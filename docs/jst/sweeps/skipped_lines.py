"""Printed lines Tesseract never found: ink rows in the gaps between its line boxes.

    uv run -q --with pillow python -I docs/jst/sweeps/skipped_lines.py [--selftest]

Faint lines (t2 p. 319 R, t2 p. 873 R, t3 p. 405 L) got no Tesseract box, so neither
kraken nor Opus was shown them, and VN, made from the same scans, dropped them too.
For each column of cmp-kraken/lines.jsonl, a gap between two boxes taller than 1.7 line
spacings is scanned row by row: a run of rows with ink across the column, at least 40% of
a line's height tall, is a printed line no reader saw (or a heading, which VN may have).
Writes scan/work/sweeps/skipped-lines.jsonl: one record per gap with ink rows, with the
gap's box, for an Opus read and a check against VN.
"""
import collections, json, statistics, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "review"))
from line_review import page_image  # noqa: E402

ROOT = HERE.parents[2]
S = ROOT / "sources/john-of-st-thomas-vetera-novis/scan"
W = S / "work"
DARK, ROW_SHARE, TALL, SPACING = 110, 0.03, 0.4, 1.7


def text_rows(prof, width, h):
    """Runs of rows whose dark-pixel count is at least ROW_SHARE of the width, at least
    TALL of a line's height tall: [(start, end)] in profile rows."""
    runs, s = [], None
    for y, n in enumerate(prof + [0]):
        on = n >= ROW_SHARE * width
        if on and s is None:
            s = y
        elif not on and s is not None:
            if y - s >= TALL * h:
                runs.append((s, y))
            s = None
    return runs


def selftest():
    w, h = 400, 20
    blank, line = [0] * 10, [40] * 14
    assert text_rows(blank + line + blank, w, h) == [(10, 24)]
    assert text_rows(blank + [40] * 3 + blank, w, h) == []          # a rule, not a line
    assert text_rows(blank + [5] * 14 + blank, w, h) == []          # specks
    assert text_rows(line + blank + line, w, h) == [(0, 14), (24, 38)]
    print("selftest passed")


def main():
    selftest()
    if "--selftest" in sys.argv:
        return
    from PIL import Image
    by_col = collections.defaultdict(list)
    for l in open(W / "cmp-kraken/lines.jsonl", encoding="utf-8"):
        r = json.loads(l); by_col[(r["tome"], r["page"], r["col"])].append(r)
    pdfs = {t: next(S.glob(f"Poinsot*-{n}-*.pdf")) for t, n in (("t1", 1), ("t2", 2), ("t3", 3))}
    pages = collections.defaultdict(list)
    for k, rs in by_col.items():
        if len(rs) >= 10:
            pages[k[:2]].append(k)
    out, tally = [], collections.Counter()
    for (t, p), ks in sorted(pages.items()):
        im = Image.open(page_image(pdfs[t], p, W / "john-q/pages")).convert("L")
        for k in ks:
            rs = sorted(by_col[k], key=lambda r: r["lbox"][1])
            sp = statistics.median(b["lbox"][1] - a["lbox"][1] for a, b in zip(rs, rs[1:]))
            h = statistics.median(r["lbox"][3] - r["lbox"][1] for r in rs)
            x0 = statistics.median(r["lbox"][0] for r in rs); x1 = statistics.median(r["lbox"][2] for r in rs)
            tally["columns examined"] += 1
            for a, b in zip(rs, rs[1:]):
                if b["lbox"][1] - a["lbox"][1] < SPACING * sp:
                    continue
                tally["gaps examined"] += 1
                ya, yb = a["lbox"][3] + 2, b["lbox"][1] - 2
                if yb - ya < TALL * h:
                    continue
                strip = im.crop((int(x0), ya, int(x1), yb))
                prof = [sum(strip.crop((0, y, strip.width, y + 1)).histogram()[:DARK]) for y in range(strip.height)]
                runs = text_rows(prof, strip.width, h)
                if runs:
                    tally["gaps with ink rows"] += 1; tally["ink rows"] += len(runs)
                    out.append({"after": a["id"], "before": b["id"], "rows": len(runs),
                                "box": [int(x0), ya + runs[0][0] - 3, int(x1), ya + runs[-1][1] + 3],
                                "vn_before": " ".join(w for w, _ in a["vn"]), "vn_after": " ".join(w for w, _ in b["vn"])})
    if not tally["gaps examined"]:
        raise SystemExit("examined nothing")
    (W / "sweeps").mkdir(exist_ok=True)
    with open(W / "sweeps/skipped-lines.jsonl", "w") as f:
        for x in out:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    for k, v in sorted(tally.items()):
        print(f"{v:>7}  {k}")
    for i in ("t2-p0319-R-21", "t2-p0873-R-10", "t3-p0405-L-23"):    # the three known cases
        print(i, "found" if any(x["after"] == i for x in out) else "MISSED")


if __name__ == "__main__":
    main()
