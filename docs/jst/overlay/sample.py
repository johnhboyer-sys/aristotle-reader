"""One picture of the overlay on lines John has ruled: the corrected text, then VN's wrong word set back.

    KRAKEN_PYTHON docs/jst/overlay/sample.py OUT.png [ID,ID,...]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import columns as C, measure as M, page as P, pick, type_fit as tf


def main():
    out, ty, fix = Path(sys.argv[1]), tf.Type.load(C.OUT / "type.npz"), pick.confirmed()
    tmp, got = C.OUT / "sample", []
    tmp.mkdir(exist_ok=True)
    for p in pick.test_pages():
        if len(got) >= 12: break
        for side in "LR":
            col, _ = C.column(p, side)
            if not any(l["id"] in fix for l in col): continue
            here = tf.set_column(col, ty)
            for l in col:
                if l["id"] not in fix: continue
                vn, right = fix[l["id"]]; text = l["text"]; t = M.vn_back(text, vn, right)
                if t is None: continue
                P.pictures(l, here, tmp); (tmp / f"{l['id']}.png").rename(tmp / f"{l['id']}-right.png")
                M.reset(l, t, here); P.pictures(l, here, tmp); M.reset(l, text, here)
                got.append((l["id"], vn, right)); print(*got[-1], flush=True)
    pick_ = sys.argv[2].split(",") if len(sys.argv) > 2 else [g[0] for g in got]
    f, W, H = ImageFont.truetype("/System/Library/Fonts/Supplemental/Georgia.ttf", 24), 1180, 225
    got = [g for g in got if g[0] in pick_]
    im = Image.new("RGB", (W, H * len(got)), "white"); d = ImageDraw.Draw(im)
    for k, (i, vn, right) in enumerate(got):
        y = H * k
        d.text((20, y + 10), f"Scan page {int(i[4:8])}, line {int(i[11:])}. Print: {right}. Vetera Novis: {vn}.", fill="#555", font=f)
        for n, (tag, name) in enumerate((("-right", "print"), ("", "VN"))):
            g = Image.open(tmp / f"{i}{tag}.png"); g = g.crop((0, 0, g.width, 78))
            im.paste(g, (95, y + 46 + 82 * n)); d.text((20, y + 66 + 82 * n), name, fill="#555", font=f)
    im.save(out)


if __name__ == "__main__":
    main()
