# Narrow re-check: docs/jst/review/quick_check.py (static read; findings only)

Do NOT edit files or load data under sources/. Your second review is below. Five items were fixed: (1) late writes: per-row (load, seq) applied only if newer, under the lock; (2) no-op marks: no history, check undisturbed; (3) unreadable success replies stay pending and retry; (4) signature over json.dumps(rows), check kept only if the stored row list equals the current one; (5) check op id, cleared when /state shows it. For each say fixed / not fixed with lines. Then report ONLY new defects by which (a) a row counts as right without John having pressed Checked after seeing it, or (b) a wrong mark John made is lost or reversed. Nothing else; no style.

## Your second review
## Earlier findings

1. **Partly fixed.** A rebuild from `[A, B]` to `[A, C]` now drops `checked_at` and keeps any mark on `A`. For signed saves, `load()` trusts the signature alone. Queue validation accepts any string ID, so an ID containing a newline can give two different row lists the same hash input. Compare the saved row list directly or hash an unambiguous encoding. Lines 71–85, 140–145, 469–473.

2. **Partly fixed.** Both writes reject a stale tab when the replacement server has a different row signature. The signature omits the page number and the rendered content, so a rebuilt queue with the same IDs can still accept a write from the old tab. Two servers sharing a rulings file can also each accept writes for their own queue because they compare against their local rows before taking the lock. Bind writes to the page and queue revision, and verify the active revision under the shared lock. Lines 71–73, 92–107, 115–137, 380, 405.

3. **Fixed within the agreed scope.** `POST /checked` with `text/plain` and `{}` returns 415. The server requires an exact write route, JSON content type, and the expected fields and types. Lines 482–491, 541–555.

4. **Fixed for the original reply-order bug.** The client overlays pending intent on saved marks, sends one mark request at a time, and ignores snapshots with older revisions. A timed-out request can still finish late, as described below. Lines 338–349, 359–385, 391–397.

5. **Partly fixed.** The button blocks while a tap is pending or failed, and the server compares the submitted marks with the saved marks under the lock. Resume can still miss the retry. If the page becomes visible while the request is busy and the refresh finishes before the request fails, nothing retries it when it later fails. A back/forward cache restore only refreshes. Retries also lack a stable request ID. Lines 96–100, 128–137, 346–349, 374–390, 402–416.

6. **Fixed.** The server derives allowed IDs from top-level entries, rejects duplicates and any mismatch with `q["rows"]`, and excludes break partners that lack their own top-level entry. Lines 119–120, 462–479, 502–508.

7. **Fixed.** The update opens the lock with `O_NOFOLLOW`, checks that it is a regular file, and uses a fresh, exclusively created temp file in the rulings directory. Lines 88–107.

8. **Fixed.** Queue validation requires integer counters and positive integer crop dimensions for both main rows and partners. Rendering also converts those values to integers and escapes both sets of Latin text. Lines 424–437, 445–446, 462–479.

## New defects

- **A timed-out mark can overwrite a later tap.** Tap `A` to flag it. Let the server receive the request but delay it before taking the write lock until after the browser times out. Tap `A` to retry, let the retry save, then tap `A` again to clear it. If the original request now takes the lock, it restores the flag. The revision increases at commit time, so the late write looks newer. Keep the same operation ID on retry and deduplicate it under the write lock. Lines 96–107, 115–125, 363–385, 391–397.
- **An interrupted success response can force a reload.** Tap `A`, then tap `B` while `A` is pending. If `A` saves and the browser receives the HTTP 200 headers but times out reading the JSON body, `call()` returns `{}`. `apply()` treats the missing signature as a queue change, and `pump()` removes `A` from the pending map and stops with `B` still queued. Treat an unreadable or invalid success response as an unacknowledged write and keep the pending intent. Lines 359–385.
- **The UI can say a check failed after reading it back from disk.** Press **Checked this page**, let the server commit it, and lose the reply before the browser receives the headers. The error handler sets “Not saved. Press again.” and refreshes. Even if `/state` returns the new check, `show()` gives the error note priority. Give the check a stable operation ID and clear the error when `/state` confirms that operation. Lines 135–137, 350–357, 387–390, 402–407.
- **Two taps that cancel out can create a false “a mark changed since” warning.** After checking the page, tap `A` to flag it and pause its response. Tap an unmarked `B` twice before `A` finishes. The pending map keeps only `B: false`. The server then records a mark event for clearing an already clear row. Even if the actual change to `A` is already accounted for by a check from another tab before `B` saves, the no-op on `B` still triggers the warning. Acknowledge unchanged marks without appending a mark event. Lines 121–125, 354–357, 374–382, 391–397.


## The file
```python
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
ID = re.compile(r"^(t\d)-p(\d{4})-([LRF])-(\d\d)(\+[a-z]\d+)?$")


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
    marks stand for rows still on the page.  `seqs`: each row's last applied (load, seq)."""
    have = json.loads(store.read_text(encoding="utf-8")) if store.exists() else {}
    same = have.get("page") == page and have.get("rows") == rows
    w = set(have.get("wrong", []))
    return {"page": page, "rows": rows, "sig": sig(rows), "rev": have.get("rev", 0), "wrong": [i for i in rows if i in w],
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


def mark(store, page, rows, sid, wrong: bool, sg: str, at) -> dict:
    """The row's intended state (not a toggle).  `at`: (load, seq), the page's load time and the
    tap's number; a write no newer than the last applied to the row (a retry, or a late one) is
    acknowledged and not applied.  A write that leaves the row as it was moves the row's (load, seq)
    on but adds no history, so it does not unsettle a check."""
    if sg != sig(rows):
        raise Stale(f"page {page} has other rows now; reload it")
    if sid not in rows:
        raise ValueError(f"{sid}: not a row of page {page}")
    def fn(st):
        last = st["seqs"].get(sid)
        if last is not None and tuple(at) <= tuple(last):
            return False
        st["seqs"][sid] = list(at)
        if (sid in st["wrong"]) == wrong:
            return
        w = set(st["wrong"]) - {sid} | ({sid} if wrong else set())
        st["wrong"] = [i for i in rows if i in w]
        st["history"].append({"at": now(), "id": sid, "wrong": wrong})
    return update(store, page, rows, fn)


def checked(store, page, rows, sg: str, wrong: list[str], op: str) -> dict:
    """`wrong`: the marks the page showed when John pressed the button; they must be the saved ones.
    `op`: the press's id, kept so a page whose reply was lost can read its check back."""
    if sg != sig(rows):
        raise Stale(f"page {page} has other rows now; reload it")
    def fn(st):
        if set(wrong) != set(st["wrong"]):
            raise Differs("the marks on the page are not the saved ones")
        st["checked_at"], st["check_op"] = now(), op
        st["history"].append({"at": st["checked_at"], "checked": True, "wrong": list(st["wrong"]), "op": op})
    return update(store, page, rows, fn)


def verdicts(st) -> dict | None:
    """Each row's verdict once the page is checked: marked rows wrong, every other row right."""
    if not st.get("checked_at"):
        return None
    w = set(st["wrong"])
    return {i: "wrong" if i in w else "right" for i in st["rows"]}


# ---------- building ----------

def label(lid: str) -> str:
    """t1-p0147-L-32 -> "t1 p. 147 L line 33"; a +u/+t/+h suffix shown as it is."""
    m = ID.match(lid)
    if not m:
        return lid
    return f"{m.group(1)} p. {int(m.group(2))} {m.group(3)} line {int(m.group(4)) + 1}{' ' + m.group(5) if m.group(5) else ''}"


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
        status[t] = [json.loads(l) for l in open(S / f"line-status-{t}.jsonl", encoding="utf-8")]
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
header{position:sticky;top:0;background:#1d1c1a;color:#f6f4ee;padding:.55rem 1rem;z-index:5;font-size:1rem}
header b{font-weight:600}
.do{margin:1rem;font-size:1.1rem}
footer .next{color:#6b675e}
main{max-width:1040px;margin:0 auto}
.row{background:#fff;border:1px solid #d9d4c7;border-left:6px solid #d9d4c7;border-radius:6px;margin:.8rem 1rem;
  padding:.6rem .9rem .7rem;cursor:pointer;touch-action:manipulation;-webkit-tap-highlight-color:transparent;
  user-select:none;-webkit-user-select:none;min-height:44px}
.row:focus-visible{outline:3px solid #0a5d8a}
.loc{font:12px ui-monospace,Menlo,monospace;color:#6b675e;letter-spacing:.06em;display:flex;gap:.6em;align-items:center;flex-wrap:wrap}
.tag{font:600 12px -apple-system,"Helvetica Neue",sans-serif;letter-spacing:.04em;padding:.1em .5em;border-radius:3px}
.pair{background:#e6f2f8;color:#0a5d8a}
.mark{display:none;background:#b3261e;color:#fff;margin-left:auto;font-size:14px;padding:.15em .7em}
img.ink{display:block;width:100%;height:auto;margin:.35rem 0 .2rem}
.la{font-family:Charter,"Iowan Old Style",Georgia,serif;font-size:1.9rem;line-height:1.35;overflow-wrap:anywhere}
.part{border-top:1px dashed #d9d4c7;margin-top:.5rem;padding-top:.3rem}
.part .loc{color:#8a857a}
.noink{color:#a33}
.row.wrong{background:#fdecea;border-color:#b3261e;border-left-color:#b3261e}
.row.wrong .mark{display:inline-block}
.row.wrong .la{color:#7a1b15}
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
@media (max-width:760px){.la{font-size:1.25rem}.row{margin:.6rem .4rem;padding:.5rem .6rem}.do{margin:.8rem .5rem}}
"""

JS = r"""
// The server holds the truth (state, with its revision `rev`).  A tap records the row's intended
// state in `want`, numbered (LOAD, seq); writes go one at a time, in tap order, each the row's whole
// intent; the server applies a write only if its number is newer than the row's last, so a retry
// (same number) or a late write changes nothing.  Replies older than the newest applied are ignored.
// A write that fails, or whose reply cannot be read, stays in `want`, shows on its row, and is sent
// again on a tap or when the page comes back into view.
const state = JSON.parse(document.getElementById('state').textContent);
const SIG = state.sig, LOAD = Date.now();
const $ = s => document.querySelector(s);
const want = new Map();
let busy = false, failed = false, stale = false, note = '', seq = 0, checkOp = null;
function when(iso){ const d = new Date(iso); return d.toLocaleString(undefined, {day:'numeric', month:'short', hour:'2-digit', minute:'2-digit'}); }
function shown(){ const w = new Set(state.wrong); want.forEach((v, id) => v.wrong ? w.add(id) : w.delete(id)); return w; }
function show(){
  const w = shown();
  document.querySelectorAll('.row').forEach(r => {
    r.classList.toggle('wrong', w.has(r.dataset.id)); r.setAttribute('aria-pressed', w.has(r.dataset.id));
    r.classList.toggle('unsaved', failed && want.has(r.dataset.id));
  });
  $('#nwrong').textContent = w.size;
  $('#done').disabled = stale || busy || failed || want.size > 0;
  const s = $('#status');
  if (stale){ s.className = 'not'; s.textContent = 'This page has changed. Reload it before you go on.'; return; }
  if (note){ s.className = 'not'; s.textContent = note; return; }
  if (!state.checked_at){ s.className = 'not'; s.textContent = 'Not checked yet'; return; }
  const h = state.history; let lastCheck = -1, lastMark = -1;
  h.forEach((e, k) => { if (e.checked) lastCheck = k; else lastMark = k; });
  s.className = lastMark > lastCheck ? 'not' : 'yes';
  s.textContent = 'Checked ' + when(state.checked_at) + (lastMark > lastCheck ? ' · a mark changed since' : '');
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
      apply(await call('mark', {id, wrong:w.wrong, sig:SIG, load:LOAD, seq:w.seq}));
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
document.querySelectorAll('.row').forEach(r => {
  const tap = () => {
    if (stale) return;
    const id = r.dataset.id;
    note = '';
    if (!(failed && want.has(id))) want.set(id, {wrong: !shown().has(id), seq: ++seq});   // a row not saved: a tap sends it again
    show(); pump();
  };
  r.addEventListener('click', tap);
  r.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); tap(); } });
});
$('#done').addEventListener('click', async () => {
  if (stale || busy || failed || want.size) return;
  busy = true; checkOp = LOAD + '-' + (++seq); show();
  try { apply(await call('checked', {sig:SIG, wrong:state.wrong, op:checkOp})); note = ''; }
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
show(); refresh();
"""


def esc(s):
    return LR.esc(s)


def part_html(e, cls=""):
    w = e.get("crop")
    img = (f'<img class="ink" src="crops/{esc(e["id"])}.png" alt="the printed line" loading="lazy" '
           f'width="{int(w[0])}" height="{int(w[1])}">' if w else '<div class="noink">no ink for this line</div>')
    return f'<div class="{cls}">{img}<div class="la" lang="la">{esc(e["text"]) or "∅"}</div></div>'


def row_html(e):
    pair = e.get("before") or e.get("after")
    parts = "".join(f'<div class="part"><div class="loc">{w} · {esc(p["label"])}</div>{part_html(p)}</div>'
                    for w, ps in (("line before", e.get("before", [])),) for p in ps)
    parts += part_html(e)
    parts += "".join(f'<div class="part"><div class="loc">{w} · {esc(p["label"])}</div>{part_html(p)}</div>'
                     for w, ps in (("line after", e.get("after", [])),) for p in ps)
    return (f'<div class="row" role="button" tabindex="0" aria-pressed="false" data-id="{esc(e["id"])}" id="{esc(e["id"])}">'
            f'<div class="loc"><span>{esc(e["label"])}</span>'
            f'{"<span class=\"tag pair\">read the pair</span>" if pair else ""}'
            f'<span class="err">not saved, tap again</span><span class="tag mark">WRONG</span></div>'
            f'{parts}</div>')


def page(q, st, next_url=None):
    nxt = f'<div class="next">{int(q["index"])} of {int(q["of"])}'
    nxt += f' · <a href="{esc(next_url)}">next page →</a></div>' if next_url else "</div>"
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{esc(q["title"])}</title><style>{CSS}</style></head><body>'
            f'<header><b>{esc(q["title"])}</b> · {len(q["entries"])} lines · <span id="nwrong">0</span> wrong</header>'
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
    """The exact JSON shape of each write, or ValueError; the shape a page from before sends, Stale."""
    keys = {"mark": {"id", "wrong", "sig", "load", "seq"}, "checked": {"wrong", "sig", "op"}}[what]
    num = lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 0
    if isinstance(b, dict) and set(b) == keys - {"load", "seq", "op"}:
        raise Stale("a page from before this server; reload it")
    if not isinstance(b, dict) or set(b) != keys or not isinstance(b["sig"], str):
        raise ValueError(f"/{what} takes exactly {sorted(keys)}")
    if what == "mark" and not (isinstance(b["id"], str) and isinstance(b["wrong"], bool) and num(b["load"]) and num(b["seq"])):
        raise ValueError("/mark: id is text, wrong is true or false, load and seq whole numbers")
    if what == "checked" and not (isinstance(b["wrong"], list) and all(isinstance(i, str) for i in b["wrong"])
                                  and isinstance(b["op"], str) and 0 < len(b["op"]) <= 100):
        raise ValueError("/checked: wrong is a list of ids, op is text")
    return b


def serve(a):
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
            self._send(200, page(q, load(store, pg, rows), nxt).encode(), "text/html; charset=utf-8")

        def do_POST(self):
            # only the page's own JSON writes: a type a form cannot send, so another origin needs a preflight (refused)
            if self.path not in ("/mark", "/checked"):
                return self._json(404, {"error": "no such route"})
            what = self.path[1:]
            if (self.headers.get("Content-Type") or "").split(";")[0].strip().lower() != "application/json":
                return self._json(415, {"error": "application/json only"})
            try:
                n = int(self.headers.get("Content-Length") or 0)
                if not 0 < n <= 65536:
                    raise ValueError("no body, or too long")
                b = body_of(what, json.loads(self.rfile.read(n).decode()))
                if what == "mark":
                    return self._json(200, mark(store, pg, rows, b["id"], b["wrong"], b["sig"], (b["load"], b["seq"])))
                return self._json(200, checked(store, pg, rows, b["sig"], b["wrong"], b["op"]))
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
  setAttribute(){}, addEventListener(t, f){ (e.ls[t] ||= []).push(f); }}; return e; }
const rows = ids.map(mk), by = {'#nwrong': mk(), '#done': mk(), '#status': mk()}, on = {};
global.document = {getElementById: () => ({textContent: JSON.stringify(state)}), querySelector: s => by[s],
  querySelectorAll: () => rows, visibilityState: 'visible', addEventListener(t, f){ (on[t] ||= []).push(f); }};
global.window = {addEventListener(){}};
global.AbortController = class { constructor(){ this.signal = {}; } abort(){} };
let srv = JSON.parse(JSON.stringify(state)), mode = 'ok';
const sent = [];
global.fetch = async (path, opt) => {
  const body = opt.method === 'POST' ? JSON.parse(opt.body) : undefined;
  sent.push({path, body});
  if (path === 'mark'){ const w = new Set(srv.wrong); body.wrong ? w.add(body.id) : w.delete(body.id);
    srv.wrong = ids.filter(i => w.has(i)); srv.rev++; srv.history = srv.history.concat([{id: body.id, wrong: body.wrong}]); }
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
        try:
            mark(store, 99, rows, "t1-p0010-L-09", True, S, (1, next(tap))); ok("a line not on the page is refused", False)
        except ValueError:
            ok("a line not on the page is refused", True)
        ok("no temp file left", not list(Path(td).glob("*.tmp")))

    review_cases(ok)
    review2_cases(ok)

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
    s = sub.add_parser("serve")
    s.add_argument("--queue", required=True); s.add_argument("--rulings", required=True)
    s.add_argument("--port", type=int, default=8845)
    s.add_argument("--next-port", type=int, help="port of the next quick-check page, linked at the foot")
    a = ap.parse_args(argv)
    build(a) if a.cmd == "build" else serve(a)


if __name__ == "__main__":
    sys.exit(main())
```
