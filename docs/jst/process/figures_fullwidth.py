"""Figures for the process page's full-width step.

    uv run -q --with pillow python -I docs/jst/process/figures_fullwidth.py OUT_DIR

  fullwidth-halves.png   t1 pdf p. 43, the line with "diffluere" twice: Tesseract's two
                         half-lines (red, blue) and the joined line (green)
  fullwidth-gutter.png   t2 pdf p. 405, top: Tesseract's cut (red) and the true gutter
                         (green), where the page's columns meet
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "docs/jst/review"))
from line_review import page_image  # noqa: E402

S = ROOT / "sources/john-of-st-thomas-vetera-novis/scan"
W = S / "work"
LINE = "t1-p0043-F-03"
RED, BLUE, GREEN = (200, 40, 40), (40, 80, 200), (30, 140, 60)


def page(t, p):
    from PIL import Image
    pdf = next(f for f in S.glob("*.pdf") if re.search(rf"\]-{t[1]}-", f.name))
    return Image.open(page_image(pdf, p, W / "john-q/pages")).convert("RGB")


def main():
    from PIL import Image, ImageDraw
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    fw = {r["id"]: r for r in map(json.loads, open(W / "fullwidth/lines.jsonl"))}
    half = {r["id"]: r for r in map(json.loads, open(W / "cmp-kraken/lines.jsonl")) if r["id"] in fw[LINE]["halves"]}
    if len(half) != 2:
        raise SystemExit(f"{LINE}: expected two halves, found {sorted(half)}")
    im = page("t1", 43)
    j = fw[LINE]["lbox"]
    x0, y0, x1, y1 = j[0] - 16, j[1] - 10, j[2] + 16, j[3] + 10
    k, gap = 2, 12
    w, h = (x1 - x0) * k, (y1 - y0) * k
    fig = Image.new("RGB", (w, 2 * h + gap), "white")
    for n, boxes in enumerate([[(half[i]["lbox"], c) for i, c in zip(sorted(half), (RED, BLUE))], [(j, GREEN)]]):
        s = im.crop((x0, y0, x1, y1)).resize((w, h), Image.LANCZOS)
        d = ImageDraw.Draw(s)
        for b, c in boxes:
            d.rectangle([(b[0] - x0) * k, (b[1] - y0) * k, (b[2] - x0) * k, (b[3] - y0) * k], outline=c, width=3)
        fig.paste(s, (0, n * (h + gap)))
    fig.save(out / "fullwidth-halves.png")
    print("fullwidth-halves.png", fig.size)

    im = page("t2", 405)
    old = [r for r in map(json.loads, open(W / "cmp-kraken/lines.jsonl")) if r["id"].startswith("t2-p0405-R-")]
    cut = min(r["lbox"][0] for r in old)                      # where Tesseract's right half began
    new = [r for r in fw.values() if r["id"].startswith("t2-p0405-")]
    gut = (max(r["lbox"][2] for r in new if r["col"] == "L") + min(r["lbox"][0] for r in new if r["col"] == "R")) // 2
    x0, y0 = min(r["lbox"][0] for r in new) - 12, min(r["lbox"][1] for r in new) - 8
    x1, y1 = max(r["lbox"][2] for r in new) + 12, max(r["lbox"][3] for r in new) + 8
    k = 2
    s = im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * k, (y1 - y0) * k), Image.LANCZOS)
    d = ImageDraw.Draw(s)
    for x, c in ((cut, RED), (gut, GREEN)):
        d.line([((x - x0) * k, 0), ((x - x0) * k, s.height)], fill=c, width=3)
    s.save(out / "fullwidth-gutter.png")
    print("fullwidth-gutter.png", s.size, "cut", cut, "gutter", gut)


if __name__ == "__main__":
    main()
