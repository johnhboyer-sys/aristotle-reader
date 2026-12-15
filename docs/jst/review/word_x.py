"""Put each word of a quick-check line under its ink: add "wx" to a queue's entries.

    python3 docs/jst/review/word_x.py QUEUE.json [...]

wx[k] = [left, right] of the line's k-th word, as fractions of the crop's width.
The word's ink comes from kraken's word boxes (cmp-kraken/lines.jsonl), matched to our
words by spelling; words kraken split or joined share its span by length; a word kraken
lacks takes the gap between its neighbours.  The crop box is ink_box's, as quick_check
builds it, so the fractions fall on the same pixels.  A line with no kraken record gets none.

doubt (a row's own line, tome 1): the indices of its words where kraken, Opus, or Calamari reads
the line otherwise; quick_check draws them in red and boxes their ink.

    uv run -q --with pillow python docs/jst/review/word_x.py --selftest
"""
import difflib, json, sys, unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import line_review as LR
import line_sort as LS
from PIL import Image

S = Path("sources/john-of-st-thomas-vetera-novis/scan/work")
SCAN = Path("sources/john-of-st-thomas-vetera-novis/scan")


def spread(words, x0, x1):
    """x0..x1 shared among words by their length (a space's worth between)."""
    n = [len(w) + 1 for w in words]
    tot, at, out = sum(n), x0, []
    for k in n:
        w = (x1 - x0) * k / tot
        out.append([at, at + w * (k - 1) / k if k > 1 else at + w])
        at += w
    return out


def word_x(text, rec):
    toks, ocr = text.split(), rec.get("ocr") or []
    if not toks or not ocr:
        return None
    xs = [None] * len(toks)
    sm = difflib.SequenceMatcher(None, [LS.key(t) for t in toks], [LS.key(w) for w, _ in ocr], autojunk=False)
    for tag, a0, a1, b0, b1 in sm.get_opcodes():
        if tag == "equal" or (tag == "replace" and a1 - a0 == b1 - b0):
            for k in range(a1 - a0):
                b = ocr[b0 + k][1]
                xs[a0 + k] = [b[0], b[2]]
        elif tag == "replace":
            xs[a0:a1] = spread(toks[a0:a1], ocr[b0][1][0], ocr[b1 - 1][1][2])
    k = 0
    while k < len(xs):   # runs kraken lacks: the gap between the neighbours' ink
        if xs[k] is None:
            j = k
            while j < len(xs) and xs[j] is None:
                j += 1
            lo = xs[k - 1][1] + 8 if k else rec["lbox"][0]
            hi = xs[j][0] - 8 if j < len(xs) else rec["lbox"][2]
            if hi - lo < 10 * (j - k):   # no room: squeeze in beside the neighbours
                lo, hi = min(lo, hi), max(lo, hi) + 10 * (j - k)
            xs[k:j] = spread(toks[k:j], lo, hi)
            k = j
        k += 1
    return xs


QUOTES = set("«»„“”‟\"‹›")
OPEN = set("«„“‹")


def _words(s, reader):
    """(word, index of our word it stands for).  A lone quotation mark joins its word (an opening mark
    the word after, a closing mark the word before): John 12-14, the space inside the marks is not a
    doubt.  A reader's leading or trailing number is the printed margin's line number, dropped."""
    toks = [unicodedata.normalize("NFC", w) for w in s.split()]
    out = []
    for k, w in enumerate(toks):
        if w and set(w) & QUOTES and not any(c.isalnum() for c in w):   # "»", "»,", "«"
            if w[-1] in OPEN and k + 1 < len(toks):
                toks[k + 1] = w + toks[k + 1]
                continue
            if out:
                out[-1] = (out[-1][0] + w, out[-1][1])
                continue
        out.append((w, k))
    if reader:
        while out and out[0][0].isdigit():
            out.pop(0)
        while out and out[-1][0].isdigit():
            out.pop()
    return out


def doubt(text, reads):
    """Our words (text split on whitespace) where any reader's line differs: whole words, exact after
    NFC, so punctuation, quotation marks, case, and æ/ae count; the space inside quotation marks and
    the margin's line numbers do not (_words).  A word a reader has and we lack marks our word before it
    (after it at the line's start).  A reading None or empty is no reading."""
    ours, out = _words(text, False), set()
    if not ours:
        return []
    for r in reads:
        if not r or not r.strip():
            continue
        theirs = [w for w, _ in _words(r, True)]
        for tag, a0, a1, b0, b1 in difflib.SequenceMatcher(None, [w for w, _ in ours], theirs, autojunk=False).get_opcodes():
            if tag != "equal":
                out.update(ours[k][1] for k in (range(a0, a1) if a1 > a0 else [max(min(a0 - 1, len(ours) - 1), 0)]))
    return sorted(out)


def readings(ids, status=S / "line-status-t1.jsonl", opus=S / "llm-read/t1/read.jsonl",
             miskeyed=S / "llm-read/t1/audit/miskeyed.json",
             cal=(S / "read-cal/t1.jsonl", S / "read-cal/t1-252.jsonl")):
    """{id: [kraken, Opus, Calamari]} for these ids, None where a reader has no line.  Kraken is
    line-status `print`; Opus by its record's id, a record touching a miskeyed id skipped."""
    def rows(path):
        with open(path, encoding="utf-8") as f:
            for l in f:
                if l.strip():
                    r = json.loads(l)
                    if r["id"] in ids:
                        yield r
    bad = {i for r in json.loads(Path(miskeyed).read_text(encoding="utf-8"))["rows"] for i in r["ids"]}
    kr = {r["id"]: r["print"] for r in rows(status)}
    op = {r["id"]: r["text"] for r in rows(opus) if not bad & set(r.get("ids") or [r["id"]])}
    ca = {r["id"]: r["text"] for p in cal for r in rows(p)}
    return {i: [kr.get(i), op.get(i), ca.get(i)] for i in ids}


def main(paths):
    want = set()
    qs = [(Path(p), json.loads(Path(p).read_text(encoding="utf-8"))) for p in paths]
    parts = lambda q: [p for e in q["entries"] for p in [e] + e.get("before", []) + e.get("after", [])]
    for _, q in qs:
        want |= {p["id"] for p in parts(q)}
    pages = {i[:8] for i in want}   # column edges come from every line on the page, as quick_check's
    recs, allr = {}, []
    with open(S / "cmp-kraken/lines.jsonl", encoding="utf-8") as f:
        for l in f:
            if l[8:16] in pages:
                r = json.loads(l)
                allr.append(r)
                if r["id"] in want:
                    recs[r["id"]] = r
    cols = LR.column_edges(allr)
    pdfs = {f"t{p.name.split(']-')[1][0]}": p for p in SCAN.glob("*.pdf") if "]-" in p.name}
    cache = S / "john-q/pages"   # quick_check's own
    rd = readings({e["id"] for _, q in qs for e in q["entries"] if e["id"].startswith("t1-")})
    for path, q in qs:
        nd = 0
        for e in q["entries"]:   # the row's own line only; tome 1 only
            if e["id"] in rd:
                e["doubt"] = doubt(e["text"], rd[e["id"]])
                nd += bool(e["doubt"])
            else:
                e.pop("doubt", None)
        n = 0
        for p in parts(q):
            rec, c = recs.get(p["id"]), p.get("crop")
            if not rec or not c:
                p.pop("wx", None)
                continue
            img = Image.open(LR.page_image(pdfs[rec["tome"]], rec["page"], cache))
            box = LR.ink_box({**rec, "base": p["text"]}, cols, img.width, img.height, 6)
            if [box[2] - box[0], box[3] - box[1]] != c:
                print(f"{p['id']}: crop {c} is not ink_box's {box}; not placed", file=sys.stderr)
                p.pop("wx", None); p.pop("doubt", None)
                continue
            xs = word_x(p["text"], rec)
            if xs is None:
                p.pop("wx", None)
                continue
            w = box[2] - box[0]
            p["wx"] = [[round(max(0, a - box[0]) / w, 4), round(min(w, b - box[0]) / w, 4)] for a, b in xs]
            n += 1
        path.write_text(json.dumps(q, ensure_ascii=False, indent=0), encoding="utf-8")
        print(f"{path}: {n} lines placed of {len(parts(q))}; {nd} rows with a reader's doubt")


def selftest():
    import tempfile
    fails = []
    def ok(name, cond):
        print(("ok   " if cond else "FAIL ") + name)
        if not cond:
            fails.append(name)
    ok("doubt: an equal line has none", doubt("versalis, quod est", ["versalis, quod est"]) == [])
    ok("doubt: a substituted word", doubt("a b c", ["a x c"]) == [1])
    ok("doubt: a reader's extra word marks our word before it", doubt("a b c", ["a b x c"]) == [1])
    ok("doubt: ... or after it at the line's start", doubt("a b c", ["x a b c"]) == [0])
    ok("doubt: a reader's missing word", doubt("a b c", ["a c"]) == [1])
    ok("doubt: punctuation only counts", doubt("a b, c", ["a b c"]) == [1])
    ok("doubt: a quotation mark only counts", doubt("est „unum in", ["est «unum in"]) == [1])
    ok("doubt: case and æ count", doubt("Sed quæ", ["sed quae"]) == [0, 1])
    ok("doubt: compared after NFC", doubt("café x", ["café x"]) == [])
    ok("doubt: a reader with no reading is skipped", doubt("a b c", [None, "", "a b c"]) == [])
    ok("doubt: readers' doubts join", doubt("a b c", ["x b c", None, "a b y"]) == [0, 2])
    with tempfile.TemporaryDirectory() as td:
        t = Path(td)
        (t / "st.jsonl").write_text('{"id": "t1-p0001-L-00", "print": "a b"}\n{"id": "t1-p0001-L-01", "print": "c"}\n')
        (t / "op.jsonl").write_text('{"id": "t1-p0001-L-00", "text": "a x", "ids": ["t1-p0001-L-00"]}\n'
                                    '{"id": "t1-p0001-L-01", "text": "z", "ids": ["t1-p0001-L-01", "t1-p0001-R-00"]}\n')
        (t / "mis.json").write_text('{"rows": [{"ids": ["t1-p0001-R-00"]}]}')
        (t / "c1.jsonl").write_text('{"id": "t1-p0001-L-00", "text": "a b"}\n')
        (t / "c2.jsonl").write_text('{"id": "t1-p0001-L-01", "text": "c"}\n')
        rd = readings({"t1-p0001-L-00", "t1-p0001-L-01"}, t / "st.jsonl", t / "op.jsonl", t / "mis.json", [t / "c1.jsonl", t / "c2.jsonl"])
        ok("readings: kraken, Opus, and both Calamari files, by id",
           rd.get("t1-p0001-L-00") == ["a b", "a x", "a b"])
        ok("readings: an Opus record touching a miskeyed id is skipped", rd.get("t1-p0001-L-01") == ["c", None, "c"])
    print("selftest:", "FAILED " + ", ".join(fails) if fails else "all passed")
    return 1 if fails else 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(selftest())
    main(sys.argv[1:])
