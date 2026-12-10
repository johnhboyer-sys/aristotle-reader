"""Column-wide line images of the lines whose Tesseract box leaves ink out and that no card
has shown (sweeps/ink-outside-box-unseen.json, from ink_outside_box.py), for an Opus
cold read: every reader before read a crop cut from the short box.

    uv run -q --with pillow python -I docs/jst/review/inkbox_crops.py

Cuts each line with line_review.ink_box (the card crop: the column's width and a margin)
into opus-read/inkbox/chunk-N/ID.png, CHUNK lines a chunk.
"""
import json, os, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import line_review as LR  # noqa: E402

ROOT = HERE.parents[2]
S = ROOT / "sources/john-of-st-thomas-vetera-novis/scan"
W = S / "work"
CHUNK = int(os.environ.get("CHUNK", 80))


def main():
    from PIL import Image
    ids = json.loads((W / "sweeps/ink-outside-box-unseen.json").read_text())
    if not ids:
        raise SystemExit("no unseen lines: nothing to cut")
    lines = [json.loads(l) for l in open(W / "cmp-kraken/lines.jsonl", encoding="utf-8")]
    cols = LR.column_edges(lines)
    by = {l["id"]: l for l in lines}
    pdfs = {f"t{m.group(1)}": p for p in S.glob("*.pdf") if (m := re.search(r"\]-(\d)-", p.name))}
    out = W / "opus-read/inkbox"
    for k, i in enumerate(ids):
        e = dict(by[i], base=" ".join(w for w, _ in by[i]["vn"]))
        img = Image.open(LR.page_image(pdfs[e["tome"]], e["page"], W / "john-q/pages"))
        d = out / f"chunk-{k // CHUNK + 1}"; d.mkdir(parents=True, exist_ok=True)
        img.crop(LR.ink_box(e, cols, img.width, img.height, 6)).save(d / f"{i}.png")
    print(len(ids), "crops in", (len(ids) - 1) // CHUNK + 1, "chunks ->", out)


if __name__ == "__main__":
    main()
