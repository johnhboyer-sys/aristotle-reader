"""Our line text for some pdf pages of tome 1, one JSON object for each printed line, for the
type-fit work in bonitz-text to test against.

    KRAKEN_PYTHON docs/jst/overlay/ground_truth.py OUT.jsonl 82 103 115 ...   [--draw DIR]
    KRAKEN_PYTHON docs/jst/overlay/ground_truth.py --selftest

A row: page (pdf page), side (L or R), line (place in the column from the top, 1 first), kind
(body, heading, note; a line all in capitals is a heading), text (our text in the print's form: its line-end hyphen, æ and œ, Reiser's
spaced « »), box ([x0, y0, x1, y1] in pixels of the page image as pdfimages gives it), status, id
(our key for the line; its number counts boxes, so it can run ahead of `line`), and italic
([start, end) places in `text` of the words our text has in italic: VN's marks, not checked against
the ink).

status:
  agreed    our text, kraken's reading and Opus's are the same, letter for letter (spaces apart)
  john      John ruled the line (`ruling` names the file); its text is the one he ruled right
  neither   neither; `kraken` and `opus` hold their readings

Left out: running heads (not in a column), and a box that holds a gutter number and no text.
The boxes are Tesseract's line boxes.  One that runs past its column's edge (it took in a gutter
number or a speck) is cut back at the gap before the edge.
"""
from __future__ import annotations
import collections, datetime, glob, json, re, sys, unicodedata
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(Path(__file__).resolve().parent), str(ROOT / "docs/jst/review")]
import columns as C         # noqa: E402
import line_review as LR    # noqa: E402
import quick_check as QC    # noqa: E402

S = C.S
RULINGS = ROOT / "docs/jst/rulings"
nfc = lambda s: unicodedata.normalize("NFC", s)
letters = lambda s: "".join(nfc(s).split())
key = lambda w: "".join(c for c in w.lower().replace("æ", "ae").replace("œ", "oe") if c.isalpha())    # a note's number is not the word


def capitals(text: str) -> bool:
    """A line all in capitals is a heading (heading_check's rule): SOLVUNTUR ARGUMENTA., which VN keeps in its text."""
    return sum(c.isupper() for c in text) > 3 and not any(c.islower() for c in text)


def johns() -> dict:
    """{line id: (rulings file, the text he ruled right)}.  A page of adjudication cards: the lines he
    accepted with their text.  A quick-check page he pressed Checked on: its rows he marked neither wrong
    nor flagged, with the text the row showed."""
    out = {}
    for p in sorted(glob.glob(str(RULINGS / "vn-adj-*.json"))):
        for i, v in json.load(open(p, encoding="utf-8")).items():
            if isinstance(v, dict) and v.get("verdict") == "accept" and v.get("detail"):
                out[i] = (Path(p).name, v["detail"])
    for p in sorted(glob.glob(str(RULINGS / "quick-check-p*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        q = S / "john-q" / f"p{d['page']}-quick-check" / "queue.json"
        if not d.get("checked_at") or not q.exists():
            continue
        if q.stat().st_mtime > datetime.datetime.fromisoformat(d["checked_at"]).timestamp():     # he may not have seen this text
            print(f"{Path(p).name}: its queue changed after John checked the page; its rows are not counted as ruled", file=sys.stderr)
            continue
        shown = {e["id"]: e["text"] for e in json.load(open(q, encoding="utf-8"))["entries"]}
        for i in d["rows"]:
            if i not in d["wrong"] and i not in d.get("flagged", []) and i in shown:
                out[i] = (Path(p).name, shown[i])
    return out


def cut(ink: np.ndarray, box: list, lo: float, hi: float) -> list:
    """The box, cut back where it runs more than 5 pixels past its column's edges lo and hi: to the
    widest empty gap within 12 pixels outside the edge (3 inside, for a letter that overhangs)."""
    x0, y0, x1, y1 = box
    def gap(a: int, b: int):
        col = ink[y0:y1, max(0, a):b].sum(0)
        best, at = (0, None), None
        for n, v in enumerate(list(col) + [1]):
            if v == 0 and at is None:
                at = n
            elif v and at is not None:
                best, at = max(best, (n - at, (max(0, a) + at, max(0, a) + n))), None
        return best[1]
    any_ink = ink[y0:y1].any(0)
    if x0 < lo - 5 and (g := gap(round(lo) - 12, round(lo) + 4)) and g[1] < x1:
        x0 = g[1]
        while x0 < x1 - 1 and not any_ink[x0]:        # an indented line: on to its first letter
            x0 += 1
    if x1 > hi + 5 and (g := gap(round(hi) - 3, round(hi) + 13)) and g[0] > x0:
        x1 = g[0]
        while x1 > x0 + 1 and not any_ink[x1 - 1]:
            x1 -= 1
    return [int(x0), y0, int(x1), y1]


def spans(text: str, ours: str, styles) -> list:
    """[start, end) in `text` of each word our text has in italic; the words are matched by their letters."""
    if styles is None:
        return []
    a, words = [key(w) for w in ours.split()], list(re.finditer(r"\S+", text))
    if len(a) != len(styles):
        raise ValueError(f"{len(styles)} styles for {len(a)} words: {ours}")
    if not any("italic" in s or s == "both" for s in styles):
        return []
    import difflib
    out = []
    for m in difflib.SequenceMatcher(None, a, [key(w[0]) for w in words], autojunk=False).get_matching_blocks():
        out += [[words[m.b + k].start(), words[m.b + k].end()] for k in range(m.size) if styles[m.a + k] in ("italic", "both")]
    return out


def rows(pages: list[int]) -> tuple[list[dict], list[str]]:
    from PIL import Image
    recs = collections.defaultdict(list)
    for l in open(S / "cmp-kraken/lines.jsonl", encoding="utf-8"):
        r = json.loads(l)
        if r["tome"] == "t1" and r["page"] in pages:
            recs[r["page"]].append(r)
    want = lambda i: int(i[4:8]) in pages
    status = {r["id"]: r for l in open(S / "line-status-t1.jsonl", encoding="utf-8") if want((r := json.loads(l))["id"])}
    head = {r["id"]: r["text"] for l in open(S / "sweeps/headings/quick-text.jsonl", encoding="utf-8") if want((r := json.loads(l))["id"])}
    styles = {r["id"]: r["styles"] for l in open(C.OUT / "our-styles.jsonl", encoding="utf-8") if want((r := json.loads(l))["id"])}
    kinds = {r["id"]: r["kind"] for l in open(S / "read-ft2/t1.jsonl", encoding="utf-8") if want((r := json.loads(l))["id"])}
    john, opus = johns(), C.opus()
    pdf = next(p for p in QC.SCAN.glob("*.pdf") if re.search(r"\]-1-", p.name))
    out, left = [], []
    for page in pages:
        if not recs[page]:
            raise SystemExit(f"p. {page}: no lines")
        ink = np.asarray(Image.open(LR.page_image(pdf, page, S / "john-q/pages")).convert("L")) < 140
        by = {r["id"]: r for r in recs[page]}
        ents = [{"id": i, "tome": "t1", "page": page, "col": r["col"], "line": r["line"],
                 "base": QC.print_form(status[i]["ours"], r)} for i, r in by.items()]
        LR.number_notes(ents)
        left += [f"{r['id']}: column {r['col']}, not L or R" for r in recs[page] if r["col"] not in "LR"]
        for side in "LR":
            col = sorted((r for r in recs[page] if r["col"] == side), key=lambda r: r["line"])
            lo = C._line([(r["lbox"][0], r["lbox"][3]) for r in col])
            hi = C._line([(r["lbox"][2], r["lbox"][3]) for r in col])
            n = 0
            for r in col:
                i, s = r["id"], status[r["id"]]
                ours = head[i] if i in head else next(e["base"] for e in ents if e["id"] == i)
                text = nfc(C.joined(ours.strip()))
                if not text:
                    if any(c.isalpha() for c in s["print"]):
                        raise SystemExit(f"{i}: the print has {s['print']!r} and we have no text")
                    left.append(f"{i}: {s['print']!r}")      # a gutter number alone, or nothing
                    continue
                n += 1
                y = r["lbox"][3]
                row = {"page": page, "side": side, "line": n, "kind": "heading" if i in head or capitals(text) else {"body": "body", "note": "note"}[kinds[i]],
                       "text": text, "box": cut(ink, r["lbox"], lo[0] * y + lo[1], hi[0] * y + hi[1]), "id": i}
                if it := spans(text, s["ours"], styles.get(i)):
                    row["italic"] = it
                # kraken's own reading: `print` is his where John ruled, and another reader's where the line was read again
                kraken = s["print"] if s["src"] == "kraken" else " ".join(w for w, _ in r["ocr"]) if s["src"] == "john" else ""
                if i in john:
                    if letters(john[i][1]) != letters(text):
                        raise SystemExit(f"{i}: John ruled {john[i][1]!r}; our text is {text!r}")
                    row |= {"status": "john", "ruling": john[i][0]}
                elif letters(text) == letters(kraken) == letters(opus.get(i, "")):
                    row["status"] = "agreed"
                else:
                    row |= {"status": "neither", "kraken": nfc(kraken), "opus": nfc(opus.get(i, ""))}
                out.append(row)
    return out, left


def pages_of(args: list[str]) -> list[int]:
    pages = [int(p) for p in args]
    if len(set(pages)) != len(pages):
        raise SystemExit(f"a page is given twice: {args}")
    return pages


def selftest() -> None:
    ink = np.zeros((10, 60), bool)
    ink[:, 2:6] = ink[:, 14:50] = True        # a gutter number, then the line; its edge is at 14
    assert cut(ink, [2, 0, 50, 10], 14, 50) == [14, 0, 50, 10], cut(ink, [2, 0, 50, 10], 14, 50)
    assert cut(ink, [12, 0, 50, 10], 14, 50) == [12, 0, 50, 10]                    # an overhang stays
    ink[:, 54:58] = True
    assert cut(ink, [14, 0, 58, 10], 14, 50) == [14, 0, 50, 10]
    ink[:, 14:20] = False                      # the line is indented: the box goes on to its first letter
    assert cut(ink, [2, 0, 50, 10], 14, 50) == [20, 0, 50, 10]
    assert capitals("SOLVUNTUR ARGUMENTA.") and not capitals("RESPONDETUR negando") and not capitals("q. 3.")
    assert spans("simplici, ut « Homo est species »;", "simplici, ut «Homo est species»;", ["", "", "italic", "", "italic"]) == [[15, 19], [24, 31]]
    assert spans("a b", "a b", ["", ""]) == []
    try:
        spans("a b", "a b", ["italic"])
    except ValueError:
        pass
    else:
        raise AssertionError("a style list of the wrong length passed")
    assert cut(np.pad(np.ones((10, 4), bool), ((0, 0), (2, 54))), [2, 0, 8, 10], 14, 50)[0] < 8, "a box left of the column came back inside out"
    assert spans("12)Hæc Hæc-", "Haec haec", ["italic", ""]) == [[0, 6]], spans("12)Hæc Hæc-", "Haec haec", ["italic", ""])
    assert spans("Thomas⁵. est", "Thomas. est", ["italic", ""]) == [[0, 8]]
    for bad in ([], ["italic"]):
        try:
            spans("a b", "a b", bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"a style list of the wrong length passed: {bad}")
    assert spans("a b", "a b", None) == []
    try:
        pages_of(["82", "82"])
    except SystemExit:
        pass
    else:
        raise AssertionError("a page given twice passed")
    assert pages_of(["82", "103"]) == [82, 103]
    print("selftest ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(selftest())
    a = sys.argv[1:]
    draw = a[a.index("--draw") + 1] if "--draw" in a else None
    a = a[:a.index("--draw")] if draw else a
    pages = pages_of(a[1:])
    got, left = rows(pages)
    with open(a[0], "w", encoding="utf-8") as f:
        for r in got:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{len(got)} lines of {len(pages)} pages; {dict(collections.Counter(r['status'] for r in got))}; "
          f"{dict(collections.Counter(r['kind'] for r in got))}; boxes left out, no text on them: {left}")
    for r in got:
        if r["status"] == "neither":
            print(f"  neither  p. {r['page']} {r['side']} line {r['line']}\n    ours   {r['text']}\n    kraken {r['kraken']}\n    opus   {r['opus']}")
    if draw:
        from PIL import Image, ImageDraw
        pdf = next(p for p in QC.SCAN.glob("*.pdf") if re.search(r"\]-1-", p.name))
        hue = {"agreed": (0, 150, 0), "john": (0, 0, 220), "neither": (220, 0, 0)}
        for page in pages:
            im = Image.open(LR.page_image(pdf, page, S / "john-q/pages")).convert("RGB")
            d = ImageDraw.Draw(im)
            for r in got:
                if r["page"] == page:
                    b = r["box"]
                    d.rectangle(b, outline=hue[r["status"]])
                    d.text((b[0] - 22 if r["side"] == "L" else b[2] + 4, b[1] + 6), str(r["line"]), fill=(200, 0, 0))
            im.save(Path(draw) / f"gt-{page}.png")
