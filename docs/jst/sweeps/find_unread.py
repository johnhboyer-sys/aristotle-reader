"""Printed body lines Tesseract never read, from kraken's line finder (blla).

    python3 docs/jst/sweeps/find_unread.py SEG_DIR OUT.jsonl
    python3 docs/jst/sweeps/find_unread.py --selftest

SEG_DIR holds <tome>-<page>.json from the jst-seg notebook (build_seg.py): a list of
line boxes [x0, y0, x1, y1] in the page image's pixels, the same frame as
cmp-kraken/lines.jsonl's lbox.  For every page with Tesseract lines, each blla box is
cut at the gutter (blla joins the two columns' lines at one height) and kept when, in
its column,
  - it overlaps no Tesseract line in height (half the smaller box) and sits mostly
    inside the column's width (x overlap at least half the box);
  - it lies below the column's first body line (running heads above are not body);
    below the last, only lines that follow on at under 1.45 line spacings each count
    (the footnotes start after a wider gap, at the rule);
  - it is not in small type: at least 0.7 of the median height of the blla boxes that
    match the column's Tesseract lines;
  - it is at least an eighth of the column wide (narrower: a margin number).
Boxes for one printed line that overlap in height are merged.
Each record names the Tesseract lines above and below it, which is where VN's words
for it now sit, unboxed.  Pages with no Tesseract lines (plates, title pages) are
skipped; so is a page whose seg file is missing or empty, and the count says so.
"""
import collections, json, sys
from pathlib import Path

W = Path("sources/john-of-st-thomas-vetera-novis/scan/work")


def cut(boxes, gutter, slack=12):
    out = []
    for b in boxes:
        if b[0] < gutter - slack and b[2] > gutter + slack:
            out += [("L", [b[0], b[1], gutter, b[3]]), ("R", [gutter, b[1], b[2], b[3]])]
        else:
            out.append(("L" if (b[0] + b[2]) / 2 < gutter else "R", b))
    return out


def y_overlap(a, b):
    return max(0, min(a[3], b[3]) - max(a[1], b[1])) >= 0.5 * min(a[3] - a[1], b[3] - b[1])


def x_inside(b, x0, x1):
    return max(0, min(b[2], x1) - max(b[0], x0)) >= 0.5 * (b[2] - b[0])


def unread_on_page(K, T):
    """K: blla boxes cut at the gutter, [(col, box)]; T: Tesseract body lines of the page.
    Returns [(col, box, above_id, below_id)]."""
    out = []
    for col in ("L", "R"):
        TC = sorted((d for d in T if d["col"] == col and d.get("lbox")), key=lambda d: d["lbox"][1])
        if not TC:
            continue
        KC = [b for c, b in K if c == col]
        x0, x1 = min(d["lbox"][0] for d in TC), max(d["lbox"][2] for d in TC)
        ys = [d["lbox"][1] for d in TC]
        steps = sorted(b - a for a, b in zip(ys, ys[1:]) if b > a)
        step = steps[len(steps) // 2] if steps else 30
        top, bottom = TC[0]["lbox"][1] - 0.5 * step, TC[-1]["lbox"][3] + 2 * step
        matched = [b[3] - b[1] for b in KC if any(y_overlap(b, d["lbox"]) for d in TC)]
        hm = sorted(matched)[len(matched) // 2] if matched else 0
        keep = []
        for b in KC:
            if not (top <= b[1] <= bottom) or not x_inside(b, x0, x1) or b[2] - b[0] < 0.12 * (x1 - x0):
                continue
            if any(y_overlap(b, d["lbox"]) for d in TC):
                continue
            if hm and b[3] - b[1] < 0.7 * hm:
                continue
            # blla can give one printed line two or three overlapping boxes: merge them
            m = next((k for k in keep if y_overlap(b, k)), None)
            if m:
                m[:] = [min(m[0], b[0]), min(m[1], b[1]), max(m[2], b[2]), max(m[3], b[3])]
            else:
                keep.append(list(b))
        # below the last read line only lines that follow on at the column's spacing are
        # body; the footnotes start after a wider gap (the rule)
        foot_y, chained = TC[-1]["lbox"][1], []
        for b in sorted(keep, key=lambda b: b[1]):
            if b[1] <= foot_y:
                chained.append(b)
            elif b[1] - foot_y <= 1.45 * step:
                chained.append(b); foot_y = b[1]
        for b in chained:
            above = [d for d in TC if d["lbox"][1] < b[1]]
            below = [d for d in TC if d["lbox"][1] > b[1]]
            out.append((col, b, above[-1]["id"] if above else None, below[0]["id"] if below else None))
    return out


def main(seg_dir, out_path):
    lines = collections.defaultdict(list)
    for l in open(W / "cmp-kraken/lines.jsonl", encoding="utf-8"):
        d = json.loads(l)
        if d.get("kind", "body") == "body":
            lines[(d["tome"], d["page"])].append(d)
    gut = {}
    for t in ("t1", "t2", "t3"):
        for r in json.load(open(W / f"out/{t}/split.json")):
            if "gutter" in r:
                gut[(t, r["page"])] = r["gutter"]
    tally = collections.Counter()
    with open(out_path, "w", encoding="utf-8") as f:
        for (tome, page), T in sorted(lines.items()):
            p = Path(seg_dir) / f"{tome}-{page:04d}.json"
            if not p.exists():
                tally["pages with no seg file"] += 1
                continue
            boxes = json.load(open(p))
            if not boxes:
                tally["pages with an empty seg file"] += 1
                continue
            if (tome, page) not in gut:
                tally["pages with no gutter"] += 1
                continue
            tally["pages compared"] += 1
            for col, b, above, below in unread_on_page(cut(boxes, gut[(tome, page)]), T):
                f.write(json.dumps({"tome": tome, "page": page, "col": col, "box": b, "above": above, "below": below}) + "\n")
                tally["unread lines"] += 1
    for k, v in tally.items():
        print(f"{v:7d}  {k}")
    if not tally["pages compared"]:
        raise SystemExit("no page compared: wrong SEG_DIR?")


def selftest():
    T = [{"id": f"x-L-{i:02d}", "col": "L", "lbox": [100, 100 + 30 * i, 400, 120 + 30 * i]} for i in range(10)]
    T = [d for d in T if d["id"] != "x-L-05"]                    # Tesseract missed line 5
    K = [("L", [100, 100 + 30 * i, 400, 120 + 30 * i]) for i in range(10)]
    K += [("L", [100, 100 + 30 * 10, 400, 120 + 30 * 10])]        # the column's foot, unread
    K += [("L", [100, 100 + 30 * 11, 400, 110 + 30 * 11])]        # small type below: a footnote
    K += [("L", [100, 100 + 30 * 14, 400, 120 + 30 * 14])]        # far below: not body
    K += [("L", [100, 100 + 30 * 12 + 20, 400, 120 + 30 * 12 + 20])]  # after a gap: a footnote
    K += [("L", [500, 100 + 30 * 5, 800, 120 + 30 * 5])]          # outside the column's width
    K += [("L", [100, 104 + 30 * 5, 380, 126 + 30 * 5])]          # a second box for line 5: merged
    K += [("L", [380, 100 + 30 * 7 + 40, 395, 120 + 30 * 7 + 40])]  # a margin number: too narrow
    got = [(b[1], a, z) for _, b, a, z in unread_on_page(K, T)]
    assert got == [(250, "x-L-04", "x-L-06"), (400, "x-L-09", None)], got
    assert [b for _, b, _, _ in unread_on_page(K, T)][0] == [100, 250, 400, 276]
    assert cut([[100, 10, 700, 30]], 400) == [("L", [100, 10, 400, 30]), ("R", [400, 10, 700, 30])]
    print("selftest ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--selftest"]:
        selftest()
    elif len(a) == 2:
        main(*a)
    else:
        raise SystemExit(__doc__)
