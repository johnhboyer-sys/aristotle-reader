"""Read the same line boxes kraken read with the five-fold Calamari ensemble.

Usage: python read_calamari.py CKPT_DIR SCAN_DIR KRAKEN_READ_DIR OUT_DIR [--tomes t1 t2 t3]

Boxes come from read_kraken.py's output (its lbox is already widened as the training
crops were), so both engines see the same pixels: Calamari must read crops cut the way
its training crops were. Writes OUT_DIR/<tome>.jsonl, one {"id","text","conf","agree"}
per line, where text is the five folds' vote and agree counts folds that read it
exactly; appended about 2,000 lines (whole pages) at a time and resumable.
"""
import argparse, glob, json, re, subprocess, tempfile
from collections import defaultdict
from pathlib import Path


def page_png(pdf, page, td):
    subprocess.run(["pdfimages", "-f", str(page), "-l", str(page), "-png", str(pdf), f"{td}/i"], check=True)
    imgs = sorted(Path(td).glob("i-*.png"), key=lambda p: p.stat().st_size)
    return imgs[-1] if imgs else None


def main():
    import numpy as np
    from PIL import Image
    from calamari_ocr.ocr.predict.predictor import MultiPredictor, PredictorParams
    ap = argparse.ArgumentParser()
    for x in ("ckpts", "scan", "kraken", "out"):
        ap.add_argument(x)
    ap.add_argument("--tomes", nargs="+", default=["t1", "t2", "t3"])
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    pdfs = {f"t{m.group(1)}": p for p in Path(a.scan).glob("*.pdf") if (m := re.search(r"\]-(\d)-", p.name))}
    pred = MultiPredictor.from_paths(checkpoints=sorted(glob.glob(f"{a.ckpts}/*.ckpt.json")),
                                     params=PredictorParams(silent=True, progress_bar=False))
    for tome in a.tomes:
        pages = defaultdict(list)
        for l in open(Path(a.kraken) / f"{tome}.jsonl", encoding="utf-8"):
            r = json.loads(l)
            pages[int(r["id"].split("-")[1][1:])].append((r["id"], r["lbox"]))
        dest = out / f"{tome}.jsonl"
        done = {int(json.loads(l)["id"].split("-")[1][1:]) for l in open(dest, encoding="utf-8")} if dest.exists() else set()
        todo = sorted(set(pages) - done)
        while todo:   # about 2,000 lines a call: each predict_raw call sets up a pipeline, which costs more than the reading
            batch, crops = [], []
            while todo and len(crops) < 2000:
                p = todo.pop(0)
                with tempfile.TemporaryDirectory() as td:
                    png = page_png(pdfs[tome], p, td)
                    im = Image.open(png).convert("L"); im.load()
                batch.append(p); crops += [np.array(im.crop(tuple(b))) for _, b in pages[p]]
            ids = [i for p in batch for i, _ in pages[p]]
            rows = []
            for i, s in zip(ids, pred.predict_raw(crops)):
                each, voted = s.outputs
                rows.append({"id": i, "text": voted.sentence, "conf": round(float(voted.avg_char_probability), 4),
                             "agree": sum(e.sentence == voted.sentence for e in each)})
            assert len(rows) == len(ids), (len(rows), len(ids))
            with open(dest, "a", encoding="utf-8") as f:
                f.write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows))
            print(tome, batch[-1], len(rows), "lines", flush=True)
        print(tome, "done", flush=True)


if __name__ == "__main__":
    main()
