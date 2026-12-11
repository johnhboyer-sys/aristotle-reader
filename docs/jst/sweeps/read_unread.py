"""Read the printed lines Tesseract never read (find_unread.py) with the fine-tuned kraken model.

    python read_unread.py MODEL UNREAD.jsonl OUT.jsonl [--device cpu]

Run it with the kraken environment's python.  Boxes get the training crops' margin
(read_kraken.py: 10 px across, 6 up and down).  Each record of UNREAD.jsonl gains an
"id" and kraken's "text" and "conf".  The id is the Tesseract line above it plus
"+uN" (N counting down the gap from 1), or, for a line above the column's first
Tesseract line, the line below plus "+tN"; Tesseract's own ids never change, so every
ruling keyed on them still holds.  Pages already in OUT are skipped, so a stopped run
resumes.

blla's boxes run about 1.5 times the height of Tesseract's (they take in the line above's
descenders), and the model, trained on Tesseract's boxes, misreads them: in a sample of 30
body lines read from blla's boxes, 10 had slips and 1 clean line came out as garbage.  So
each box is first fitted to the column's median Tesseract line height (from
cmp-kraken/lines-tesseract.jsonl): the band of that height inside the box (or just past
it) that holds the most ink.  The fitted box is recorded as "rbox"; "box" stays blla's.
"""
import argparse, collections, json, re, subprocess, sys, tempfile
from pathlib import Path

PAD_Y, PAD_X = 6, 10
LOW = 0.9
SCAN = Path("sources/john-of-st-thomas-vetera-novis/scan")
TESS_LINES = Path("sources/john-of-st-thomas-vetera-novis/scan/work/cmp-kraken/lines-tesseract.jsonl")


def line_heights(path=TESS_LINES):
    """Median Tesseract line-box height per (tome, page, col), and per tome as a fallback."""
    import statistics
    per, tome = collections.defaultdict(list), collections.defaultdict(list)
    for l in open(path, encoding="utf-8"):
        d = json.loads(l)
        if d.get("lbox"):
            h = d["lbox"][3] - d["lbox"][1]
            per[(d["tome"], d["page"], d["col"])].append(h)
            tome[d["tome"]].append(h)
    return ({k: statistics.median(v) for k, v in per.items()},
            {k: statistics.median(v) for k, v in tome.items()})


def fit(rows, box, h):
    """The band of height h with the most ink.  rows[y] = dark pixels in row y across the
    box's width (whole image height).  The band's top may start at most 2 px above the box
    (blla's box catches the line above, never the line's own top: allowed to rise h/2, the
    band jumped to the line above on short lines such as "mini.") and its foot may run h/4
    past the box's."""
    h = int(round(h))
    x0, y0, x1, y1 = (int(round(v)) for v in box)
    if y1 - y0 <= h:
        return list(box)
    lo, hi = max(0, y0 - 2), min(len(rows) - h, y1 + h // 4 - h)
    if lo > hi:                 # a box hanging off the image: read it as blla drew it
        return list(box)
    best = max(range(lo, hi + 1), key=lambda t: (sum(rows[t:t + h]), -abs(t + h / 2 - (y0 + y1) / 2)))
    return [x0, best, x1, best + h]


def ids(recs):
    """Ids for one page's unread lines, in the order of their tops."""
    n = collections.Counter()
    out = []
    for r in sorted(recs, key=lambda r: (r["col"], r["box"][1])):
        anchor, mark = (r["above"], "u") if r["above"] else (r["below"], "t")
        n[anchor] += 1
        out.append((f"{anchor}+{mark}{n[anchor]}", r))
    return out


def pending(by_page, done_ids):
    """{(tome, page): [(id, rec)]} of the lines with no record yet, decided line by line."""
    out = {}
    for k in sorted(by_page):
        left = [(i, r) for i, r in ids(by_page[k]) if i not in done_ids]
        if left:
            out[k] = left
    return out


def is_note(text, i):
    """A read that is no body line.  A numbered footnote ("1) c. 14. (1029 a 23)") that slipped
    past find_unread, as compare_vn_ocr.is_note tells one; a line above the column's first
    (id +tN) that reads like a running head (capitals, numbers, stops)."""
    note = bool(re.match(r"^\W?[\dIl]{1,2}\)", text.strip()))
    # the printer's signature at a sheet's first page ("27. — IO. A S. THOMA, Cursus Phil., II.";
    # kraken also reads it "TROMA", "TnoMA", "TBOMA", "THOMA. Curaus PhiI."): at the line's start
    # the sheet number and "— Io. A S", or the capitals "A S. T..MA, Cu... Ph..." ending the line
    # with at most the tome's numeral; not a body line that names the Cursus or cites a page
    note = note or bool(re.search(r"^\W*\d{1,2}\s*[.,]?\s*[—–-]+\s*[IJ1l][oO0]\.?\s*A\.?\s*S\b", text)
                        or re.search(r"A\.?\s*S\.?\s*T\w{1,3}MA\s*[.,:]?\s*[CO]u\w{2,5}\s+Ph\w{0,4}[.,]*"
                                     r"(\s*[IVXl1]{1,4}[.,]*)?\s*$", text))
    letters = [c for c in text if c.isalpha()]
    if "+t" in i and (not letters or sum(c.isupper() for c in letters) > 0.8 * len(letters)):
        note = True
    return note


def check_count(key, lines, preds):
    """kraken must return one prediction per line; zip would drop the rest unseen."""
    if lines != preds:
        raise SystemExit(f"{key}: {lines} lines sent to kraken, {preds} predictions back")


def main():
    from PIL import Image
    from kraken.containers import Segmentation, BBoxLine
    from kraken.configs import RecognitionInferenceConfig
    from kraken.tasks import RecognitionTaskModel
    from kraken.ketos.util import to_ptl_device
    ap = argparse.ArgumentParser()
    ap.add_argument("model"); ap.add_argument("unread"); ap.add_argument("out")
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--no-fit", action="store_true", help="read blla's boxes as they are")
    a = ap.parse_args()
    heights, tome_h = line_heights()
    by_page = collections.defaultdict(list)
    for l in open(a.unread, encoding="utf-8"):
        r = json.loads(l)
        by_page[(r["tome"], r["page"])].append(r)
    done = set()
    if Path(a.out).exists():
        done = {json.loads(l)["id"] for l in open(a.out, encoding="utf-8") if l.strip()}
    todo_lines = pending(by_page, done)
    pdfs = {f"t{m.group(1)}": p for p in SCAN.glob("*.pdf") if (m := re.search(r"\]-(\d)-", p.name))}
    if len(pdfs) != 3:
        raise SystemExit(f"{SCAN}: expected three tome PDFs, found {sorted(pdfs)}")
    net = RecognitionTaskModel.load_model(a.model)
    acc, dev = to_ptl_device(a.device)
    cfg = RecognitionInferenceConfig(accelerator=acc, device=dev, batch_size=32, num_threads=2)
    todo = sorted(todo_lines)
    print(f"{len(todo)} pages, {sum(len(v) for v in todo_lines.values())} lines to read", flush=True)
    for n, (tome, page) in enumerate(todo):
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(["pdfimages", "-f", str(page), "-l", str(page), "-png", str(pdfs[tome]), f"{td}/i"], check=True)
            png = sorted(Path(td).glob("i-*.png"), key=lambda p: p.stat().st_size)[-1]
            im = Image.open(png); im.load()
        recs = todo_lines[(tome, page)]
        gray = im.convert("L")
        rbox = {}
        for i, r in recs:
            b = r["box"]
            if a.no_fit:
                rbox[i] = list(b)
                continue
            strip = gray.crop((b[0], 0, b[2], gray.height)).point(lambda v: 255 if v < 128 else 0)
            w = strip.width
            data = strip.tobytes()
            rows = [data[y * w:(y + 1) * w].count(255) for y in range(strip.height)]
            rbox[i] = fit(rows, b, heights.get((tome, page, r["col"]), tome_h[tome]))
        boxes = [(i, (max(0, b[0] - PAD_X), max(0, b[1] - PAD_Y), min(im.width, b[2] + PAD_X), min(im.height, b[3] + PAD_Y)))
                 for i, b in ((i, rbox[i]) for i, r in recs)]
        seg = Segmentation(type="bbox", imagename=str(png), text_direction="horizontal-lr", script_detection=False,
                           lines=[BBoxLine(id=i, bbox=b) for i, b in boxes])
        rows = []
        preds = list(net.predict(im, seg, cfg))
        check_count((tome, page), len(recs), len(preds))
        for (i, r), p in zip(recs, preds):
            conf = sum(p.confidences) / len(p.confidences) if p.confidences else 0.0
            note = is_note(p.prediction, i)
            # under 0.9 the reads are mostly garble (bold footnote type, faint gap lines, rules):
            # "low" keeps them out of compare_vn_ocr --extra, like notes
            rows.append({**r, "id": i, "rbox": rbox[i], "text": p.prediction, "conf": round(conf, 4), "note": note,
                         "low": conf < LOW})
        with open(a.out, "a", encoding="utf-8") as f:
            f.write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows))
        if n % 25 == 0:
            print(tome, page, len(rows), "lines", flush=True)
    want = {i for k in by_page for i, _ in ids(by_page[k])}
    have = {json.loads(l)["id"] for l in open(a.out, encoding="utf-8") if l.strip()}
    print(f"lines expected {len(want)}, written {len(want & have)}", flush=True)
    if want - have:
        raise SystemExit(f"{len(want - have)} lines have no record, e.g. {sorted(want - have)[:5]}")
    print("done", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        got = [i for i, _ in ids([{"col": "L", "box": [0, 50, 9, 60], "above": "a", "below": "b"},
                                  {"col": "L", "box": [0, 30, 9, 40], "above": "a", "below": "b"},
                                  {"col": "L", "box": [0, 5, 9, 15], "above": None, "below": "c"}])]
        assert got == ["c+t1", "a+u1", "a+u2"], got
        # a box of height 30 over rows 100-129 whose own line's ink is rows 112-129, with
        # a few descender pixels of the line above at 100-104: the 18-row band is 112-129
        rows = [0] * 200
        for y in range(100, 105): rows[y] = 3
        for y in range(112, 130): rows[y] = 40
        assert fit(rows, [0, 100, 50, 130], 18) == [0, 112, 50, 130], fit(rows, [0, 100, 50, 130], 18)
        # a short line ("mini.") whose box holds more of the line above's ink than its own:
        # the band must not rise above the box
        # (with the old h/2 rise the band went to 87-104, the line above)
        rows = [0] * 200
        for y in range(78, 96): rows[y] = 40
        for y in range(96, 101): rows[y] = 3
        for y in range(112, 130): rows[y] = 8
        assert fit(rows, [0, 96, 50, 130], 18) == [0, 112, 50, 130], fit(rows, [0, 96, 50, 130], 18)
        # a box hanging off the image, or with float coordinates, does not stop the page
        assert fit([0] * 100, [0, 95, 50, 140], 18) == [0, 95, 50, 140]
        assert fit([0] * 200, [0, 100.0, 50, 130.0], 18)[1] in range(98, 113)
        # a box already as short as the line is kept
        assert fit(rows, [0, 112, 50, 128], 18) == [0, 112, 50, 128]
        # done is judged per line id: a page with one record is not a finished page
        bp = {("t1", 5): [{"col": "L", "box": [0, 50, 9, 60], "above": "a", "below": "b"},
                          {"col": "L", "box": [0, 70, 9, 80], "above": "a", "below": "b"}]}
        assert list(pending(bp, set()).values())[0] and len(pending(bp, set())[("t1", 5)]) == 2
        assert [i for i, _ in pending(bp, {"a+u1"})[("t1", 5)]] == ["a+u2"]
        assert pending(bp, {"a+u1", "a+u2"}) == {}
        # fewer predictions than lines stops the run
        check_count(("t1", 5), 2, 2)
        try:
            check_count(("t1", 5), 2, 1)
            raise AssertionError("short prediction list passed")
        except SystemExit as e:
            assert "2 lines" in str(e) and "1 predictions" in str(e), e
        # the signature, as kraken reads it on the unread lines and on Tesseract's (read-ft2)
        for sig in ("27. — 10. A S. THOMA, Cursus Phil., I.", "6. — 10. A S. TROMA, Cursus Phu., 1.",
                    "35. — Io A S. TnoMA. Curaus PhiI. III.", "19. — 10. A S. TnOMA, Cursus Phil., II.",
                    "39. — 10. A S. THOMA. Cursus Phil.. III.", "45. — I0. A S. THOMA, Curgus Phil., I.",
                    "27. — I0. A S. THOMA, Oursus Phit., 1I.", "24. — 10. A S. TRoMA, Curns Phu., III.",
                    "14. — 10. A S. TBOMA, Cursus Phil. II.",
                    # (Grok 12-11) a stop missing or added, a letter doubled
                    "27. — IO. A S THOMA, Cursus Phil., II.", "35. — Io A S TnoMA. Curaus PhiI. III.",
                    "27. — IO. A. S. THOMA, Cursus Phil., II.", "6. — 10. A. S. TROMA, Cursus Phu., 1.",
                    "A S. TROMA, Cuursus Phu."):
            assert is_note(sig, "x+u1"), sig
        # body lines that name St. Thomas or the Cursus stay body
        for body in ("ut docet S. Thomas 4. Contra Gent.", "S. Thomæ, ut in libris de Generat.",
                     "Opera: Cursus theologicus, nova ed. Parisita", "tur in Cursu Carmel. hic disp. 19. q. 8.",
                     "Ioannes a S. Thoma, Cursus Phil. I. p. 20",
                     # (Grok 12-11) a dash and "A S." in the body; the capitals in a citation
                     "speciem, — Io. A S. Thoma non sequitur", "negatur, — 10. A S. Thoma conceditur maior",
                     "Ioannes A S. THOMA, Cursus Phil. I. p. 20", "A S. THOMA, Cursu Philosophico dicitur"):
            assert not is_note(body, "x+u1"), body
        print("selftest ok")
    else:
        main()
