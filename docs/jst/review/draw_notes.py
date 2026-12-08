"""Footnote lines for kraken ground truth: Reiser's small type, which the body comparison leaves out.

Usage: python draw_notes.py VN_DIR OCR_DIR SCAN_DIR OUT_DIR [--per-tome 167] [--seed 20261207]

A footnote line (as compare_vn_ocr.py finds them: the block at a column's foot) is a
candidate when Tesseract read at least 3 words and its letters occur, in order and
whole, inside one of VN's notes for that tome. Writes OUT_DIR/notes.jsonl (id, tome,
page, col, lbox, ocr) and one crop per line in OUT_DIR/crops, for an Opus cold read.
The text of record is then Opus's, where its letters equal Tesseract's (three readers
agreeing on letters); punctuation and note numbers rest on Opus alone.
"""
import argparse, json, random, re, sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "compare"))
sys.path.insert(0, str(HERE))
import compare_vn_ocr as C  # noqa: E402
from line_review import page_image  # noqa: E402


def vn_notes(vn_dir, tome):
    out = []
    for part in C.PARTS[tome]:
        d = json.loads((vn_dir / f"cursus-philosophicus-thomisticus-{part}.la-en.json").read_text())

        def walk(xs):
            for x in xs:
                t = (x.get("texts") or {}).get("la") or ""
                out.extend(C.fold(n) for n in re.findall(r"\^\[(.*?)\](?!\])", t, flags=re.S))
                walk(x.get("children") or [])
        walk(d["sections"])
    return "|".join(out)


def note_lines(ocr_dir, tome):
    d = ocr_dir / tome
    for rec in json.loads((d / "split.json").read_text()):
        if rec.get("noimage"):
            continue
        p, h, gx = rec["page"], rec["h"], rec["gutter"]
        for side in ("L", "R"):
            lines = C.parse_hocr(d / f"p{p:04d}-{side}.hocr")
            body = list(lines)
            while body and C.is_head(body[0]) and body[0]["bbox"][1] < 0.2 * h:
                body.pop(0)
            sizes = sorted(ln["x_size"] for ln in body if ln["x_size"])
            med = sizes[len(sizes) // 2] if sizes else 0
            n = len(body)
            while body and ((med and body[-1]["x_size"] < 0.85 * med) or C.is_note(body[-1])):
                body.pop()
            off = gx if side == "R" else 0
            for k, ln in enumerate(lines[len(lines) - (n - len(body)):] if n > len(body) else []):
                b = ln["bbox"]
                yield {"id": f"{tome}-p{p:04d}-{side}-n{k:02d}", "tome": tome, "page": p, "col": side,
                       "lbox": [b[0] + off, b[1], b[2] + off, b[3]], "ocr": " ".join(w for w, _ in ln["words"])}


def main():
    from PIL import Image
    ap = argparse.ArgumentParser()
    for x in ("vn", "ocr", "scan", "out"): ap.add_argument(x)
    ap.add_argument("--per-tome", type=int, default=167); ap.add_argument("--seed", type=int, default=20261207)
    a = ap.parse_args()
    out = Path(a.out); (out / "crops").mkdir(parents=True, exist_ok=True)
    pdfs = {f"t{m.group(1)}": p for p in Path(a.scan).glob("*.pdf") if (m := re.search(r"\]-(\d)-", p.name))}
    rng, chosen = random.Random(a.seed), []
    for tome in ("t1", "t2", "t3"):
        notes = vn_notes(Path(a.vn), tome)
        cands = [l for l in note_lines(Path(a.ocr), tome)
                 if len(l["ocr"].split()) >= 3 and len(C.fold(l["ocr"])) >= 12 and C.fold(l["ocr"]) in notes]
        got = rng.sample(cands, min(a.per_tome, len(cands)))
        print(tome, len(cands), "candidate note lines; drew", len(got), flush=True)
        chosen += got
    cache = out / "pages"; cache.mkdir(exist_ok=True)
    for l in chosen:
        img = Image.open(page_image(pdfs[l["tome"]], l["page"], cache))
        x0, y0, x1, y1 = l["lbox"]
        img.crop((max(0, x0 - 10), max(0, y0 - 6), min(img.width, x1 + 10), min(img.height, y1 + 6))).save(out / "crops" / f"{l['id']}.png")
    (out / "notes.jsonl").write_text("".join(json.dumps(l, ensure_ascii=False) + "\n" for l in chosen))
    print(len(chosen), "->", out)


if __name__ == "__main__":
    main()
