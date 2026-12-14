"""The Nicomachean Ethics in Ross and Peters under v6 (John, 2026-12-03: "Do the ethics trans."):
cut the same chapter groups as the Ostwald production (production/cuts/en-*.json, VI.1-2 joined)
with production/cut.py, and write v6 prompts with production/prompt.py.

  python3 -I production/ethics/prep.py

Book files: the frozen copies the Ostwald cuts came from (~/Developer/word-hover-cuts/
book-01-2026-11-18.json, en-books/book-NN-2026-11-25.json). Writes cuts/<stem>.json and
prompts/<stem>-p<k>.txt, stem = EN<book>-<chapters, 2 digits, joined by ->-<trans>, e.g.
EN2-01-ross, EN6-01-02-peters. Ross is the per-chapter slot "ross"; Peters is overlays.peters.
"""
import json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent; PROD = HERE.parent
SRC = Path.home() / "Developer/word-hover-cuts"
TRANS = {"ross": ("ross", "W. D. Ross, 1925", "Ross"), "peters": ("peters", "F. H. Peters, 1893", "Peters")}
ROMAN = "I II III IV V VI VII VIII IX X".split()
(HERE / "cuts").mkdir(exist_ok=True)
n_cuts = 0
for o in sorted((PROD / "cuts").glob("en-*.json")):
    book = int(o.stem.split("-")[1]); chs = json.loads(o.read_text())["chapters"]
    src = SRC / ("book-01-2026-11-18.json" if book == 1 else f"en-books/book-{book:02d}-2026-11-25.json")
    for t, (slot, label, short) in TRANS.items():
        stem = f"EN{book}-{'-'.join(f'{int(c):02d}' for c in chs)}-{t}"
        cut = HERE / "cuts" / f"{stem}.json"
        subprocess.run([sys.executable, "-I", str(PROD / "cut.py"), str(src), str(cut), "--chapters", *chs,
                        "--slot", slot, "--translator", label], check=True, capture_output=True)
        subprocess.run([sys.executable, "-I", str(PROD / "prompt.py"), str(cut),
                        f"Nicomachean Ethics {ROMAN[book - 1]}.{'–'.join(chs)}, {short}", str(HERE / "prompts")], check=True)
        n_cuts += 1
print(f"{n_cuts} cuts, {len(list((HERE / 'prompts').glob('*.txt')))} prompts")
