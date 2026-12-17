"""Read pages of Reiser with the fine-tuned kraken model and keep each letter's place.

    KRAKEN_PYTHON docs/jst/overlay/read_places.py OUT.jsonl PAGE [PAGE ...]     (tome 1, pdf pages)

read_kraken.py keeps the text and drops the places; the overlay (type_fit.py) needs them.
The lines and their boxes are the line build's (cmp-kraken/lines.jsonl), with the training
crops' margin, so every id is one the rulings know.  Headings are left out.  One record a
line: {"id", "lbox", "text", "x": [[x0, x1] a letter]}, in the page image's own pixels.
A page already in OUT is skipped.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "docs/jst/review"))
import line_review as LR  # noqa: E402

SCAN = ROOT / "sources/john-of-st-thomas-vetera-novis/scan"
S = SCAN / "work"
PAD_Y, PAD_X = 6, 10


def main():
    import time
    from PIL import Image
    from kraken.containers import Segmentation, BBoxLine
    from kraken.configs import RecognitionInferenceConfig
    from kraken.tasks import RecognitionTaskModel
    from kraken.ketos.util import to_ptl_device
    out, pages = Path(sys.argv[1]), {int(p) for p in sys.argv[2:]}
    done = {int(json.loads(l)["id"][4:8]) for l in open(out, encoding="utf-8")} if out.exists() else set()
    pages -= done
    by = {}
    for l in open(S / "cmp-kraken/lines.jsonl", encoding="utf-8"):
        r = json.loads(l)
        if r["tome"] == "t1" and r["page"] in pages and r.get("kind") != "heading":
            by.setdefault(r["page"], []).append(r)
    pdf = next(p for p in SCAN.glob("*.pdf") if re.search(r"\]-1-", p.name))
    net = RecognitionTaskModel.load_model(str(S / "jst-kraken-ft2.safetensors"))
    acc, dev = to_ptl_device("cpu")
    cfg = RecognitionInferenceConfig(accelerator=acc, device=dev, batch_size=32, num_threads=2)
    for p in sorted(by):
        t0 = time.time()
        png = LR.page_image(pdf, p, S / "john-q/pages")
        im = Image.open(png); im.load()
        boxes = [(max(0, b[0] - PAD_X), max(0, b[1] - PAD_Y), min(im.width, b[2] + PAD_X), min(im.height, b[3] + PAD_Y))
                 for b in (r["lbox"] for r in by[p])]
        seg = Segmentation(type="bbox", imagename=str(png), text_direction="horizontal-lr", script_detection=False,
                           lines=[BBoxLine(id=r["id"], bbox=b) for r, b in zip(by[p], boxes)])
        got = list(net.predict(im, seg, cfg))
        if len(got) != len(boxes):
            raise SystemExit(f"p. {p}: {len(boxes)} lines sent, {len(got)} back")
        with open(out, "a", encoding="utf-8") as f:
            for r, g in zip(by[p], got):
                x = [[int(min(q[0] for q in c)), int(max(q[0] for q in c))] for c in g.cuts]
                if len(x) != len(g.prediction):
                    raise SystemExit(f"{r['id']}: {len(g.prediction)} letters, {len(x)} places")
                f.write(json.dumps({"id": r["id"], "lbox": r["lbox"], "text": g.prediction, "x": x}, ensure_ascii=False) + "\n")
        print(p, len(got), "lines", f"{time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
