"""Hand fixes to the gap page (john-q/p20-gaps), after gap_cards.py:
- t3 p. 199 R: the gap holds the heading ARTICULUS III., which VN keeps as a section title:
  no card.
- t2 p. 319 R: VN's second omission lies on lines 22-24, which Tesseract found (Opus read
  them: opus-read/inkbox), so the card runs through line 25: crop, print rows and VN's
  words. Line 25 is cut at "si", where VN's line 26 goes on.

    uv run -q --with pillow python -I docs/jst/review/gap_cards_fix.py
"""
import glob, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); import line_review as LR
from gap_cards import join_lines
from PIL import Image
S = HERE.parents[2] / "sources/john-of-st-thomas-vetera-novis/scan"; W = S / "work"; D = W / "john-q/p20-gaps"
q = json.loads((D / "queue.json").read_text())
q["entries"] = [e for e in q["entries"] if e["id"] != "t3-p0199-R-01"]
by = {}
for l in open(W / "cmp-kraken/lines.jsonl", encoding="utf-8"):
    r = json.loads(l)
    if r["id"].startswith("t2-p0319-R-"): by[r["id"]] = r
op = {}
for f in glob.glob(str(W / "opus-read/inkbox/chunk-*.jsonl")):
    for l in open(f, encoding="utf-8"):
        r = json.loads(l); op[r["id"]] = r["text"]
e = next(e for e in q["entries"] if e["id"] == "t2-p0319-R-21")
lines = e["gap"]["lines"][:-1] + [op[f"t2-p0319-R-{k}"] for k in (22, 23, 24)] + ["talium specierum, unde si"]
base = [w for k in range(21, 26) for w, _ in by[f"t2-p0319-R-{k}"]["vn"]]
pw = join_lines(lines)
img = Image.open(LR.page_image(next(S.glob("Poinsot*-2-*.pdf")), 319, W / "john-q/pages"))
g = next(json.loads(l) for l in open(W / "sweeps/skipped-lines.jsonl") if json.loads(l)["after"] == "t2-p0319-R-21")
x0, x1 = g["box"][0] - 8, g["box"][2] + 8     # the column's edges (Tesseract's boxes stop short)
crop = img.crop((x0, by["t2-p0319-R-21"]["lbox"][1] - 4, x1, by["t2-p0319-R-25"]["lbox"][3] + 4))
crop.save(D / "crops/t2-p0319-R-21.png")
e.update(vn=[[w, None] for w in base], base=" ".join(base), vn_x=[None] * len(base), ocr=[[w, None] for w in pw],
         crop=[crop.width, crop.height])
e["gap"].update(before="t2-p0319-R-25", lines=lines)
e["note"] = "lines no reader was shown, and lines 22-24 that VN lacks: " + " / ".join(lines[1:-1])
(D / "queue.json").write_text(json.dumps(q, ensure_ascii=False, indent=0))
print(len(q["entries"]), "cards;", e["base"], "||", " ".join(pw))
