"""Figures for the process page's step 15 (text VN keeps in the wrong place).

    uv run -q --with pillow python -I docs/jst/process/figures_moves.py [OUT_DIR]

  moves-paste.png   t1 pdf p. 564, right column top: the paste point line (green) and the first
                    printed lines of the moved text below it (red)
  moves-order.png   VN's order of the Categories text against the print's, with the move
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "docs/jst/review"))
from line_review import page_image  # noqa: E402

S = ROOT / "sources/john-of-st-thomas-vetera-novis/scan"
W = S / "work"
SANS = "/System/Library/Fonts/Supplemental/Arial.ttf"
SANSB = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
INK, RED, GREEN, GREY = (30, 30, 30), (200, 16, 46), (29, 122, 74), (120, 120, 120)


def paste_figure(out):
    from PIL import Image, ImageDraw
    L = {r["id"]: r for r in map(json.loads, open(W / "cmp-kraken/lines.jsonl"))}
    pdf = next(f for f in S.glob("*.pdf") if re.search(r"\]-1-", f.name))
    im = Image.open(page_image(pdf, 564, W / "john-q/pages")).convert("RGB")
    ids = [f"t1-p0564-R-{n:02d}" for n in range(7, 15)]
    bx = {i: L[i]["lbox"] for i in ids}
    x0 = min(b[0] for b in bx.values()) - 20; x1 = max(b[2] for b in bx.values()) + 20
    y0 = min(b[1] for b in bx.values()) - 14; y1 = max(b[3] for b in bx.values()) + 14
    k = 2
    fig = im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * k, (y1 - y0) * k), Image.LANCZOS)
    d = ImageDraw.Draw(fig, "RGBA")
    for i, b in bx.items():
        n = int(i[-2:])
        if n < 9: continue
        c = GREEN if n == 9 else RED
        d.rectangle([(b[0] - x0) * k, (b[1] - y0) * k, (b[2] - x0) * k, (b[3] - y0) * k],
                    outline=c + (255,), width=3, fill=c + (28,))
    fig.save(out / "moves-paste.png", optimize=True)
    print("paste", fig.size)


def order_figure(out):
    from PIL import Image, ImageDraw, ImageFont
    k = 2; Wd, H = 760, 350
    im = Image.new("RGB", (Wd * k, H * k), "white"); d = ImageDraw.Draw(im)
    f, fb = ImageFont.truetype(SANS, 14 * k), ImageFont.truetype(SANSB, 14 * k)

    def box(x, y, w, h, text, col, fill):
        d.rectangle([x * k, y * k, (x + w) * k, (y + h) * k], outline=col, width=2 * k, fill=fill)
        d.text(((x + 10) * k, (y + h / 2 - 9) * k), text, font=f, fill=INK)

    def col(x, title, blocks):
        d.text((x * k, 14 * k), title, font=fb, fill=INK)
        y = 50
        for text, c, fill in blocks:
            box(x, y, 300, 56, text, c, fill); y += 76
        return y

    pale, rpale = (240, 240, 238), (252, 232, 236)
    gpale = (230, 244, 236)
    col(30, "VN prints", [("cap. 1–4 summaries", GREEN, gpale),
                          ("cap. 5–9 summaries", RED, rpale),
                          ("text between (p. 518 to p. 564)", GREY, pale)])
    col(430, "Reiser prints", [("cap. 1–4 summaries", GREEN, gpale),
                               ("text between (p. 518 to p. 564)", GREY, pale),
                               ("cap. 5–9 summaries (pp. 564–565)", RED, rpale)])
    # arrow from VN's block 2 to the print's block 3
    x0, y0, x1, y1 = 330, 50 + 76 + 28, 430, 50 + 152 + 28
    d.line([(x0 * k, y0 * k), (380 * k, y0 * k), (380 * k, y1 * k), (x1 * k - 6, y1 * k)], fill=RED, width=3 * k)
    d.polygon([(x1 * k, y1 * k), ((x1 - 12) * k, (y1 - 7) * k), ((x1 - 12) * k, (y1 + 7) * k)], fill=RED)
    d.text((30 * k, 305 * k), "The ledger cuts the red block from VN's order and pastes it after",
           font=f, fill=GREY)
    d.text((30 * k, 328 * k), "“quae ex dictis manet probata.”, where the print has it.", font=f, fill=GREY)
    im.save(out / "moves-order.png", optimize=True)
    print("order", im.size)


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs/jst/process/img"
    out.mkdir(parents=True, exist_ok=True)
    paste_figure(out); order_figure(out)


if __name__ == "__main__":
    main()
