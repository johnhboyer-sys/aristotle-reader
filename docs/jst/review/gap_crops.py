"""Crops of the gaps where Tesseract found no line but the ink has rows
(sweeps/skipped-lines.jsonl, from sweeps/skipped_lines.py), for an Opus cold read.
Each crop runs from the line above the gap to the line below it, the column's width,
so the reader transcribes every line and the first and last tie the gap to VN's text.

    uv run -q --with pillow python -I docs/jst/review/gap_crops.py

Writes opus-read/gaps/chunk-N/<after-id>.png, CHUNK crops a chunk.
"""
import json, os, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import line_review as LR  # noqa: E402

ROOT = HERE.parents[2]
S = ROOT / "sources/john-of-st-thomas-vetera-novis/scan"
W = S / "work"
CHUNK = int(os.environ.get("CHUNK", 72))


def main():
    from PIL import Image
    gaps = [json.loads(l) for l in open(W / "sweeps/skipped-lines.jsonl", encoding="utf-8")]
    if not gaps:
        raise SystemExit("no gaps")
    by = {}
    for l in open(W / "cmp-kraken/lines.jsonl", encoding="utf-8"):
        r = json.loads(l); by[r["id"]] = r
    pdfs = {f"t{m.group(1)}": p for p in S.glob("*.pdf") if (m := re.search(r"\]-(\d)-", p.name))}
    out = W / "opus-read/gaps"
    for k, g in enumerate(gaps):
        a, b = by[g["after"]], by[g["before"]]
        img = Image.open(LR.page_image(pdfs[a["tome"]], a["page"], W / "john-q/pages"))
        x0, x1 = g["box"][0] - 8, g["box"][2] + 8
        box = (max(0, x0), max(0, a["lbox"][1] - 4), min(img.width, x1), min(img.height, b["lbox"][3] + 4))
        d = out / f"chunk-{k // CHUNK + 1}"; d.mkdir(parents=True, exist_ok=True)
        img.crop(box).save(d / f"{g['after']}.png")
    print(len(gaps), "crops in", (len(gaps) - 1) // CHUNK + 1, "chunks ->", out)


if __name__ == "__main__":
    main()
