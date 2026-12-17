"""Quick-check pages: each line the sort put in no card's bin, its ink over our text, for
John to look at once and tap the ones that are wrong.

    uv run -q --with pillow python -I docs/jst/review/quick_check.py build [--ids FILE] [--first 35] [--per 100]
    python3 -I docs/jst/review/quick_check.py serve --queue QDIR/queue.json --rulings docs/jst/rulings/quick-check-pNN.json --port P [--next-port P2]
    python3 -I docs/jst/review/quick_check.py --selftest

line_sort.py (2026-12-12) put 946 t1 lines in no-card bins: noise (Tesseract reads as VN),
break (only where the line ends differs) and punct-only.  The sort can hide a real VN error,
so every one passes John's eye (John, 2026-12-12).  A row: the printed line cut from the
scan, under it our line (line-status `ours`) in the print's form, as line_review.py builds
its TEXT row.  A break row shows the neighbour the difference runs into too: the line
before where the lines' starts differ, the line after where their ends do.

John taps a row to mark it wrong, again to clear it; "Checked this page" records that he
looked at every row, so a row not marked counts as right.  Each tap saves at once to
docs/jst/rulings/quick-check-pNN.json.  A quick-check file never changes the text: the
ledger (build_ledger.py) must not read it, so a rulings name its globs match is refused.
Lines marked wrong get full cards later.
"""
from __future__ import annotations

import argparse, ast, datetime, difflib, fcntl, fnmatch, hashlib, json, math, os, re, stat, subprocess, sys, tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import line_review as LR  # noqa: E402
import line_sort as LS    # noqa: E402

S = ROOT / "sources/john-of-st-thomas-vetera-novis/scan/work"
SCAN = ROOT / "sources/john-of-st-thomas-vetera-novis/scan"
LEDGER = ROOT / "docs/jst/corrections/build_ledger.py"
BINS = ("noise", "break", "punct-only")
ID = re.compile(r"^(t\d)-p(\d{4})-([LRF])-n?(\d\d)(\+[a-z]\d+)?$")   # -nNN: a footnote line (notes-ink)


# ---------- the rulings file ----------

def ledger_globs() -> list[str]:
    """build_ledger.py's RULING_GLOBS, read from its source (importing it loads the whole corpus)."""
    for node in ast.parse(LEDGER.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "RULING_GLOBS" for t in node.targets):
            globs = ast.literal_eval(node.value)
            if globs:
                return globs
    raise SystemExit(f"{LEDGER}: no RULING_GLOBS found; cannot tell whether the ledger would read the file")


def check_name(store: Path, globs=None) -> None:
    globs = ledger_globs() if globs is None else globs
    hit = [g for g in globs if fnmatch.fnmatch(store.name, g)]
    if hit:
        raise ValueError(f"{store.name}: the ledger reads files matching {hit}; a quick check must not")


def now() -> str:
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


class Stale(Exception):
    """A write from a page whose rows are not the ones served now."""


class Differs(Exception):
    """A check from a page that does not show the saved marks."""


def sig(rows: list[str]) -> str:
    """The page's row list, in order, as one hash (of its JSON, so no id can run into the next):
    a write from a page with other rows is refused."""
    return hashlib.sha256(json.dumps(rows).encode()).hexdigest()


def load(store: Path, page: int, rows: list[str]) -> dict:
    """The saved state for this page and these rows.  `checked_at` (and the check's operation id)
    stands only if it was made on this page and this row list, the stored list itself compared;
    marks stand for rows still on the page.  `seqs`: each row's last applied (load, seq).
    `flagged`: rows John flagged to look at again; `words`: {row: [word indices]}, the words he
    marked wrong, each its place in the row's text split on whitespace.  A file from before these
    two has none of either."""
    have = json.loads(store.read_text(encoding="utf-8")) if store.exists() else {}
    same = have.get("page") == page and have.get("rows") == rows
    w, f, ws = set(have.get("wrong", [])), set(have.get("flagged", [])), have.get("words", {})
    return {"page": page, "rows": rows, "sig": sig(rows), "rev": have.get("rev", 0), "wrong": [i for i in rows if i in w],
            "flagged": [i for i in rows if i in f], "words": {i: ws[i] for i in rows if i in ws},
            "checked_at": have.get("checked_at") if same else None, "check_op": have.get("check_op") if same else None,
            "seqs": have.get("seqs", {}), "history": have.get("history", [])}


def update(store: Path, page: int, rows: list[str], fn) -> dict:
    """fn(state) changes the state; written atomically under line_review's lock, as its record(),
    through a fresh temp file; never through a symlink.  fn returning False: nothing to write."""
    store.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(store) + ".lock", os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o644)
    with LR._WRITE, os.fdopen(fd, "r+") as lk:
        if not stat.S_ISREG(os.fstat(lk.fileno()).st_mode):
            raise PermissionError(f"{store}.lock: not a regular file")
        fcntl.flock(lk, fcntl.LOCK_EX)
        if store.is_symlink():
            raise PermissionError(f"{store}: a symlink; not written through")
        st = load(store, page, rows)
        if fn(st) is False:
            return st
        st["rev"] += 1
        fd, tmp = tempfile.mkstemp(dir=store.parent, prefix=store.name + ".", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(json.dumps(st, ensure_ascii=False, indent=1) + "\n")
            os.chmod(tmp, 0o644)
            os.replace(tmp, store)
        except BaseException:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise
        return st


def mark(store, page, rows, sid, wrong: bool, sg: str, at, flag=None, words=None, nwords=None) -> dict:
    """The row's intended state (not a toggle): wrong, flagged, its words marked wrong.  `at`: (load,
    seq), the page's load time and the tap's number; a write no newer than the last applied to the row
    (a retry, or a late one) is acknowledged and not applied.  A write that leaves the row as it was
    moves the row's (load, seq) on but adds no history, so it does not unsettle a check.
    A row with words marked is wrong: words on a row not marked wrong are refused.  Unmarking the last
    word leaves the row wrong; clearing the row clears its words.  `flag` None: as it was (a page
    from before flags); `words` None: as they were, or none if the row is cleared.  `nwords`: the
    row's word count, which word indices must fall within."""
    if sg != sig(rows):
        raise Stale(f"page {page} has other rows now; reload it")
    if sid not in rows:
        raise ValueError(f"{sid}: not a row of page {page}")
    if words is not None:
        if nwords is None or not all(isinstance(k, int) and not isinstance(k, bool) and 0 <= k < nwords for k in words) \
                or len(set(words)) != len(words):
            raise ValueError(f"{sid}: words are whole numbers under {nwords}, each once")
        if words and not wrong:
            raise ValueError(f"{sid}: a row with words marked is wrong")
        words = sorted(words)
    def fn(st):
        last = st["seqs"].get(sid)
        if last is not None and tuple(at) <= tuple(last):
            return False
        st["seqs"][sid] = list(at)
        f = (sid in st["flagged"]) if flag is None else flag
        ws = words if words is not None else st["words"].get(sid, []) if wrong else []
        if (sid in st["wrong"], sid in st["flagged"], st["words"].get(sid, [])) == (wrong, f, ws):
            return
        w = set(st["wrong"]) - {sid} | ({sid} if wrong else set())
        fl = set(st["flagged"]) - {sid} | ({sid} if f else set())
        st["wrong"], st["flagged"] = [i for i in rows if i in w], [i for i in rows if i in fl]
        wd = {**st["words"], sid: ws}
        st["words"] = {i: wd[i] for i in rows if wd.get(i)}
        st["history"].append({"at": now(), "id": sid, "wrong": wrong, "flag": f, "words": ws})
    return update(store, page, rows, fn)


def checked(store, page, rows, sg: str, wrong: list[str], op: str, flagged=None, words=None) -> dict:
    """`wrong` (and `flagged`, `words`, unless a page from before them): the marks the page showed when
    John pressed the button; they must be the saved ones.  `op`: the press's id, kept so a page whose
    reply was lost can read its check back."""
    if sg != sig(rows):
        raise Stale(f"page {page} has other rows now; reload it")
    def fn(st):
        if set(wrong) != set(st["wrong"]) or flagged is not None and set(flagged) != set(st["flagged"]) \
                or words is not None and {i: sorted(v) for i, v in words.items() if v} != st["words"]:
            raise Differs("the marks on the page are not the saved ones")
        st["checked_at"], st["check_op"] = now(), op
        st["history"].append({"at": st["checked_at"], "checked": True, "wrong": list(st["wrong"]), "flagged": list(st["flagged"]),
                              "words": dict(st["words"]), "op": op})
    return update(store, page, rows, fn)


def verdicts(st) -> dict | None:
    """Each row's verdict once the page is checked: marked rows wrong, every other row right.
    None until checked, and None again once a mark changes after the last check (John presses again)."""
    if not st.get("checked_at"):
        return None
    h = st.get("history", [])
    last = max((k for k, e in enumerate(h) if e.get("checked")), default=None)
    if last is not None and any(not e.get("checked") for e in h[last + 1:]):
        return None
    w = set(st["wrong"])
    return {i: "wrong" if i in w else "right" for i in st["rows"]}


def findings(st) -> dict | None:
    """verdicts(st), and beside them the rows flagged to look at again and the words marked wrong
    ({row: [word indices in its text split on whitespace]}); None while verdicts(st) is."""
    v = verdicts(st)
    return None if v is None else {"verdicts": v, "flagged": list(st.get("flagged", [])), "words": dict(st.get("words", {}))}


# ---------- building ----------

def label(lid: str) -> str:
    """t1-p0147-L-32 -> "t1 p. 147 L line 33"; a +u/+t/+h suffix shown as it is."""
    m = ID.match(lid)
    if not m:
        return lid
    return f"{m.group(1)} p. {int(m.group(2))} {m.group(3)} {'note line' if '-n' in lid else 'line'} {int(m.group(4)) + 1}{' ' + m.group(5) if m.group(5) else ''}"


def print_form(ours: str, rec: dict | None) -> str:
    """Our line as line_review's TEXT row: each word diplomatic against the kraken word set
    under it (the line's `ocr`), Reiser's spaced guillemets."""
    words = ours.split()
    ocr = [w for w, _ in (rec or {}).get("ocr", [])]
    partner = [""] * len(words)
    sm = difflib.SequenceMatcher(None, [LS.key(w) for w in words], [LS.key(w) for w in ocr], autojunk=False)
    for tag, a0, a1, b0, b1 in sm.get_opcodes():
        if tag == "equal" or (tag == "replace" and a1 - a0 == b1 - b0):
            for k in range(a1 - a0):
                partner[a0 + k] = ocr[b0 + k]
    return LR.guillemets(" ".join(d for w, p in zip(words, partner) if (d := LR.diplomatic(w, p)).strip()))


def break_side(ours: str, prn: str) -> list[str]:
    """Which neighbour a break runs into: the line before where the lines' first words differ,
    the line after where their last words do (both, or the line after when neither)."""
    v, k = [LS.key(w) for w in ours.split() if LS.key(w)], [LS.key(w) for w in prn.split() if LS.key(w)]
    side = []
    if not v or not k or v[0] != k[0]:
        side.append("before")
    if not v or not k or v[-1] != k[-1]:
        side.append("after")
    return side or ["after"]


def split_pages(ids: list, per: int) -> list[list]:
    """About `per` a page, the pages as even as can be."""
    n = max(1, math.ceil(len(ids) / per))
    size, extra = divmod(len(ids), n)
    out, at = [], 0
    for p in range(n):
        k = size + (p < extra)
        out.append(ids[at:at + k]); at += k
    return out


def build(a):
    from PIL import Image
    tri = {}
    for ln in open(a.triage, encoding="utf-8").read().splitlines()[1:]:
        f = ln.split("\t")
        tri[f[0]] = f[1]
    if a.ids:
        want = []
        for ln in open(a.ids, encoding="utf-8"):
            ln = ln.strip()
            if ln:
                want.append(json.loads(ln)["id"] if ln.startswith("{") else ln)
    else:
        want = [i for i, b in tri.items() if b in BINS]
    if len(set(want)) != len(want):
        raise SystemExit("ids repeat")
    tomes = sorted({ID.match(i).group(1) for i in want})
    status = {}
    for t in tomes:
        status[t] = [json.loads(l) for l in open(a.status_file or S / f"line-status-{t}.jsonl", encoding="utf-8")]
    at = {r["id"]: (t, k) for t, rs in status.items() for k, r in enumerate(rs)}
    miss = [i for i in want if i not in at]
    if miss:
        raise SystemExit(f"{len(miss)} ids not in the line status: {miss[:5]}")

    def st(i):
        t, k = at[i]
        return status[t][k]

    def neighbour(i, d):
        t, k = at[i]
        return status[t][k + d]["id"] if 0 <= k + d < len(status[t]) else None

    rows = []
    for i in want:
        r = {"id": i, "bin": tri.get(i, ""), "partners": []}
        if r["bin"] == "break":
            for side in break_side(st(i)["ours"], st(i)["print"]):
                n = neighbour(i, -1 if side == "before" else 1)
                if n:
                    r["partners"].append({"id": n, "where": side})
        rows.append(r)
    shown = {i for r in rows for i in [r["id"]] + [p["id"] for p in r["partners"]]}
    pages = {(ID.match(i).group(1), int(ID.match(i).group(2))) for i in shown}
    recs = {}
    for l in open(a.lines, encoding="utf-8"):
        d = json.loads(l)
        if (d["tome"], d["page"]) in pages:
            recs[d["id"]] = d
    missing = [r["id"] for r in rows if r["id"] not in recs]
    if missing:
        raise SystemExit(f"{len(missing)} rows have no line box: {missing[:5]}")

    # each line's text in the print's form; note numbers counted over the whole page, as line_review
    ents = []
    for t in tomes:
        for s in status[t]:
            m = ID.match(s["id"])
            if m and (t, int(m.group(2))) in pages:
                rec = recs.get(s["id"])
                ents.append({"id": s["id"], "tome": t, "page": int(m.group(2)), "col": m.group(3),
                             "line": rec["line"] if rec else int(m.group(4)), "base": print_form(s["ours"], rec)})
    LR.number_notes(ents)
    text = {e["id"]: e["base"] for e in ents}
    if a.text:   # given text, for lines whose own text is not in `ours` (heading_check.py's vn_line)
        given = {(r := json.loads(l))["id"]: r for l in open(a.text, encoding="utf-8") if l.strip()}
        if set(want) - set(given):
            raise SystemExit(f"--text lacks {len(set(want) - set(given))} of the ids")
        for r in rows:
            g = given[r["id"]].get("text")
            text[r["id"]] = g if g is not None else text.get(r["id"], "")   # no "text" (or null): keep our line, add only the tag
            r["bin"] = given[r["id"]].get("bin", r["bin"])

    rows.sort(key=lambda r: (lambda d: (d["tome"], d["page"], d["col"], d["line"]))(recs[r["id"]]))
    cols = LR.column_edges(list(recs.values()))
    pdfs = {f"t{m.group(1)}": p for p in SCAN.glob("*.pdf") if (m := re.search(r"\]-(\d)-", p.name))}
    cache = Path(a.cache); cache.mkdir(parents=True, exist_ok=True)
    groups = split_pages(rows, a.per)
    nums = [a.first + k for k in range(len(groups))]
    for k, grp in enumerate(groups):
        out = Path(a.out_root) / f"p{nums[k]}-quick-check"
        (out / "crops").mkdir(parents=True, exist_ok=True)

        def one(i):
            rec = recs.get(i)
            e = {"id": i, "label": label(i), "text": text.get(i, ""), "crop": None}
            if rec:
                img = Image.open(LR.page_image(pdfs[rec["tome"]], rec["page"], cache))
                box = LR.ink_box({**rec, "base": e["text"]}, cols, img.width, img.height, 6)
                img.crop(box).save(out / "crops" / f"{i}.png")
                e["crop"] = [box[2] - box[0], box[3] - box[1]]
            return e
        entries = []
        for r in grp:
            e = {**one(r["id"]), "bin": r["bin"]}
            e["before"] = [one(p["id"]) for p in r["partners"] if p["where"] == "before"]
            e["after"] = [one(p["id"]) for p in r["partners"] if p["where"] == "after"]
            entries.append(e)
        q = {"page": nums[k], "index": k + 1, "of": len(groups), "title": f"JST · quick check {k + 1} of {len(groups)}",
             "made_from": str(a.ids or a.triage), "rows": [e["id"] for e in entries], "entries": entries}
        (out / "queue.json").write_text(json.dumps(q, ensure_ascii=False, indent=0), encoding="utf-8")
        print(f"p{nums[k]}: {len(entries)} rows ({sum(bool(e['before'] or e['after']) for e in entries)} pairs) -> {out}")


# ---------- the page ----------

CSS = """
body{margin:0;background:#f6f4ee;color:#1d1c1a;font:16px/1.4 -apple-system,"Helvetica Neue",sans-serif}
header{position:sticky;top:0;background:#1d1c1a;color:#f6f4ee;padding:.55rem 1rem;z-index:5;font-size:1rem;
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
header b{font-weight:600}
.do{margin:.5rem 1rem;font-size:1.1rem}
.keys{display:none;margin-left:1.2em;color:#c9c2b0;font-weight:400}
@media (pointer:fine){.keys{display:inline}}
footer .next{color:#6b675e}
main{max-width:1040px;margin:0 auto}
.row{background:#fff;border:1px solid #d9d4c7;border-left:6px solid #d9d4c7;border-radius:6px;margin:.4rem 1rem;
  padding:.3rem .9rem .35rem;scroll-margin:3.5rem 0 1rem;cursor:pointer;touch-action:manipulation;-webkit-tap-highlight-color:transparent;
  user-select:none;-webkit-user-select:none;min-height:44px}
.row:focus-visible{outline:3px solid #0a5d8a;outline-offset:2px}
.loc{font:12px ui-monospace,Menlo,monospace;color:#6b675e;letter-spacing:.06em;display:flex;gap:.6em;align-items:center;flex-wrap:nowrap;white-space:nowrap}
.loc>span{flex:none}
.loc>.where{flex:0 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis}
.loc>.why{flex:1 1 0;min-width:0;overflow:hidden;text-overflow:ellipsis}
.tag{font:600 12px -apple-system,"Helvetica Neue",sans-serif;letter-spacing:.04em;padding:.1em .5em;border-radius:3px}
.pair{background:#e6f2f8;color:#0a5d8a}
.mark{display:none;background:#b3261e;color:#fff;font-size:14px;padding:.15em .7em}
.end{margin-left:auto;display:flex;gap:.6em;align-items:center}
.flagged-tag{display:none;background:#b26a00;color:#fff;font-size:14px;padding:.15em .7em}
.flag{font:600 15px -apple-system,"Helvetica Neue",sans-serif;min-height:44px;min-width:64px;padding:0 .9em;border-radius:6px;
  border:1px solid #c9c2b0;background:#fff;color:#6b675e;cursor:pointer;touch-action:manipulation}
img.ink{display:block;width:100%;height:auto;margin:.1rem 0 0}
.la{font-family:Charter,"Iowan Old Style",Georgia,serif;font-size:1.9rem;line-height:1.35;overflow-wrap:anywhere}
.wl{position:relative;height:1.25em;overflow:visible;white-space:nowrap;font-family:Gelasio,Georgia,serif;font-weight:400}
.wl span{position:absolute;top:0;transform-origin:0 50%}
.wl span.hot{background:#ffe066;border-radius:3px}
.hl{position:absolute;pointer-events:none;background:#ffd60a;mix-blend-mode:multiply;opacity:.55;border-radius:3px;display:none}
.dw{color:#b3261e;font-weight:600}
.wl.fitting span.dw{font-weight:400}
.db{position:absolute;pointer-events:none;border:2px solid #b3261e;border-radius:3px;box-sizing:border-box}
.part{border-top:1px dashed #d9d4c7;margin-top:.25rem;padding-top:.15rem}
.part .loc{color:#8a857a}
.noink{color:#a33}
.row.wrong{background:#fdecea;border-color:#b3261e;border-left-color:#b3261e}
.row.wrong .mark{display:inline-block}
.row.wrong .la{color:#7a1b15}
.row.flagged{border-left-color:#e09a1a}
.row.flagged .flagged-tag{display:inline-block}
.row.flagged .flag{background:#fdf1d8;border-color:#b26a00;color:#7a4a00}
.wl.own span{cursor:pointer}
.wl span.bad{color:#b3261e;text-decoration:underline 3px #b3261e;text-underline-offset:.15em}
.err{display:none;color:#b3261e;font-weight:600}
.row.unsaved .err{display:inline}
footer{margin:2rem 1rem 4rem;text-align:center}
#status{font-size:1.15rem;margin:.6rem 0 1rem}
#status.not{color:#8a5a00}
#status.yes{color:#2d6a3e}
#done{font:600 1.25rem -apple-system,"Helvetica Neue",sans-serif;min-height:56px;padding:.7rem 2.2rem;border-radius:8px;
  border:2px solid #2d6a3e;background:#2d6a3e;color:#fff;cursor:pointer;touch-action:manipulation}
#done:disabled{opacity:.5}
.next{display:block;margin-top:2rem;font-size:1.3rem}
.next a{display:inline-block;min-height:44px;line-height:44px;padding:0 1rem}
@media (max-width:760px){.la{font-size:1.25rem}.row{margin:.3rem .4rem;padding:.25rem .6rem}.do{margin:.4rem .5rem}}
"""

JS = r"""
// The server holds the truth (state, with its revision `rev`).  A tap records the row's intended
// state in `want`, numbered (LOAD, seq); writes go one at a time, in tap order, each the row's whole
// intent; the server applies a write only if its number is newer than the row's last, so a retry
// (same number) or a late write changes nothing.  Replies older than the newest applied are ignored.
// A write that fails, or whose reply cannot be read, stays in `want`, shows on its row, and is sent
// again on a tap or when the page comes back into view.
// A row's state is {wrong, flag, words}: words are the main line's word indices marked wrong.  A word
// marked makes the row wrong; unmarking the last word leaves it wrong (a row tap clears it, words and all).
const state = JSON.parse(document.getElementById('state').textContent);
const SIG = state.sig, LOAD = Date.now();
const $ = s => document.querySelector(s);
const want = new Map();
let busy = false, failed = false, stale = false, note = '', seq = 0, checkOp = null;
function when(iso){ const d = new Date(iso); return d.toLocaleString(undefined, {day:'numeric', month:'short', hour:'2-digit', minute:'2-digit'}); }
function cur(id){ return want.get(id) || {wrong: state.wrong.includes(id), flag: (state.flagged || []).includes(id), words: (state.words || {})[id] || []}; }
function shown(){ return new Set(state.rows.filter(id => cur(id).wrong)); }
function show(){
  const w = shown();
  document.querySelectorAll('.row').forEach(r => {
    const v = cur(r.dataset.id), fb = r.querySelector('.flag'), own = r.querySelector('.own');
    r.classList.toggle('wrong', v.wrong); r.setAttribute('aria-pressed', v.wrong);
    r.classList.toggle('flagged', v.flag); if (fb) fb.setAttribute('aria-pressed', v.flag);
    if (own) [...own.children].forEach((s, k) => s.classList.toggle('bad', v.words.includes(k)));
    r.classList.toggle('unsaved', failed && want.has(r.dataset.id));
  });
  $('#nwrong').textContent = w.size;
  const imgs = [...document.querySelectorAll('img.ink')];
  const unseen = imgs.filter(i => !(i.complete && i.naturalWidth > 0)).length;   // a scan not yet shown
  $('#done').disabled = stale || busy || failed || want.size > 0 || unseen > 0;
  const s = $('#status');
  if (stale){ s.className = 'not'; s.textContent = 'This page has changed. Reload it before you go on.'; return; }
  if (note){ s.className = 'not'; s.textContent = note; return; }
  if (unseen && imgs.some(i => i.complete && i.naturalWidth === 0)){ s.className = 'not'; s.textContent = 'A line from the scan did not load. Reload the page.'; return; }
  if (!state.checked_at){ s.className = 'not'; s.textContent = 'Not checked yet'; return; }
  const h = state.history; let lastCheck = -1, lastMark = -1;
  h.forEach((e, k) => { if (e.checked) lastCheck = k; else lastMark = k; });
  s.className = lastMark > lastCheck ? 'not' : 'yes';
  s.textContent = 'Checked ' + when(state.checked_at) + (lastMark > lastCheck ? ' · a mark changed since: press Checked this page again' : '');
}
function apply(st){
  if (st.sig !== SIG){ stale = true; return; }
  if (st.rev >= state.rev) Object.assign(state, st);
  if (checkOp && state.check_op === checkOp) note = '';   // the check was saved, its reply lost
}
async function call(path, body){
  const ctl = new AbortController(), t = setTimeout(() => ctl.abort(), 15000);
  try {
    const r = await fetch(path, body === undefined ? {cache:'no-store', signal:ctl.signal}
      : {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body), signal:ctl.signal});
    const j = await r.json().catch(() => null);
    if (r.status === 409 && j && j.error === 'stale') stale = true;
    if (!r.ok) throw new Error((j && j.error) || r.status);
    if (!j || typeof j.sig !== 'string' || typeof j.rev !== 'number' || !Array.isArray(j.wrong) || !Array.isArray(j.history))
      throw new Error('unreadable reply');   // not an acknowledgement
    return j;
  } finally { clearTimeout(t); }
}
async function pump(){
  if (busy || stale) return;
  busy = true; failed = false; show();
  try {
    while (want.size && !stale){
      const [id, w] = want.entries().next().value;
      apply(await call('mark', {id, wrong:w.wrong, flag:w.flag, words:w.words, sig:SIG, load:LOAD, seq:w.seq}));
      if (want.get(id) === w) want.delete(id);
      show();
    }
  } catch (e) { failed = true; }
  busy = false; show();
}
async function refresh(){
  try { apply(await call('state')); } catch (e) {}
  show();
}
const ROWS = [...document.querySelectorAll('.row')], flagOf = new Map();
ROWS.forEach(r => {
  const id = r.dataset.id;
  const change = f => {
    if (stale) return;
    note = '';
    if (!(failed && want.has(id))) want.set(id, {...f(cur(id)), seq: ++seq});   // a row not saved: a tap sends it again
    show(); pump();
  };
  const tap = () => change(v => v.wrong ? {wrong: false, flag: v.flag, words: []} : {wrong: true, flag: v.flag, words: v.words});
  r.addEventListener('click', tap);
  r.addEventListener('keydown', e => { if (e.target === r && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); if (!e.repeat) tap(); } });
  const fb = r.querySelector('.flag'), own = r.querySelector('.own');   // a tap on these is not a row tap
  const flag = () => change(v => ({wrong: v.wrong, flag: !v.flag, words: v.words}));
  flagOf.set(r, flag);
  if (fb) fb.addEventListener('click', e => { e.stopPropagation(); flag(); });
  if (own) [...own.children].forEach((s, k) => s.addEventListener('click', e => { e.stopPropagation(); change(v => {
    const ws = v.words.includes(k) ? v.words.filter(j => j !== k) : [...v.words, k].sort((a, b) => a - b);
    return {wrong: v.wrong || ws.length > 0, flag: v.flag, words: ws};
  }); }));
});
// keys on a computer: ArrowDown/ArrowUp or j/k move the focus from row to row; Space or Enter on the
// focused row is a tap (the row's own keydown, above); F flags it.  None while typing in a form control;
// a button keeps its own Space and Enter.
function go(d, from){
  let k = ROWS.indexOf(from);
  if (k < 0){   // from no row: the first row not under the header
    const top = (document.querySelector('header') || {}).offsetHeight || 0;
    k = Math.max(0, ROWS.findIndex(r => r.getBoundingClientRect && r.getBoundingClientRect().bottom > top + 8));
  } else k = Math.max(0, Math.min(ROWS.length - 1, k + d));
  const r = ROWS[k];
  if (!r) return;
  r.focus({preventScroll: true});
  const still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  r.scrollIntoView({block: 'nearest', behavior: still ? 'auto' : 'smooth'});
}
document.addEventListener('keydown', e => {
  const t = e.target, k = e.key;
  if (e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey || !t) return;
  if (t.matches && t.matches('input,textarea,select,[contenteditable],[contenteditable] *')) return;
  const row = t.closest ? t.closest('.row') : null;
  if (k === 'ArrowDown' || k === 'j' || k === 'ArrowUp' || k === 'k'){ e.preventDefault(); go(k === 'ArrowDown' || k === 'j' ? 1 : -1, row); return; }
  if ((k === 'f' || k === 'F') && row && !(t.matches && t.matches('button'))){ e.preventDefault(); if (!e.repeat) flagOf.get(row)(); }
});
$('#done').addEventListener('click', async () => {
  if (stale || busy || failed || want.size) return;
  busy = true; checkOp = LOAD + '-' + (++seq); show();
  try { apply(await call('checked', {sig:SIG, wrong:state.wrong, flagged:state.flagged || [], words:state.words || {}, op:checkOp})); note = ''; }
  catch (e) { if (!stale) { note = 'Not saved. Press again.'; await refresh(); } }
  busy = false; show();
  if (want.size) pump();
});
document.addEventListener('visibilitychange', async () => {
  if (document.visibilityState !== 'visible') return;
  await refresh();
  if (failed) pump();
});
window.addEventListener('pageshow', e => { if (e.persisted) refresh(); });
document.querySelectorAll('img.ink').forEach(i => { i.addEventListener('load', show); i.addEventListener('error', show); });
// each word centred under its ink, all in one size (John 12-14: stretching each word to its own ink
// made the sizes uneven).  The size is the one at which every word fits its own ink (one bad box may not
// shrink the row below 70% of the size that fills the row's ink); then words that still touch are pushed
// apart, a space between, left to right and back from the right edge.
function fit(){
  document.querySelectorAll('.wl').forEach(l => {
    const sp = [...l.children], W = l.clientWidth;
    if (!W || !sp.length) return;
    l.style.fontSize = '20px'; l.classList.add('fitting');   // the size as if no word were bold (a doubt may not shrink the line)
    sp.forEach(s => { s.style.width = 'auto'; s.style.display = 'inline'; });
    const box = sp.map(s => s.dataset.w.split(',').map(Number).map(v => v * W));
    let nat = sp.map(s => s.offsetWidth);
    const sum = a => a.reduce((x, y) => x + y, 0);
    const fill = 20 * sum(box.map(([a, b]) => b - a)) / sum(nat);
    const each = 20 * Math.min(...box.map(([a, b], k) => (b - a) / nat[k]));
    const px = Math.max(11, Math.min(Math.max(each, 0.7 * fill), fill, parseFloat(l.dataset.h) * W * 1.05));
    l.style.fontSize = px + 'px'; l.classList.remove('fitting');
    nat = sp.map(s => s.offsetWidth);
    const gap = 0.3 * px, x = box.map(([a, b], k) => (a + b - nat[k]) / 2);
    for (let k = 1; k < x.length; k++) x[k] = Math.max(x[k], x[k - 1] + nat[k - 1] + gap);
    x[x.length - 1] = Math.min(x[x.length - 1], W - nat[x.length - 1]);
    for (let k = x.length - 2; k >= 0; k--) x[k] = Math.min(x[k], x[k + 1] - gap - nat[k]);
    sp.forEach((s, k) => { s.style.left = Math.max(0, x[k]) + 'px'; });
  });
  boxes();
}
// a reader's doubt: a thin red box on the ink of each word drawn red, placed as light() places its highlight
function boxes(){
  document.querySelectorAll('.wl').forEach(l => {
    const box = l.parentElement, img = box.querySelector('img.ink');
    box.querySelectorAll('.db').forEach(d => d.remove());
    if (!img) return;
    [...l.children].forEach(s => {
      if (!s.classList.contains('dw')) return;
      const [a, b] = s.dataset.w.split(',').map(Number), d = document.createElement('div');
      d.className = 'db'; box.style.position = 'relative';
      Object.assign(d.style, {left: img.offsetLeft + a * img.offsetWidth + 'px', width: (b - a) * img.offsetWidth + 'px',
                              top: img.offsetTop + 'px', height: img.offsetHeight + 'px'});
      box.appendChild(d);
    });
  });
}
// the pointer on a word lights that word and its ink; on the ink, the word under it
function light(l, k){
  const box = l.parentElement, img = box.querySelector('img.ink');
  if (!img) return;
  let hl = box.querySelector('.hl');
  if (!hl){ hl = document.createElement('div'); hl.className = 'hl'; box.style.position = 'relative'; box.appendChild(hl); }
  [...l.children].forEach((s, j) => s.classList.toggle('hot', j === k));
  if (k < 0){ hl.style.display = 'none'; return; }
  const [a, b] = l.children[k].dataset.w.split(',').map(Number);
  Object.assign(hl.style, {display: 'block', left: img.offsetLeft + a * img.offsetWidth + 'px', width: (b - a) * img.offsetWidth + 'px',
                           top: img.offsetTop + 'px', height: img.offsetHeight + 'px'});
}
function wired(){
  document.querySelectorAll('.wl').forEach(l => {
    const img = l.parentElement.querySelector('img.ink');
    [...l.children].forEach((s, k) => s.addEventListener('mouseenter', () => light(l, k)));
    l.addEventListener('mouseleave', () => light(l, -1));
    if (img){
      img.addEventListener('mousemove', e => { const f = e.offsetX / img.offsetWidth;
        light(l, [...l.children].findIndex(s => { const [a, b] = s.dataset.w.split(',').map(Number); return f >= a && f <= b; })); });
      img.addEventListener('mouseleave', () => light(l, -1));
    }
  });
}
if (document.fonts){   // a real page (the self-test's page has no layout)
  document.querySelectorAll('.wl span').forEach(s => { const l = parseFloat(s.style.left), w = parseFloat(s.style.width); s.dataset.w = [l / 100, (l + w) / 100].join(','); });
  window.addEventListener('resize', fit); document.fonts.ready.then(fit); fit(); wired();
}
// the next-page link waits while a tap is unsaved
document.querySelectorAll('.next a').forEach(a => a.addEventListener('click', e => {
  if (busy || want.size){ e.preventDefault(); note = 'Saving your taps. Try the link again in a moment.'; show(); }
}));
show(); refresh();
"""


def esc(s):
    return LR.esc(s)


def part_html(e, cls="", own=False):
    w = e.get("crop")
    img = (f'<img class="ink" src="crops/{esc(e["id"])}.png" alt="the printed line" loading="eager" '
           f'width="{int(w[0])}" height="{int(w[1])}">' if w else '<div class="noink">no ink for this line</div>')
    wx, toks = e.get("wx"), e["text"].split()
    dv = set(e.get("doubt") or [])   # word_x.py: words a machine reader reads otherwise
    dc = lambda k: ' class="dw"' if k in dv else ""
    if w and wx and len(wx) == len(toks):   # word_x.py: each word under its ink
        words = "".join(f'<span{dc(k)} style="left:{float(a) * 100:.2f}%;width:{(float(b) - float(a)) * 100:.2f}%">{esc(t)}</span>'
                        for k, (t, (a, b)) in enumerate(zip(toks, wx)))
        return f'<div class="{cls}">{img}<div class="la wl{" own" if own else ""}" lang="la" data-h="{(int(w[1]) - 12) / int(w[0]):.4f}">{words}</div></div>'
    text = " ".join(f'<span class="dw">{esc(t)}</span>' if k in dv else esc(t) for k, t in enumerate(toks)) if dv else esc(e["text"])
    return f'<div class="{cls}">{img}<div class="la" lang="la">{text or "∅"}</div></div>'


def row_html(e):
    pair = e.get("before") or e.get("after")
    parts = "".join(f'<div class="part"><div class="loc">{w} · {esc(p["label"])}</div>{part_html(p)}</div>'
                    for w, ps in (("line before", e.get("before", [])),) for p in ps)
    parts += part_html(e, own=True)   # only the row's own line has words to mark
    parts += "".join(f'<div class="part"><div class="loc">{w} · {esc(p["label"])}</div>{part_html(p)}</div>'
                     for w, ps in (("line after", e.get("after", [])),) for p in ps)
    tag = esc(e["bin"]) if e.get("bin") and e["bin"] not in BINS else ""   # a given tag (headings); line-sort bins stay hidden
    return (f'<div class="row" role="button" tabindex="0" aria-pressed="false" data-id="{esc(e["id"])}" id="{esc(e["id"])}">'
            f'<div class="loc"><span class="where">{esc(e["label"])}</span>'
            f'{"<span class=\"tag pair\">read the pair</span>" if pair else ""}'
            f'{"<span class=\"tag why\" title=\"" + tag + "\">" + tag + "</span>" if tag else ""}'
            f'<span class="err">not saved, tap again</span><span class="end"><span class="tag flagged-tag">FLAGGED</span>'
            f'<span class="tag mark">WRONG</span><button class="flag" type="button" aria-pressed="false">flag</button></span></div>'
            f'{parts}</div>')


def page(q, st, next_url=None):
    nxt = f'<div class="next">{int(q["index"])} of {int(q["of"])}'
    nxt += f' · <a href="{esc(next_url)}">next page →</a></div>' if next_url else "</div>"
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{esc(q["title"])}</title><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Gelasio:wght@400;600&display=swap"><style>{CSS}</style></head><body>'
            f'<header><b>{esc(q["title"])}</b> · {len(q["entries"])} lines · <span id="nwrong">0</span> wrong'
            f'<span class="keys">↓ ↑ or j k: move · Space: wrong · F: flag</span></header>'
            f'<main><p class="do">Tap any line that does not read as the ink. Then press Checked this page.</p>'
            f'{"".join(row_html(e) for e in q["entries"])}</main>'
            f'<footer><div id="status" class="not">Not checked yet</div>'
            f'<button id="done" type="button">Checked this page</button>{nxt}</footer>'
            f'<script id="state" type="application/json">{json.dumps(st, ensure_ascii=False).replace("</", "<\\/")}</script>'
            f'<script>{JS}</script></body></html>')


# ---------- serving ----------

def check_queue(q: dict) -> list[str]:
    """The page's rows: its top-level entries' ids, each once, and q["rows"] must be the same list
    (a break partner is a row only if it is an entry too).  Counters and crop sizes whole numbers."""
    num = lambda v: isinstance(v, int) and not isinstance(v, bool)
    for k in ("page", "index", "of"):
        if not num(q.get(k)):
            raise ValueError(f"{k} {q.get(k)!r} is not a whole number")
    ids = [e["id"] for e in q["entries"]]
    if not all(isinstance(i, str) for i in ids) or len(set(ids)) != len(ids):
        raise ValueError("an entry's id repeats or is not text")
    if q.get("rows") != ids:
        raise ValueError("rows are not the entries' ids in order")
    for e in q["entries"]:
        for p in [e] + e.get("before", []) + e.get("after", []):
            c = p.get("crop")
            if c is not None and not (isinstance(c, list) and len(c) == 2 and all(num(x) and x > 0 for x in c)):
                raise ValueError(f"{p.get('id')}: crop {c!r} is not two whole numbers")
    return ids


def body_of(what: str, b) -> dict:
    """The exact JSON shape of each write, or ValueError; the shape a page from before sends, Stale.
    The flags and word marks (`flag`, `words`; `flagged`, `words`) come together or not at all: a
    page from before them sends neither, and its writes leave them be (mark())."""
    keys = {"mark": {"id", "wrong", "sig", "load", "seq"}, "checked": {"wrong", "sig", "op"}}[what]
    extra = {"mark": {"flag", "words"}, "checked": {"flagged", "words"}}[what]
    num = lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 0
    if isinstance(b, dict) and set(b) == keys - {"load", "seq", "op"}:
        raise Stale("a page from before this server; reload it")
    if not isinstance(b, dict) or set(b) not in (keys, keys | extra) or not isinstance(b["sig"], str):
        raise ValueError(f"/{what} takes exactly {sorted(keys)}, or those and {sorted(extra)}")
    if what == "mark" and not (isinstance(b["id"], str) and isinstance(b["wrong"], bool) and num(b["load"]) and num(b["seq"])
                               and ("flag" not in b or isinstance(b["flag"], bool) and isinstance(b["words"], list))):
        raise ValueError("/mark: id is text, wrong and flag true or false, words a list, load and seq whole numbers")
    if what == "checked" and not (isinstance(b["wrong"], list) and all(isinstance(i, str) for i in b["wrong"])
                                  and isinstance(b["op"], str) and 0 < len(b["op"]) <= 100):
        raise ValueError("/checked: wrong is a list of ids, op is text")
    if what == "checked" and "words" in b and not (
            isinstance(b["flagged"], list) and all(isinstance(i, str) for i in b["flagged"]) and isinstance(b["words"], dict)
            and all(isinstance(v, list) and all(num(k) for k in v) for v in b["words"].values())):
        raise ValueError("/checked: flagged is a list of ids, words {id: [whole numbers]}")
    return b


def serve(a, draw=None, post=None):
    """`draw` (page() unless given) makes the page; `post`: {route: fn(body) -> (code, answer)} adds writes to it
    (overlay/page.py)."""
    qpath, store = Path(a.queue), Path(a.rulings)
    try:
        check_name(store)
    except ValueError as e:
        raise SystemExit(str(e))
    if store.is_symlink():
        raise SystemExit(f"{store}: a symlink; not written through")
    q = json.loads(qpath.read_text(encoding="utf-8"))
    try:
        rows = check_queue(q)
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        raise SystemExit(f"{qpath}: {e}")
    crops = qpath.parent / "crops"
    need = [p["id"] for e in q["entries"] for p in [e] + e.get("before", []) + e.get("after", []) if p.get("crop")]
    missing = [i for i in need if not (crops / f"{i}.png").exists()]
    if missing:
        raise SystemExit(f"{len(missing)} lines have no ink: {missing[:5]}")
    pg = q["page"]
    nwords = {e["id"]: len(e["text"].split()) for e in q["entries"]}

    class H(BaseHTTPRequestHandler):
        def log_message(self, *x):
            pass

        def _send(self, code, body, ctype):
            self.send_response(code); self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body))); self.send_header("Cache-Control", "no-store")
            self.end_headers(); self.wfile.write(body)

        def _json(self, code, obj):
            self._send(code, json.dumps(obj, ensure_ascii=False).encode(), "application/json")

        def do_GET(self):
            path = self.path.split("?")[0]
            if path.startswith("/crops/"):
                f = crops / Path(path).name
                return self._send(200, f.read_bytes(), "image/png") if f.exists() else self._send(404, b"", "text/plain")
            if path == "/state":
                return self._json(200, load(store, pg, rows))
            if path != "/":
                return self._send(404, b"", "text/plain")
            nxt = None
            if a.next_port:
                host = (self.headers.get("Host") or "localhost").rsplit(":", 1)[0]
                nxt = f"http://{host}:{a.next_port}/"
            self._send(200, (draw or page)(q, load(store, pg, rows), nxt).encode(), "text/html; charset=utf-8")

        def do_POST(self):
            # only the page's own JSON writes: a type a form cannot send, so another origin needs a preflight (refused)
            if self.path not in ("/mark", "/checked", *(post or {})):
                return self._json(404, {"error": "no such route"})
            what = self.path[1:]
            if (self.headers.get("Content-Type") or "").split(";")[0].strip().lower() != "application/json":
                return self._json(415, {"error": "application/json only"})
            try:
                n = int(self.headers.get("Content-Length") or 0)
                if not 0 < n <= 65536:
                    raise ValueError("no body, or too long")
                if self.path in (post or {}):
                    return self._json(*post[self.path](json.loads(self.rfile.read(n).decode())))
                b = body_of(what, json.loads(self.rfile.read(n).decode()))
                if what == "mark":
                    return self._json(200, mark(store, pg, rows, b["id"], b["wrong"], b["sig"], (b["load"], b["seq"]),
                                                b.get("flag"), b.get("words"), nwords.get(b["id"])))
                return self._json(200, checked(store, pg, rows, b["sig"], b["wrong"], b["op"], b.get("flagged"), b.get("words")))
            except Stale as e:
                return self._json(409, {"error": "stale", "detail": str(e)})
            except Differs as e:
                return self._json(409, {"error": "differs", "detail": str(e)})
            except ValueError as e:  # json's errors, bad UTF-8 included
                return self._json(400, {"error": str(e)})
            except OSError as e:
                return self._json(500, {"error": str(e)})

    ip = subprocess.run(["ipconfig", "getifaddr", "en0"], capture_output=True, text=True).stdout.strip()
    print(f"p{pg}: {len(rows)} lines · http://{ip or 'localhost'}:{a.port}  ->  {store}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", a.port), H).serve_forever()


# ---------- selftest ----------

def _server(td: Path, q: dict, name="quick-check-p98.json", crops=()):
    """Run `serve` on a queue in its own process; (process, port), port None if it would not start."""
    import socket, time, urllib.request
    qdir = td / f"q{len(list(td.glob('q*')))}"
    (qdir / "crops").mkdir(parents=True)
    for c in crops:
        (qdir / "crops" / f"{c}.png").write_bytes(b"png")
    (qdir / "queue.json").write_text(json.dumps(q), encoding="utf-8")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    p = subprocess.Popen([sys.executable, "-I", str(Path(__file__).resolve()), "serve", "--queue", str(qdir / "queue.json"),
                          "--rulings", str(td / name), "--port", str(port)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(200):
        if p.poll() is not None:
            return p, None
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/state", timeout=1).read()
            return p, port
        except OSError:
            time.sleep(0.05)
    return p, port


def _http(port, path, body=None, ctype="application/json"):
    """(status, json reply or None)."""
    import urllib.request, urllib.error
    data = None if body is None else body if isinstance(body, bytes) else json.dumps(body).encode()
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=data, method="GET" if data is None else "POST",
                                 headers={"Content-Type": ctype})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            raw = r.read()
            return r.status, json.loads(raw) if r.headers.get_content_type() == "application/json" else raw.decode()
    except urllib.error.HTTPError as e:
        return e.code, None


def review_cases(ok):
    """Codex's review of 2026-12-12 (docs/jst/audit/code-review-codex-2026-12-12-quickcheck.md), findings 1-8."""
    def case(name, fn):
        try:
            r = fn()
        except Exception as e:  # an exception is a failure, named
            print(f"     {name}: raised {type(e).__name__}: {e}")
            return ok(name, False)
        ok(name, bool(r))

    A, B, C, D, X = (f"t1-p0020-L-0{k}" for k in range(5))
    ent = lambda i, **k: {"id": i, "label": i, "text": "x", "crop": None, "bin": "noise", "before": [], "after": [], **k}
    que = lambda ents, rows=None, **k: {"page": 98, "index": 1, "of": 1, "title": "t", "made_from": "test",
                                        "rows": [e["id"] for e in ents] if rows is None else rows, "entries": ents, **k}
    procs = []
    with tempfile.TemporaryDirectory() as tdn:
        td = Path(tdn)
        try:
            # 1: a check never carries over to rows John did not see
            r1, r2 = [A, B, C], [A, C, D]
            store = td / "quick-check-p97.json"
            store.write_text(json.dumps({"page": 97, "rows": r1, "wrong": [A, B],
                                         "checked_at": "2026-12-12T10:00:00-06:00", "history": []}))
            st = load(store, 97, r2)
            case("1: an old file's check dropped when the rows changed, marks on rows still there kept",
                 lambda: st["checked_at"] is None and st["wrong"] == [A] and verdicts(st) is None)
            case("1: an old file's check kept when its rows are the page's", lambda: load(store, 97, r1)["checked_at"])
            case("1: a check on another page number dropped", lambda: load(store, 96, r1)["checked_at"] is None)

            p, port = _server(td, que([ent(A), ent(B), ent(C)])); procs.append(p)
            s0 = _http(port, "/state")[1]
            sg = s0.get("sig")
            case("2: the page carries the row list's signature", lambda: sg and sg in _http(port, "/")[1])
            # 3: only the exact JSON writes
            case("3: a text/plain check refused", lambda: _http(port, "/checked", {"sig": sg, "wrong": [], "op": "op"}, "text/plain")[0] == 415
                 and _http(port, "/state")[1]["checked_at"] is None)
            case("3: an unknown key refused", lambda: _http(port, "/mark", {"id": A, "wrong": True, "sig": sg, "x": 1, "load": 1, "seq": 1})[0] == 400)
            case("3: a wrong that is not true/false refused", lambda: _http(port, "/mark", {"id": A, "wrong": 1, "sig": sg, "load": 1, "seq": 2})[0] == 400)
            case("3: a check with no body refused", lambda: _http(port, "/checked", {})[0] == 400)
            case("3: an unknown route refused", lambda: _http(port, "/x/mark", {"id": A, "wrong": True, "sig": sg, "load": 1, "seq": 3})[0] == 404
                 and _http(port, "/state")[1]["wrong"] == [])
            # 2: a write from a page with other rows is refused
            case("2: a mark with another row list's signature gets 409",
                 lambda: _http(port, "/mark", {"id": A, "wrong": True, "sig": "0" * 64, "load": 1, "seq": 4})[0] == 409
                 and _http(port, "/state")[1]["wrong"] == [])
            case("2: a check with another row list's signature gets 409",
                 lambda: _http(port, "/checked", {"sig": "0" * 64, "wrong": [], "op": "op"})[0] == 409
                 and _http(port, "/state")[1]["checked_at"] is None)
            # 4: each write carries the row's intended state; replies carry a revision
            a1 = _http(port, "/mark", {"id": A, "wrong": True, "sig": sg, "load": 1, "seq": 5})
            a2 = _http(port, "/mark", {"id": A, "wrong": True, "sig": sg, "load": 1, "seq": 6})
            case("4: a repeated write is the same state, a later revision",
                 lambda: a1[0] == a2[0] == 200 and a1[1]["wrong"] == a2[1]["wrong"] == [A] and a2[1]["rev"] == a1[1]["rev"] + 1)
            # 5: a check whose marks are not the saved ones is refused
            case("5: a check from a page showing other marks gets 409",
                 lambda: _http(port, "/checked", {"sig": sg, "wrong": [], "op": "op"})[0] == 409 and _http(port, "/state")[1]["checked_at"] is None)
            done = _http(port, "/checked", {"sig": sg, "wrong": [A], "op": "op"})
            case("5: a check from a page showing the saved marks recorded", lambda: done[0] == 200 and done[1]["checked_at"])
            p.terminate(); p.wait()
            # 1 again, through the server: rebuilt with C swapped for D, same rulings file
            p, port = _server(td, que([ent(A), ent(B), ent(D)])); procs.append(p)
            st = _http(port, "/state")[1] if port else {}
            case("1: a rebuilt page's check dropped, its surviving mark kept", lambda: st["checked_at"] is None and st["wrong"] == [A])
            p.terminate(); p.wait()
            p, port = _server(td, que([ent(A), ent(B), ent(C)])); procs.append(p)
            case("1: the page that was checked, served again, has its check back", lambda: _http(port, "/state")[1]["checked_at"])

            # 6: the rows are the entries, once each
            p, port = _server(td, que([ent(A)], rows=[A, X]), name="quick-check-p95.json"); procs.append(p)
            case("6: a queue whose rows are not its entries is not served", lambda: port is None)
            p, port = _server(td, que([ent(A), ent(A)]), name="quick-check-p95.json"); procs.append(p)
            case("6: a queue with a repeated entry is not served", lambda: port is None)
            p, port = _server(td, que([ent(A, after=[ent(B)])]), name="quick-check-p95.json"); procs.append(p)
            case("6: a break partner is not a row",
                 lambda: _http(port, "/mark", {"id": B, "wrong": True, "sig": _http(port, "/state")[1].get("sig"), "load": 1, "seq": 7})[0] == 400)

            # 7: no write through a symlink
            outside = td / "outside.json"
            outside.write_text("keep")
            (td / "quick-check-p94.json.tmp").symlink_to(outside)
            p, port = _server(td, que([ent(A)]), name="quick-check-p94.json"); procs.append(p)
            w = _http(port, "/mark", {"id": A, "wrong": True, "sig": _http(port, "/state")[1].get("sig"), "load": 1, "seq": 8})
            case("7: a stale .tmp symlink is not written through",
                 lambda: w[0] == 200 and outside.read_text() == "keep" and json.loads((td / "quick-check-p94.json").read_text())["wrong"] == [A])
            outside.write_text(json.dumps({"page": 98, "rows": [A], "wrong": [], "checked_at": None, "history": []}))
            before = outside.read_text()
            (td / "quick-check-p93.json").symlink_to(outside)
            p, port = _server(td, que([ent(A)]), name="quick-check-p93.json"); procs.append(p)
            case("7: a rulings path that is a symlink is refused",
                 lambda: port is None or _http(port, "/mark", {"id": A, "wrong": True, "sig": _http(port, "/state")[1].get("sig"), "load": 1, "seq": 9})[0] != 200
                 and (td / "quick-check-p93.json").is_symlink() and outside.read_text() == before)

            # 8: whole numbers only, before they go into HTML
            p, port = _server(td, que([ent(A)], index="<script>alert(1)</script>"), name="quick-check-p92.json"); procs.append(p)
            case("8: a page counter that is not a number is not served",
                 lambda: port is None or "<script>alert" not in str(_http(port, "/")[1]))
            p, port = _server(td, que([ent(A, crop=['1" onerror="alert(1)', 5])]), name="quick-check-p92.json", crops=[A]); procs.append(p)
            case("8: a crop size that is not a number is not served",
                 lambda: port is None or "onerror" not in str(_http(port, "/")[1]))
        finally:
            for p in procs:
                p.terminate(); p.wait()


# The page's script under node, with a stub DOM and a stub server: `mode` makes the next write's
# reply unreadable ("badjson") or lost after the server saved it ("lost").
_HARNESS = r"""
const fs = require('fs'), vm = require('vm');
const {js, state, ids, scenario} = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
function mk(id){ const s = new Set(), e = {dataset:{id}, textContent:'', className:'', disabled:false, ls:{}, s,
  classList:{toggle:(c, on) => (on === undefined ? !s.has(c) : on) ? s.add(c) : s.delete(c)},
  setAttribute(){}, addEventListener(t, f){ (e.ls[t] ||= []).push(f); }, querySelector: s => (e.q || {})[s] || null,
  closest: () => e.row || null, matches: sel => !!e.tag && sel.split(',').some(x => x.trim() === e.tag),
  focus(){ document.activeElement = e; }, scrollIntoView(){}}; return e; }
const rows = ids.map(id => { const r = mk(id), fb = Object.assign(mk(), {tag: 'button'}); r.row = r; fb.row = r;
  return Object.assign(r, {q: {'.flag': fb, '.own': {children: [mk(), mk(), mk()]}}}); }), by = {'#nwrong': mk(), '#done': mk(), '#status': mk()}, on = {};
global.document = {getElementById: () => ({textContent: JSON.stringify(state)}), querySelector: s => by[s], activeElement: null,
  querySelectorAll: () => rows, visibilityState: 'visible', addEventListener(t, f){ (on[t] ||= []).push(f); }};
global.window = {addEventListener(){}};
global.AbortController = class { constructor(){ this.signal = {}; } abort(){} };
let srv = JSON.parse(JSON.stringify(state)), mode = 'ok';
const sent = [];
global.fetch = async (path, opt) => {
  const body = opt.method === 'POST' ? JSON.parse(opt.body) : undefined;
  sent.push({path, body});
  if (path === 'mark'){ const w = new Set(srv.wrong); body.wrong ? w.add(body.id) : w.delete(body.id);
    srv.wrong = ids.filter(i => w.has(i));
    const f = new Set(srv.flagged || []); body.flag ? f.add(body.id) : f.delete(body.id); srv.flagged = ids.filter(i => f.has(i));
    srv.words = Object.assign({}, srv.words); if (body.words && body.words.length) srv.words[body.id] = body.words; else delete srv.words[body.id];
    srv.rev++; srv.history = srv.history.concat([{id: body.id, wrong: body.wrong}]); }
  if (path === 'checked'){ srv.checked_at = '2026-12-12T10:00:00-06:00'; srv.check_op = body.op; srv.rev++;
    srv.history = srv.history.concat([{checked: true, wrong: srv.wrong}]); }
  const m = body ? mode : 'ok';
  if (body) mode = 'ok';
  if (m === 'lost') throw new TypeError('the reply was lost');
  const text = m === 'badjson' ? '{"wro' : JSON.stringify(srv);
  return {ok: true, status: 200, json: async () => JSON.parse(text)};
};
const settle = async () => { for (let k = 0; k < 50; k++) await new Promise(r => setTimeout(r, 0)); };
const tap = i => rows[i].ls.click[0]();
(async () => {
  vm.runInThisContext(js);
  await settle();
  const out = {};
  if (scenario === 'badjson'){
    mode = 'badjson'; tap(0); tap(1); await settle();
    out.stale = by['#status'].textContent.startsWith('This page has changed');
    out.unsaved = rows[0].s.has('unsaved');
    on.visibilitychange.forEach(f => f()); await settle();
    const a = sent.filter(x => x.path === 'mark' && x.body.id === ids[0]).map(x => x.body);
    out.sameSeq = a.length === 2 && typeof a[0].seq === 'number' && a[0].seq === a[1].seq && a[0].load === a[1].load;
    out.saved = JSON.stringify(srv.wrong) === JSON.stringify([ids[0], ids[1]]) && !rows.some(r => r.s.has('unsaved'));
  }
  if (scenario === 'lostcheck'){
    mode = 'lost'; by['#done'].ls.click[0](); await settle();
    out.status = by['#status'].textContent; out.cls = by['#status'].className;
  }
  if (scenario === 'flagword'){
    const ev = () => ({stopped: false, stopPropagation(){ this.stopped = true; }}), eq = (a, b) => JSON.stringify(a) === JSON.stringify(b);
    const fb = rows[0].q['.flag'], e1 = ev();
    fb.ls.click[0](e1); await settle();
    out.flag = e1.stopped && eq(srv.flagged, [ids[0]]) && srv.wrong.length === 0 && rows[0].s.has('flagged') && !rows[0].s.has('wrong');
    const sp = rows[1].q['.own'].children, e2 = ev();
    sp[1].ls.click[0](e2); await settle();
    out.word = e2.stopped && eq(srv.words, {[ids[1]]: [1]}) && eq(srv.wrong, [ids[1]]) && rows[1].s.has('wrong')
      && sp[1].s.has('bad') && !sp[0].s.has('bad');
    sp[1].ls.click[0](ev()); await settle();
    const still = eq(srv.wrong, [ids[1]]) && eq(srv.words, {}) && rows[1].s.has('wrong') && !sp[1].s.has('bad');
    sp[2].ls.click[0](ev()); await settle();
    tap(1); await settle();   // the row tap clears the row and its words
    out.unword = still && srv.wrong.length === 0 && eq(srv.words, {}) && !rows[1].s.has('wrong') && !sp[2].s.has('bad');
    sp[0].ls.click[0](ev()); await settle();
    by['#done'].ls.click[0](); await settle();
    const c = sent.filter(x => x.path === 'checked').pop();
    out.check = !!c && eq(c.body.flagged, [ids[0]]) && eq(c.body.words, {[ids[1]]: [0]}) && by['#status'].className === 'yes';
    const n = sent.length, kd = {key: 'Enter', repeat: false, preventDefault(){}};
    rows[2].ls.keydown[0]({...kd, target: rows[2].q['.flag']}); await settle();
    const none = sent.length === n && !rows[2].s.has('wrong');
    rows[2].ls.keydown[0]({...kd, target: rows[2]}); await settle();   // the control: a key on the row itself is a tap
    out.key = none && rows[2].s.has('wrong');
  }
  if (scenario === 'keys'){
    // a key as the browser sends it: to the focused element, then up through its row, then the document
    const key = (target, k) => { let pd = false;
      const ev = {key: k, target, repeat: false, metaKey: false, ctrlKey: false, altKey: false,
                  get defaultPrevented(){ return pd; }, preventDefault(){ pd = true; }, stopPropagation(){}};
      [...new Set([target, target.row].filter(Boolean))].forEach(el => (el.ls.keydown || []).forEach(f => f(ev)));
      (on.keydown || []).forEach(f => f(ev)); };
    const eq = (a, b) => JSON.stringify(a) === JSON.stringify(b), body = mk();
    key(body, 'ArrowDown'); const first = document.activeElement === rows[0];
    key(rows[0], 'ArrowDown'); const second = document.activeElement === rows[1];
    key(rows[1], 'j'); const third = document.activeElement === rows[2];
    key(rows[2], 'k'); key(rows[1], 'ArrowUp');
    out.down = first && second && third && document.activeElement === rows[0];
    key(rows[0], 'ArrowDown'); await settle();
    key(rows[1], ' '); await settle();
    out.space = eq(srv.wrong, [ids[1]]) && rows[1].s.has('wrong') && sent.filter(x => x.path === 'mark').length === 1;
    key(rows[1], 'f'); await settle();
    out.flag = eq(srv.flagged, [ids[1]]) && eq(srv.wrong, [ids[1]]) && rows[1].s.has('flagged');
    const inp = Object.assign(mk(), {tag: 'input'}), n = sent.length, at = document.activeElement;
    ['ArrowDown', 'j', ' ', 'Enter', 'f'].forEach(k => key(inp, k)); await settle();
    out.input = sent.length === n && document.activeElement === at && eq(srv.flagged, [ids[1]]);
  }
  console.log(JSON.stringify(out));
})();
"""


def _js(scenario: str, ids: list[str]) -> dict:
    """Run the page's script under node on a fresh page of `ids`; the scenario's findings."""
    import shutil
    if not shutil.which("node"):
        raise RuntimeError("node not found; the page's script was not run")
    st = {"page": 98, "rows": ids, "sig": sig(ids), "rev": 0, "wrong": [], "checked_at": None, "history": []}
    with tempfile.TemporaryDirectory() as td:
        (Path(td) / "h.js").write_text(_HARNESS, encoding="utf-8")
        (Path(td) / "in.json").write_text(json.dumps({"js": JS, "state": st, "ids": ids, "scenario": scenario}), encoding="utf-8")
        r = subprocess.run(["node", str(Path(td) / "h.js"), str(Path(td) / "in.json")], capture_output=True, text=True, timeout=60)
    if r.returncode:
        raise RuntimeError(r.stderr.strip()[-400:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def review2_cases(ok):
    """Codex's second review of 2026-12-12 (docs/jst/audit/code-review-codex-2026-12-12-quickcheck2.md)."""
    def case(name, fn):
        try:
            r = fn()
        except Exception as e:
            print(f"     {name}: raised {type(e).__name__}: {e}")
            return ok(name, False)
        ok(name, bool(r))

    A, B, C = (f"t1-p0021-L-0{k}" for k in range(3))
    L = 1765500000000
    ent = lambda i: {"id": i, "label": i, "text": "x", "crop": None, "bin": "noise", "before": [], "after": []}
    q = {"page": 98, "index": 1, "of": 1, "title": "t", "made_from": "test", "rows": [A, B, C], "entries": [ent(A), ent(B), ent(C)]}
    procs = []
    with tempfile.TemporaryDirectory() as tdn:
        td = Path(tdn)
        try:
            p, port = _server(td, q, name="quick-check-p91.json"); procs.append(p)
            sg = (_http(port, "/state")[1] or {}).get("sig")
            m = lambda i, w, load, seq: _http(port, "/mark", {"id": i, "wrong": w, "sig": sg, "load": load, "seq": seq})
            hist = lambda: len(_http(port, "/state")[1]["history"])
            # 1: a late write is older than the last applied for its row, and changes nothing
            m(A, True, L, 1); m(A, False, L, 2); n = hist()
            late = m(A, True, L, 1)
            case("1: a late flag after a newer clear is acknowledged and not applied",
                 lambda: late[0] == 200 and _http(port, "/state")[1]["wrong"] == [] and hist() == n)
            m(B, True, L, 5); late = m(B, False, L, 4)
            case("1: a late clear after a newer flag is acknowledged and not applied",
                 lambda: late[0] == 200 and _http(port, "/state")[1]["wrong"] == [B])
            case("1: a fresh load's first tap outranks an older load's later one",
                 lambda: m(B, False, L + 1, 1)[0] == 200 and _http(port, "/state")[1]["wrong"] == [])
            m(A, True, L + 1, 2); n = hist()
            case("1: a retry of an applied write (same load and seq) adds nothing",
                 lambda: m(A, True, L + 1, 2)[0] == 200 and hist() == n and _http(port, "/state")[1]["wrong"] == [A])
            case("1: a mark without load and seq (a page from before) is told to reload",
                 lambda: _http(port, "/mark", {"id": A, "wrong": False, "sig": sg})[0] == 409
                 and _http(port, "/state")[1]["wrong"] == [A])
            # 2: a mark that changes nothing leaves no history and keeps the check unchallenged
            done = _http(port, "/checked", {"sig": sg, "wrong": [A], "op": "op-1"})
            n = hist()
            r1, r2 = m(C, False, L + 1, 3), m(A, True, L + 1, 4)
            case("2: no-op marks are acknowledged without a history entry",
                 lambda: done[0] == r1[0] == r2[0] == 200 and hist() == n and _http(port, "/state")[1]["checked_at"])
            case("2: ... and a no-op still counts as the row's newest write",
                 lambda: m(A, False, L + 1, 3)[0] == 200 and _http(port, "/state")[1]["wrong"] == [A])
            # 5: the check's operation id is read back
            case("5: /state carries the last check's operation id", lambda: _http(port, "/state")[1].get("check_op") == "op-1")
            case("5: a check without an operation id (a page from before) is told to reload",
                 lambda: _http(port, "/checked", {"sig": sg, "wrong": [A]})[0] == 409)
        finally:
            for p in procs:
                p.terminate(); p.wait()

        # 4: the signature cannot be forged by an id holding the separator; the row list decides
        case("4: rows that join to the same text have different signatures", lambda: sig(["a\nb"]) != sig(["a", "b"]))
        store = td / "quick-check-p90.json"
        store.write_text(json.dumps({"page": 90, "rows": ["a\nb"], "sig": sig(["a", "b"]), "wrong": [],
                                     "checked_at": "2026-12-12T10:00:00-06:00", "history": []}))
        case("4: a check whose stored rows are not the page's is dropped, whatever its signature",
             lambda: load(store, 90, ["a", "b"])["checked_at"] is None)
        old = hashlib.sha256("\n".join([A, B]).encode()).hexdigest()
        store.write_text(json.dumps({"page": 90, "rows": [A, B], "sig": old, "rev": 3, "wrong": [B],
                                     "checked_at": "2026-12-12T10:00:00-06:00", "history": [{"checked": True, "wrong": [B]}]}))
        case("4: a file signed the old way, same rows, keeps its check and marks",
             lambda: load(store, 90, [A, B])["checked_at"] and load(store, 90, [A, B])["wrong"] == [B])

    # 3 and 5, the page's side
    case("3: an unreadable success reply is not taken for a changed page", lambda: not _js("badjson", [A, B, C])["stale"])
    case("3: ... the write stays pending, is resent with the same load and seq, and saves",
         lambda: (lambda o: o["unsaved"] and o["sameSeq"] and o["saved"])(_js("badjson", [A, B, C])))
    case("5: a check whose reply was lost shows as checked once /state has its operation id",
         lambda: (lambda o: o["cls"] == "yes" and o["status"].startswith("Checked"))(_js("lostcheck", [A, B, C])))


def flag_word_cases(ok):
    """A row flagged to look at again, and words marked wrong (John, 12-14)."""
    def case(name, fn):
        try:
            r = fn()
        except Exception as e:
            print(f"     {name}: raised {type(e).__name__}: {e}")
            return ok(name, False)
        ok(name, bool(r))

    A, B, C = (f"t1-p0022-L-0{k}" for k in range(3))
    L = 1765600000000
    ent = lambda i, **k: {"id": i, "label": i, "text": "una duo tres", "crop": None, "bin": "noise", "before": [], "after": [], **k}
    q = {"page": 98, "index": 1, "of": 1, "title": "t", "made_from": "test", "rows": [A, B, C],
         "entries": [ent(A), ent(B, after=[ent(C + "x")]), ent(C)]}
    procs, seq = [], iter(range(1, 1000))
    with tempfile.TemporaryDirectory() as tdn:
        td = Path(tdn)
        try:
            name = "quick-check-p89.json"
            p, port = _server(td, q, name=name); procs.append(p)
            sg = (_http(port, "/state")[1] or {}).get("sig")
            m = lambda i, w, f, ws, **k: _http(port, "/mark", {"id": i, "wrong": w, "flag": f, "words": ws, "sig": sg,
                                                                "load": L, "seq": next(seq), **k})
            st = lambda: _http(port, "/state")[1]
            r = m(A, False, True, [])
            case("flag/word: a flag saves, and does not mark the row wrong",
                 lambda: r[0] == 200 and st()["flagged"] == [A] and st()["wrong"] == [])
            r = m(B, True, False, [2, 0])
            case("flag/word: a word mark saves, its row wrong, the words in order",
                 lambda: r[0] == 200 and st()["words"] == {B: [0, 2]} and st()["wrong"] == [B])
            p.terminate(); p.wait()
            p, port = _server(td, q, name=name); procs.append(p)
            case("flag/word: flag and word marks read back by a new server",
                 lambda: st()["flagged"] == [A] and st()["words"] == {B: [0, 2]} and st()["wrong"] == [B])
            case("flag/word: ... and stored in the rulings file",
                 lambda: (lambda d: d["flagged"] == [A] and d["words"] == {B: [0, 2]})(json.loads((td / name).read_text())))
            # the row's whole intent: clearing the row clears its words; a row's words without the row wrong refused
            case("flag/word: words on a row not marked wrong refused",
                 lambda: m(C, False, False, [1])[0] == 400 and st()["words"] == {B: [0, 2]})
            case("flag/word: unmarking the last word leaves the row wrong",
                 lambda: m(B, True, False, [])[0] == 200 and st()["words"] == {} and st()["wrong"] == [B])
            m(B, True, False, [1])
            case("flag/word: a mark without flag and words (a page from before) clearing the row clears its words",
                 lambda: _http(port, "/mark", {"id": B, "wrong": False, "sig": sg, "load": L, "seq": next(seq)})[0] == 200
                 and st()["words"] == {} and st()["wrong"] == [] and st()["flagged"] == [A])
            # bad input
            case("flag/word: a flag on a line not a row refused",
                 lambda: m(C + "x", False, True, [])[0] == 400 and m("t1-p0022-L-09", False, True, [])[0] == 400 and st()["flagged"] == [A])
            for bad in ([3], [-1], [True], ["1"], [1.0], [1, 1], 1, None):
                case(f"flag/word: word indices {bad!r} refused", lambda: m(C, True, False, bad)[0] == 400 and st()["words"] == {})
            case("flag/word: a flag that is not true/false refused", lambda: m(C, False, 1, [])[0] == 400 and st()["flagged"] == [A])
            # a check sees flags and words; a change after it unsettles it
            n0 = len(st()["history"])
            m(A, False, True, [])
            case("flag/word: a flag write that changes nothing adds no history", lambda: len(st()["history"]) == n0)
            m(C, True, False, [1])
            s = st()
            case("flag/word: a check from a page showing other flags refused",
                 lambda: _http(port, "/checked", {"sig": sg, "wrong": s["wrong"], "flagged": [], "words": s["words"], "op": "o1"})[0] == 409)
            case("flag/word: a check from a page showing other words refused",
                 lambda: _http(port, "/checked", {"sig": sg, "wrong": s["wrong"], "flagged": s["flagged"], "words": {C: [2]}, "op": "o2"})[0] == 409)
            case("flag/word: a check with words of a bad shape refused",
                 lambda: _http(port, "/checked", {"sig": sg, "wrong": s["wrong"], "flagged": s["flagged"], "words": [1], "op": "o3"})[0] == 400)
            done = _http(port, "/checked", {"sig": sg, "wrong": s["wrong"], "flagged": s["flagged"], "words": s["words"], "op": "o4"})
            fd = lambda: findings(json.loads((td / name).read_text()))
            case("flag/word: a checked page's findings carry the flags and words",
                 lambda: done[0] == 200 and fd() == {"verdicts": {A: "right", B: "right", C: "wrong"}, "flagged": [A], "words": {C: [1]}})
            m(A, False, False, [])
            case("flag/word: a flag changed after the check unsettles it",
                 lambda: verdicts(json.loads((td / name).read_text())) is None and fd() is None)
            s = st()
            _http(port, "/checked", {"sig": sg, "wrong": s["wrong"], "flagged": s["flagged"], "words": s["words"], "op": "o5"})
            m(C, True, False, [0, 1])
            case("flag/word: a word changed after the check unsettles it", lambda: fd() is None)
        finally:
            for p in procs:
                p.terminate(); p.wait()

        # an old rulings file, with no flags or words, loads and behaves as before
        old = {"page": 88, "rows": [A, B, C], "sig": sig([A, B, C]), "rev": 4, "wrong": [B],
               "checked_at": "2026-12-13T10:00:00-06:00", "check_op": "op-x", "seqs": {B: [L, 3]},
               "history": [{"at": "2026-12-13T09:59:00-06:00", "id": B, "wrong": True},
                           {"at": "2026-12-13T10:00:00-06:00", "checked": True, "wrong": [B], "op": "op-x"}]}
        store = td / "quick-check-p88.json"
        store.write_text(json.dumps(old))
        raw = store.read_bytes()
        st0 = load(store, 88, [A, B, C])
        case("flag/word: an old file loads as before, with no flags or words",
             lambda: all(st0[k] == old[k] for k in old) and st0["flagged"] == [] and st0["words"] == {}
             and verdicts(st0) == verdicts(old) == {A: "right", B: "wrong", C: "right"} and store.read_bytes() == raw)
        case("flag/word: an old file's findings: its verdicts, nothing flagged",
             lambda: findings(old) == {"verdicts": verdicts(old), "flagged": [], "words": {}})
        case("flag/word: an old-shape check still records against an old file",
             lambda: checked(store, 88, [A, B, C], sig([A, B, C]), [B], "op-y")["checked_at"])

    # the page's side
    try:
        o = _js("flagword", [A, B, C])
    except Exception as e:
        print(f"     flag/word page: raised {type(e).__name__}: {e}")
        o = {}
    case("flag/word page: the flag button saves a flag, does not mark the row, stops the tap", lambda: o["flag"])
    case("flag/word page: a word tap saves the word, marks the row wrong, stops the tap", lambda: o["word"])
    case("flag/word page: unmarking the word leaves the row wrong; a row tap then clears it", lambda: o["unword"])
    case("flag/word page: the check sends the flags and words", lambda: o["check"])
    case("flag/word page: a key on the flag button is not a row tap", lambda: o["key"])


def key_cases(ok):
    """Keys on a computer: arrows or j/k move between rows, Space or Enter marks wrong, F flags."""
    A, B, C = (f"t1-p0023-L-0{k}" for k in range(3))
    try:
        o = _js("keys", [A, B, C])
    except Exception as e:
        print(f"     keys page: raised {type(e).__name__}: {e}")
        o = {}
    for name, k in (("keys: ArrowDown (and j, k, ArrowUp) move the focus from row to row", "down"),
                    ("keys: Space on the focused row saves it WRONG", "space"),
                    ("keys: F on the focused row saves a flag", "flag"),
                    ("keys: a key while focus is in an input does nothing", "input")):
        ok(name, bool(o.get(k)))


def doubt_cases(ok):
    """A reader's doubt (word_x.py `doubt`): the word drawn red, its ink boxed."""
    e = {"id": "t1-p0024-L-00", "text": "una duo tres", "crop": [100, 20], "wx": [[0, .3], [.35, .6], [.65, 1]], "doubt": [1]}
    h = part_html(e, own=True)
    spans = re.findall(r"<span[^>]*>[^<]*</span>", h)
    ok("doubt: the doubted word, and only it, is drawn as a doubt",
       len(spans) == 3 and [' class="dw"' in s for s in spans] == [False, True, False])
    ok("doubt: a row with no doubt draws nothing extra", "dw" not in part_html({**e, "doubt": []}, own=True))
    ok("doubt: a line with no ink places still shows the doubted word",
       re.search(r'<span class="dw">duo</span>', part_html({**e, "wx": None}, own=True)) is not None)


def selftest():
    fails = []
    def ok(name, cond):
        print(("ok   " if cond else "FAIL ") + name)
        if not cond:
            fails.append(name)
    # the failing case first: a name the ledger would read must be refused
    for bad in ("vn-adj-p35-quick-check.json", "probe-p35.json", "vn-dropped-lines-qc.json", "spot-vn-wrong-qc.json"):
        try:
            check_name(Path(bad)); ok(f"refuses {bad}", False)
        except ValueError:
            ok(f"refuses {bad}", True)
    try:
        check_name(Path("quick-check-p35.json")); ok("takes quick-check-p35.json", True)
    except ValueError:
        ok("takes quick-check-p35.json", False)
    ok("the ledger's globs were read", len(ledger_globs()) >= 4)

    with tempfile.TemporaryDirectory() as td:
        store, rows = Path(td) / "quick-check-p99.json", ["t1-p0010-L-00", "t1-p0010-L-01", "t1-p0010-L-02"]
        S, tap = sig(rows), iter(range(1, 100))
        st = mark(store, 99, rows, rows[1], True, S, (1, next(tap)))
        disk = json.loads(store.read_text())
        ok("a tap saves at once", disk["wrong"] == [rows[1]] and disk["page"] == 99 and disk["rows"] == rows)
        ok("not checked before the button", disk["checked_at"] is None and verdicts(disk) is None)
        mark(store, 99, rows, rows[1], False, S, (1, next(tap)))
        ok("a second tap clears it", json.loads(store.read_text())["wrong"] == [])
        mark(store, 99, rows, rows[2], True, S, (1, next(tap))); mark(store, 99, rows, rows[0], True, S, (1, next(tap)))
        ok("marks kept in page order", json.loads(store.read_text())["wrong"] == [rows[0], rows[2]])
        st = checked(store, 99, rows, S, [rows[0], rows[2]], "op-a")
        disk = json.loads(store.read_text())
        ok("checked records the time", bool(disk["checked_at"]) and datetime.datetime.fromisoformat(disk["checked_at"]))
        ok("unmarked rows count as right",
           verdicts(disk) == {rows[0]: "wrong", rows[1]: "right", rows[2]: "wrong"})
        first = disk["checked_at"]
        disk["checked_at"] = "2000-01-01T00:00:00+00:00"; store.write_text(json.dumps(disk))   # an old save
        mark(store, 99, rows, rows[0], False, S, (1, next(tap)))
        checked(store, 99, rows, S, [rows[2]], "op-b")
        disk = json.loads(store.read_text())
        ok("a later save replaces an earlier", disk["checked_at"] >= first and disk["wrong"] == [rows[2]]
           and verdicts(disk)[rows[0]] == "right"
           and [h["wrong"] for h in disk["history"] if h.get("checked")] == [[rows[0], rows[2]], [rows[2]]])
        mark(store, 99, rows, rows[2], False, S, (1, next(tap)))   # a mark changed after the check
        disk = json.loads(store.read_text())
        ok("a mark changed after the check unsettles it (Codex 12-12 re-check)", verdicts(disk) is None)
        checked(store, 99, rows, S, [], "op-c")
        ok("pressing again settles it", verdicts(json.loads(store.read_text())) == {i: "right" for i in rows})
        try:
            mark(store, 99, rows, "t1-p0010-L-09", True, S, (1, next(tap))); ok("a line not on the page is refused", False)
        except ValueError:
            ok("a line not on the page is refused", True)
        ok("no temp file left", not list(Path(td).glob("*.tmp")))

    review_cases(ok)
    review2_cases(ok)
    flag_word_cases(ok)
    key_cases(ok)
    doubt_cases(ok)

    ok("label", label("t1-p0147-L-32") == "t1 p. 147 L line 33" and label("t1-p0006-L-00+h0") == "t1 p. 6 L line 1 +h0")
    ok("print form: æ, guillemets",
       print_form("quae «dicit» haec", {"ocr": [["quæ", None], ["«dicit»", None], ["hæc", None]]}) == "quæ « dicit » hæc")
    ok("print form: Reiser's plain ae kept", print_form("praeter", {"ocr": [["praeter", None]]}) == "praeter")
    ok("break into the line after", break_side("divisio termini subiectum", "divisio termini sub-") == ["after"])
    ok("break into the line before", break_side("vel in maius ex-", "s iectum vel in maius ex-") == ["before"])
    sp = split_pages(list(range(946)), 100)
    ok("pages: each id once, about 100 a page",
       [x for p in sp for x in p] == list(range(946)) and len(sp) == 10 and {len(p) for p in sp} == {94, 95})
    print("selftest:", "FAILED " + ", ".join(fails) if fails else "all passed")
    return 1 if fails else 0


def main(argv=None):
    if argv is None and sys.argv[1:] == ["--selftest"] or argv == ["--selftest"]:
        return selftest()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--triage", default=str(S / "triage-1212/triage.tsv"))
    b.add_argument("--ids", help="the lines to queue, one id a line (or JSONL with \"id\"); default: triage's noise, break, punct-only")
    b.add_argument("--lines", default=str(S / "cmp-kraken/lines.jsonl"))
    b.add_argument("--cache", default=str(S / "john-q/pages"), help="page images, shared with line_review's queues")
    b.add_argument("--out-root", default=str(S / "john-q"))
    b.add_argument("--first", type=int, default=35, help="the first page's review number")
    b.add_argument("--per", type=int, default=100)
    b.add_argument("--status-file", help="line-status-form JSONL in place of line-status-<tome>.jsonl (footnote lines: note_gaps.py)")
    b.add_argument("--text", help="JSONL {id, text, bin}: the row's text and tag in place of line-status `ours` (headings, which VN keeps as titles)")
    s = sub.add_parser("serve")
    s.add_argument("--queue", required=True); s.add_argument("--rulings", required=True)
    s.add_argument("--port", type=int, default=8845)
    s.add_argument("--next-port", type=int, help="port of the next quick-check page, linked at the foot")
    a = ap.parse_args(argv)
    build(a) if a.cmd == "build" else serve(a)


if __name__ == "__main__":
    sys.exit(main())
