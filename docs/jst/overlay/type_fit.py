"""Our text set in Reiser's own type and laid on the scan (John of St. Thomas, tome 1).

Copied 2026-12-17 from bonitz-text `bonitz_pipeline/type_fit.py`; the method is told there, in
`docs/type-fit/README.md`.  The type is cut from the book itself: one averaged picture a sort.
Every line of a column is then set in it and compared with the ink.  Changed for Reiser:
  - the page is enlarged SCALE times, so that Bonitz's measures (UP, DOWN, HALF, the limits) hold;
  - letter places come from read_places.py and lines are matched by id, never by likeness;
  - the baseline comes from the ink (`baselines`);
  - fi, fl, ff, ffi and ffl are one sort each (the print joins them); Greek twins and Bekker's raised
    letters are gone;
  - a line takes part in learning only if it has `use`; the others are set, so that their ink is
    not laid to their neighbours.
A flag says only that the ink does not look like the letter the text has there:
  swap     another sort fits the ink better than the text's
  extra    the text has a letter where there is no ink for it
  missing  ink that no letter of the text accounts for
  unseen   the text has a sort the type was never shown
  dot      a dot over a letter that has none, or an i without its dot: in/m and ri/n differ in nothing else
  tight    two letters fit the ink only when set closer than metal type can stand: o and e over an œ
  worn     another sort fits the ink better, but not the room between the neighbours, and there is no
           ink the text's letter does not have: a worn letter (John, 2026-12-17: a worn æ leaves the gap
           its a took, which an e would not).  Not a doubt about the text.
"""
from __future__ import annotations

import collections
import difflib
import unicodedata
from pathlib import Path

import numpy as np

UP, DOWN, HALF = 46, 34, 30          # rows over and under the baseline; half a sort's width
H, W = UP + DOWN, 2 * HALF + 1
PAD = 60                             # blank columns either side of the strip
EDGE = 3                             # blank rows over and under it
MIN_SAMPLES = 20                     # a sort seen less often is learned by `extend`, the others held
SCALE = 1.83                         # Reiser's line pitch is 30 pixels, Bonitz's 55
ITAL = 'ⁱ'                           # ends the name of an italic sort: aⁱ is the italic a
SMALL = 'ˢ'                          # and of a small capital: Aˢ
BOLD = 'ᵇ'                           # and of a bold letter
STYLES = ITAL + SMALL + BOLD
LIGATURES = ('ffi', 'ffl', 'ff', 'fi', 'fl')


def nfc(s: str) -> str:
    return unicodedata.normalize('NFC', s)


def split(text: str, loose=()) -> tuple[list[str], list[bool]]:
    """The line's sorts without its spaces, and whether a space stands before each.  In the words
    numbered in `loose` the letters of fi, ff ... stand apart (a word set with wide spaces)."""
    out, gap = [], []
    for n, word in enumerate(nfc(text).split()):
        i = 0
        while i < len(word):
            s = next((g for g in LIGATURES if word.startswith(g, i) and n not in loose), word[i])
            out.append(s)
            gap.append(i == 0 and len(out) > 1)
            i += len(s)
    return out, gap


def letters(text: str) -> list[str]:
    return split(text)[0]


def ink_of(gray: np.ndarray) -> np.ndarray:
    """0 paper, 1 ink, the paper's tone taken from each row's neighbourhood."""
    bg = np.percentile(gray, 90, axis=1)
    k = 41
    bg = np.convolve(np.pad(bg, k // 2, 'edge'), np.ones(k) / k, 'valid')[:, None]
    return np.clip((bg - gray) / np.maximum(bg - 40, 1) * 1.15 - .1, 0, 1).astype(np.float32)


def baselines(ink: np.ndarray, boxes: list[tuple[float, float]]) -> list[np.ndarray]:
    """Each line's baseline across the column (a y for every x): the row where the ink falls off
    most sharply, on the slope the whole column shares.  `boxes`: each line's top and foot."""
    h, w = ink.shape
    X = np.arange(w)
    cols = np.array_split(X, 16)                  # the column in upright slices, each moved by the slope
    prof = [ink[:, c].sum(1) for c in cols]
    mid = [c.mean() - w / 2 for c in cols]
    def profile(s):
        return sum(np.interp(np.arange(h) + s * m, np.arange(h), p) for m, p in zip(mid, prof)) / w
    slope = max(np.arange(-.03, .0301, .001), key=lambda s: float((np.diff(profile(s)) ** 2).sum()))
    near = [(s, profile(s)) for s in slope + np.arange(-.004, .0041, .001)]
    out = []
    for top, foot in boxes:
        a, b = max(1, int(top + .45 * (foot - top))), min(h - 3, int(foot + 4))
        best = None
        for s, p in near:
            drop = p[a - 1:b] + p[a:b + 1] - p[a + 1:b + 2] - p[a + 2:b + 3]      # two rows over y, two under
            k = int(drop.argmax())
            v = float(drop[k]) - 2 * abs(s - slope)
            if best is None or v > best[0]:
                best = v, a + k + 1, s            # the first row under the letters' feet
        out.append(best[1] + best[2] * (X - w / 2))
    return out


def cut_lines(gray: np.ndarray, lines: list[dict], name: str = '') -> list[dict]:
    """Each line's strip of ink, straightened on its baseline, with a first guess at every letter's
    place.  `gray` is the column enlarged; a line is {id, box: (top, foot), read, gx, text, use}:
    the box, and gx (the middle of each letter kraken read), in the pixels of `gray`."""
    ink, out = ink_of(gray), []
    X = np.arange(-PAD, gray.shape[1] + PAD)
    for n, (r, at) in enumerate(zip(lines, baselines(ink, [r['box'] for r in lines]))):
        base = np.interp(X, np.arange(gray.shape[1]), at)
        yy = base[None] + np.arange(-UP, DOWN)[:, None]
        y0 = np.floor(yy).astype(int)
        f = (yy - y0).astype(np.float32)
        xi = np.clip(X, 0, gray.shape[1] - 1)[None]
        def row(y):
            return np.where((y >= 0) & (y < gray.shape[0]), ink[np.clip(y, 0, gray.shape[0] - 1), xi], 0)
        strip = (1 - f) * row(y0) + f * row(y0 + 1)
        strip[:, (X < 0) | (X >= gray.shape[1])] = 0
        got = [(c, x) for c, x in zip(nfc(r['read']), r['gx']) if not c.isspace()]
        out.append({'id': r['id'], 'col': name, 'n': n + 1, 'read': ''.join(c for c, _ in got), 'use': r.get('use', False),
                    'gx': np.array([x for _, x in got], float) + PAD, 'base': base,
                    'P': np.pad(strip, ((EDGE, EDGE), (0, 0))).astype(np.float32)})
        set_text(out[-1], r['text'])
    return out


def set_text(l: dict, text: str) -> None:
    """Give the strip a text: its letters, where words break, first places."""
    ch, gap = split(text, l.get('loose', ()))
    s = ''.join(ch)
    xs = np.full(len(s), np.nan)
    for a, b, n in difflib.SequenceMatcher(None, l['read'], s, autojunk=False).get_matching_blocks():
        xs[b:b + n] = l['gx'][a:a + n]
    xs = xs[np.cumsum([0] + [len(c) for c in ch[:-1]])]      # a sort stands where its letter does
    ok = ~np.isnan(xs)
    if ok.any():
        at, known = np.where(ok)[0], xs[ok]
        j = np.arange(len(ch))
        xs = np.interp(j, at, known)         # past the ends, a letter's width apart
        xs += 20 * np.minimum(j - at[0], 0) + 20 * np.maximum(j - at[-1], 0)
    else:
        xs = np.linspace(l['gx'][0], l['gx'][-1], len(ch))
    word = np.cumsum(gap) if len(gap) else []
    it, sc, bd = l.get('it', ()), l.get('sc', {}), l.get('bd', ())
    first = np.r_[True, np.diff(word) > 0] if len(gap) else []
    ch = [c if not c.isalpha() else c + ITAL if w in it else c + SMALL if w in sc and c.isupper() and not (f and sc[w]) else c + BOLD if w in bd and w not in sc else c
          for c, w, f in zip(ch, word, first)]
    l.update(text=text, ch=ch, x0=xs, gap=np.array(gap, bool))


LEANS = np.arange(-.1, .45, .025)


def lean(a: np.ndarray) -> tuple[float, float]:
    """(the slant at which a strip's upright strokes stand sharpest, how much sharper than upright)."""
    h, w = a.shape
    X, v = np.arange(w + 60) - 30., []
    for s in LEANS:
        p = sum(np.interp(X + s * (h / 2 - y), np.arange(w), a[y], 0, 0) for y in range(h))
        v.append(float((np.diff(p) ** 2).sum()))
    return float(LEANS[int(np.argmax(v))]), max(v) / max(v[int(np.abs(LEANS).argmin())], 1e-6)


def weights(l: dict, ty: Type) -> np.ndarray:
    """Each word's ink against the ink its letters have in the type (1 as the type, a bold word 1.2 and
    more); nan for a word with a letter the type lacks."""
    word, own = np.cumsum(l['gap']), l['P'][EDGE + 8:EDGE + UP + 3]
    mass = ty.T[:, 8:UP + 3].sum((1, 2))
    out = np.full(int(word[-1]) + 1 if len(word) else 0, np.nan)
    for w in range(len(out)):
        i = np.flatnonzero(word == w)
        k = [ty.idx.get(l['ch'][j], -1) for j in i]
        if min(k) >= 0:
            a, b = int(l['x0'][i[0]]) - 16, int(l['x0'][i[-1]]) + 17
            out[w] = own[:, max(0, a):b].sum() / mass[k].sum()
    return out


def _try(l: dict, ty: Type, T: np.ndarray, w: int, style: str) -> bool:
    """Set word w in another style, and leave it so if that explains the ink better."""
    i = np.flatnonzero(np.cumsum(l['gap']) == w)
    new = [ty.idx.get(l['ch'][j] + style, -1) for j in i]
    if max(new) < 0 or min(l['k'][i]) < 0:
        return False
    ink = _own(l)[:, max(0, int(l['xi'][i[0]]) - 18):int(l['xi'][i[-1]]) + 19]
    was, before = (l['xi'].copy(), l['dy'].copy(), l['k'].copy()), misfit(l, T)
    l['k'][i] = [n if n >= 0 else k for n, k in zip(new, l['k'][i])]
    settle(l, T, 3)
    if before - misfit(l, T) > .03 * float((ink ** 2).sum()):
        for j, n in zip(i, new):         # only the letters the type has in this style: `fit` looks each name up again
            l['ch'][j] += style if n >= 0 else ''
        return True
    l['xi'], l['dy'], l['k'] = was
    return False


def letters_in(ch) -> int:
    """How many letters these sorts print: a joined ffi is three."""
    return sum(len(c.rstrip(STYLES)) for c in ch if c[0].isalpha())


def restyled(l: dict, ty: Type, T: np.ndarray) -> None:
    """The words the first look at the ink missed, tried against the type.  Italic: a word beside an
    italic one, or one whose ink its letters leave an eighth of unexplained.  Bold: a run of heavy words of
    eight letters and more; one short word is heavy by chance (p78: et, in, non, de)."""
    word = np.cumsum(l['gap'])
    n = int(word[-1]) + 1 if len(word) else 0
    it, styles = set(l.get('it', ())), {s[-1] for s in ty.sorts}
    plain = lambda w: w not in it and w not in l.get('sc', {})
    for w in [w for w, full in l.get('sc', {}).items() if not full]:      # a full capital first after all?
        j = int(np.flatnonzero((word == w) & np.array([c[0].isalpha() for c in l['ch']]))[0])
        big = ty.idx.get(l['ch'][j].rstrip(SMALL), -1)
        if big < 0 or l['k'][j] < 0:
            continue
        ink = _own(l)[:, max(0, int(l['xi'][j]) - 20):int(l['xi'][j]) + 21]
        was, before = (l['xi'].copy(), l['dy'].copy(), l['k'].copy()), misfit(l, T)
        l['k'][j] = big
        settle(l, T, 6)
        if before - misfit(l, T) > .1 * float((ink ** 2).sum()):
            l['ch'][j], l['sc'] = l['ch'][j].rstrip(SMALL), {**l['sc'], w: True}
        else:
            l['xi'], l['dy'], l['k'] = was
    if ITAL in styles:
        own = _own(l); left = (own - render(l, T)) ** 2; own = own ** 2
        def poor(w):
            i = np.flatnonzero(word == w)
            at = slice(max(0, int(l['xi'][i[0]]) - 14), int(l['xi'][i[-1]]) + 15)
            return left[:, at].sum() > .12 * own[:, at].sum()
        for w in [w for w in range(n) if plain(w) and (w - 1 in it or w + 1 in it or poor(w))]:
            if _try(l, ty, T, w, ITAL):
                it.add(w)
        l['it'] = frozenset(it)
    if BOLD in styles:
        own, got, run = _own(l), set(), []
        for w in range(n + 1):
            if w < n and plain(w):
                i = np.flatnonzero(word == w)
                at = slice(max(0, int(l['xi'][i[0]]) - 18), int(l['xi'][i[-1]]) + 19)
                if min(l['k'][i]) >= 0 and own[EDGE + 8:EDGE + UP + 3, at].sum() >= 1.06 * T[l['k'][i], 8:UP + 3].sum():
                    run.append(w); continue
            if letters_in(c for c, v in zip(l['ch'], word) if v in run) >= 8:
                got |= {v for v in run if _try(l, ty, T, v, BOLD)}
            run = []
        keep = {w for r in _runs(sorted(got)) if letters_in(c for c, v in zip(l['ch'], word) if v in r) >= 8 for w in r}
        for w in got - keep:
            for j in np.flatnonzero(word == w):
                l['ch'][j] = l['ch'][j].rstrip(BOLD)
                l['k'][j] = ty.idx.get(l['ch'][j], -1)
        l['bd'] = frozenset(keep)


def _runs(ns: list[int]) -> list[list[int]]:
    out = []
    for v in ns:
        if out and out[-1][-1] == v - 1:
            out[-1].append(v)
        else:
            out.append([v])
    return out


def spaced(l: dict, ty: Type) -> list[int]:
    """The words set with their letters apart, Reiser's other way to stress a word.  In seven columns the
    words set close stood 2.2 pixels wide at most, those set apart 2.8 and more (2026-12-17)."""
    word, k = np.cumsum(l['gap']), l['k']
    far, two = set(), set()
    for w in range(int(word[-1]) + 1 if len(word) else 0):
        i = np.flatnonzero(word == w)
        over = [l['xi'][b] - l['xi'][a] - ty.r[k[a]] - ty.q[k[b]] for a, b in zip(i, i[1:])
                if min(k[a], k[b]) >= 0 and l['ch'][a][0].isalpha() and l['ch'][b][0].isalpha()]
        if over and np.median(over) >= 2.5:
            (far if len(over) > 1 else two).add(w)
    return sorted(far | {w for w in two if w - 1 in far or w + 1 in far})


def small_caps(l: dict) -> dict:
    """{word: whether its first letter is a full capital} for the all-capital words whose letters stand
    as high as small capitals (25-30 pixels; a full one 35-40), by the ink."""
    word, out = np.cumsum(l['gap']), {}
    for w in range(int(word[-1]) + 1 if len(word) else 0):
        i = [j for j in np.flatnonzero(word == w) if l['ch'][j][0].isalpha()]
        if len(i) < 2 or not all(l['ch'][j][0].isupper() for j in i):
            continue
        high = []
        for j in i:
            x = int(round(l['x0'][j]))
            m = l['P'][EDGE:EDGE + UP, max(0, x - 9):x + 10].max(1) > .35
            m[:4] = False                     # the feet of the line above
            on = np.flatnonzero(m)
            cut = np.flatnonzero(np.diff(on) > 12)          # ink far over the letter is not its own
            high.append(UP - on[cut[-1] + 1 if len(cut) else 0] if len(on) else 0)
        rest = float(np.median(high[1:]))
        if 18 <= rest <= 33:
            out[w] = high[0] >= rest + 5
    return out


def italics(l: dict) -> frozenset:
    """The words that lean, by the ink alone.  A word of one or two letters says too little by itself:
    it is italic if a neighbour is and it does not stand upright."""
    word, x = np.cumsum(l['gap']), np.round(l['x0']).astype(int)
    n, got, short = int(word[-1]) + 1 if len(word) else 0, set(), {}
    for w in range(n):
        i = np.flatnonzero(word == w)
        size = sum(len(l['ch'][j]) for j in i if l['ch'][j][0].isalpha())
        if not size:
            continue
        s, r = lean(l['P'][EDGE + UP - 40:EDGE + UP + 14, max(0, x[i[0]] - 18):x[i[-1]] + 18])
        if .15 <= s <= .375 and r > 1.1:
            (got.add(w) if size > 2 else short.setdefault(w, 1))
    for _ in range(n):
        got |= {w for w in short if w - 1 in got or w + 1 in got}
    return frozenset(got)


def _sorts(l: dict, idx: dict) -> np.ndarray:
    return np.array([idx.get(l['ch'][i], -1) for i in range(len(l['ch']))], int)


def place(l: dict, idx: dict, off: np.ndarray | None = None) -> None:
    l['k'] = _sorts(l, idx)
    x = l['x0'] + (np.where(l['k'] >= 0, off[l['k']], 0) if off is not None else 0)
    l['x'] = x
    l['xi'] = np.clip(np.round(x).astype(int), HALF, l['P'].shape[1] - HALF - 1)
    l['dy'] = np.zeros(len(l['ch']), int)


def _draw(canvas: np.ndarray, t: np.ndarray, x: int, top: int) -> None:
    a, b = max(0, top), min(canvas.shape[0], top + H)
    if a < b:
        canvas[a:b, x - HALF:x + HALF + 1] += t[a - top:b - top]


def render(l: dict, T: np.ndarray) -> np.ndarray:
    r = np.zeros_like(l['P'])
    for x, d, k in zip(l['xi'], l['dy'], l['k']):
        if k >= 0:
            _draw(r, T[k], x, EDGE + d)
    return r


def neighbours(column: list[dict], T: np.ndarray) -> None:
    """The ink each strip shows of the lines over and under it (descenders,
    accents), so that it is not laid to the line's own letters."""
    for i, l in enumerate(column):
        r = np.zeros_like(l['P'])
        for m in column[max(0, i - 1):i] + column[i + 1:i + 2]:
            if m['P'].shape != l['P'].shape:
                continue
            for x, d, k in zip(m['xi'], m['dy'], m['k']):
                if k >= 0:
                    _draw(r, T[k], x, EDGE + d + int(round(m['base'][x] - l['base'][x])))
        l['nb'] = r


def _own(l: dict) -> np.ndarray:
    nb = l.get('nb')
    return l['P'] if nb is None else np.clip(l['P'] - nb, 0, 1)


def settle(l: dict, T: np.ndarray, rx: int = 2, rd: int = 1, reach: int = 26) -> None:
    """Move each letter to where it fits best with the others held."""
    res = _own(l) - render(l, T)
    for i, k in enumerate(l['k']):
        if k < 0:
            continue
        x, d = l['xi'][i], l['dy'][i]
        _draw(res, T[k], x, EDGE + d)
        best = None
        for dd in range(max(-2, d - rd), min(2, d + rd) + 1):
            for X in range(x - rx, x + rx + 1):
                if X < HALF or X + HALF + 1 > res.shape[1] or abs(X - l['x'][i]) > reach:
                    continue
                v = float((res[EDGE + dd:EDGE + dd + H, X - HALF:X + HALF + 1] * T[k]).sum()) - .02 * abs(X - x)
                if best is None or v > best[0]:
                    best = (v, X, dd)
        if best:
            l['xi'][i], l['dy'][i] = best[1:]
        _draw(res, -T[k], l['xi'][i], EDGE + l['dy'][i])


def widths(lines: list[dict], n: int) -> tuple[np.ndarray, np.ndarray]:
    """(right, left) half-widths: next letter's place = right + left inside a word."""
    A, B, D = [], [], []
    for l in lines:
        for i in range(len(l['k']) - 1):
            if l['k'][i] >= 0 and l['k'][i + 1] >= 0 and not l['gap'][i + 1]:
                A.append(l['k'][i]); B.append(l['k'][i + 1]); D.append(l['xi'][i + 1] - l['xi'][i])
    A, B, D = np.array(A), np.array(B), np.array(D, float)
    r, q = np.full(n, 12.), np.full(n, 12.)
    keep = np.ones(len(D), bool)
    for turn in range(3):            # drop letterspaced and badly set pairs
        for _ in range(60):
            for v, i, o, j in ((r, A, q, B), (q, B, r, A)):
                s = np.bincount(i[keep], (D - o[j])[keep], n)
                m = np.bincount(i[keep], minlength=n)
                v[:] = (s + 24) / (m + 2)
        keep = np.abs(D - r[A] - q[B]) < 7
    return r, q


def chain(l: dict, T: np.ndarray, r: np.ndarray, q: np.ndarray, reach: int = 26) -> None:
    """Place the whole line at once: each letter's fit to the ink, and the
    distance the type itself sets between letters of one word."""
    P, E = _own(l), (T ** 2).sum((1, 2))
    K, R = l['k'], np.arange(-reach, reach + 1)
    n = len(K)
    if not n:
        return
    c = np.clip(np.round(l['x']).astype(int), HALF + reach, P.shape[1] - HALF - reach - 1)
    U = np.zeros((n, len(R)))
    for i, k in enumerate(K):
        if k < 0:
            continue
        a = P[EDGE:EDGE + H, c[i] - HALF - reach:c[i] + HALF + reach + 1]
        win = np.lib.stride_tricks.sliding_window_view(a, W, axis=1)      # H, pos, W
        U[i] = E[k] - 2 * np.einsum('hpw,hw->p', win, T[k], optimize=True)
        U[i] += .02 * R ** 2
    best, back = U[0].copy(), []
    for i in range(1, n):
        d = (c[i] + R)[None] - (c[i - 1] + R)[:, None]
        want = (r[K[i - 1]] if K[i - 1] >= 0 else 12) + (q[K[i]] if K[i] >= 0 else 12)
        over = d - want
        if l['gap'][i]:
            cost = np.where(over < 5, .3 * (over - 5) ** 2, 0)
        else:
            cost = np.where(over < 0, .5 * over ** 2, np.minimum(.15 * over ** 2, 30))
        tot = best[:, None] + np.minimum(cost, 400)
        j = tot.argmin(0)
        back.append(j)
        best = tot[j, np.arange(len(R))] + U[i]
    p = int(best.argmin())
    path = [p]
    for j in reversed(back):
        p = int(j[p])
        path.append(p)
    l['xi'] = c + R[np.array(path[::-1])]
    l['dy'][:] = 0


def misfit(l: dict, T: np.ndarray) -> float:
    return float(((_own(l) - render(l, T)) ** 2).sum())


def fit(l: dict, ty_T, r, q, idx, starts=(('now', 2), ('chain', 2))) -> None:
    """Set the line from each start and keep the setting that leaves least ink
    unexplained: the chain mends a letter that slid onto its neighbour, but
    on letterspaced words the free setting is the better one."""
    best = None
    keep = l['xi'].copy(), l['dy'].copy(), l['k'].copy()
    for how, rx in starts:
        l['xi'], l['dy'], l['k'] = (a.copy() for a in keep)
        if how != 'now':
            l['k'] = _sorts(l, idx)
        if how == 'chain':
            chain(l, ty_T, r, q)
        elif how == 'guess':
            l['xi'] = np.clip(np.round(l['x']).astype(int), HALF, l['P'].shape[1] - HALF - 1)
            l['dy'][:] = 0
            settle(l, ty_T, 6)
        settle(l, ty_T, 3)
        settle(l, ty_T, rx)
        e = misfit(l, ty_T)
        if best is None or e < best[0]:
            best = e, l['xi'], l['dy'], l['k']
    l['xi'], l['dy'], l['k'] = best[1:]


class Type:
    """The learned sorts: pictures, places and widths."""

    def __init__(self, sorts, T, off, r, q, count):
        self.sorts, self.T, self.off, self.r, self.q, self.count = list(sorts), T, off, r, q, count
        self.idx = {c: i for i, c in enumerate(self.sorts)}

    def save(self, path: Path) -> None:
        np.savez_compressed(path, sorts=np.array(self.sorts), T=self.T.astype(np.float32),
                            off=self.off, r=self.r, q=self.q, count=self.count)

    @classmethod
    def load(cls, path: Path) -> 'Type':
        z = np.load(path, allow_pickle=False)
        return cls([str(s) for s in z['sorts']], z['T'], z['off'], z['r'], z['q'], z['count'])


def learn(columns: list[list[dict]], rounds: int = 6, log=lambda *a: None) -> Type:
    lines = [l for c in columns for l in c]
    used = [l for l in lines if l['use']]
    cnt = collections.Counter()
    for l in used:
        cnt.update(l['ch'][i] for i in range(len(l['ch'])))
    sorts = [c for c, n in cnt.most_common() if n >= MIN_SAMPLES]
    idx = {c: i for i, c in enumerate(sorts)}
    n, xx = len(sorts), np.arange(-HALF, HALF + 1)
    window = np.exp(-(np.abs(xx) / 16.) ** 4).astype(np.float32)
    for l in lines:
        place(l, idx)

    def mean():
        A, m = np.zeros((n, H, W), np.float32), np.zeros(n)
        for l in used:
            for x, k in zip(l['xi'], l['k']):
                if k >= 0:
                    A[k] += l['P'][EDGE:EDGE + H, x - HALF:x + HALF + 1]
                    m[k] += 1
        return A / np.maximum(m, 1)[:, None, None]

    T = mean()
    for _ in range(4):                       # each letter onto its sort's average
        Z = T * window
        Z = Z - Z.mean((1, 2), keepdims=True)
        for l in lines:
            for i, k in enumerate(l['k']):
                if k >= 0:
                    l['xi'][i] = max(
                        (float((l['P'][EDGE:EDGE + H, X - HALF:X + HALF + 1] * Z[k]).sum()), X)
                        for X in range(l['xi'][i] - 5, l['xi'][i] + 6)
                        if HALF <= X < l['P'].shape[1] - HALF and abs(X - l['x0'][i]) <= 22 or X == l['xi'][i])[1]
        T = mean()
    T = T * window * .5

    def improve(T, steps):
        m = np.bincount(np.concatenate([l['k'][l['k'] >= 0] for l in used]), minlength=n)[:, None, None]
        V = np.zeros_like(T)
        for _ in range(steps):
            G = np.zeros_like(T)
            for l in used:
                r = _own(l) - render(l, T)
                for x, d, k in zip(l['xi'], l['dy'], l['k']):
                    if k >= 0:
                        G[k] += r[EDGE + d:EDGE + d + H, x - HALF:x + HALF + 1]
            V = .7 * V + .5 * G / (m + 2)
            T = np.clip(T + V - .002, 0, 1).astype(np.float32)
        return T

    for it in range(rounds):
        T = tidy(improve(T, 6))
        for k in range(n):                   # keep each picture centred
            m = T[k].sum(0)
            c = int(round(float((m * xx).sum() / max(m.sum(), 1e-6))))
            if c:
                T[k] = np.roll(T[k], -c, 1)
                for l in lines:
                    l['xi'][l['k'] == k] += c
        for l in lines:
            l['xi'] = np.clip(l['xi'], HALF, l['P'].shape[1] - HALF - 1)
        for c in columns:
            neighbours(c, T)
        off = _offsets(used, n)
        if it >= 2:
            r, q = widths(used, n)
            for l in lines:
                l['x'] = l['x0'] + np.where(l['k'] >= 0, off[l['k']], 0)
                fit(l, T, r, q, idx)
                if it == 2:
                    level(l, T)
        else:
            for l in lines:
                settle(l, T, 3)
        e = sum(misfit(l, T) for l in used)
        log(f'round {it}: ink not explained {e / sum(float((_own(l) ** 2).sum()) for l in used):.3f}')
    T = improve(T, 8)
    T = np.where(T > .06, T, 0).astype(np.float32)
    return Type(sorts, T, _offsets(used, n), *widths(used, n),
                np.bincount(np.concatenate([l['k'][l['k'] >= 0] for l in used]), minlength=n))


def _set(job: tuple) -> tuple:
    return job[0], set_column(*job)


def _middle(g: np.ndarray) -> int:
    """How far the letter in a wide patch stands from the patch's middle, by its edges."""
    on = np.where((g > .3).sum(0) > 1)[0]
    parts = [p for p in np.split(on, np.where(np.diff(on) > 6)[0] + 1) if len(p)]
    if not parts:
        return 0
    mid = min(parts, key=lambda p: np.abs(p - HALF - 12).min())
    return int(np.clip(round((mid[0] + mid[-1]) / 2) - HALF - 12, -12, 12))


def extend(ty: Type, columns: list[list[dict]], log=lambda *a: None, run=map) -> Type:
    """The type with every sort of these columns that it lacked, however few
    the samples. The sorts it has are held as they are; what they leave of the
    ink where a new one stands is that sort. `count` says how many were seen,
    and `flags` does not trust a sort seen fewer than MIN_CHECK times."""
    at = np.abs(np.arange(-HALF, HALF + 1))
    narrow = np.exp(-(at / 16.) ** 4).astype(np.float32)
    broad = np.exp(-(at / 29.) ** 16).astype(np.float32)    # a capital, its breathing standing before it
    new = sorted({s for c in columns for l in c if l['use'] for s in l['ch']} - set(ty.sorts))
    old = len(ty.sorts)
    big = ty
    for turn in range(2):
        got = {s: [] for s in new}                 # (wide patch, line, letter)
        sets = list(run(_set, [(c, big) for c in columns]))
        for c, here in sets:
            for l in c:
                names = l['ch'] if l['use'] else []
                at = [i for i, s in enumerate(names) if s in got]
                if not at:
                    continue
                bare = here.T.copy()
                bare[old:] = 0                     # leave the new sorts' own ink in
                res = np.pad(_own(l) - render(l, bare), ((4, 4), (12, 12)))
                for i in at:
                    y, x = 4 + EDGE + int(l['dy'][i]), int(l['xi'][i]) + 12
                    got[names[i]].append((np.clip(res[y - 2:y + H + 2, x - HALF - 12:x + HALF + 13], 0, 1), l, i))
        new = [s for s in new if got[s]]           # a ligature whose letters all stood apart is no sort here
        T, off, rt, lf = [], [], [], []
        for s in new:
            G, sh = [g for g, _, _ in got[s]], [(0, 0)] * len(got[s])
            cut = lambda g, d, x: g[2 + d:2 + d + H, 12 + x:12 + x + W]
            window = broad if s[0].isupper() else narrow
            if window is broad:              # centre each on its own edges, breathing and all: H has two like stems
                sh = [(0, _middle(g)) for g in G]
            for _ in range(6):
                t = np.stack([cut(g, *v) for g, v in zip(G, sh)])
                t = (np.median(t, 0) if len(t) >= 5 else t.mean(0)) * window
                m = t.sum(0)
                c0 = int(round(float((m * np.arange(-HALF, HALF + 1)).sum() / max(m.sum(), 1e-6))))
                t = t if window is broad else np.roll(t, -c0, 1)
                sh = [max((float((cut(g, d, x) * t).sum()) - .02 * (abs(x) + abs(d)), d, x)
                          for d in (-2, -1, 0, 1, 2) for x in range(-12, 13))[1:] for g in G]
            t = np.stack([cut(g, *v) for g, v in zip(G, sh)])
            t = (np.median(t, 0) if len(t) >= 5 else t.mean(0)) * window
            t = np.where(t > .1, t, 0).astype(np.float32)
            T.append(t)
            wide = np.where(t.max(0) > .3)[0]
            half = (wide[-1] - wide[0]) / 2 + 2 if len(wide) else 10.
            right, left, o = [], [], []
            for (g, l, i), (d, x) in zip(got[s], sh):
                X = l['xi'][i] + x
                o.append(X - l['x0'][i])
                if i + 1 < len(l['k']) and 0 <= l['k'][i + 1] < old and not l['gap'][i + 1]:
                    right.append(l['xi'][i + 1] - X - ty.q[l['k'][i + 1]])
                if i and 0 <= l['k'][i - 1] < old and not l['gap'][i]:
                    left.append(X - l['xi'][i - 1] - ty.r[l['k'][i - 1]])
            off.append(np.median(o))
            rt.append(np.median(right) if len(right) >= 2 else half)
            lf.append(np.median(left) if len(left) >= 2 else half)
        big = Type(ty.sorts + new, np.concatenate([ty.T, np.stack(T)]) if new else ty.T, np.r_[ty.off, off],
                   np.r_[ty.r, rt], np.r_[ty.q, lf], np.r_[ty.count, [len(got[s]) for s in new]].astype(int))
        log(f'pass {turn}: {len(new)} new sorts, ' + ' '.join(f'{s}{len(got[s])}' for s in new))
    return big


def restyle(ty: Type, columns: list[list[dict]], rounds: int = 5, log=lambda *a: None) -> Type:
    """The type with the italic letters and small capitals of these columns.  Each starts as the roman
    letter slanted, or the capital made smaller, and is then corrected by the ink the line leaves
    unexplained; the sorts `ty` has are held.  All letters of a line are corrected at once, so letters
    that touch are not learned as one."""
    old = len(ty.sorts)
    cnt = collections.Counter(c for col in columns for l in col if l['use'] for c in l['ch'] if c[-1] in STYLES and c[:-1] in ty.idx)
    new = sorted(cnt)
    yy, xx = np.mgrid[:H, :W].astype(float)
    def seed(c):
        t = ty.T[ty.idx[c[:-1]]]
        z = .78 if c[-1] == SMALL else 1.
        Y = UP + (yy - UP) / z
        X = HALF + (xx - HALF) / z + (.27 * (yy - UP + 14) if c[-1] == ITAL else 0)
        if c[-1] == BOLD:
            t = .4 * t + .6 * np.maximum(t, np.maximum(np.roll(t, 1, 1), np.roll(t, -1, 1)))
        y0, x0 = np.floor(Y).astype(int), np.floor(X).astype(int)
        at = lambda y, x: np.where((y >= 0) & (y < H) & (x >= 0) & (x < W), t[np.clip(y, 0, H - 1), np.clip(x, 0, W - 1)], 0)
        f, g = Y - y0, X - x0
        return ((1 - f) * (1 - g) * at(y0, x0) + (1 - f) * g * at(y0, x0 + 1) + f * (1 - g) * at(y0 + 1, x0) + f * g * at(y0 + 1, x0 + 1)).astype(np.float32)
    base = np.array([ty.idx[c[:-1]] for c in new]); z = np.array([.82 if c[-1] == SMALL else 1. for c in new])
    big = Type(ty.sorts + new, np.concatenate([ty.T, np.stack([seed(c) for c in new])]), np.r_[ty.off, ty.off[base]],
               np.r_[ty.r, ty.r[base] * z], np.r_[ty.q, ty.q[base] * z], np.r_[ty.count, [cnt[c] for c in new]].astype(int))
    log(f'{len(new)} sorts, {sum(cnt.values())} letters')
    work = []                                  # (line, this column's inking of the held sorts)
    for c in columns:
        here = set_column(c, big)
        work += [(l, here.T[:old]) for l in c if l['use'] and (l['k'] >= old).any()]
    T, n, at = big.T[old:].copy(), len(big.sorts), np.arange(-HALF, HALF + 1)
    m = np.bincount(np.concatenate([l['k'] for l, _ in work]).clip(0), minlength=n)[old:, None, None]
    for turn in range(rounds):
        V = np.zeros_like(T)
        for _ in range(8):
            G = np.zeros_like(T)
            for l, held in work:
                r = _own(l) - render(l, np.concatenate([held, T]))
                for x, d, k in zip(l['xi'], l['dy'], l['k']):
                    if k >= old:
                        G[k - old] += r[EDGE + d:EDGE + d + H, x - HALF:x + HALF + 1]
            V = .7 * V + .5 * G / (m + 2)
            T = np.clip(T + V - .002, 0, 1).astype(np.float32)
        T = tidy(T)
        for j in range(len(T)):
            w = T[j].sum(0)
            c = int(round(float((w * at).sum() / max(w.sum(), 1e-6))))
            if c:
                T[j] = np.roll(T[j], -c, 1)
                for l, _ in work:
                    l['xi'][l['k'] == old + j] += c
        A, B, D = [], [], []
        for l, _ in work:
            l['xi'] = np.clip(l['xi'], HALF, l['P'].shape[1] - HALF - 1)
            for i in range(len(l['k']) - 1):
                if min(l['k'][i], l['k'][i + 1]) >= 0 and max(l['k'][i], l['k'][i + 1]) >= old and not l['gap'][i + 1]:
                    A.append(l['k'][i]); B.append(l['k'][i + 1]); D.append(l['xi'][i + 1] - l['xi'][i])
        A, B, D = np.array(A), np.array(B), np.array(D, float)
        r, q = big.r.copy(), big.q.copy()
        for _ in range(40):
            for v, i, o, j in ((r, A, q, B), (q, B, r, A)):
                for k in range(old, n):
                    d = (D - o[j])[i == k]
                    if len(d):
                        v[k] = np.median(d) if len(d) > 2 else (d.sum() + 2 * v[k]) / (len(d) + 2)
        big = Type(big.sorts, np.concatenate([ty.T, T]), big.off, r, q, big.count)
        own = _offsets([l for l, _ in work], n)
        big.off = np.r_[ty.off, own[old:]]
        e = f = 0.
        for l, held in work:
            l['x'] = l['x0'] + np.where(l['k'] >= 0, big.off[l['k']], 0)
            full = np.concatenate([held, T])
            fit(l, full, r, q, big.idx, (('now', 2), ('chain', 2)))
            e += misfit(l, full); f += float((_own(l) ** 2).sum())
        log(f'style round {turn}: ink not explained {e / f:.3f} on {len(work)} lines')
    return big


def tidy(T: np.ndarray) -> np.ndarray:
    """The letters without the ghosts beside and under them: the average of what usually stands next to
    a letter, and the heads of the line below.  Kept is what lies within 3 pixels of firm ink."""
    firm = T > .5 * T.max((1, 2), keepdims=True)
    firm[:, UP + 26:] = False
    near = np.zeros_like(firm)
    P = np.pad(firm, ((0, 0), (3, 3), (3, 3)))
    for a in range(7):
        for b in range(7):
            near |= P[:, a:a + H, b:b + W]
    return np.where(near, T, 0).astype(np.float32)


def _offsets(lines, n):
    got = collections.defaultdict(list)
    for l in lines:
        for a, b, k in zip(l['xi'], l['x0'], l['k']):
            got[k].append(a - b)
    return np.array([np.median(got[k]) if got[k] else 0. for k in range(n)])


def level(l: dict, T: np.ndarray) -> None:
    """Put the strip on the line's true baseline: kraken's can be off by a few
    pixels or tilted, and then every letter of the line looks wrong. Each
    letter says how far up or down it fits best; a straight line through
    those moves the strip."""
    P, n = l['P'], len(l['k'])
    at, by, w = [], [], []
    for i, k in enumerate(l['k']):
        if k < 0 or T[k].sum() < 25:
            continue
        x = l['xi'][i]
        big = np.pad(P[EDGE:-EDGE, x - HALF:x + HALF + 1], ((8, 8), (0, 0)))
        got = [float((big[8 + d:8 + d + H] * T[k]).sum()) for d in range(-7, 8)]
        at.append(x); by.append(int(np.argmax(got)) - 7); w.append(float((T[k] ** 2).sum()))
    if len(at) < 6:
        return
    at, by = np.array(at, float), np.array(by, float)
    keep = np.ones(len(at), bool)
    for _ in range(4):
        a, b = np.polyfit(at[keep], by[keep], 1)
        e = np.abs(by - a * at - b)
        new = e <= max(1.5, 1.5 * float(np.median(e)))
        if new.sum() < 6:
            break
        keep = new
    X = np.arange(P.shape[1])
    # near the gutter the page curls and the line dips: follow it with the middle
    # value of every seven letters, so that no one letter can bend the line
    e = by - a * at - b
    m = np.array([np.median(e[max(0, min(i - 3, len(e) - 7)):max(0, min(i - 3, len(e) - 7)) + 7]) for i in range(len(e))])
    m = np.convolve(np.pad(m, 2, 'edge'), np.ones(5) / 5, 'valid')
    move = np.clip(a * np.clip(X, at.min(), at.max()) + b + np.interp(X, at, m), -7, 7)
    if np.abs(move).max() < .4:
        return
    yy = np.arange(P.shape[0])[:, None] + move[None]
    y0 = np.floor(yy).astype(int)
    f = (yy - y0).astype(np.float32)
    def row(y):
        return np.where((y >= 0) & (y < P.shape[0]), P[np.clip(y, 0, P.shape[0] - 1), X[None]], 0)
    l['P'] = ((1 - f) * row(y0) + f * row(y0 + 1)).astype(np.float32)
    l['base'] = l['base'] + move


def inked(column: list[dict], ty: Type) -> np.ndarray:
    """The type as this column prints it: one small blur or sharpening for all
    sorts alike (5 x 5), so a heavy or grey page is not read as wrong letters.
    The same for every sort, it can bend no letter toward a mistake in the text."""
    k = [(a, b) for a in range(-2, 3) for b in range(-2, 3)]
    A, B = np.zeros((25, 25)), np.zeros(25)
    for l in column:
        R = render(l, ty.T)
        rows = [np.roll(R, s, (0, 1))[EDGE:-EDGE, 4:-4].ravel() for s in k]
        m = np.stack(rows)[:, rows[12] > .02]
        y = _own(l)[EDGE:-EDGE, 4:-4].ravel()[rows[12] > .02]
        A += m @ m.T
        B += m @ y
    c = np.linalg.solve(A + np.eye(25) * A.trace() / 25 * .01, B + np.eye(25)[12] * A.trace() / 25 * .01)
    return np.clip(sum(v * np.roll(ty.T, s, (1, 2)) for v, s in zip(c, k)), 0, 1).astype(np.float32)


def loosen(l: dict, ty: Type, T: np.ndarray) -> None:
    """Try each word that has a ligature with its letters apart, and keep what leaves less ink."""
    words = l['text'].split()
    for n, w in enumerate(words):
        if not {g for g in split(w)[0] if len(g) > 1} & set(ty.idx):     # none, or not learned yet
            continue
        was = {k: l[k] for k in ('ch', 'gap', 'x0', 'x', 'xi', 'dy', 'k')}
        loose, before = l.get('loose', frozenset()), misfit(l, T)
        l['loose'] = loose | {n}
        set_text(l, l['text'])
        place(l, ty.idx, ty.off)
        fit(l, T, ty.r, ty.q, ty.idx, (('guess', 2), ('chain', 2)))
        if misfit(l, T) > before - 8:
            l.update(was, loose=loose)


def set_column(column: list[dict], ty: Type) -> Type:
    """Set a whole column; returns the type as this column prints it, which
    `score` and the pictures must use."""
    for l in column:
        l.pop('nb', None)
        place(l, ty.idx, ty.off)
    here = Type(ty.sorts, ty.T, ty.off, ty.r, ty.q, ty.count)
    for turn in range(4):
        for l in column:
            fit(l, here.T, ty.r, ty.q, ty.idx,
                (('guess', 2), ('chain', 2)) if not turn else (('now', 2), ('chain', 2)))
            if turn < 2:
                level(l, here.T)
        neighbours(column, here.T)
        if turn == 0:       # another kraken model marks its letters elsewhere: this column's own offsets
            own = _offsets(column, len(ty.sorts))
            seen = np.bincount(np.concatenate([l['k'][l['k'] >= 0] for l in column]), minlength=len(ty.sorts))
            own = np.where(seen >= 5, own, ty.off + float(np.median((own - ty.off)[seen >= 5])) if (seen >= 5).any() else ty.off)
            for l in column:
                l['x'] = l['x0'] + np.where(l['k'] >= 0, own[l['k']], 0)
                if 'it' in l and not l.get('held'):      # the strip is level now: read the styles again
                    now = italics(l), small_caps(l)
                    if now != (l['it'], l['sc']):
                        l['it'], l['sc'] = now
                        set_text(l, l['text'])
                        place(l, ty.idx, own)
                        fit(l, here.T, ty.r, ty.q, ty.idx, (('guess', 2), ('chain', 2)))
        if turn == 1:
            for l in column:
                loosen(l, ty, here.T)
                if not l.get('held'):
                    l['first'] = l.get('it', frozenset()), dict(l.get('sc', {})), l.get('bd', frozenset())   # for measure.py
                    restyled(l, ty, here.T)
        if turn == 1 and len(column) >= 10:      # too few lines say little of the inking
            here.T = inked(column, ty)
    return here


TIGHT = 7               # pixels two letters may stand closer than their own widths: real pairs 6 at most, oe over œ 9 and more


def tight(l: dict, ty: Type) -> list[tuple[int, int]]:
    """(i, pixels) for each letter i set too close to the next letter of its word."""
    k, out = l['k'], []
    for i in range(len(k) - 1):
        if min(k[i], k[i + 1]) >= 0 and not l['gap'][i + 1] and l['ch'][i][0].isalpha() and l['ch'][i + 1][0].isalpha():
            short = ty.r[k[i]] + ty.q[k[i + 1]] - (l['xi'][i + 1] - l['xi'][i])
            if short > TIGHT:
                out.append((i, int(round(short))))
    return out


def apart(l: dict, ty: Type) -> np.ndarray:
    """The letters' places for drawing: those set too close are moved apart to their true distance, so
    that a wrong oe does not pass for an œ (John, 2026-12-17)."""
    x = l['xi'].copy()
    for i, short in tight(l, ty):
        x[i] -= short // 2
        x[i + 1] += short - short // 2
    return np.clip(x, HALF, l['P'].shape[1] - HALF - 1)


def tracking(l: dict, ty: Type) -> np.ndarray:
    """For each letter, what its word adds between letters (spaced-out words), by the word's median."""
    n, out, i = len(l['k']), np.zeros(len(l['k'])), 0
    while i < n:
        j = i + 1
        while j < n and not l['gap'][j]:
            j += 1
        over = [l['xi'][m + 1] - l['xi'][m] - ty.r[l['k'][m]] - ty.q[l['k'][m + 1]]
                for m in range(i, j - 1) if l['k'][m] >= 0 and l['k'][m + 1] >= 0]
        out[i:j] = np.median(over) if len(over) > 2 else 0
        i = j
    return out


def room(l: dict, ty: Type, i: int, x: int, tr: float) -> np.ndarray:
    """Which sorts, set at x in place of letter i, would stand as the type sets them by its neighbours."""
    ok, k = np.ones(len(ty.sorts), bool), l['k']
    if i and not l['gap'][i] and k[i - 1] >= 0:
        ok &= np.abs(x - l['xi'][i - 1] - ty.r[k[i - 1]] - ty.q - tr) <= ROOM
    if i + 1 < len(k) and not l['gap'][i + 1] and k[i + 1] >= 0:
        ok &= np.abs(l['xi'][i + 1] - x - ty.r - ty.q[k[i + 1]] - tr) <= ROOM
    return ok


DOTTED = ('i', 'i' + ITAL, 'i' + BOLD)


def dots(l: dict, ty: Type) -> np.ndarray:
    """For each i, how much of its dot is there; for each letter that reaches no higher than an n, how much
    of an i's dot stands over it that nothing on the line accounts for.  1 a whole dot, 0 none."""
    top = int(np.flatnonzero(ty.T[ty.idx['n']].sum(1) > 1)[0]) - 2          # over the small letters
    roman = np.clip(ty.T[ty.idx['i']][:top], 0, None)
    own, out = _own(l), np.full(len(l['k']), np.nan)
    res = own - render(l, ty.T)
    for i, k in enumerate(l['k']):
        has = k >= 0 and ty.sorts[k] in DOTTED
        D = np.clip(ty.T[k][:top], 0, None) if has else roman
        if k < 0 or not has and np.clip(ty.T[k][:top], 0, None).sum() > .1 * D.sum():
            continue
        x, D2 = l['xi'][i], (D ** 2).sum()
        a = own if has else res
        reach = range(x - 3, x + 4) if has else range(x - int(ty.q[k]), x + int(ty.r[k]) + 1)
        out[i] = max((float((a[EDGE + d:EDGE + d + top, X - HALF:X + HALF + 1] * D).sum() / D2)
                      for d in range(-2, 3) for X in reach if HALF <= X < a.shape[1] - HALF), default=0)
    return out


def score(l: dict, ty: Type) -> dict:
    """For each letter: how much better another sort fits (`margin`, `other`)
    and how much of the letter the ink bears out (`held`, 1 all, 0 none); and
    the ink no letter accounts for (`loose`: gain, sort, place)."""
    T, F = ty.T, ty.T.reshape(len(ty.sorts), -1)
    E = (F ** 2).sum(1)
    res = _own(l) - render(l, T)
    n = len(l['k'])
    margin, held, other = np.full(n, np.nan), np.full(n, np.nan), [''] * n
    slanted = np.array([x[-1] if x[-1] in STYLES else '' for x in ty.sorts])
    letter = np.array([x[0].isalpha() for x in ty.sorts])
    free, alien, tr = np.full(n, np.nan), np.full(n, np.nan), tracking(l, ty)
    for i, k in enumerate(l['k']):
        if k < 0:
            continue
        x, d = l['xi'][i], l['dy'][i]
        _draw(res, T[k], x, EDGE + d)
        best, fits = np.full(len(E), np.inf), np.full(len(E), np.inf)      # anywhere near; in the room there is
        for dd in range(max(-2, d - 1), min(2, d + 1) + 1):
            for X in range(x - 4, x + 5):
                if HALF <= X < res.shape[1] - HALF:
                    p = res[EDGE + dd:EDGE + dd + H, X - HALF:X + HALF + 1].ravel()
                    u = E - 2 * (F @ p)
                    best = np.minimum(best, u)
                    fits = np.minimum(fits, np.where(room(l, ty, i, X, tr[i]), u, np.inf))
        _draw(res, -T[k], x, EDGE + d)
        mine = best[k]
        held[i] = -mine / E[k]
        best[k] = fits[k] = np.inf
        if letter[k]:
            best[letter & (slanted != slanted[k])] = fits[letter & (slanted != slanted[k])] = np.inf
        w = int(best.argmin())
        free[i], other[i] = mine - best[w], ty.sorts[w]
        margin[i] = mine - fits.min()
        if margin[i] > SWAP:
            other[i] = ty.sorts[int(fits.argmin())]
        lo, hi = x - int(ty.q[k]), x + int(ty.r[k]) + 1
        alien[i] = np.clip(res[EDGE + 6:EDGE + UP + 12, lo:hi] - .25, 0, None).sum() / E[k]
    loose = []
    r = res.copy()
    for _ in range(6):
        mass = np.convolve(np.clip(r[EDGE + 6:-EDGE - 4], 0, 1).sum(0), np.ones(15), 'same')
        mass[:HALF] = mass[-HALF:] = 0
        top = None
        for X in {int(v) for v in np.argsort(-mass)[:40]}:
            if not HALF <= X < r.shape[1] - HALF:
                continue
            for dd in (-1, 0, 1):
                g = 2 * (F @ r[EDGE + dd:EDGE + dd + H, X - HALF:X + HALF + 1].ravel()) - E
                w = int(g.argmax())
                if top is None or g[w] > top[0]:
                    top = (float(g[w]), w, X, dd)
        if top is None or top[0] < 6:
            break
        loose.append((top[0], ty.sorts[top[1]], top[2]))
        _draw(r, -T[top[1]], top[2], EDGE + top[3])
    return {'margin': margin, 'free': free, 'alien': alien, 'held': held, 'other': other, 'loose': loose, 'dot': dots(l, ty), 'tight': tight(l, ty)}


SWAP, HELD, LOOSE = 6., .45, 14.
ROOM = 7                # pixels a letter may stand off the place its neighbours give it
DOT = .5                # half a dot: less is none, more is one
ALIEN = .1              # foreign ink, as a share of the letter: more than a worn letter shows
MIN_CHECK = 5           # a sort seen fewer times is drawn, but not trusted to judge


def flags(l: dict, s: dict, swap=SWAP, held=HELD, loose=LOOSE,
          count=None) -> list[dict]:
    out = []
    for i, c in enumerate(l['ch']):
        x = int(l['xi'][i])
        if l['k'][i] < 0 or count is not None and count[l['k'][i]] < MIN_CHECK:
            out.append({'kind': 'unseen', 'i': i, 'x': x, 'has': c, 'fits': '', 'by': 0.})
        elif s['margin'][i] > swap:
            out.append({'kind': 'swap', 'i': i, 'x': x, 'has': c, 'fits': s['other'][i], 'by': float(s['margin'][i])})
        elif s['free'][i] > swap:
            kind = 'worn' if s['alien'][i] < ALIEN and s['held'][i] >= held / 2 else 'swap'
            out.append({'kind': kind, 'i': i, 'x': x, 'has': c, 'fits': s['other'][i], 'by': float(s['free'][i])})
        elif s['held'][i] < held:
            out.append({'kind': 'extra', 'i': i, 'x': x, 'has': c, 'fits': '', 'by': float(1 - s['held'][i])})
        elif (s['dot'][i] < DOT) if c in DOTTED else (s['dot'][i] > DOT):
            out.append({'kind': 'dot', 'i': i, 'x': x, 'has': c, 'fits': '' if c in DOTTED else 'i', 'by': float(s['dot'][i])})
    marked = {f['i'] for f in out if f['kind'] not in ('unseen', 'worn')}
    for i, short in s['tight']:
        if not marked & {i, i + 1}:
            out = [f for f in out if f['i'] not in (i, i + 1)]
            out.append({'kind': 'tight', 'i': i, 'x': int(l['xi'][i]), 'has': l['ch'][i] + l['ch'][i + 1], 'fits': '', 'by': float(short)})
    lo, hi = l['edge']           # past it stand the line numbers of the gutter
    blind = [int(x) for x, k in zip(l['xi'], l['k']) if k < 0]
    for g, c, x in s['loose']:
        if g > loose and lo <= x <= hi and all(abs(x - b) > 30 for b in blind):
            i = int(np.abs(l['xi'] - x).argmin())
            out.append({'kind': 'missing', 'i': i, 'x': int(x), 'has': '', 'fits': c, 'by': float(g)})
    return sorted(out, key=lambda f: f['x'])
