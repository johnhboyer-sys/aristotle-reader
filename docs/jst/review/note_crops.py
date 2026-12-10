"""Crop footnote lines for a cold reading: column-wide, as line_review crops body lines.

    uv run --with pillow python docs/jst/review/note_crops.py IDS.json OUT_DIR [--per 100]

IDS.json: kraken note-line ids (read-ft2, kind "note"). Lines already read cold in
scan/work/opus-read/notes/*.jsonl are skipped unless --redo: those 12-07 crops were
Tesseract's line box, which can stop short ("(Pa XVI" for "(Pa XVII. 62 a)."), so
they are re-cut column-wide and read again.
Writes OUT_DIR/chunk-N/<id>.png, --per lines a chunk.
"""
import argparse, glob, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import line_review as LR

W = Path("sources/john-of-st-thomas-vetera-novis/scan/work")
SCAN = Path("sources/john-of-st-thomas-vetera-novis/scan")


def main():
    from PIL import Image
    ap = argparse.ArgumentParser()
    ap.add_argument("ids"); ap.add_argument("out"); ap.add_argument("--per", type=int, default=100)
    ap.add_argument("--redo", action="store_true")
    a = ap.parse_args()
    want = json.load(open(a.ids))
    done = {json.loads(l)["id"] for f in glob.glob(str(W / "opus-read/notes/*.jsonl")) for l in open(f)}
    want = [i for i in want if a.redo or i not in done]
    recs = {}
    for t in ("t1", "t2", "t3"):
        for l in open(W / f"read-ft2/{t}.jsonl"):
            r = json.loads(l)
            if r["id"] in set(want):
                recs[r["id"]] = r
    missing = [i for i in want if i not in recs]
    if missing:
        raise SystemExit(f"{len(missing)} ids not in read-ft2, e.g. {missing[:3]}")
    pages = {(i[:2], int(i[4:8])) for i in want}
    body = [json.loads(l) for l in open(W / "cmp-kraken/lines.jsonl")]
    cols = LR.column_edges([b for b in body if (b["tome"], b["page"]) in pages])
    pdfs = {f"t{p.name.split(']-')[1][0]}": p for p in SCAN.glob("*.pdf") if "]-" in p.name}
    out = Path(a.out)
    for k, i in enumerate(sorted(want)):
        r = recs[i]
        tome, page, col = i[:2], int(i[4:8]), i.split("-")[2]
        e = {"tome": tome, "page": page, "col": col, "lbox": r["lbox"], "base": r["text"], "vn": []}
        img = Image.open(LR.page_image(pdfs[tome], page, W / "john-q/pages"))
        box = LR.ink_box(e, cols, img.width, img.height, 4)
        d = out / f"chunk-{k // a.per + 1}"; d.mkdir(parents=True, exist_ok=True)
        img.crop(box).save(d / f"{i}.png")
    print(f"{len(want)} crops ({len(done)} lines already read) -> {out}")


if __name__ == "__main__":
    main()
