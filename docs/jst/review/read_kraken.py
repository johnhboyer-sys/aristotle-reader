"""Read every Tesseract line of the Reiser scans with a kraken model (the fine-tuned CATMuS).

Usage: python read_kraken.py MODEL SCAN_DIR OCR_DIR OUT_DIR [--tomes t1 t2 t3] [--device cuda:0] [--pages A-B]

Line boxes are Tesseract's (OCR_DIR/<tome>/p####-L|R.hocr, split.json for the gutter
offset), widened by the same margin as the training crops (10 px across, 6 up and down),
so the model sees lines as it was trained on them. Gutter numbers are not cut here:
the model reads what is in the box, and the comparison with VN tells a gutter number
from a citation. Ids follow compare_vn_ocr.py for body lines ({tome}-p####-{L|R}-NN, after
the running head) and draw_notes.py for footnote lines (-nNN); running heads are -hNN.
Writes OUT_DIR/<tome>.jsonl, one {"id","kind","lbox","text","conf"} per line, appended a
page at a time; pages already there are skipped, so a stopped run resumes.
"""
import argparse, json, re, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "compare"))
sys.path.insert(0, str(HERE))
import compare_vn_ocr as C  # noqa: E402

PAD_Y, PAD_X = 6, 10


def page_png(pdf, page, td):
    subprocess.run(["pdfimages", "-f", str(page), "-l", str(page), "-png", str(pdf), f"{td}/i"], check=True)
    imgs = sorted(Path(td).glob("i-*.png"), key=lambda p: p.stat().st_size)
    if not imgs:
        return None
    out = imgs[-1]
    for p in imgs[:-1]:
        p.unlink()
    return out


def column_lines(ocr, tome, rec):
    """Every line of a page, in reading order, with its id and kind (as compare_vn_ocr.py splits them)."""
    p, h, gx = rec["page"], rec["h"], rec["gutter"]
    for side in ("L", "R"):
        lines = C.parse_hocr(ocr / tome / f"p{p:04d}-{side}.hocr")
        body = list(lines)
        heads = []
        while body and C.is_head(body[0]) and body[0]["bbox"][1] < 0.2 * h:
            heads.append(body.pop(0))
        sizes = sorted(ln["x_size"] for ln in body if ln["x_size"])
        med = sizes[len(sizes) // 2] if sizes else 0
        notes = []
        while body and ((med and body[-1]["x_size"] < 0.85 * med) or C.is_note(body[-1])):
            notes.insert(0, body.pop())
        off = gx if side == "R" else 0
        for kind, group, tag in (("head", heads, "h"), ("body", body, ""), ("note", notes, "n")):
            for k, ln in enumerate(group):
                x0, y0, x1, y1 = ln["bbox"]
                yield (f"{tome}-p{p:04d}-{side}-{tag}{k:02d}", kind, [x0 + off, y0, x1 + off, y1])


def main():
    from PIL import Image
    from kraken.containers import Segmentation, BBoxLine
    from kraken.configs import RecognitionInferenceConfig
    from kraken.tasks import RecognitionTaskModel
    ap = argparse.ArgumentParser()
    for x in ("model", "scan", "ocr", "out"):
        ap.add_argument(x)
    ap.add_argument("--tomes", nargs="+", default=["t1", "t2", "t3"])
    ap.add_argument("--device", default="cuda:0")
    ap.add_argument("--pages")
    a = ap.parse_args()
    ocr, out = Path(a.ocr), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    pdfs = {f"t{m.group(1)}": p for p in Path(a.scan).glob("*.pdf") if (m := re.search(r"\]-(\d)-", p.name))}
    net = RecognitionTaskModel.load_model(a.model)   # kraken 7: .safetensors from ketos train
    from kraken.ketos.util import to_ptl_device
    acc, dev = to_ptl_device(a.device)
    cfg = RecognitionInferenceConfig(accelerator=acc, device=dev, batch_size=64, num_threads=4)
    lo, hi = (int(x) for x in a.pages.split("-")) if a.pages else (0, 10 ** 6)
    for tome in a.tomes:
        dest = out / f"{tome}.jsonl"
        done = set()
        if dest.exists():
            done = {int(json.loads(l)["id"].split("-")[1][1:]) for l in open(dest, encoding="utf-8") if l.strip()}
        recs = [r for r in json.loads((ocr / tome / "split.json").read_text())
                if not r.get("noimage") and lo <= r["page"] <= hi and r["page"] not in done]
        for n, rec in enumerate(recs):
            lines = list(column_lines(ocr, tome, rec))
            if not lines:
                continue
            with tempfile.TemporaryDirectory() as td:
                png = page_png(pdfs[tome], rec["page"], td)
                if png is None:
                    continue
                im = Image.open(png); im.load()
            boxes = [(i, k, (max(0, b[0] - PAD_X), max(0, b[1] - PAD_Y), min(im.width, b[2] + PAD_X), min(im.height, b[3] + PAD_Y)))
                     for i, k, b in lines]
            seg = Segmentation(type="bbox", imagename=str(png), text_direction="horizontal-lr", script_detection=False,
                               lines=[BBoxLine(id=i, bbox=b) for i, _, b in boxes])
            rows = []
            for (i, kind, b), r in zip(boxes, net.predict(im, seg, cfg)):
                conf = sum(r.confidences) / len(r.confidences) if r.confidences else 0.0
                rows.append({"id": i, "kind": kind, "lbox": list(b), "text": r.prediction, "conf": round(conf, 4)})
            with open(dest, "a", encoding="utf-8") as f:
                f.write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows))
            if n % 25 == 0:
                print(tome, rec["page"], len(rows), "lines", flush=True)
        print(tome, "done", flush=True)


if __name__ == "__main__":
    main()
