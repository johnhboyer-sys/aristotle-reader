"""Settle the flags on the printed lines Tesseract never read (find_unread.py, read_unread.py)
with a cold Opus read of each line.

    uv run -q --with pillow python -I docs/jst/sweeps/unread_adjudicate.py crops
    python3 -I docs/jst/sweeps/unread_adjudicate.py decide
    python3 -I docs/jst/sweeps/unread_adjudicate.py --selftest

crops: takes compare_vn_ocr.py's flags (cmp-kraken/flags.jsonl) that sit on an unread line
inside VN's parts (part-spans.json), writes them with the line's id to unread/flags.jsonl,
and cuts each such line, and the line after it when kraken's text ends in a hyphen, at the
column's width (line_review.ink_box) and at the height read_unread.py fitted ("rbox"), to
opus-read/unread/chunk-1/<id>.png.  Opus reads them with docs/jst/review/opus-read-brief.md
(chunk-50 -> unread/chunk-1).

decide: per flag, comparing words folded as adjudicate_vn.py folds them:
  spill     VN's side is over 8 words, or VN-only words on a column's last line: VN's text
            for lines nobody read in order (a page's end running into the next page's text),
            not a reading of this line; set aside
  note      Opus's line opens with a note number ("1)") or is the printer's signature
            ("6. — IO. A S. THOMA, Cursus Phil., I."): no body line
  split     kraken's word is the line-start or line-end piece of VN's whole word
  vn-wrong  Opus's line holds kraken's reading as whole words and not VN's, neither side
            marked unsure, and the flag is a substitution or a print-only run (VN lacks words
            the print has): two readers of the ink against VN
  vn-right  Opus's line holds VN's reading and not kraken's (kraken misread)
  john      headings kraken has and VN lacks; a word joined across the line end to a capital
            ("quaConfirmatur", where a printed line between is unread); anything else (VN-only words, which may stand on the next line; unsure; Opus with
            neither): a card
Writes unread/adj-{spill,note,split,vn-wrong,vn-right,john}.jsonl, and the vn-wrong ones to
docs/jst/rulings/machine-vn-wrong-8.jsonl for the ledger (whole words, as
machine-vn-wrong-2 has them), and prints the counts.
"""
import collections, glob, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "docs/jst/review"))
sys.path.insert(0, str(ROOT / "docs/jst/compare"))
S = ROOT / "sources/john-of-st-thomas-vetera-novis/scan"
W = S / "work"
U = W / "unread"
READ = W / "opus-read/unread"
SPILL = 8
BASIS = "machine: kraken and Opus against VN, on the lines Tesseract never read (not spot-checked)"


def fold_words(text):
    import compare_vn_ocr as C
    return [w for w in (C.fold(x) for x in text.split()) if w]


def holds(L, span):
    s = fold_words(span)
    return bool(s) and any(L[i:i + len(s)] == s for i in range(len(L) - len(s) + 1))


def body_pages():
    spans = json.load(open(W / "part-spans.json")).values()
    return lambda t, p: any(t == a and lo <= int(p) <= hi for a, lo, hi, _ in spans)


def crops():
    from PIL import Image
    import line_review as LR
    body = body_pages()
    lines = [json.loads(l) for l in open(W / "cmp-kraken/lines.jsonl", encoding="utf-8")]
    rbox = {r["id"]: r["rbox"] for r in map(json.loads, open(U / "read.jsonl", encoding="utf-8"))}
    unread = {(l["tome"], int(l["page"]), l["col"], tuple(l["lbox"])): l for l in lines
              if l.get("kind") == "unread" and body(l["tome"], l["page"])}
    order = collections.defaultdict(list)
    for l in lines:
        order[(l["tome"], int(l["page"]), l["col"])].append(l)
    nxt = {}
    for col in order.values():
        col.sort(key=lambda l: float(l["line"]))
        for a, b in zip(col, col[1:]):
            nxt[a["id"]] = b
    flags = []
    for f in map(json.loads, open(W / "cmp-kraken/flags.jsonl", encoding="utf-8")):
        l = unread.get((f["tome"], int(f["page"]), f["col"], tuple(f["lbox"])))
        if l:
            flags.append(dict(f, id=l["id"]))
    want = {}
    for f in flags:
        l = unread[(f["tome"], int(f["page"]), f["col"], tuple(f["lbox"]))]
        want[l["id"]] = l
        text = " ".join(w for w, _ in l["ocr"])
        n = nxt.get(l["id"])
        f["last"] = n is None       # the column's last line: what VN has past it is the next column's
        if text.rstrip().endswith("-") and n:
            want[n["id"]] = n
            f["next"] = n["id"]
    with open(U / "flags.jsonl", "w", encoding="utf-8") as fo:
        fo.write("".join(json.dumps(f, ensure_ascii=False) + "\n" for f in flags))
    cols = LR.column_edges(lines)
    pdfs = {f"t{m.group(1)}": p for p in S.glob("*.pdf") if (m := re.search(r"\]-(\d)-", p.name))}
    out = READ / "chunk-1"
    out.mkdir(parents=True, exist_ok=True)
    for i, l in sorted(want.items()):
        img = Image.open(LR.page_image(pdfs[l["tome"]], int(l["page"]), W / "john-q/pages"))
        b = list(l["lbox"])
        if i in rbox:       # the band read_unread.py fitted, not blla's tall box
            b[1], b[3] = rbox[i][1], rbox[i][3]
        e = {"tome": l["tome"], "page": int(l["page"]), "col": l["col"], "lbox": b,
             "base": " ".join(w for w, _ in l["vn"]) or "x", "vn": l["vn"]}
        img.crop(LR.ink_box(e, cols, img.width, img.height, 6)).save(out / f"{i}.png")
    print(f"{len(flags)} flags on {len({f['id'] for f in flags})} unread body lines; "
          f"{len(want)} crops -> {out}")


def decide_one(f, r, nxt):
    """f: the flag; r: Opus's read of its line; nxt: Opus's read of the next line or None."""
    if len(fold_words(f["vn"])) > SPILL or f["class"] == "vn-only" and f.get("last"):
        return "spill"
    if re.match(r"\W?[\d¹²³⁴⁵⁶⁷⁸⁹⁰]{1,2}\)", r["text"].strip()) or re.search(r"A\s*S\.\s*T[HR]OMA,?\s*Cursus", r["text"]):
        return "note"           # a footnote or the printer's signature: no body line
    text = r["text"].rstrip()
    if text.endswith("-") and nxt:
        if nxt["text"].lstrip()[:1].isupper():
            return "john"       # "qua-" + "Confirmatur": a printed line between is unread
        text = text[:-1] + nxt["text"].lstrip()
    L = fold_words(text)
    has_v, has_o = holds(L, f["vn"]), holds(L, f["ocr"])
    unsure = {w for x in r.get("unsure", []) for w in fold_words(x)}
    fv, fo, raw = "".join(fold_words(f["vn"])), "".join(fold_words(f["ocr"])), fold_words(r["text"])
    head = raw[:1] == [fo] and fv.endswith(fo)
    tail = r["text"].rstrip().endswith("-") and raw[-1:] == [fo] and fv.startswith(fo)
    if fo and fv != fo and (head or tail):
        return "split"
    if "**" in f["vn"] or "#" in f["vn"]:
        return "john"
    if unsure & set(fold_words(f["vn"]) + fold_words(f["ocr"])) or unsure and not (has_v or has_o):
        return "john"
    if f["class"] == "vn-only":
        return "john"
    if f["class"] == "ocr-only" and raw[:len(fold_words(f["ocr"]))] == fold_words(f["ocr"]):
        return "john"           # print-only words opening the line: the tail of a word VN has whole
                                # on the line above ("tio" of "operatio") cannot be told from an omission
    letters = [c for c in f["ocr"] if c.isalpha()]
    if f["class"] == "ocr-only" and letters and all(c.isupper() for c in letters):
        return "john"           # a heading: VN sets its headings apart, and the ledger does not edit them
    if re.search(r"[a-zæœ][A-Z]", f["ocr"]):
        return "john"           # a word joined across the line end to a capital ("quaConfirmatur"):
                                # a printed line between them is unread
    if has_o and not has_v:
        return "vn-wrong"
    if has_v and not has_o and f["class"] != "ocr-only":
        return "vn-right"
    return "john"


def require_reads(flags, opus):
    """Stop, before anything is written, if a flag has no Opus read or no flag exists."""
    gone = [f["id"] for f in flags if f["id"] not in opus]
    if gone:
        raise SystemExit(f"{len(gone)} flags have no Opus read, e.g. {', '.join(gone[:5])}")
    if not flags:
        raise SystemExit("nothing examined: no flags")


def decide():
    opus = {}
    for p in glob.glob(str(READ / "chunk-*.jsonl")):
        for l in open(p, encoding="utf-8"):
            if l.strip():
                r = json.loads(l); opus[r["id"]] = r
    flags = [json.loads(l) for l in open(U / "flags.jsonl", encoding="utf-8")]
    require_reads(flags, opus)
    bins = collections.defaultdict(list)
    for f in flags:
        r = opus[f["id"]]
        n = opus.get(f.get("next"))
        if not r["text"].strip():
            raise SystemExit(f"{f['id']}: Opus's read is empty")
        k = decide_one(f, r, n)
        line = r["text"].rstrip()
        if line.endswith("-") and n:     # the text the verdict rests on, so the ledger row can be checked
            line = line + " | " + n["text"].strip()
        bins[k].append(dict(f, opus=line, opus_unsure=r.get("unsure", [])))
    for k in ("spill", "note", "split", "vn-wrong", "vn-right", "john"):
        with open(U / f"adj-{k}.jsonl", "w", encoding="utf-8") as fo:
            fo.write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in bins[k]))
    with open(ROOT / "docs/jst/rulings/machine-vn-wrong-8.jsonl", "w", encoding="utf-8") as fo:
        for x in bins["vn-wrong"]:
            fo.write(json.dumps({"id": x["id"], "class": x["class"], "vn": x["vn"], "print": x["ocr"],
                                 "opus_line": x["opus"], "basis": BASIS,
                                 "verdict": "machine: kraken and Opus read the print otherwise"},
                                ensure_ascii=False) + "\n")
    examined = sum(len(v) for v in bins.values())
    print(f"examined {examined} flags of {len(flags)}")
    for k, v in sorted(bins.items()):
        print(f"{len(v):5}  {k}")
    if not examined:
        raise SystemExit("nothing examined")


def selftest():
    f = {"vn": "intrinsice,", "ocr": "intrinsece,", "class": "neither"}
    assert decide_one(f, {"text": "dicitur intrinsece, et"}, None) == "vn-wrong"
    assert decide_one(f, {"text": "dicitur intrinsice, et"}, None) == "vn-right"
    assert decide_one(f, {"text": "dicitur intrinsece, et", "unsure": ["intrinsece,"]}, None) == "john"
    assert decide_one(dict(f, vn=" ".join(["verbum"] * 9)), {"text": "x"}, None) == "spill"
    assert decide_one({"vn": "pro operatione.", "ocr": "", "class": "vn-only"}, {"text": "pro"}, None) == "john"
    # a hyphen at the line's end: the next line's read completes the word
    g = {"vn": "continua", "ocr": "comtinua", "class": "neither"}
    assert decide_one(g, {"text": "et com-"}, {"text": "tinua sunt"}) == "vn-wrong"
    assert decide_one({"vn": "permitti.", "ocr": "", "class": "vn-only", "last": True}, {"text": "x"}, None) == "spill"
    assert decide_one({"vn": "x", "ocr": "y", "class": "neither"}, {"text": "1) Lu: ex eo"}, None) == "note"
    assert decide_one({"vn": "", "ocr": "ET SUBICIBILI", "class": "ocr-only"}, {"text": "ET SUBICIBILI"}, None) == "john"
    assert decide_one({"vn": "qualitatum. Confirmatur", "ocr": "quaConfirmatur", "class": "ocr-nonword"},
                      {"text": "substantia qua-"}, {"text": "Confirmatur quia"}) == "john"
    # Grok's review of e5195a2f98: a capital opening the next line stops the join; a superscript
    # note number opens a footnote; print-only words opening the line may be a word's tail
    assert decide_one({"vn": "qualitatum. Confirmatur", "ocr": "qua-Confirmatur", "class": "ocr-nonword"},
                      {"text": "substantia qua-"}, {"text": "Confirmatur quia"}) == "john"
    assert decide_one({"vn": "subiiciatur", "ocr": "subiciatur", "class": "vn-nonword"},
                      {"text": "de substantia sub-"}, {"text": "Iciatur quod"}) == "john"
    assert decide_one({"vn": "subiiciatur", "ocr": "subiciatur", "class": "vn-nonword"},
                      {"text": "de substantia sub-"}, {"text": "iciatur quod"}) == "vn-wrong"
    assert decide_one({"vn": "x", "ocr": "y", "class": "neither"}, {"text": "¹) c. 14."}, None) == "note"
    assert decide_one({"vn": "", "ocr": "tio", "class": "ocr-only"}, {"text": "tio in omni creatura est"}, None) == "john"
    assert decide_one({"vn": "", "ocr": "ei", "class": "ocr-only"}, {"text": "tio in omni creatura est aliquid ei"}, None) == "vn-wrong"
    # a flag without an Opus read, or no flags at all, stops the run before any file is written
    for fl, op, word in (([{"id": "a"}, {"id": "b"}], {"a": {}}, "1 flags"), ([], {}, "nothing examined")):
        try:
            require_reads(fl, op)
            raise AssertionError("passed")
        except SystemExit as e:
            assert word in str(e), e
    require_reads([{"id": "a"}], {"a": {}})
    print("selftest ok")


if __name__ == "__main__":
    {"crops": crops, "decide": decide, "--selftest": selftest}[sys.argv[1]]()
