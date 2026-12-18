"""Figures for the process page's steps 16 and 17, from files the overlay has already made
(scan/work/overlay); the screenshots come from figures_overlay.cjs.

    KRAKEN_PYTHON docs/jst/process/figures_overlay.py"""
import sys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "overlay"))
import columns as C

sheet = Image.open(C.OUT / "type-sheet.png").convert("L")
sheet = sheet.crop((0, 0, sheet.width, min(sheet.height, 1300)))
sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS).save(HERE / "img/overlay-type.png", optimize=True)

crops, i = C.OUT / "p78/crops", "t1-p0798-L-44"
rows = [Image.open(crops / f"{i}{tag}.png").convert("RGB") for tag in ("-ink", "-type", "")]
w, h = rows[0].size
out = Image.new("RGB", (w, 3 * h + 20), "white")
for n, im in enumerate(rows):
    out.paste(im, (0, n * (h + 10)))
out.save(HERE / "img/overlay-line.png", optimize=True)
print("overlay-type.png", sheet.size, "overlay-line.png", out.size)
