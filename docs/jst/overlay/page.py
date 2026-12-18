"""A quick-check page with our text laid over the scan in Reiser's own type.

    KRAKEN_PYTHON docs/jst/overlay/page.py make 79
    KRAKEN_PYTHON docs/jst/overlay/page.py serve 79 --port 8960
    KRAKEN_PYTHON docs/jst/overlay/page.py --selftest

`make` takes the queue of quick-check page 79 as it stands (same rows, same text) and draws each line
three ways into scan/work/overlay/p79/crops: ID.png, scan blue and our text red, black where they match,
green where the letters match and the style is not our text's; ID-ink.png, the scan alone; ID-type.png,
our text alone in Reiser's type.  A line whose text does not stand on it is shown as the scan alone.
Every word whose style differs (italic, bold, small capitals, letters set apart) is named on its card and
listed in p79/styles.jsonl, from our text's own marks (our-styles.jsonl, made by our_styles.py).  `serve` is quick_check's server: marks, flags and word marks go to
the page's usual file, docs/jst/rulings/quick-check-p79.json.  New here: a line can be corrected; that
goes to quick-check-p79-fixes.json, and counts only while the line is marked wrong.

The page never marks where the program doubts our text (John, 2026-12-16).  Space held shows the other
view, so W (or Enter) marks a line wrong here."""
from __future__ import annotations
import argparse, collections, difflib, fcntl, functools, json, os, shutil, subprocess, sys, tempfile, unicodedata
from pathlib import Path

import columns as C
import quick_check as QC

ROOT, esc = C.ROOT, QC.esc


def queue_of(n: int) -> Path:
    return next((C.S / "john-q").glob(f"p{n}-*/queue.json"))


# ---------- styles ----------

@functools.cache
def our_styles() -> dict:
    f = C.OUT / "our-styles.jsonl"
    if not f.exists():
        raise SystemExit(f"{f} is missing: run our_styles.py first")
    return {(r := json.loads(x))["id"]: r["styles"] for x in open(f, encoding="utf-8")}


def ours_for(text: str, known: str, styles) -> list | None:
    """Our text's style for each word of the page's text; None where our text does not have the word."""
    if styles is None:
        return None
    key = lambda w: "".join(c for c in w.lower().replace("æ", "ae").replace("œ", "oe") if c.isalnum())
    a, b = [key(w) for w in known.split()], [key(w) for w in text.split()]
    if len(a) != len(styles):
        raise ValueError(f"{len(styles)} styles for {len(a)} words: {known}")
    out = [None if w else "" for w in b]
    for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(m.size):
            out[m.b + k] = styles[m.a + k]
    return out


def scan_styles(l: dict, here) -> list[str]:
    import type_fit as tf
    apart = set(tf.spaced(l, here))
    return ["" if not any(c.isalpha() for c in w) else "small capitals" if n in l["sc"] else "italic" if n in l["it"]
            else "bold" if n in l.get("bd", ()) else "letters apart" if n in apart else "" for n, w in enumerate(l["text"].split())]


def differing(words: list[str], scan: list[str], ours: list | None, sc: dict) -> list[dict]:
    """The words whose style in the scan is not the one our text has."""
    out = []
    for n, (w, a) in enumerate(zip(words, scan)):
        b = ours[n] if ours else None
        if not any(c.isalpha() for c in w) or a == (b or ""):
            continue
        out.append({"word": n, "text": w, "scan": a, "ours": b, **({"first": bool(sc[n])} if a == "small capitals" else {})})
    return out


def in_words(diff: list[dict]) -> list[str]:
    """What the card says: neighbours of one style together."""
    runs = []
    for d in diff:
        last = runs[-1] if runs else None
        if last and last[-1]["word"] == d["word"] - 1 and (last[-1]["scan"], last[-1]["ours"]) == (d["scan"], d["ours"]):
            last.append(d)
        else:
            runs.append([d])
    out = []
    for r in runs:
        a, b, what = r[0]["scan"], r[0]["ours"], " ".join(d["text"] for d in r)
        if a == "small capitals":
            full = [next(c for c in d["text"] if c.isalpha()) for d in r if d["first"]]
            what += f" ({', '.join(full)} full size)" if full else " (all small)"
        have = {"both": "italic and bold", "": "", None: ""}.get(b, b)
        lead = "stressed in the print (letters set apart)" if a == "letters apart" else f"{a} in the print"
        out.append(f"{lead}: {what} · our text has {have or 'no mark'}" if a else f"our text has {have}, the print does not: {what}")
    return out


# ---------- pictures ----------

def laid_over(own, type_, other, green=None):
    """The scan blue, our text red, black where they line up.  `other`, ink of the lines above and below
    and of the gutter, is pale grey.  `green`: the columns where black is green, our text having the letters
    and not the style.  Otherwise the same for every line: nothing here knows of a mismatch."""
    import numpy as np
    a, b = (np.clip((x[..., None] - .08) / .8, 0, 1) for x in (own, type_))
    grey = 1 - .3 * np.clip(other[..., None], 0, 1)
    im = grey * (1 - a * (1 - np.array([0, .35, 1.]))) * (1 - b * (1 - np.array([1., .05, .05])))
    if green is not None:
        im = im + np.minimum(a, b) * green[None, :, None] * np.array([0, .55, .2])
    return im


def bands(px: list, which: list[int], w: int) -> list[tuple]:
    """The columns to colour for the words `which`: 14 pixels past each word's first and last letter, and
    no further than half way to the word beside it.  `px`: each word's first and last letter, in pixels."""
    out = []
    for n in which:
        lo, hi = max(0, px[n][0] - 14), min(w, px[n][1] + 14)
        if n:
            lo = max(lo, (px[n - 1][1] + px[n][0]) // 2 + 1)
        if n + 1 < len(px):
            hi = min(hi, (px[n][1] + px[n + 1][0]) // 2)
        out.append((int(lo), int(hi)))
    return out


def pictures(l: dict, here, out: Path, ours: list | None) -> dict:
    """The three pictures of a line, their size, and where each word of our text stands on them."""
    import numpy as np
    from PIL import Image
    import type_fit as tf
    lo, hi = (int(v) for v in l["edge"])
    cut = slice(max(0, lo - 30), min(l["P"].shape[1], hi + 60))
    a = l["P"][tf.EDGE:-tf.EDGE, cut]
    own = tf._own(l)[tf.EDGE:-tf.EDGE, cut].copy()
    X = np.arange(cut.start, cut.stop)
    b = np.clip(tf.render({**l, "xi": tf.apart(l, here)}, here.T)[tf.EDGE:-tf.EDGE, cut], 0, 1)
    # a letter the column's edge runs through is this line's: take it whole
    ink = own[6:tf.UP + 20].max(0)
    while lo > cut.start and ink[lo - cut.start] > .3 and l["edge"][0] - lo < 24: lo -= 1
    while hi < cut.stop - 1 and ink[hi - cut.start] > .3 and hi - l["edge"][1] < 24: hi += 1
    own[:, (X < lo) | (X > hi)] = 0
    near = b > .1                     # below, the heads of the next line, but not where a letter of ours reaches down
    for _ in range(3):
        near = near | np.roll(near, 1, 0) | np.roll(near, -1, 0) | np.roll(near, 1, 1) | np.roll(near, -1, 1)
    own[tf.UP + 20:][~near[tf.UP + 20:]] = 0
    w, wx, px, k = a.shape[1], [], [], 0
    for word in l["text"].split():
        n = len(tf.split(word, {0} if len(wx) in l.get("loose", ()) else ())[0]); xs = l["xi"][k:k + n] - cut.start; k += n
        wx.append([round(max(0, int(xs.min()) - 14) / w, 4), round(min(w, int(xs.max()) + 14) / w, 4)])
        px.append((int(xs.min()), int(xs.max())))
    diff = differing(l["text"].split(), scan_styles(l, here), ours, l["sc"])
    green = np.zeros(w)
    for lo, hi in bands(px, [d["word"] for d in diff], w):
        green[lo:hi + 1] = 1
    for tag, im in (("", laid_over(own, b, a - own, green)), ("-ink", 1 - a), ("-type", 1 - b)):
        Image.fromarray(np.uint8(255 * np.clip(im, 0, 1))).save(out / f"{l['id']}{tag}.png")
    return {"crop": [int(w), int(a.shape[0])], "wx": wx, "styles": diff}


def make(n: int) -> None:
    import type_fit as tf
    ty, q = tf.Type.load(C.OUT / "type.npz"), json.loads(queue_of(n).read_text(encoding="utf-8"))
    out = C.OUT / f"p{n}"
    (out / "crops").mkdir(parents=True, exist_ok=True)
    given = {e["id"]: e["text"] for e in q["entries"]}
    need = {int(i[4:8]) for i in given}
    if need - {int(i[4:8]) for i in C.places()}:      # to a file of its own: learn.py learns from the shared one
        C.PLACES = out / "places.jsonl"
        subprocess.run([sys.executable, str(Path(__file__).with_name("read_places.py")), str(C.PLACES), *map(str, sorted(need))], check=True)
        C.places.cache_clear()
    cols, done, off, doubts = sorted({(int(i[4:8]), i[9]) for i in given}), {}, [], {}
    for page, side in cols:
        col, lost = C.column(page, side, given)
        here = tf.set_column(col, ty)
        for l in col:
            if l["id"] in given:
                known = C.status().get(l["id"], {}).get("ours", "")
                done[l["id"]] = pictures(l, here, out / "crops", ours_for(given[l["id"]], known, our_styles().get(l["id"])))
                doubts[l["id"]] = [{k: f[k] for k in ("kind", "has", "fits")} | {"by": round(f["by"], 1), "at": f["i"]}
                                   for f in tf.flags(l, tf.score(l, here), count=here.count)]
        off += [i for i in lost if i in given]
    lost = [i for i in given if i not in done]
    for e in q["entries"]:            # the scan alone, from the page as it was: shown, never left out
        if e["id"] in lost:
            for tag in ("", "-ink"):
                shutil.copyfile(queue_of(n).parent / "crops" / f"{e['id']}.png", out / "crops" / f"{e['id']}{tag}.png")
            done[e["id"]] = {"crop": e["crop"], "wx": e["wx"], "styles": [], "alone": True}
    entries = [{"id": e["id"], "label": e["label"], "text": C.joined(e["text"]), "bin": e["bin"], "before": [], "after": [], **done[e["id"]]}
               for e in q["entries"]]
    with open(out / "styles.jsonl", "w", encoding="utf-8") as f:
        for e in entries:
            f.writelines(json.dumps({"id": e["id"], "where": e["label"], **d}, ensure_ascii=False) + "\n" for d in e["styles"])
    new = {**q, "rows": [e["id"] for e in entries], "entries": entries, "left_off": lost, "title": f"JST · page {n} · our text on the scan"}
    (out / "queue.json").write_text(json.dumps(new, ensure_ascii=False, indent=0), encoding="utf-8")
    (out / "doubts.json").write_text(json.dumps(doubts, ensure_ascii=False, indent=0), encoding="utf-8")
    kinds = collections.Counter(f["kind"] for v in doubts.values() for f in v)
    print(f"p{n}: {len(entries)} of {len(given)} lines from {len(cols)} columns; the scan alone for {lost}; styles our text lacks or has wrong {dict(collections.Counter(d['scan'] or 'none' for e in entries for d in e['styles']))}; the program's own doubts {dict(kinds)}")


# ---------- corrections ----------

class Fixes:
    """{line id: {"text", "was", "at"}} with its history.  A save names the correction its page knew of
    (`seen`); where another stands now it is refused, so an old window cannot undo a newer one."""
    def __init__(self, path: Path, shown: dict):
        QC.check_name(path)
        self.path, self.sig = path, QC.sig(list(shown))
        self.shown = {i: self.plain(t) for i, t in shown.items()}

    @staticmethod
    def plain(t: str) -> str:
        return " ".join(unicodedata.normalize("NFC", t).split())

    def read(self) -> dict:
        return json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {"fixes": {}, "history": []}

    def post(self, b) -> tuple[int, dict]:
        if not isinstance(b, dict) or set(b) != {"id", "text", "seen", "sig"} or not all(isinstance(v, str) for v in b.values()) or b["id"] not in self.shown:
            return 400, {"error": "id, text, seen and sig, of a line on this page"}
        if b["sig"] != self.sig:
            return 409, {"error": "the page has been rebuilt: load it again"}
        text, seen = self.plain(b["text"]), self.plain(b["seen"])
        if not text:
            return 400, {"error": "an empty line is not saved"}
        was = self.shown[b["id"]]
        with QC.LR._WRITE, open(str(self.path) + ".lock", "a") as lk:
            fcntl.flock(lk, fcntl.LOCK_EX)
            if self.path.is_symlink():
                raise PermissionError(f"{self.path}: a symlink; not written through")
            d = self.read()
            now = d["fixes"].get(b["id"], {}).get("text", was)
            if now not in (seen, text):
                return 409, {"error": "stale", "text": now}
            if text == was:
                d["fixes"].pop(b["id"], None)
            else:
                d["fixes"][b["id"]] = {"text": text, "was": was, "at": QC.now()}
            if now != text:
                d["history"].append({"at": QC.now(), "id": b["id"], "text": text})
                fd, tmp = tempfile.mkstemp(dir=self.path.parent, prefix=self.path.name + ".", suffix=".tmp")
                with os.fdopen(fd, "w", encoding="utf-8") as f:
                    f.write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
                os.chmod(tmp, 0o644)
                os.replace(tmp, self.path)
        return 200, {"text": text}


# ---------- the page ----------

CSS = QC.CSS + """
header{white-space:normal;overflow:visible}
header i.long{font-style:normal} header b.ours{color:#ff6b5e} header b.scan{color:#6db3ff} header b.st{color:#58d68d}
#over,#help{font:600 .85rem system-ui,sans-serif;padding:.3rem .7rem;border-radius:5px;border:1px solid #ffd98a;background:#ffd98a;color:#1d1c1a;cursor:pointer}
#help{display:none;background:none;color:#ffd98a}
.bar{display:flex;gap:.4rem .9rem;align-items:center;flex-wrap:wrap}
#over{margin-left:auto} #over i{font-style:normal}
.how{font-size:.92rem;line-height:1.45;margin-top:.35rem;color:#ddd6c6}
.how b{color:#fff}
.cap{font:600 .8rem/1.3 system-ui,sans-serif;color:#6b675e;margin:.1rem 0}
.cap .scan{color:#0a59ff} .cap .ours{color:#d0201a} .cap .m{color:#000}
.row.bare .cap .laid,.row:not(.bare) .cap .alone{display:none}
.pic{position:relative}
.pic img.plain{position:absolute;inset:0;width:100%;height:100%;visibility:hidden;pointer-events:none}
.row.bare .pic img.plain{visibility:visible}
img.type{display:block;width:100%;height:auto;margin:.1rem 0}
.wide{position:relative}
.wl{margin:.2rem 0 .35rem}
.tools{display:flex;gap:.5rem;margin:.15rem 0 .2rem;align-items:center;flex-wrap:wrap}
.tools button{font:600 14px system-ui,sans-serif;min-height:40px;padding:0 .9em;border-radius:6px;border:1px solid #c9c2b0;background:#fff;color:#4a463d;cursor:pointer}
.edit{display:none;width:100%;gap:.5rem;flex-wrap:wrap}
.row.editing .edit{display:flex}
.row.editing .tools>.open{display:none}
.edit input{flex:1 1 20rem;min-width:0;font:1.35rem Georgia,serif;padding:.35rem .5rem;border:2px solid #0a5d8a;border-radius:6px;user-select:text;-webkit-user-select:text}
.edit .save{background:#0a5d8a;color:#fff;border-color:#0a5d8a}
.fixed{display:none;font:1.2rem Georgia,serif;color:#2d6a3e}
.row.hasfix .fixed{display:block} .row.hasfix:not(.wrong) .fixed{color:#8a5a00} .row.wrong .fixed .un{display:none}
.style{font:600 .95rem/1.35 system-ui,sans-serif;color:#0b6b2f;margin:.15rem 0}
.cap .st{color:#0b7a35}
.row.wrong .la{color:inherit}
@media (max-width:760px),(max-height:500px){
  header{padding:.35rem .6rem;font-size:.9rem} #help{display:block} .how{display:none;max-height:60vh;overflow:auto} header.help .how{display:block}
  #over i,.long{display:none} .bar{flex-wrap:nowrap;white-space:nowrap}
  .keys{display:none!important} .loc{flex-wrap:wrap}}
@media (max-width:700px) and (orientation:portrait){
  .strip{overflow-x:auto;-webkit-overflow-scrolling:touch;border-right:4px solid #d9d4c7}
  .strip.more{border-right-color:#e08a00}
  .wide{width:300%}}
"""

JS = r"""
// the scan with our text over it, or the scan alone: a button and O for every line, a button a line,
// Space held for a moment
let bareAll = localStorage.getItem('jst-overlay') === 'off', held = null;
const setBare = (r, on) => { r.classList.toggle('bare', on); r.querySelector('.one').textContent = on ? 'Show our text' : 'Hide our text'; };
function paintAll(){ ROWS.forEach(r => setBare(r, bareAll)); $('#over').innerHTML = (bareAll ? 'Show' : 'Hide') + ' our text<i> on every line</i>'; }
function turn(){ letgo(); bareAll = !bareAll; localStorage.setItem('jst-overlay', bareAll ? 'off' : 'on'); paintAll(); }
function letgo(){ if (held){ setBare(held, !held.classList.contains('bare')); held = null; } }
$('#over').addEventListener('click', e => { turn(); e.target.blur(); });
$('#help').addEventListener('click', () => $('header').classList.toggle('help'));
const typing = t => t && t.matches && t.matches('input,textarea');
document.addEventListener('keydown', e => {
  if (typing(e.target) || e.metaKey || e.ctrlKey || e.altKey) return;
  const b = e.target.closest && e.target.closest('button');
  const row = (e.target.closest && e.target.closest('.row')) || nearest();
  if (e.key === ' ' && !b){ e.preventDefault(); if (!e.repeat && !held && row){ held = row; setBare(row, !row.classList.contains('bare')); } }
  else if ((e.key === 'o' || e.key === 'O') && !e.repeat) turn();
  else if ((e.key === 'e' || e.key === 'E') && row && !e.repeat){ e.preventDefault(); openEdit(row); }
});
document.addEventListener('keyup', e => { if (e.key === ' ') letgo(); });
window.addEventListener('blur', letgo);
function nearest(){ const top = $('header').offsetHeight; return ROWS.find(r => r.getBoundingClientRect().bottom > top + 40); }
// correcting a line: saved at once, and the line is marked wrong with it
const fixes = JSON.parse(document.getElementById('fixes').textContent), plain = t => t.normalize('NFC').trim().split(/\s+/).join(' ');
function drawFix(r){ const f = fixes[r.dataset.id]; r.classList.toggle('hasfix', !!f); const el = r.querySelector('.fixed'); el.textContent = f ? 'Corrected: ' + f : ''; if (f){ const u = document.createElement('span'); u.className = 'un'; u.textContent = ' · not counted, the line is not marked wrong'; el.append(u); } }
function openEdit(r){ r.classList.add('editing'); const i = r.querySelector('input'); i.value = fixes[r.dataset.id] || r.dataset.text; i.focus(); }
function closeEdit(r){ r.classList.remove('editing'); r.focus({preventScroll: true}); }
async function saveFix(r){
  const id = r.dataset.id, i = r.querySelector('input'), err = r.querySelector('.editerr');
  err.textContent = '';
  try {
    const a = await fetch('fix', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({id, text:i.value, seen:fixes[id] || r.dataset.text, sig:SIG})});
    const j = await a.json();
    if (!a.ok && j.text === undefined){ err.textContent = 'Not saved: ' + j.error + '.'; return; }
    if (a.status === 409){ if (j.text === plain(r.dataset.text)) delete fixes[id]; else fixes[id] = j.text;
      drawFix(r); err.textContent = 'Not saved: this line was corrected in another window, to “' + j.text + '”. Save again to replace it.'; return; }
    if (!a.ok) throw 0;
    if (j.text === plain(r.dataset.text)) delete fixes[id]; else { fixes[id] = j.text; markWrong.get(r)(); }
    drawFix(r); closeEdit(r);
  } catch (e) { err.textContent = 'Not saved. Try again.'; }
}
ROWS.forEach(r => {
  drawFix(r);
  r.querySelectorAll('.tools').forEach(t => t.addEventListener('click', e => e.stopPropagation()));
  r.querySelector('.tools').addEventListener('keydown', e => { if (e.key !== 'Escape') e.stopPropagation(); });
  r.querySelector('.one').addEventListener('click', e => { setBare(r, !r.classList.contains('bare')); e.target.blur(); });
  r.querySelector('.open').addEventListener('click', () => openEdit(r));
  r.querySelector('.save').addEventListener('click', () => saveFix(r));
  r.querySelector('.drop').addEventListener('click', () => closeEdit(r));
  r.querySelector('input').addEventListener('keydown', e => { if (e.key === 'Enter'){ e.preventDefault(); saveFix(r); } else if (e.key === 'Escape'){ e.preventDefault(); closeEdit(r); } });
  const s = r.querySelector('.strip'), more = () => s.classList.toggle('more', s.scrollLeft + s.clientWidth < s.scrollWidth - 8);
  s.addEventListener('scroll', more, {passive: true}); window.addEventListener('resize', more); window.addEventListener('load', more);
});
paintAll();
"""


def script() -> str:
    """quick_check's script with its two keys changed (Space is the other view here) and ours after it."""
    s = QC.JS
    for a, b in (("(e.key === 'Enter' || e.key === ' ')", "(e.key === 'Enter' || e.key === 'w' || e.key === 'W')"),
                 ("  flagOf.set(r, flag);\n", "  flagOf.set(r, flag);\n  markWrong.set(r, () => change(v => ({...v, wrong: true})));\n"),
                 ("flagOf = new Map();", "flagOf = new Map(), markWrong = new Map();")):
        if s.count(a) != 1:
            raise SystemExit(f"quick_check.JS has changed: {a!r} stands in it {s.count(a)} times")
        s = s.replace(a, b)
    return s + JS


def row_html(e) -> str:
    w, h = e["crop"]
    img = lambda cls, tag, alt: f'<img class="{cls}" src="crops/{esc(e["id"])}{tag}.png" alt="{alt}" width="{w}" height="{h}">'
    words = "".join(f'<span style="left:{a * 100:.2f}%;width:{(b - a) * 100:.2f}%">{esc(t)}</span>' for t, (a, b) in zip(e["text"].split(), e["wx"]))
    alone = e.get("alone")
    cap = ('<span>the scan alone: our text, below it, could not be set on this line</span>' if alone else
           f'<span class="laid"><span class="scan">blue = scan</span> · <span class="ours">red = our text</span> · <span class="m">black = match</span>'
           f'{" · <span class=st>green = match, style differs</span>" if e["styles"] else ""}</span><span class="alone">the scan alone</span>')
    style = "".join(f'<div class="style">{esc(t[0].upper() + t[1:])}</div>' for t in in_words(e["styles"]))
    return (f'<div class="row" role="button" tabindex="0" aria-pressed="false" data-id="{esc(e["id"])}" id="{esc(e["id"])}" data-text="{esc(e["text"])}">'
            f'<div class="loc"><span class="where">{esc(e["label"])}</span><span class="err">not saved, tap again</span>'
            f'<span class="end"><span class="tag flagged-tag">FLAGGED</span><span class="tag mark">WRONG</span>'
            f'<button class="flag" type="button" aria-pressed="false">flag</button></span></div>'
            f'<div class="cap">{cap}</div>'
            f'<div class="strip"><div class="wide"><div class="pic">{img("ink", "", "the scan with our text over it")}{img("plain", "-ink", "the scan")}</div>'
            f'{"" if alone else img("type", "-type", "our text in Reiser&#39;s type")}'
            f'<div class="la wl own" lang="la" data-h="{(h - 12) / w:.4f}">{words}</div></div></div>{style}'
            f'<div class="tools"><button type="button" class="one">Hide our text</button><button type="button" class="open">Correct this line</button>'
            f'<div class="edit"><input lang="la" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" aria-label="the line as it should read">'
            f'<button type="button" class="save">Save</button><button type="button" class="drop">Cancel</button><span class="err editerr" style="display:inline"></span></div></div>'
            f'<div class="fixed" lang="la"></div></div>')


def draw(q, st, nxt, fixes) -> str:
    js = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{esc(q["title"])}</title><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Gelasio:wght@400;600&display=swap"><style>{CSS}</style></head><body>'
            f'<header><div class="bar"><span><b>{esc(q["title"].split(" · our")[0])}<i class="long"> · our text on the scan</i></b> · {len(q["entries"])} lines · <span id="nwrong">0</span> wrong</span>'
            f'<button type="button" id="help" aria-label="how this works">?</button><button type="button" id="over">Hide our text<i> on every line</i></button></div>'
            f'<div class="how">The scan is <b class="scan">blue</b>, our text in Reiser’s type is <b class="ours">red</b>; where they match they make black. '
            f'Blue or red left over is a difference in the letters. <b class="st">Green</b> is a match in the letters where the style differs: the card names it, and it is already listed, so you needn’t mark it. Mark it only if the card has the style wrong. Pale grey belongs to other lines or the gutter.<br>'
            f'<b>Line wrong?</b> Tap it, or tap the wrong word, or correct it. Lines you leave alone count as right when you press Checked this page.'
            f'<span class="keys"><br>↓ ↑ or j k: move · <b>hold Space: scan alone</b> · <b>W or Enter: wrong</b> · E: correct · F: flag · O: our text on or off</span></div></header>'
            f'<main>{"".join(row_html(e) for e in q["entries"])}</main>'
            f'<footer><div id="status" class="not">Not checked yet</div><button id="done" type="button">Checked this page</button></footer>'
            f'<script id="state" type="application/json">{js(st)}</script><script id="fixes" type="application/json">{js(fixes)}</script>'
            f'<script>{script()}</script></body></html>')


def serve(n: int, port: int, rulings=None, queue=None) -> None:
    queue = Path(queue or C.OUT / f"p{n}/queue.json")
    rulings = Path(rulings or ROOT / f"docs/jst/rulings/quick-check-p{n}.json")
    q = json.loads(queue.read_text(encoding="utf-8"))
    fx = Fixes(rulings.with_name(rulings.stem + "-fixes.json"), {e["id"]: e["text"] for e in q["entries"]})
    a = argparse.Namespace(queue=str(queue), rulings=str(rulings), port=port, next_port=None)
    QC.serve(a, draw=lambda q, st, nxt: draw(q, st, nxt, {i: f["text"] for i, f in fx.read()["fixes"].items()}), post={"/fix": fx.post})


def selftest() -> None:
    import tempfile
    script()
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "quick-check-p98-fixes.json"
        fx, other = Fixes(p, {"a": "abc def", "e": "e\u0301  x"}), Fixes(p, {"a": "abc def", "e": "e\u0301  x"})
        say = lambda f, i, text, seen, **k: f.post({"id": i, "text": text, "seen": seen, "sig": f.sig, **k})
        assert say(fx, "a", " abd  def ", "abc def") == (200, {"text": "abd def"})
        assert fx.read()["fixes"]["a"]["was"] == "abc def"
        # a second window that never saw the correction cannot replace it or take it back
        assert say(other, "a", "xyz", "abc def") == (409, {"error": "stale", "text": "abd def"})
        assert say(other, "a", "abc def", "abc def")[0] == 409 and fx.read()["fixes"]["a"]["text"] == "abd def"
        # a save whose answer was lost is sent again, and is not written twice
        assert say(fx, "a", "abd def", "abc def")[0] == 200 and len(fx.read()["history"]) == 1
        # an emptied field is refused, and so is a page since rebuilt
        assert say(fx, "a", "  ", "abd def")[0] == 400 and say(fx, "a", "q", "abd def", sig="0")[0] == 409 and fx.read()["fixes"]["a"]["text"] == "abd def"
        # setting our own text back takes the correction off
        assert say(fx, "a", "abc def", "abd def") == (200, {"text": "abc def"}) and fx.read()["fixes"] == {}
        # a field saved untouched is no correction, whatever its accents and spaces are made of
        n = len(fx.read()["history"])
        assert say(fx, "e", "e\u0301  x", "e\u0301  x")[0] == 200 and fx.read()["fixes"] == {} and len(fx.read()["history"]) == n
        assert say(fx, "zz", "x", "")[0] == 400 and say(fx, "a", 3, "")[0] == 400
        q = Path(td) / "quick-check-p97-fixes.json"; out = Path(td) / "outside"; out.write_text("{}"); q.symlink_to(out)
        try:
            say(Fixes(q, {"a": "b"}), "a", "c", "b"); raise SystemExit("written through a symlink")
        except PermissionError:
            assert out.read_text() == "{}"
        try:
            Fixes(Path(td) / "vn-adj-p98.json", {}); raise SystemExit("a name the ledger reads was taken")
        except ValueError:
            pass
    # styles: what the scan has and our text lacks, what our text has and the scan lacks, and no more
    W = "Secunda, PRIMUM HIS est ratio 4.".split()
    d = differing(W, ["italic", "small capitals", "small capitals", "", "bold", ""], ["italic", "", "bold", "italic", "bold", ""], {1: True, 2: False})
    assert [x["text"] for x in d] == ["PRIMUM", "HIS", "est"]
    assert in_words(d) == ["small capitals in the print: PRIMUM (P full size) · our text has no mark",
                           "small capitals in the print: HIS (all small) · our text has bold", "our text has italic, the print does not: est"], in_words(d)
    assert in_words([{"word": 0, "text": "ipsis", "scan": "letters apart", "ours": ""}, {"word": 1, "text": "principiis", "scan": "letters apart", "ours": ""}]) \
        == ["stressed in the print (letters set apart): ipsis principiis · our text has no mark"]
    assert ours_for("a x c", "a b c", ["", "bold", "italic"]) == ["", None, "italic"] and ours_for("a", "a", None) is None
    # the page sets spaces inside « » and prints æ and capitals; our text does not
    assert ours_for("« Hæc PRIMA » est", "«haec Prima» est", ["italic", "bold", ""]) == ["", "italic", "bold", "", ""]
    # a style trial that passes names in the new style only the letters the type has in it (Codex 12-18, 1):
    # a later fit looks each sort up again, and a name the type lacks is a letter not drawn
    import numpy as np, type_fit as tf
    class Ty: idx = {"a": 0, "z": 1, "a" + tf.ITAL: 2}
    l = {"gap": np.array([False, False]), "ch": ["a", "z"], "k": np.array([0, 1]), "xi": np.array([40, 60]), "dy": np.zeros(2, int), "P": np.ones((40, 100))}
    real, left = (tf.settle, tf.misfit, tf._own), iter([100., 0.])
    tf.settle, tf.misfit, tf._own = (lambda *a: None), (lambda *a: next(left)), (lambda l: l["P"])
    try:
        assert tf._try(l, Ty, None, 0, tf.ITAL)
    finally:
        tf.settle, tf.misfit, tf._own = real
    assert l["ch"] == ["a" + tf.ITAL, "z"] and list(l["k"]) == [2, 1], (l["ch"], l["k"])
    assert tf.letters_in(["o", "ffi", "c", "i", "u", "m" + tf.BOLD, ","]) == 8       # a joined ffi is three letters (Codex, 12)
    # a word's green stops half way to its neighbours (Codex, 6)
    assert bands([[100, 160], [185, 220]], [0, 1], 300) == [(86, 172), (173, 234)], bands([[100, 160], [185, 220]], [0, 1], 300)
    assert bands([[100, 160], [300, 330]], [0], 400) == [(86, 174)] and bands([[20, 30]], [0], 40) == [(6, 40)] and bands([], [], 10) == []
    print("selftest ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); raise SystemExit
    ap = argparse.ArgumentParser()
    ap.add_argument("do", choices=("make", "serve")); ap.add_argument("page", type=int); ap.add_argument("--port", type=int, default=8960)
    ap.add_argument("--rulings"); ap.add_argument("--queue")
    a = ap.parse_args()
    make(a.page) if a.do == "make" else serve(a.page, a.port, a.rulings, a.queue)
