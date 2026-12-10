"""Body lines whose Tesseract box leaves ink out: words none of the readers was shown.

    uv run -q --with pillow python -I docs/jst/sweeps/ink_outside_box.py

For each line of cmp-kraken/lines.jsonl, looks at the strip between its box and its
column's edge (line_review.column_edges' median), on the middle 60% of the line's height
(clear of the lines above and below), and counts dark pixels. Ink there means the box
stops short (right) or starts late (left) of printed letters: Tesseract, kraken, and Opus
read crops cut from that box. The gutter numbers stand outside the column edge, so the
strip stops at the edge. Writes scan/work/sweeps/ink-outside-box.jsonl.
"""
import collections, json, statistics, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "review"))
from line_review import page_image  # noqa: E402

ROOT = HERE.parents[2]
S = ROOT / "sources/john-of-st-thomas-vetera-novis/scan"
W = S / "work"
DARK, MIN_PX, GAP = 110, 25, 4


def main():
    from PIL import Image
    lines = [json.loads(l) for l in open(W / "cmp-kraken/lines.jsonl", encoding="utf-8")]
    by_page = collections.defaultdict(list)
    for r in lines:
        by_page[(r["tome"], r["page"])].append(r)
    pdfs = {t: next(S.glob(f"Poinsot*-{n}-*.pdf")) for t, n in (("t1", 1), ("t2", 2), ("t3", 3))}
    out, tally = [], collections.Counter()
    for (t, p), rs in sorted(by_page.items()):
        im = Image.open(page_image(pdfs[t], p, W / "john-q/pages")).convert("L")
        cols = collections.defaultdict(list)
        for r in rs:
            cols[r["col"]].append(r["lbox"])
        edge = {c: (statistics.median(b[0] for b in v), statistics.median(b[2] for b in v)) for c, v in cols.items() if len(v) >= 5}
        tally["pages"] += 1
        for r in rs:
            e = edge.get(r["col"])
            if not e:
                tally["lines on a column too short to have edges"] += 1; continue
            tally["lines examined"] += 1
            x0, y0, x1, y1 = r["lbox"]
            h = y1 - y0; ya, yb = y0 + int(0.2 * h), y1 - int(0.2 * h)
            def ink(a, b):
                a, b = max(0, int(a)), min(im.width, int(b))
                return sum(im.crop((a, ya, b, yb)).histogram()[:DARK]) if b - a > 2 and yb > ya else 0
            right, left = ink(x1 + GAP, e[1] + 2), ink(e[0] - 2, x0 - GAP)
            if right >= MIN_PX or left >= MIN_PX:
                side = "both" if right >= MIN_PX and left >= MIN_PX else "right" if right >= MIN_PX else "left"
                tally[f"ink outside the box: {side}"] += 1
                out.append({"id": r["id"], "side": side, "right_px": right, "left_px": left,
                            "short_right": round(e[1] - x1), "late_left": round(x0 - e[0]),
                            "ocr": " ".join(w for w, _ in r["ocr"]), "vn": " ".join(w for w, _ in r["vn"])})
    (W / "sweeps").mkdir(exist_ok=True)
    with open(W / "sweeps/ink-outside-box.jsonl", "w") as f:
        for x in out:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    for k, v in sorted(tally.items()):
        print(f"{v:>7}  {k}")
    if not tally["lines examined"]:
        raise SystemExit("examined nothing")


if __name__ == "__main__":
    main()
