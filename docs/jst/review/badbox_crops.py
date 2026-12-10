"""Line images of the bad-box lines the ink does not support, for an Opus cold read.

    uv run -q --with pillow python -I docs/jst/review/badbox_crops.py [IDS.json OUT_NAME]

With IDS.json and OUT_NAME, cuts those lines instead, into opus-read/OUT_NAME/: a bad-box
line from its padded box, a full-width preface line (F) from fullwidth/lines.jsonl,
a footnote line from notes-ink/align-lines.jsonl (page-wide), any other from its
cmp-kraken box padded the same way.

Reads scan/work/badbox-out/lettered.json (the lines with a lettered low word under both
boxes, from badbox_triage.py's runs) and the padded column-width boxes in
badbox-align-lines.jsonl; cuts each box, widened 15 px a side, from the page image (line_review.page_image,
cached in john-q/pages) into opus-read/badbox/chunk-N/ID.png, 40 lines a chunk.
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from line_review import page_image  # noqa: E402

ROOT = HERE.parents[2]
S = ROOT / "sources/john-of-st-thomas-vetera-novis/scan"
W = S / "work"
CHUNK = int(__import__("os").environ.get("CHUNK", 40))
WIDEN = 15   # px each side past the padded box: the box still cuts some first letters


def main():
    from PIL import Image
    ids_file, name = (sys.argv[1], sys.argv[2]) if len(sys.argv) == 3 else (W / "badbox-out/lettered.json", "badbox")
    ids = json.loads(Path(ids_file).read_text())
    if not ids:
        raise SystemExit(f"{ids_file} is empty: nothing to cut")
    want = set(ids)
    box = {r["id"]: [r["lbox"][0] - 10, r["lbox"][1] - 6, r["lbox"][2] + 10, r["lbox"][3] + 6]
           for r in map(json.loads, open(W / "cmp-kraken/lines.jsonl")) if r["id"] in want}
    if (W / "fullwidth/lines.jsonl").exists():   # full-width preface lines (fullwidth_lines.py), padded the same way
        box.update({r["id"]: [r["lbox"][0] - 10, r["lbox"][1] - 6, r["lbox"][2] + 10, r["lbox"][3] + 6]
                    for r in map(json.loads, open(W / "fullwidth/lines.jsonl")) if r["id"] in want})
    box.update({r["id"]: r["lbox"] for r in map(json.loads, open(W / "badbox-align-lines.jsonl"))})   # padded already
    if (W / "notes-ink/align-lines.jsonl").exists():   # footnote lines, page-wide and padded (notes_lines.py)
        box.update({r["id"]: r["lbox"] for r in map(json.loads, open(W / "notes-ink/align-lines.jsonl")) if r["id"] in want})
    pdfs = {f"t{m.group(1)}": p for p in S.glob("*.pdf") if (m := re.search(r"\]-(\d)-", p.name))}
    if len(pdfs) != 3:
        raise SystemExit(f"expected three tome PDFs in {S}, found {sorted(pdfs)}")
    out = W / "opus-read" / name
    for n, i in enumerate(ids):
        t, p = i.split("-")[0], int(i.split("-")[1][1:])
        im = Image.open(page_image(pdfs[t], p, W / "john-q/pages"))
        b = box[i]
        d = out / f"chunk-{n // CHUNK + 1}"; d.mkdir(parents=True, exist_ok=True)
        im.crop((max(0, b[0] - WIDEN), max(0, b[1]), min(im.width, b[2] + WIDEN), min(im.height, b[3]))).save(d / f"{i}.png")
    print(len(ids), "crops in", len(range(0, len(ids), CHUNK)), "chunks ->", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
