"""Recut line crops whose Tesseract line box takes in a gutter line number (5, 10, ...).

Usage: python trim_gutter.py WORK_DIR SCAN_DIR --gt GT_DIR [GT_DIR ...] --q QDIR [QDIR ...] [--dry]

The ground truth leaves the number out, so the image must too. Position alone does
not tell a gutter number from a citation number ending a justified line (their overhangs
overlap), so the ground truth decides: a number Tesseract read as a word of its own is
a gutter number when, without it, Tesseract's edge word folds close to the ground
truth's edge word (half its letters or more in common: Tesseract misreads that
word too). A right-column line is then cut from its first real word, a left-column
line to its last; the padding on that side stays inside the gap. A number fused to a
word ("10licet") has no clean cut: those ids go to docs/jst/rulings/bad-crops.txt. Rewrites
QDIR/crops/<id>.png in place (through symlinks) for every id it finds there.
"""
import argparse, difflib, json, re, sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "compare"))
sys.path.insert(0, str(HERE))
import compare_vn_ocr as C  # noqa: E402
from line_review import page_image  # noqa: E402

PAD_Y, PAD_X = 6, 10


def main():
    from PIL import Image
    ap = argparse.ArgumentParser()
    ap.add_argument("work"); ap.add_argument("scan")
    ap.add_argument("--gt", nargs="+", required=True); ap.add_argument("--q", dest="qdirs", nargs="+", required=True)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    work = Path(a.work)
    pdfs = {f"t{m.group(1)}": p for p in Path(a.scan).glob("*.pdf") if (m := re.search(r"\]-(\d)-", p.name))}
    gt = {}
    for d in a.gt:
        for f in Path(d).glob("*.gt.txt"):
            gt[f.name[:-7]] = f.read_text(encoding="utf-8").split()
    where = {}
    for q in a.qdirs:
        for e in json.loads((Path(q) / "queue.json").read_text())["entries"]:
            if not re.search(r"-n\d\d$", e["id"]):
                if e["id"] in gt:
                    where.setdefault(e["id"], Path(q) / "crops" / f"{e['id']}.png")
    pages = {}
    for i in where:
        t, p, s, l = i.split("-")
        pages.setdefault((t, int(p[1:]), s), []).append((int(l), i))
    splits = {t: {r["page"]: r for r in json.loads((work / "out" / t / "split.json").read_text())} for t in ("t1", "t2", "t3")}
    cut, fused = 0, []
    cache = work / "trim-pages"; cache.mkdir(exist_ok=True)
    for (t, p, s), ls in sorted(pages.items()):
        rec = splits[t][p]
        body = list(C.parse_hocr(work / "out" / t / f"p{p:04d}-{s}.hocr"))
        while body and C.is_head(body[0]) and body[0]["bbox"][1] < 0.2 * rec["h"]:
            body.pop(0)
        off = rec["gutter"] if s == "R" else 0
        for l, i in ls:
            w = body[l]["words"]
            st = C.strip_gutter_numbers(w, s)
            if len(st) == len(w) and st[0][0] == w[0][0] and st[-1][0] == w[-1][0]:
                continue
            if len(st) == len(w):          # number fused to a word: no clean cut
                fused.append(i)
                if a.dry: print("fused", i)
                continue
            mine, theirs = (st[0][0], gt[i][0]) if s == "R" else (st[-1][0], gt[i][-1])
            fm, ft = C.fold(mine), C.fold(theirs)
            if not fm or not ft or difflib.SequenceMatcher(None, fm, ft).ratio() < 0.5:   # the number is the line's own text
                if a.dry: print("kept", i, w[0][0] if s == "R" else w[-1][0], "|", theirs)
                continue
            x0, y0, x1, y1 = body[l]["bbox"]
            if s == "R":                   # number is the first word
                gap = st[0][1][0] - w[0][1][2]
                x0 = st[0][1][0] - max(0, min(PAD_X, gap // 2)) + PAD_X
            else:                          # number is the last word
                gap = w[-1][1][0] - st[-1][1][2]
                x1 = st[-1][1][2] + max(0, min(PAD_X, gap // 2)) - PAD_X
            if a.dry:
                print("cut", i); cut += 1; continue
            img = Image.open(page_image(pdfs[t], p, cache))
            box = (max(0, x0 + off - PAD_X), max(0, y0 - PAD_Y), min(img.width, x1 + off + PAD_X), min(img.height, y1 + PAD_Y))
            img.crop(box).save(where[i].resolve())
            cut += 1
    print(f"{cut} crops recut; {len(fused)} fused (bad crops)")
    if fused and not a.dry:
        bad = HERE.parent / "rulings" / "bad-crops.txt"
        have = set(bad.read_text().split())
        bad.write_text("".join(x + "\n" for x in sorted(have | set(fused))))


if __name__ == "__main__":
    main()
