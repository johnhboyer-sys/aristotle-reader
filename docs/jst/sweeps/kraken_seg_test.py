"""Does kraken's own line finder (blla) find the lines Tesseract missed?

Test pages are ones where Tesseract is known to have failed: columns whose last
printed line it never boxed (column-foot-hang.jsonl), the gaps VN dropped lines in
(page 20's cards), the three edits garbled by a short line it skipped, pages with
bad boxes, and three control pages.

    python3 -I kraken_seg_test.py pages > PAGES.txt          # the test pages, "tome pdfpage" a line
    KRAKEN_PY kraken_seg_test.py segment PAGES.txt OUT_DIR    # kraken's lines, OUT_DIR/<tome>-<page>.json
    python3 -I kraken_seg_test.py compare PAGES.txt OUT_DIR   # the score
    python3 -I kraken_seg_test.py --selftest

Kraken's lines that cross the gutter are cut there (blla joins two columns' lines that
sit at the same height).  A kraken line matches a Tesseract line in the same column
when they overlap by half the shorter one's height.
"""
import json, random, re, subprocess, sys, tempfile, collections
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
VN = ROOT / "sources/john-of-st-thomas-vetera-novis"
W = VN / "scan/work"


def pages():
    rng = random.Random(20261209)
    hang = [json.loads(l)["after"] for l in open(W / "sweeps/column-foot-hang.jsonl")]
    pick = {"t3-p0390", "t2-p0103", "t1-p0661"}
    pick |= set(rng.sample(sorted({h[:8] for h in hang} - pick), 9))
    out = [(p, "foot") for p in sorted(pick)]
    out += [(p, "gap") for p in ("t2-p0319", "t2-p0348", "t2-p0508", "t2-p0720", "t2-p0873", "t3-p0405")]
    out += [(p, "garbled") for p in ("t2-p0882", "t3-p0398", "t3-p0399")]
    bad = sorted({i[:8] for i in json.load(open(W / "adj-out/badbox-lines.json"))})
    out += [(p, "badbox") for p in rng.sample(bad, 6)]
    known = {p for p, _ in out} | {h[:8] for h in hang} | set(bad)
    body = sorted({json.loads(l)["id"][:8] for l in open(W / "cmp-kraken/lines.jsonl")} - known)
    out += [(p, "control") for p in rng.sample([p for p in body if 60 < int(p[4:]) < 600], 3)]
    for p, why in out:
        print(p[:2], int(p[4:]), why)


def segment(listing, outdir):
    from PIL import Image
    from kraken import blla
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    for line in open(listing):
        tome, page, _ = line.split()
        dest = outdir / f"{tome}-{int(page):04d}.json"
        if dest.exists():
            continue
        pdf = next(p for p in (VN / "scan").glob("*.pdf") if re.search(rf"\]-{tome[1]}-", p.name))
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(["pdfimages", "-f", page, "-l", page, "-png", str(pdf), f"{td}/i"], check=True)
            png = sorted(Path(td).glob("i-*.png"), key=lambda p: p.stat().st_size)[-1]
            seg = blla.segment(Image.open(png))
        rows = []
        for l in seg.lines:
            xs = [p[0] for p in l.boundary]; ys = [p[1] for p in l.boundary]
            rows.append([min(xs), min(ys), max(xs), max(ys)])
        dest.write_text(json.dumps(rows))
        print(dest.name, len(rows), flush=True)


def cut(boxes, gutter, slack=12):
    """Cut every box that crosses the gutter into a left and a right part."""
    out = []
    for b in boxes:
        if b[0] < gutter - slack and b[2] > gutter + slack:
            out += [("L", [b[0], b[1], gutter, b[3]]), ("R", [gutter, b[1], b[2], b[3]])]
        else:
            out.append(("L" if (b[0] + b[2]) / 2 < gutter else "R", b))
    return out


def overlap(a, b):
    return max(0, min(a[3], b[3]) - max(a[1], b[1])) >= 0.5 * min(a[3] - a[1], b[3] - b[1])


def selftest():
    assert cut([[100, 10, 700, 30]], 400) == [("L", [100, 10, 400, 30]), ("R", [400, 10, 700, 30])]
    assert cut([[100, 10, 390, 30]], 400) == [("L", [100, 10, 390, 30])]
    assert overlap([0, 10, 5, 30], [0, 20, 5, 40]) and not overlap([0, 10, 5, 30], [0, 25, 5, 45])
    print("selftest ok")


def compare(listing, outdir):
    lines = collections.defaultdict(list)
    for l in open(W / "cmp-kraken/lines.jsonl"):
        d = json.loads(l)
        lines[(d["tome"], d["page"])].append(d)
    gut = {}
    for t in ("t1", "t2", "t3"):
        for r in json.load(open(W / f"out/{t}/split.json")):
            if "gutter" in r:
                gut[(t, r["page"])] = r["gutter"]
    hang = {json.loads(l)["after"] for l in open(W / "sweeps/column-foot-hang.jsonl")}
    gaps = collections.defaultdict(list)
    for l in open(W / "sweeps/skipped-lines.jsonl"):
        g = json.loads(l)
        gaps[g["after"][:8]].append(g)
    tally = collections.Counter()
    for line in open(listing):
        tome, page, why = line.split()
        page = int(page)
        K = cut(json.load(open(Path(outdir) / f"{tome}-{page:04d}.json")), gut[(tome, page)])
        T = lines[(tome, page)]
        ys = [d["lbox"][1] for d in T]
        top, bottom = min(ys) - 8, max(d["lbox"][3] for d in T) + 60
        extra = [(c, b) for c, b in K if top <= b[1] <= bottom
                 and not any(d["col"] == c and overlap(b, d["lbox"]) for d in T)]
        missed = [d for d in T if not any(c == d["col"] and overlap(b, d["lbox"]) for c, b in K)]
        short = [d for d in T for c, b in K if c == d["col"] and overlap(b, d["lbox"])
                 and (d["lbox"][2] - d["lbox"][0]) < 0.8 * (b[2] - b[0])]
        # known misses on this page: the line under a hanging column foot, and each gap's ink
        found_foot = found_gap = want_foot = want_gap = 0
        for d in T:
            if d["id"] in hang:
                want_foot += 1
                found_foot += any(c == d["col"] and b[1] > d["lbox"][1] + 8 and b[1] < d["lbox"][3] + 30 for c, b in extra)
        for g in gaps.get(f"{tome}-p{page:04d}", []):
            bx = g["box"]
            want_gap += 1
            found_gap += any(b[1] >= bx[1] - 4 and b[3] <= bx[3] + 4 and b[0] < bx[2] and b[2] > bx[0] for _, b in extra)
        tally[why, "pages"] += 1
        for k, v in (("kraken lines Tesseract lacks", len(extra)), ("Tesseract lines kraken lacks", len(missed)),
                     ("Tesseract boxes under 80% of kraken's", len(short)), ("foot lines wanted", want_foot),
                     ("foot lines found", found_foot), ("gap places wanted", want_gap), ("gap places found", found_gap)):
            tally[why, k] += v
        print(f"{tome} p{page:4d} {why:8s} kraken {len(K):3d} tess {len(T):3d} | extra {len(extra):2d} "
              f"missed {len(missed):2d} short {len(short):2d} | foot {found_foot}/{want_foot} gap {found_gap}/{want_gap}"
              + (f" | extra at {[ (c, b[1]) for c, b in extra][:6]}" if extra else ""))
    print()
    for why in ("foot", "gap", "garbled", "badbox", "control"):
        print(why, {k: v for (w, k), v in tally.items() if w == why})


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--selftest"]:
        selftest()
    elif a[0] == "pages":
        pages()
    elif a[0] == "segment":
        segment(a[1], a[2])
    elif a[0] == "compare":
        compare(a[1], a[2])
