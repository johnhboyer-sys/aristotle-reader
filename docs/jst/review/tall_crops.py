"""Show each unruled card's line with the printed lines above and below it, faded.

    uv run -q --with pillow python -I docs/jst/review/tall_crops.py QDIR RULINGS.json

A word VN has that the reader's line lacks is often on the line above or below (a line
the OCR never read, a word broken at the line end), and John flagged page 21's cards
mostly for crops too tight to tell.  The crop keeps its width (line_review.ink_box) and
grows by the column's neighbouring lines, up to twice the line's height each way; the
rows outside the card's line are blended halfway to white.  The card's line keeps its
drawn size (line_h), and line_y keeps the word highlight on it.  The old crop is kept
as crops/ID.line.png; cards already tall, ruled, or with no crop_box are left alone.
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import line_review as LR  # noqa: E402

W = Path("sources/john-of-st-thomas-vetera-novis/scan/work")
SCAN = Path("sources/john-of-st-thomas-vetera-novis/scan")


def tall_box(box, me, col_boxes, H):
    """box: the card's crop; me: its line box; col_boxes: the column's line boxes."""
    h = me[3] - me[1]
    above = [b for b in col_boxes if b[3] <= me[1] + 2 and b[1] < me[1] - 2]
    below = [b for b in col_boxes if b[1] >= me[3] - 2 and b[3] > me[3] + 2]
    top = max(min(b[1] for b in above[-1:]) if above else me[1] - h, me[1] - 2 * h) - 4
    bot = min(max(b[3] for b in below[:1]) if below else me[3] + h, me[3] + 2 * h) + 4
    return [box[0], max(0, min(box[1], top)), box[2], min(H, max(box[3], bot))]


def main():
    from PIL import Image
    qdir, rulings = Path(sys.argv[1]), Path(sys.argv[2])
    q = json.load(open(qdir / "queue.json"))
    ruled = json.load(open(rulings)) if rulings.exists() else {}
    pdfs = {f"t{p.name.split(']-')[1][0]}": p for p in SCAN.glob("*.pdf") if "]-" in p.name}
    pages = {(e["tome"], e["page"]) for e in q["entries"]}
    cols = {}
    for l in map(json.loads, open(W / "cmp-kraken/lines.jsonl", encoding="utf-8")):
        if (l["tome"], l["page"]) in pages:
            cols.setdefault((l["tome"], l["page"], l["col"]), []).append(l["lbox"])
    n = 0
    for e in q["entries"]:
        if e["id"] in ruled or e.get("line_y") or not e.get("crop_box") or "gap" in e:
            continue
        img = Image.open(LR.page_image(pdfs[e["tome"]], e["page"], W / "john-q/pages")).convert("RGB")
        old = e["crop_box"]
        col = sorted(cols.get((e["tome"], e["page"], e["col"]), []), key=lambda b: b[1])
        box = tall_box(old, e["lbox"], col, img.height)
        crop = img.crop(box)
        white = Image.new("RGB", crop.size, "white")
        faded = Image.blend(crop, white, 0.5)
        y0, y1 = old[1] - box[1], old[3] - box[1]
        faded.paste(crop.crop((0, y0, crop.width, y1)), (0, y0))
        src = qdir / "crops" / f"{e['id']}.png"
        keep = qdir / "crops" / f"{e['id']}.line.png"
        if not keep.exists():
            src.replace(keep)
        faded.save(src)
        hgt = box[3] - box[1]
        e["line_h"] = old[3] - old[1]
        e["line_y"] = [round(y0 / hgt, 4), round((hgt - y1) / hgt, 4)]   # top and bottom of the line, as fractions
        e["crop"], e["crop_box"], e["line_box"] = [box[2] - box[0], hgt], box, old
        n += 1
    (qdir / "queue.json").write_text(json.dumps(q, ensure_ascii=False, indent=0))
    print(n, "cards given the lines around them")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        col = [[0, 100, 300, 118], [0, 121, 300, 139], [0, 142, 300, 160]]
        assert tall_box([0, 115, 300, 145], col[1], col, 999) == [0, 96, 300, 164]
        assert tall_box([0, 94, 300, 124], col[0], col, 999) == [0, 78, 300, 143]   # column top: one line height
        print("selftest ok")
    else:
        main()
