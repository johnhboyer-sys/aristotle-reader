"""Read again the body lines kraken read as empty in the full read (read-ft2), with a
tighter box.

    python reread_empty.py MODEL READ_DIR OUT.jsonl [--device cpu]

Run it with the kraken environment's python.  read_kraken.py widened each Tesseract box
by 6 px up and down, as the training crops were; on a short line (a paragraph's last,
"ponit." on t1 pdf p. 50 R 37) that margin takes in the descenders and ascenders of the
lines on either side and the model returns nothing (confidence 0).  The same box with
2 px up and down reads "ponit." at 1.0.  A line still empty is read once more with the box
cut across to its ink (a short word in a long box).  That does not help where the box also
takes in the next line ("dicii." on t1 pdf p. 282 L 48 stays empty).  Each record of OUT
is one empty line of READ_DIR/<tome>.jsonl: its id, kind, the box read ("lbox"), kraken's
"text" and "conf".  12-10: 178 lines, 82 read; the rest are rules, ornaments, and specks.
"""
import argparse, collections, json, re, subprocess, tempfile
from pathlib import Path

TRIM = 4     # read_kraken's 6 px margin less 4: 2 px up and down
SCAN = Path("sources/john-of-st-thomas-vetera-novis/scan")


def empties(read_dir):
    """The body lines of each tome's read with no text, by (tome, page)."""
    out = collections.defaultdict(list)
    for p in sorted(Path(read_dir).glob("t?.jsonl")):
        for l in open(p, encoding="utf-8"):
            r = json.loads(l)
            if r["kind"] == "body" and not r["text"].strip():
                out[(p.stem, int(r["id"].split("-")[1][1:]))].append(r)
    return out


def tight(b):
    x0, y0, x1, y1 = b
    return [x0, y0 + TRIM, x1, y1 - TRIM] if y1 - y0 > 2 * TRIM + 4 else list(b)


def ink_cut(gray, b, pad=10):
    """The box cut across to the columns that hold ink (dark pixels), plus pad."""
    x0, y0, x1, y1 = b
    strip = gray.crop((x0, y0, x1, y1)).point(lambda v: 255 if v < 128 else 0)
    cols = [x for x in range(strip.width) if strip.crop((x, 0, x + 1, strip.height)).getbbox()]
    if not cols:
        return list(b)
    return [max(x0, x0 + cols[0] - pad), y0, min(x1, x0 + cols[-1] + 1 + pad), y1]


def read(net, cfg, im, png, boxes):
    from kraken.containers import Segmentation, BBoxLine
    seg = Segmentation(type="bbox", imagename=str(png), text_direction="horizontal-lr", script_detection=False,
                       lines=[BBoxLine(id=i, bbox=b) for i, b in boxes])
    preds = list(net.predict(im, seg, cfg))
    if len(preds) != len(boxes):
        raise SystemExit(f"{png}: {len(boxes)} lines sent to kraken, {len(preds)} predictions back")
    return [(p.prediction, sum(p.confidences) / len(p.confidences) if p.confidences else 0.0) for p in preds]


def main():
    from PIL import Image
    from kraken.configs import RecognitionInferenceConfig
    from kraken.tasks import RecognitionTaskModel
    from kraken.ketos.util import to_ptl_device
    ap = argparse.ArgumentParser()
    ap.add_argument("model"); ap.add_argument("read_dir"); ap.add_argument("out")
    ap.add_argument("--device", default="cpu")
    a = ap.parse_args()
    todo = empties(a.read_dir)
    pdfs = {f"t{m.group(1)}": p for p in SCAN.glob("*.pdf") if (m := re.search(r"\]-(\d)-", p.name))}
    if len(pdfs) != 3:
        raise SystemExit(f"{SCAN}: expected three tome PDFs, found {sorted(pdfs)}")
    net = RecognitionTaskModel.load_model(a.model)
    acc, dev = to_ptl_device(a.device)
    cfg = RecognitionInferenceConfig(accelerator=acc, device=dev, batch_size=32, num_threads=2)
    print(f"{sum(len(v) for v in todo.values())} empty body lines on {len(todo)} pages", flush=True)
    rows = []
    for tome, page in sorted(todo):
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(["pdfimages", "-f", str(page), "-l", str(page), "-png", str(pdfs[tome]), f"{td}/i"], check=True)
            png = sorted(Path(td).glob("i-*.png"), key=lambda p: p.stat().st_size)[-1]
            im = Image.open(png); im.load()
        recs = todo[(tome, page)]
        boxes = {r["id"]: tight(r["lbox"]) for r in recs}
        got = dict(zip(boxes, read(net, cfg, im, png, list(boxes.items()))))
        again = {i: ink_cut(im.convert("L"), boxes[i]) for i, (t, _) in got.items() if not t.strip()}
        again = {i: b for i, b in again.items() if b != boxes[i]}
        if again:
            for (i, b), tc in zip(again.items(), read(net, cfg, im, png, list(again.items()))):
                boxes[i], got[i] = b, tc
        for r in recs:
            t, conf = got[r["id"]]
            rows.append({"id": r["id"], "kind": r["kind"], "lbox": boxes[r["id"]], "text": t, "conf": round(conf, 4)})
    Path(a.out).write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows))
    n = sum(1 for x in rows if x["text"].strip())
    print(f"examined {len(rows)} lines; read {n}, still empty {len(rows) - n} -> {a.out}", flush=True)


if __name__ == "__main__":
    main()
