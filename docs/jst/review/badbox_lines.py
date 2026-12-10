"""Column-width boxes for the lines whose Tesseract box stopped short or ran into the
other column (adj-out/badbox-lines.json, from bad_boxes.py), for align_check.py.

    python3 -I docs/jst/review/badbox_lines.py

Each new box keeps the line's top and bottom and runs from the column's left edge to
its right edge, padded as read_kraken.py pads (10 px across, 6 up and down): the medians of that column's other line boxes (lines of under half the
median width, like a paragraph's last line, left out of the medians). Writes
scan/work/badbox-align-lines.jsonl in align_lines.py's form (id, lbox, text: kraken's
old reading, vn: VN's words) and prints the widening per line.
"""
import json, statistics as St
from collections import defaultdict
from pathlib import Path

W = Path("sources/john-of-st-thomas-vetera-novis/scan/work")
PAD_X, PAD_Y = 10, 6   # as read_kraken.py
GUTTER = 12            # px past the column's median edge that is still the column (bad_boxes.py)


def main():
    bad = set(json.load(open(W / "adj-out/badbox-lines.json")))
    if not bad:
        raise SystemExit("badbox-lines.json is empty: examined nothing")
    col, rows = defaultdict(list), {}
    for r in map(json.loads, open(W / "cmp-kraken/lines.jsonl")):
        col[(r["tome"], r["page"], r["col"])].append(r)
        if r["id"] in bad:
            rows[r["id"]] = r
    missing = bad - set(rows)
    if missing:
        raise SystemExit(f"{len(missing)} bad-box ids not in cmp-kraken/lines.jsonl, e.g. {sorted(missing)[:3]}")
    out, moved = [], []
    for i in sorted(bad):
        r = rows[i]
        others = [o["lbox"] for o in col[(r["tome"], r["page"], r["col"])] if o["id"] not in bad]
        wmed = St.median(b[2] - b[0] for b in others)
        full = [b for b in others if b[2] - b[0] >= wmed / 2]
        x0, x1 = int(St.median(b[0] for b in full)), int(St.median(b[2] for b in full))
        b = r["lbox"]
        # the line's own edge where it lies outside the median but not in the gutter (a
        # median edge cuts the first letter of a line that starts further out), then the
        # padding read_kraken.py gave every box (the model was trained on padded crops)
        left = b[0] if x0 - GUTTER <= b[0] < x0 else x0
        right = b[2] if x1 < b[2] <= x1 + GUTTER else x1
        nb = [left - PAD_X, b[1] - PAD_Y, right + PAD_X, b[3] + PAD_Y]
        moved.append((i, nb[0] - b[0], nb[2] - b[2]))
        out.append({"id": i, "lbox": nb, "text": " ".join(w for w, _ in r["ocr"]), "vn": [w for w, _ in r["vn"]]})
    (W / "badbox-align-lines.jsonl").write_text("".join(json.dumps(o, ensure_ascii=False) + "\n" for o in out))
    big = sorted(moved, key=lambda m: -max(abs(m[1]), abs(m[2])))
    print(len(out), "lines ->", W / "badbox-align-lines.jsonl")
    print("largest moves (left edge, right edge, px):", big[:5])
    print("unmoved:", sum(1 for m in moved if not m[1] and not m[2]))


if __name__ == "__main__":
    main()
