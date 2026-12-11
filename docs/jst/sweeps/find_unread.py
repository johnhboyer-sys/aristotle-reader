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
  - it lies no more than 1.3 line spacings above the column's first body line (a missed
    first line; read_unread.py marks one that reads like a running head);
    below the last, only lines that follow on at under 1.45 line spacings each count
    (the footnotes start after a wider gap, at the rule);
  - it is not in small type: at least 0.7 of the median height of the blla boxes that
    match the column's Tesseract lines;
  - it is at least an eighth of the column wide (narrower: a margin number).
Boxes for one printed line that overlap in height are merged.
Each record names the Tesseract lines above and below it, which is where VN's words
for it now sit, unboxed.  After them come the boxes of hand-boxes.json (hand_records):
lines these rules miss, cut from the page image by eye.  Pages with no Tesseract lines
(plates, title pages) are skipped; so is a page whose seg file is missing or empty, and
the count says so.
"""
import collections, json, sys
from pathlib import Path

W = Path("sources/john-of-st-thomas-vetera-novis/scan/work")
HAND = Path(__file__).parent / "hand-boxes.json"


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


def merge(boxes):
    """Boxes for one printed line (overlapping in height) as one, until none overlap."""
    out = [list(b) for b in boxes]
    joined = True
    while joined:
        joined = False
        for i in range(len(out)):
            for j in range(i + 1, len(out)):
                if y_overlap(out[i], out[j]):
                    a, b = out[i], out.pop(j)
                    out[i] = [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]
                    joined = True
                    break
            if joined:
                break
    return out


def unread_on_page(K, T, tome_step=30, tally=None):
    """K: blla boxes cut at the gutter, [(col, box)]; T: Tesseract body lines of the page;
    tome_step: the tome's median line spacing, for a column with under five lines.
    Returns [(col, box, above_id, below_id)]."""
    tally = tally if tally is not None else collections.Counter()
    out = []
    for col in ("L", "R"):
        TC = sorted((d for d in T if d["col"] == col and d.get("lbox")), key=lambda d: d["lbox"][1])
        if not TC:
            if any(c == col for c, _ in K):
                tally["columns with blla lines and no Tesseract line (not examined)"] += 1
            continue
        KC = [b for c, b in K if c == col]
        x0, x1 = min(d["lbox"][0] for d in TC), max(d["lbox"][2] for d in TC)
        ys = [d["lbox"][1] for d in TC]
        steps = sorted(b - a for a, b in zip(ys, ys[1:]) if b > a)
        # a short column's own spacing can be a gap's (unread_sides in build_ledger.py)
        # four lines' three spacings can't outvote a gap: Grok (12-11) made columns that fail
        # either way (>= 3 or >= 4), and neither changes a box on any page of the scan
        step = steps[len(steps) // 2] if len(steps) >= 4 else tome_step
        top = TC[0]["lbox"][1] - 1.3 * step
        matched = [b[3] - b[1] for b in KC if any(y_overlap(b, d["lbox"]) for d in TC)]
        if not matched:
            tally["columns where no blla box matches a Tesseract line (small-type test off)"] += 1
        hm = sorted(matched)[len(matched) // 2] if matched else 0
        keep = []
        for b in KC:
            if b[1] < top or not x_inside(b, x0, x1) or b[2] - b[0] < 0.12 * (x1 - x0):
                continue
            if any(y_overlap(b, d["lbox"]) for d in TC):
                continue
            if hm and b[3] - b[1] < 0.7 * hm:
                continue
            keep.append(b)
        keep = merge(keep)   # blla can give one printed line two or three overlapping boxes
        # below the last read line only lines that follow on at the column's spacing are
        # body, however many; the footnotes start after a wider gap (the rule).  No fixed
        # depth bounds the foot: a bound of two spacings cut it at +u3 (t1 pdf p. 108 R)
        # Where no box matched a line (hm 0) type size can't be told, and the old bound of
        # two spacings below the last line stands.  (A box blla drew over two lines, t1 pdf
        # p. 164 R, ends the chain: letting the next line sit on its bottom edge also let
        # whole footnote blocks in, whose boxes overlap.)
        foot_y, chained = TC[-1]["lbox"][1], []
        floor = TC[-1]["lbox"][3] + 2 * step if not hm else float("inf")
        for b in sorted(keep, key=lambda b: b[1]):
            if b[1] <= foot_y:
                chained.append(b)
            elif b[1] <= floor and b[1] - foot_y <= 1.45 * step:
                chained.append(b); foot_y = b[1]
        for b in chained:
            above = [d for d in TC if d["lbox"][1] < b[1]]
            below = [d for d in TC if d["lbox"][1] > b[1]]
            out.append((col, b, above[-1]["id"] if above else None, below[0]["id"] if below else None))
    return out


def hand_records(hand, lines, own):
    """Records for hand-boxes.json's boxes: printed lines no rule above reaches (each cut
    from the page image by eye; the rules that would find them let footnotes in).  Named
    like the finder's own (the Tesseract lines above and below).  read_unread.py numbers a
    gap's lines by their tops, so a hand box must lie below every own record it shares a
    neighbour with, or that record's id would move; and it must not sit on a read line."""
    out = []
    for h in hand:
        T = [d for d in lines.get((h["tome"], h["page"]), []) if d["col"] == h["col"] and d.get("lbox")]
        b, where = h["box"], f"hand box {h['tome']} p. {h['page']} {h['col']} {h['box']}"
        if not T:
            raise SystemExit(f"{where}: no Tesseract line in its column")
        hit = [d["id"] for d in T if y_overlap(b, d["lbox"])]
        if hit:
            raise SystemExit(f"{where}: overlaps a read line ({hit[0]})")
        above = [d for d in sorted(T, key=lambda d: d["lbox"][1]) if d["lbox"][1] < b[1]]
        below = [d for d in sorted(T, key=lambda d: d["lbox"][1]) if d["lbox"][1] > b[1]]
        r = {"tome": h["tome"], "page": h["page"], "col": h["col"], "box": b,
             "above": above[-1]["id"] if above else None, "below": below[0]["id"] if below else None}
        anchor = r["above"] or r["below"]
        late = [o["box"][1] for o in own if (o["tome"], o["page"], o["col"]) == (r["tome"], r["page"], r["col"])
                and (o["above"] or o["below"]) == anchor and o["box"][1] >= b[1]]
        if late:
            raise SystemExit(f"{where}: above an own record of the gap after {anchor} (top {late[0]})")
        out.append(r)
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
    tome_step = {}
    for t in ("t1", "t2", "t3"):
        st = []
        for (tt, _), T in lines.items():
            if tt != t:
                continue
            for c in ("L", "R"):
                ys = sorted(d["lbox"][1] for d in T if d["col"] == c and d.get("lbox"))
                st += [b - a for a, b in zip(ys, ys[1:]) if b > a]
        tome_step[t] = sorted(st)[len(st) // 2] if st else 30
    own = []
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
            for col, b, above, below in unread_on_page(cut(boxes, gut[(tome, page)]), T, tome_step[tome], tally):
                own.append({"tome": tome, "page": page, "col": col, "box": b, "above": above, "below": below})
                f.write(json.dumps(own[-1]) + "\n")
                tally["unread lines"] += 1
        for r in hand_records(json.load(open(HAND, encoding="utf-8")), lines, own):
            f.write(json.dumps(r) + "\n")
            tally["unread lines from hand-boxes.json"] += 1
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
    assert merge([[0, 100, 9, 118], [0, 122, 9, 140], [0, 105, 9, 135]]) == [[0, 100, 9, 140]]
    T2 = [{"id": "c-L-00", "col": "L", "lbox": [100, 100, 400, 120]}, {"id": "c-L-01", "col": "L", "lbox": [100, 130, 400, 150]},
          {"id": "c-L-02", "col": "L", "lbox": [100, 190, 400, 210]}]
    got2 = [(b[1], a, z) for _, b, a, z in unread_on_page([("L", [100, 70, 400, 90]), ("L", [100, 160, 400, 180]),
                                                            ("L", [100, 240, 400, 260])], T2, tome_step=30)]
    assert got2 == [(70, None, "c-L-00"), (160, "c-L-01", "c-L-02")], got2   # short column: the tome's spacing
    got = [(b[1], a, z) for _, b, a, z in unread_on_page(K, T)]
    assert got == [(250, "x-L-04", "x-L-06"), (400, "x-L-09", None)], got
    assert [b for _, b, _, _ in unread_on_page(K, T)][0] == [100, 250, 400, 276]
    assert cut([[100, 10, 700, 30]], 400) == [("L", [100, 10, 400, 30]), ("R", [400, 10, 700, 30])]
    # Tesseract stops at line 9 of a column whose foot runs six lines more (t1 pdf p. 108 R):
    # the whole foot is body, however far below the last read line; the footnotes after the
    # rule (a gap of 2.3 spacings, body-height boxes included) are not
    T3 = [{"id": f"f-R-{i:02d}", "col": "R", "lbox": [600, 100 + 30 * i, 900, 120 + 30 * i]} for i in range(10)]
    K3 = [("R", [600, 100 + 30 * i, 900, 120 + 30 * i]) for i in range(16)]
    K3 += [("R", [600, 619 + 30 * i, 900, 639 + 30 * i]) for i in range(2)]   # footnotes, body height
    K3 += [("R", [600, 679, 900, 691])]                                       # a footnote in small type
    got3 = [(b[1], a, z) for _, b, a, z in unread_on_page(K3, T3)]
    assert got3 == [(100 + 30 * i, "f-R-09", None) for i in range(10, 16)], got3
    # a gap of two spacings inside the foot ends it, as the rule does: blla's boxes cannot
    # tell a missed line from the footnotes' gap, which is 2 to 2.5 spacings on most pages
    K4 = [("R", [600, 100 + 30 * i, 900, 120 + 30 * i]) for i in (10, 11, 13, 14)]
    assert [b[1] for _, b, _, _ in unread_on_page(K4, T3)] == [400, 430], unread_on_page(K4, T3)
    # (Grok 12-11) no blla box matches a Tesseract line, so type size can't be told: the foot
    # keeps the old bound of two spacings below the last line
    K6 = [("R", [600, 400 + 30 * i, 900, 412 + 30 * i]) for i in range(4)]            # no box over a read line
    assert [b[1] for _, b, _, _ in unread_on_page(K6, T3)] == [400, 430], unread_on_page(K6, T3)
    # hand boxes (hand-boxes.json): lines no rule reaches, appended after the finder's own
    # records with their neighbours named the same way; an own record keeps its id
    own = [{"tome": "t1", "page": 3, "col": "L", "box": [100, 430, 400, 450], "above": "x-L-09", "below": None}]
    hand = [{"tome": "t1", "page": 3, "col": "L", "box": [100, 470, 400, 490], "why": "foot"},
            {"tome": "t1", "page": 3, "col": "L", "box": [100, 70, 400, 90], "why": "top"}]
    got = hand_records(hand, {("t1", 3): T}, own)
    assert got == [{"tome": "t1", "page": 3, "col": "L", "box": [100, 470, 400, 490], "above": "x-L-09", "below": None},
                   {"tome": "t1", "page": 3, "col": "L", "box": [100, 70, 400, 90], "above": None, "below": "x-L-00"}], got
    for bad, why in (([100, 400, 400, 420], "above an own record"),    # would take +u1 from the record at 430
                     ([100, 158, 400, 178], "a read line")):           # x-L-02's height: not an unread line
        try:
            hand_records([{"tome": "t1", "page": 3, "col": "L", "box": bad, "why": ""}], {("t1", 3): T}, own)
            raise AssertionError(f"{why}: passed")
        except SystemExit as e:
            assert why in str(e), e
    print("selftest ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--selftest"]:
        selftest()
    elif len(a) == 2:
        main(*a)
    else:
        raise SystemExit(__doc__)
