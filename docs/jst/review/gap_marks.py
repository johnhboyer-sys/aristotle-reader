"""Shade, on each gap card's ink, the printed words VN lacks (John 2026-12-09: "mark on the
image where the passage in question begins and ends").

    uv run -q --with pillow python -I docs/jst/review/gap_marks.py

For john-q/p20-gaps: VN's row and the print's row (Opus) are diffed by word; the print's
words VN lacks or reads otherwise are found on the crop: its text rows from the ink's row
profile (one per Opus line, or the card is left unmarked and named), each row's words from
the gaps between ink runs (or, if the count is off, by the share of the line's letters
before the word). The clean crop is kept as ID-clean.png.
"""
import difflib, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from gap_cards import run  # noqa: E402

W = HERE.parents[2] / "sources/john-of-st-thomas-vetera-novis/scan/work"
D = W / "john-q/p20-gaps"
DARK = 150


def rows(im):
    """Text rows: [(y0, y1)], from the ink per pixel row."""
    prof = [sum(im.crop((0, y, im.width, y + 1)).histogram()[:DARK]) for y in range(im.height)]
    on = [n >= 0.04 * im.width for n in prof]
    out, s = [], None
    for y, v in enumerate(on + [False]):
        if v and s is None:
            s = y
        elif not v and s is not None:
            out.append((s, y)); s = None
    h = max((b - a for a, b in out), default=0)
    return [(a, b) for a, b in out if b - a >= 0.45 * h]


def words_x(im, band, n, line):
    """x spans of the n words of a row: ink runs split at gaps over a quarter of the row's
    height; failing a count of n, by the share of the line's letters."""
    a, b = band
    strip = im.crop((0, a, im.width, b))
    ink = [sum(strip.crop((x, 0, x + 1, strip.height)).histogram()[:DARK]) > 0 for x in range(im.width)]
    runs, s, gap = [], None, 0
    for x, v in enumerate(ink + [False] * 50):
        if v:
            if s is None:
                s = x
            gap = 0; e = x
        elif s is not None:
            gap += 1
            if gap > 0.25 * (b - a):
                runs.append((s, e + 1)); s = None
    if len(runs) == n:
        return runs
    x0, x1 = (runs[0][0], runs[-1][1]) if runs else (0, im.width)
    ws = line.split(); tot = len(line); out, c = [], 0
    for w in ws:
        k = line.index(w, c); out.append((x0 + (x1 - x0) * k // tot, x0 + (x1 - x0) * (k + len(w)) // tot)); c = k + len(w)
    return out


def main():
    from PIL import Image, ImageDraw
    q = json.loads((D / "queue.json").read_text())
    for e in q["entries"]:
        clean = D / "crops" / f"{e['id']}-clean.png"
        src = clean if clean.exists() else D / "crops" / f"{e['id']}.png"
        im = Image.open(src).convert("L")
        if not clean.exists():
            im.save(clean)
        lines = [l.replace("[?]", "").strip() for l in e["gap"]["lines"]]
        bands = rows(im)
        if len(bands) != len(lines):
            print(e["id"], f"unmarked: {len(bands)} ink rows, {len(lines)} lines"); continue
        # each print word (hyphen-joined) -> its pieces' (line, word in line)
        pieces, places = [], []
        for k, ln in enumerate(lines):
            for j, w in enumerate(ln.split()):
                if pieces and pieces[-1].endswith("-") and j == 0:
                    pieces[-1] = pieces[-1][:-1] + w; places[-1].append((k, j))
                else:
                    pieces.append(w); places.append([(k, j)])
        vn = [run(w) for w in e["base"].split()]
        pr = [run(w) for w in pieces]
        mark = set()
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, vn, pr, autojunk=False).get_opcodes():
            if tag in ("insert", "replace"):
                for j in range(j1, j2):
                    mark.update(places[j])
        xs = {k: words_x(im, bands[k], len(lines[k].split()), lines[k]) for k in range(len(lines))}
        rgb = Image.open(src).convert("RGB"); over = Image.new("RGBA", rgb.size, (0, 0, 0, 0)); d = ImageDraw.Draw(over)
        for k in range(len(lines)):
            js = sorted(j for kk, j in mark if kk == k)
            for j0 in js:   # shade each marked word, and the space to a marked neighbour
                x0, x1 = xs[k][j0]
                if j0 + 1 in js:
                    x1 = xs[k][j0 + 1][0]
                d.rectangle((x0 - 2, bands[k][0] - 2, x1 + 2, bands[k][1] + 2), fill=(255, 200, 0, 90))
        Image.alpha_composite(rgb.convert("RGBA"), over).convert("RGB").save(D / "crops" / f"{e['id']}.png")
        print(e["id"], "marked", len(mark), "word pieces on", len({k for k, _ in mark}), "rows")


if __name__ == "__main__":
    main()
