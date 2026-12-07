"""Tesseract (lat, tessdata_best) over Reiser's Cursus Philosophicus scans, column by column.

Usage: python ocr_reiser.py PDF_DIR OUT_DIR [--pages N-M] [--workers K]

Each PDF page's image is split at the gutter (the least-inked vertical band in
the middle of the page) and each half is read with --psm 4, keeping hOCR (line
boxes) and plain text.  OUT_DIR/<tome>/pNNNN-{L,R}.{hocr,txt} plus
OUT_DIR/<tome>/split.json recording every gutter, so the crops can be rebuilt.
"""
import argparse, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

TOMES = {"1": "t1", "2": "t2", "3": "t3"}


def tome_of(pdf: Path) -> str:
    m = re.search(r"\]-(\d)-", pdf.name)
    if not m:
        raise SystemExit(f"cannot tell the tome of {pdf.name}")
    return TOMES[m.group(1)]


def gutter(img: Image.Image) -> int:
    """x of the least-inked 1%-wide band between 35% and 65% of the width,
    measured on the middle 70% of the height (skips running head and notes)."""
    a = np.asarray(img.convert("L"), dtype=np.float32)
    h, w = a.shape
    body = a[int(h * 0.15): int(h * 0.85)]
    ink = (body < 128).sum(axis=0).astype(np.float32)
    k = max(3, w // 100)
    smooth = np.convolve(ink, np.ones(k) / k, mode="same")
    lo, hi = int(w * 0.35), int(w * 0.65)
    return lo + int(np.argmin(smooth[lo:hi]))


def read_page(job):
    pdf, page, outdir, tessdata = job
    stem = f"p{page:04d}"
    if (outdir / f"{stem}-R.txt").exists():
        return page, json.loads((outdir / f"{stem}.split").read_text())
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["pdfimages", "-f", str(page), "-l", str(page), "-png", str(pdf), f"{td}/i"], check=True)
        imgs = sorted(Path(td).glob("i-*.png"))
        if not imgs:  # a typeset cover or blank leaf: recorded, not read
            rec = {"page": page, "noimage": True}
            (outdir / f"{stem}.split").write_text(json.dumps(rec))
            (outdir / f"{stem}-R.txt").write_text("")
            return page, rec
        img = Image.open(max(imgs, key=lambda p: p.stat().st_size))
        w, h = img.size
        gx = gutter(img)
        rec = {"page": page, "w": w, "h": h, "gutter": gx}
        for side, box in (("L", (0, 0, gx, h)), ("R", (gx, 0, w, h))):
            crop = Path(td) / f"{side}.png"
            img.crop(box).save(crop)
            base = outdir / f"{stem}-{side}"
            env = dict(os.environ, OMP_THREAD_LIMIT="1")
            subprocess.run(["tesseract", str(crop), str(base), "--tessdata-dir", tessdata,
                            "-l", "lat", "--psm", "4", "-c", "tessedit_create_hocr=1", "-c", "tessedit_create_txt=1"],
                           check=True, env=env, stderr=subprocess.DEVNULL)
    (outdir / f"{stem}.split").write_text(json.dumps(rec))
    return page, rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf_dir"); ap.add_argument("out_dir")
    ap.add_argument("--pages"); ap.add_argument("--workers", type=int, default=os.cpu_count())
    ap.add_argument("--tessdata", default=os.environ.get("TESSDATA", "/usr/share/tesseract-ocr/5/tessdata"))
    a = ap.parse_args()
    pdfs = sorted(Path(a.pdf_dir).glob("*.pdf"))
    if len(pdfs) != 3:
        raise SystemExit(f"expected 3 PDFs in {a.pdf_dir}, found {len(pdfs)}")
    jobs = []
    for pdf in pdfs:
        out = Path(a.out_dir) / tome_of(pdf); out.mkdir(parents=True, exist_ok=True)
        n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, check=True).stdout).group(1))
        lo, hi = (map(int, a.pages.split("-")) if a.pages else (1, n))
        jobs += [(pdf, p, out, a.tessdata) for p in range(lo, min(hi, n) + 1)]
    print(f"{len(jobs)} pages", flush=True)
    with ProcessPoolExecutor(a.workers) as ex:
        for i, (page, rec) in enumerate(ex.map(read_page, jobs, chunksize=4)):
            if i % 100 == 0:
                print(i, flush=True)
    for t in TOMES.values():
        d = Path(a.out_dir) / t
        if d.exists():
            recs = sorted((json.loads(p.read_text()) for p in d.glob("*.split")), key=lambda r: r["page"])
            (d / "split.json").write_text(json.dumps(recs, indent=0))
            print(t, "pages without an image:", [r["page"] for r in recs if r.get("noimage")], flush=True)
            missing = [r["page"] for r in recs if not r.get("noimage") and not ((d / f"p{r['page']:04d}-L.hocr").exists() and (d / f"p{r['page']:04d}-R.hocr").exists())]
            print(t, len(recs), "pages", "missing hocr:", missing, flush=True)
            if missing:
                sys.exit(1)


if __name__ == "__main__":
    main()
