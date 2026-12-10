"""Figure for the process page's bad-box step.

    uv run -q --with pillow python -I docs/jst/process/figures_badbox.py OUT_DIR

  badbox-boxes.png   t2 pdf p. 71 L 19 twice: the old line box (red; kraken read
                     "cipium generationi") and the padded column-width box (green; kraken
                     read "cipium generationis substantialis. Et", as VN has it)
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "docs/jst/review"))
from line_review import page_image  # noqa: E402

S = ROOT / "sources/john-of-st-thomas-vetera-novis/scan"
W = S / "work"
ID = "t2-p0071-L-19"


def box(path):
    for l in open(path):
        if f'"{ID}"' in l[:40]:
            return json.loads(l)["lbox"]
    raise SystemExit(f"{ID} not in {path}")


def main():
    from PIL import Image, ImageDraw
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    t, p = ID.split("-")[0], int(ID.split("-")[1][1:])
    boxes = [box(W / "cmp-kraken/lines.jsonl"), box(W / f"badbox-out/run3/{t}.jsonl")]
    colours = [(200, 40, 40), (30, 140, 60)]
    pdf = next(f for f in S.glob("*.pdf") if re.search(rf"\]-{t[1]}-", f.name))
    page = Image.open(page_image(pdf, p, W / "john-q/pages")).convert("RGB")
    x0, y0, x1, y1 = boxes[1][0] - 20, boxes[1][1] - 10, boxes[1][2] + 20, boxes[1][3] + 10
    k, gap = 3, 14
    strip = (x1 - x0) * k, (y1 - y0) * k
    im = Image.new("RGB", (strip[0], len(boxes) * strip[1] + (len(boxes) - 1) * gap), "white")
    for n, (b, c) in enumerate(zip(boxes, colours)):
        s = page.crop((x0, y0, x1, y1)).resize(strip, Image.LANCZOS)
        ImageDraw.Draw(s).rectangle([(b[0] - x0) * k, (b[1] - y0) * k, (b[2] - x0) * k, (b[3] - y0) * k], outline=c, width=4)
        im.paste(s, (0, n * (strip[1] + gap)))
    im.save(out / "badbox-boxes.png")
    print("badbox-boxes.png", im.size)


if __name__ == "__main__":
    main()
