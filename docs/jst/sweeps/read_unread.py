"""Read the printed lines Tesseract never read (find_unread.py) with the fine-tuned kraken model.

    python read_unread.py MODEL UNREAD.jsonl OUT.jsonl [--device cpu]

Run it with the kraken environment's python.  Boxes get the training crops' margin
(read_kraken.py: 10 px across, 6 up and down).  Each record of UNREAD.jsonl gains an
"id" and kraken's "text" and "conf".  The id is the Tesseract line above it plus
"+uN" (N counting down the gap from 1), or, for a line above the column's first
Tesseract line, the line below plus "+tN"; Tesseract's own ids never change, so every
ruling keyed on them still holds.  Pages already in OUT are skipped, so a stopped run
resumes.
"""
import argparse, collections, json, re, subprocess, sys, tempfile
from pathlib import Path

PAD_Y, PAD_X = 6, 10
SCAN = Path("sources/john-of-st-thomas-vetera-novis/scan")


def ids(recs):
    """Ids for one page's unread lines, in the order of their tops."""
    n = collections.Counter()
    out = []
    for r in sorted(recs, key=lambda r: (r["col"], r["box"][1])):
        anchor, mark = (r["above"], "u") if r["above"] else (r["below"], "t")
        n[anchor] += 1
        out.append((f"{anchor}+{mark}{n[anchor]}", r))
    return out


def main():
    from PIL import Image
    from kraken.containers import Segmentation, BBoxLine
    from kraken.configs import RecognitionInferenceConfig
    from kraken.tasks import RecognitionTaskModel
    from kraken.ketos.util import to_ptl_device
    ap = argparse.ArgumentParser()
    ap.add_argument("model"); ap.add_argument("unread"); ap.add_argument("out")
    ap.add_argument("--device", default="cpu")
    a = ap.parse_args()
    by_page = collections.defaultdict(list)
    for l in open(a.unread, encoding="utf-8"):
        r = json.loads(l)
        by_page[(r["tome"], r["page"])].append(r)
    done = set()
    if Path(a.out).exists():
        done = {(json.loads(l)["tome"], json.loads(l)["page"]) for l in open(a.out, encoding="utf-8") if l.strip()}
    pdfs = {f"t{m.group(1)}": p for p in SCAN.glob("*.pdf") if (m := re.search(r"\]-(\d)-", p.name))}
    if len(pdfs) != 3:
        raise SystemExit(f"{SCAN}: expected three tome PDFs, found {sorted(pdfs)}")
    net = RecognitionTaskModel.load_model(a.model)
    acc, dev = to_ptl_device(a.device)
    cfg = RecognitionInferenceConfig(accelerator=acc, device=dev, batch_size=32, num_threads=2)
    todo = [k for k in sorted(by_page) if k not in done]
    print(f"{len(todo)} pages, {sum(len(by_page[k]) for k in todo)} lines to read", flush=True)
    for n, (tome, page) in enumerate(todo):
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(["pdfimages", "-f", str(page), "-l", str(page), "-png", str(pdfs[tome]), f"{td}/i"], check=True)
            png = sorted(Path(td).glob("i-*.png"), key=lambda p: p.stat().st_size)[-1]
            im = Image.open(png); im.load()
        recs = ids(by_page[(tome, page)])
        boxes = [(i, (max(0, b[0] - PAD_X), max(0, b[1] - PAD_Y), min(im.width, b[2] + PAD_X), min(im.height, b[3] + PAD_Y)))
                 for i, b in ((i, r["box"]) for i, r in recs)]
        seg = Segmentation(type="bbox", imagename=str(png), text_direction="horizontal-lr", script_detection=False,
                           lines=[BBoxLine(id=i, bbox=b) for i, b in boxes])
        rows = []
        for (i, r), p in zip(recs, net.predict(im, seg, cfg)):
            conf = sum(p.confidences) / len(p.confidences) if p.confidences else 0.0
            # a numbered footnote ("1) c. 14. (1029 a 23)") that slipped past find_unread, as
            # compare_vn_ocr.is_note tells one; a line above the column's first that reads like a
            # running head (capitals, numbers, stops) is no body line either
            note = bool(re.match(r"^\W?[\dIl]{1,2}\)", p.prediction.strip()))
            letters = [c for c in p.prediction if c.isalpha()]
            if "+t" in i and (not letters or sum(c.isupper() for c in letters) > 0.8 * len(letters)):
                note = True
            rows.append({**r, "id": i, "text": p.prediction, "conf": round(conf, 4), "note": note})
        with open(a.out, "a", encoding="utf-8") as f:
            f.write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows))
        if n % 25 == 0:
            print(tome, page, len(rows), "lines", flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        got = [i for i, _ in ids([{"col": "L", "box": [0, 50, 9, 60], "above": "a", "below": "b"},
                                  {"col": "L", "box": [0, 30, 9, 40], "above": "a", "below": "b"},
                                  {"col": "L", "box": [0, 5, 9, 15], "above": None, "below": "c"}])]
        assert got == ["c+t1", "a+u1", "a+u2"], got
        print("selftest ok")
    else:
        main()
