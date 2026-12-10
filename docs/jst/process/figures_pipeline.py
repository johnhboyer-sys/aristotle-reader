"""Figures for the process page's early steps.

    uv run -q --with pillow python docs/jst/process/figures_pipeline.py OUT_DIR

  page-plain.png   t2 p. 200 as scanned
  page-lines.png   t2 p. 200 with every line box kraken read drawn on it (body blue,
                   notes orange, running head grey): how a page becomes 90-odd lines
"""
import gzip, json, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
VN = ROOT / "sources/john-of-st-thomas-vetera-novis"
W = VN / "scan/work"


def main():
    from PIL import Image, ImageDraw
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    pdf = next(p for p in (VN / "scan").glob("*.pdf") if "]-2-" in p.name)
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["pdfimages", "-f", "200", "-l", "200", "-png", str(pdf), f"{td}/i"], check=True)
        im = Image.open(sorted(Path(td).glob("i-*.png"), key=lambda p: p.stat().st_size)[-1]).convert("RGB"); im.load()
    im.save(out / "page-plain.png")
    d = ImageDraw.Draw(im, "RGBA")
    colours = {"body": (30, 90, 200, 60), "note": (230, 120, 20, 70), "head": (120, 120, 120, 60)}
    n = 0
    for l in open(W / "read-ft2/t2.jsonl"):
        r = json.loads(l)
        if r["id"].startswith("t2-p0200-"):
            d.rectangle(r["lbox"], fill=colours[r["kind"]], outline=colours[r["kind"]][:3] + (180,)); n += 1
    if not n:
        raise SystemExit("no lines for t2 p. 200: drew nothing")
    im.save(out / "page-lines.png")
    print(n, "line boxes ->", out / "page-lines.png")


if __name__ == "__main__":
    main()
