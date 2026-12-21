"""The adopted Bekker tick rules R1-R6 (../bekker-tick-rules.md) as one function, and cases for every tick of the ten
Opus-linked translations.

The rule code is lifted from rules-pilot/test5.py, test5b.py, test5c.py, and test5d.py `place(c, "trail", 8, 4)`. Those
files run their report loops on import (and test5 rewrites test5.json), so nothing here imports them.

Self-test:  python3 -I rules.py   must score 106 of 132 of John's taps within 2 words, as test5d does.
"""
import sys, json, re, collections

LC = "/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/"
REPO = LC.rsplit("/docs/", 1)[0]
for p in (LC + "audit", LC + "audit/linestart", LC + "audit/linestart2", LC + "audit/links-other", LC + "audit/rules3"):
    sys.path.insert(0, p)
import subprocess, tempfile, collect, yaml_lite
from pathlib import Path


BASE = "438944159a^"   # parent of "Bekker ticks: apply rules R1-R6"


def committed_anchors(srcdir):
    """{bekker: at} from sources/<srcdir>/anchors.yaml as committed just before this track applied the rules
    (BASE): the live ticks, the ones John's taps were scored against. Parsed by yaml_lite, as ls.load_anch does."""
    raw = subprocess.run(["git", "-C", REPO, "show", f"{BASE}:sources/{srcdir}/anchors.yaml"],
                         capture_output=True, text=True, check=True).stdout
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "anchors.yaml"; p.write_text(raw, encoding="utf-8")
        return {a["bekker"]: a["at"] for a in yaml_lite.load_anchors(p)}


collect.load_anch = committed_anchors
import rules3                      # builds the round-3/pilot cases; patches ls2 so each placed line records its context
from rules3 import CTX, frac_rule, sentence_ends
import ls, ls2, collect, collect2
from ls import norm, POST

WORK = lambda c: {"NE/Ross": "EN", "NE/Ostwald": "EN", "NE/Peters": "EN"}.get(c["label"], c["label"].split("/")[0])
CADENCE = re.compile(r"^\d+[ab](1|\d*[05])$")


# ---- the rules (from test5 / test5b / test5c / test5d)
def ctx(c):
    return CTX[(id(c["win"].W), c["bekker"])]


def closing_chunk(c):
    """Tokens of the line before its first Greek sentence end, if the line has one and the chunk is not the whole line."""
    F, tokw, wline, toks, prev = ctx(c); ends = sentence_ends(WORK(c), toks); lt = toks.get(c["bekker"], [])
    for i, (g, w) in enumerate(lt):
        if g in ends: return lt[:i + 1] if i + 1 < len(lt) else None
    return None


def next_start(c):
    ch = closing_chunk(c); F, tokw, wline, toks, prev = ctx(c)
    rest = toks[c["bekker"]][len(ch):]
    e = [x for g, w in rest if norm(w) not in POST for x in tokw.get(g, [])]
    return min(e) if e else None


def trailing_prev(c):
    ch = closing_chunk(c)
    if not ch: return 0, None
    F, tokw, wline, toks, prev = ctx(c); ns = next_start(c); p = c["old"]
    if ns is None or ns <= p: return 0, ns
    return sum(1 for q in range(p + 1, ns) if wline.get(q) == {prev}), ns


def r6(c, pos, back=15):
    F, tokw, wline, toks, prev = ctx(c); ln = c["bekker"]
    s = pos
    while s > 0 and not F.B[s] and pos - s < back: s -= 1
    if s == pos or not F.B[s]: return pos
    first = next((q for q in range(s, pos) if wline.get(q)), None)
    if first is None or ln not in wline[first]: return pos
    mine = sum(1 for q in range(s, pos) if wline.get(q) == {ln})
    other = sum(1 for q in range(s, pos) if wline.get(q) and ln not in wline[q])
    return s if mine >= other else pos


_FR = {}
def frac(c):
    k = (id(c["win"].W), c["bekker"])
    if k not in _FR:
        F, tokw, wline, toks, prev = ctx(c); _FR[k] = frac_rule(c, F, tokw, toks, c["bekker"], WORK(c))[0]
    return _FR[k]


def place_r6(c, N=8, maxch=4):
    """(word index, rule) for case c by R1-R6: R5 if it fires; else R3 (column's first line) or R4 (flag) with the
    sentence fraction; else R1/R2, then R6. The spot-check key and John's earlier taps were made against these."""
    ch = closing_chunk(c)
    size = sum(1 for g, w in ch if norm(w) not in POST) if ch else None
    if ch and size <= maxch:
        n, ns = trailing_prev(c)
        if n >= N:
            q = ns if size <= 2 else frac(c)
            if q is not None: return q, "R5"
    if (c["first"] or "first-after-bulk" in c["flag"]) and frac(c) is not None:
        return frac(c), ("R3" if c["first"] else "R4")
    q = r6(c, c["old"])
    return q, ("R6" if q != c["old"] else "R1")


L7 = 25          # R7 looks at most this many words past the tick
MIN_AFTER = 3    # R7 moves only if at least this many of the line's own words follow, in the same sentence

def r7(c, p):
    """R7 (John, 12-21, r7 page): when the words after an R1/R6 tick are mostly English of earlier lines, up to the
    sentence end or a later line's English, the tick goes just after the last of them, if at least MIN_AFTER of the
    line's own words follow in that sentence."""
    F, tokw, wline, toks, prev = ctx(c); o = {l: i for i, l in enumerate(toks)}; me = o.get(c["bekker"])
    if me is None: return p
    lines = lambda q: {o[l] for l in wline.get(q, ()) if l in o}
    seen = []                                                        # (word, the line's own?) for linked words
    for q in range(p, min(len(F.W), p + L7)):
        if q > p and F.S[q]: break                                   # sentence end
        idx = lines(q)
        if any(i > me for i in idx): break                           # a later line's English
        if idx: seen.append((q, me in idx))
    earlier = [q for q, m in seen if not m]
    if not earlier: return p
    last = earlier[-1]
    if len(earlier) <= sum(1 for q, m in seen if m and q < last): return p
    after = 0
    for q in range(last + 1, len(F.W)):
        if q > last + 1 and F.S[q]: break
        if me in lines(q): after += 1
    return last + 1 if after >= MIN_AFTER else p


def place(c):
    """(word index, rule) by R1-R7: R7 may move an R1 or R6 tick."""
    q, rule = place_r6(c)
    if rule in ("R1", "R6"):
        q2 = r7(c, q)
        if q2 != q: return q2, "R7"
    return q, rule


# ---- cases for every tick
MAIN = collect.MAIN      # (work, trans, srcdir, label, genre): Cat, Int Edghill; APr Jenkinson; APo Mure


def main_cases(work, trans, src, label, genre, unplaced=False):
    """collect.run_main, widened from the lines already in anchors.yaml to every cadence line (1, 5, 10, ...) plus
    those. `cur` (the live tick's word) is None where the line has no anchor today. With `unplaced`, a line the links
    cannot place but that has an anchor comes back too, as {..., unplaced: True, cur}."""
    anch = collect.load_anch(src); idx = collect.index(); out = []
    for book in sorted({c["book"] for c in idx["chunks"] if c["work"] == work}):
        F, tokw, wline, toks, line_cid, linetext = ls.book_data(work, trans, book)
        lines = list(toks.keys()); win = collect.Win(F.W, lambda i, j, F=F: collect.piece(F, i, j))
        for i, ln in enumerate(lines):
            if not (CADENCE.match(ln) or ln in anch): continue
            prev = lines[i - 1] if i else None
            ls2.uninstall(); r0 = ls.place_line(F, tokw, wline, toks, ln, prev)
            r = ls2.place_line2(F, tokw, wline, toks, ln, prev)
            cur = None
            if ln in anch:
                lo, hi = F.col[line_cid[ln]]; cur = F.find(anch[ln], lo, hi)
                if cur < 0: cur = F.find(anch[ln], 0, len(F.W))
                if cur < 0: cur = None
            if r is None or r0 is None:
                if unplaced and cur is not None:
                    out.append(dict(id=f"{work}-{ln}", bekker=ln, book=book, col=line_cid[ln], win=win, cur=cur,
                                    unplaced=True, first=bool(re.search(r"[ab]1$", ln))))
                continue
            out.append(dict(id=f"{work}-{ln}", bekker=ln, label=label, genre=genre, col=line_cid[ln], book=book,
                            win=win, old=r0["pos"], new=r["pos"], cur=cur, flag=r.get("flag") or [],
                            first=bool(re.search(r"[ab]1$", ln))))
    return out


def other_cases(key, label, genre):
    """collect.run_other, plus a row {unplaced: True, cur} for every live tick the links cannot place: an overlay
    with an anchors file loses its interpolated ticks, so those lines need an entry at their live word."""
    import bisect, common_o as co
    from place import lineof
    from ls_other import PUNCT, STRONG, Sh
    t = co.TARGETS[key]; books = {}; out = []
    for stem, p in co.cut_files(t):
        c = json.load(open(p)); bn = co.book_no(stem)
        book = books.setdefault((t["work"], bn), json.load(open(co.DIST / t["work"] / f"book-{bn:02d}.json")))
        r = co.rebuild(book, c["chapters"], t["slot"]); W = r["words"]; raw = r["english_raw"]
        F = Sh(); F.W = W; F.B = []; F.S = []; prev = 0
        for s_, e_ in zip(r["wstart"], r["wend"]):
            g = raw[prev:s_]; F.B.append(bool(PUNCT.search(g)) or prev == 0); F.S.append(bool(STRONG.search(g)) or prev == 0); prev = e_
        F.span = [(0,)] * len(W); ws = r["wstart"]
        win = collect.Win(W, lambda i, j, raw=raw, ws=ws: " ".join(raw[ws[i] if i < len(ws) else len(raw):ws[j] if j < len(ws) else len(raw)].split()))
        units, missing = co.load_units(t, stem, len(c["parts"]))
        tokw = {}; wline = collections.defaultdict(set)
        for u in units:
            wss = sorted(set(u["lit"]) | set(u["loose"])); n = len(u["g"]); every = set(wss) | set(u["sup"])
            for w in every:
                for g in u["g"]: wline[w].add(lineof(g))
            for k, g in enumerate(u["g"]):
                if not wss: tokw[g] = []; continue
                a = k * len(wss) // n; b = max((k + 1) * len(wss) // n, a + 1); tokw[g] = wss[a:b]
        toks = collections.OrderedDict()
        for g, w in c["greek"]: toks.setdefault(lineof(g), []).append((g, w))
        lines = list(toks.keys())
        for (lab, off, real, pg, n) in r["ticks"]:
            lid = f"{pg}{n}"
            if lid not in r["lines"]:
                alt = [l for l in r["lines"] if l.startswith(lid) and not l[len(lid):len(lid) + 1].isdigit()]; lid = alt[0] if alt else lid
            cur = min(bisect.bisect_left(ws, off), len(W) - 1)
            base = dict(id=f"{t['work']}-{lid}", bekker=lid, label=label, genre=genre, col=pg, book=f"{bn}", win=win,
                        cur=cur, first=(n == 1), stem=stem)
            rr = r0 = None
            if lid in toks:
                i = lines.index(lid); prv = lines[i - 1] if i else None
                r0 = ls2._orig(F, tokw, wline, toks, lid, prv); rr = ls2.place_line2(F, tokw, wline, toks, lid, prv)
            if rr is None or r0 is None:
                out.append(dict(base, unplaced=True)); continue
            out.append(dict(base, old=r0["pos"], new=rr["pos"], flag=rr.get("flag") or []))
    return out


def all_cases():
    """{label: [case, ...]} for the ten translations. Overlays and NE come from collect/collect2 unchanged: they already
    cover every tick in dist."""
    by = collections.defaultdict(list)
    for m in MAIN:
        by[m[3]] += main_cases(*m)
    for key, lab, genre in collect.OTH:
        by[lab] += collect.run_other(key, lab, genre)
    for c in collect2.cases():
        by[c["label"]].append(c)
    return by


# ---- John's taps (from test5.py)
def johns_words():
    STRIP = "‘’'\"“”(),.;:—-"; P = LC + "rules-pilot/"; cases = rules3.cases; J = {}
    for r in json.load(open(LC + "audit/rules3/rows.json")):
        J[r["id"]] = cases[r["id"]]["old"] - r["plain"]
    K = json.load(open(P + "key.json")); S = json.load(open(P + "db-snapshot.json"))
    h = open(P + "index.full.html").read(); a = h.index("const D = ") + 10
    for d in json.JSONDecoder().raw_decode(h[a:])[0]:
        r = S[d["id"]]; pos = K[d["id"]]["pos"]
        if r["choice"] == "A": J[d["id"]] = pos; continue
        m = len(d["seg"][0]["t"].split()); j = pos + r["word"] - m
        W = cases[d["id"]]["win"].W; t = r["text"].strip(STRIP)
        jj = [k for k in sorted(range(j - 4, j + 5), key=lambda k: abs(k - j)) if W[k].strip(STRIP) == t]
        assert jj, d["id"]
        J[d["id"]] = jj[0]
    return J


if __name__ == "__main__":
    J = johns_words()
    d = [abs(place_r6(rules3.cases[cid])[0] - j) for cid, j in J.items()]
    hit = sum(x <= 2 for x in d)
    print(f"self-test, R1-R6: {hit} of {len(d)} within 2 words (want 106 of 132); off by more than 5: {sum(x > 5 for x in d)}")
    ok = len(d) == 132 and hit == 106
    # the widened main cases must place John's lines exactly as the harness's cases do
    by = all_cases(); mine = {c["id"]: c for cs in by.values() for c in cs}
    diff = [cid for cid in J if cid in mine and place(mine[cid])[0] != place(rules3.cases[cid])[0]]
    seen = sum(cid in mine for cid in J)
    print(f"widened cases cover {seen} of {len(J)} tapped lines; placed differently: {diff}")
    ok = ok and seen == len(J) and not diff
    # the overlay cases (with unplaced rows) must place every line as collect.run_other does
    for key, lab, genre in collect.OTH:
        a = {c["id"]: place(c)[0] for c in by[lab]}
        b = {c["id"]: place(c)[0] for c in other_cases(key, lab, genre) if not c.get("unplaced")}
        bad = [k for k in a if a[k] != b.get(k)]
        print(f"  {lab}: {len(b)} placed in other_cases, {len(a)} in run_other, differ {len(bad)} {bad[:5]}")
        ok = ok and not bad and len(a) == len(b)
    for lab, cs in sorted(by.items()):
        print(f"  {lab:14} {len(cs):5} ticks  " + " ".join(f"{k} {v}" for k, v in sorted(collections.Counter(place(c)[1] for c in cs).items())))
    sys.exit(0 if ok else 1)
