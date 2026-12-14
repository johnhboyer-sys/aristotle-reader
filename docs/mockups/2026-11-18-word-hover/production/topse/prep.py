"""Topics and Sophistical Refutations under v6 (John, 2026-12-03: "proceed to other works"):
cut every chapter in both translations with production/cut.py and write v6 prompts with
production/prompt.py.

  python3 -I production/topse/prep.py [<src dir>]   # default ~/Developer/word-hover-cuts/top-se/src-2026-12-03

<src dir> holds the live book files frozen 2026-12-03 (Top-book-01..08.json, SE-book-01.json).
Writes cuts/<stem>.json and prompts/<stem>-p<k>.txt, stem = <work><book>-<chapter, 2 digits>-<trans>,
e.g. Top1-01-pickard, SE1-34-owen. Pickard-Cambridge is the per-page "english" slot; Owen the
per-chapter slot the corpus names "ross".
"""
import json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent; PROD = HERE.parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Developer/word-hover-cuts/top-se/src-2026-12-03"
TRANS = {"pickard": ("english", "W. A. Pickard-Cambridge, 1928", "Pickard-Cambridge"),
         "owen": ("ross", "O. F. Owen, 1853", "Owen")}
ROMAN = "I II III IV V VI VII VIII".split()
(HERE / "cuts").mkdir(exist_ok=True)
n_cuts = 0
for f in sorted(SRC.glob("*-book-*.json")):
    work, book = f.stem.split("-book-"); book = int(book)
    segs = json.loads(f.read_text())["segments"]
    chs = [c["chapter"] for s in segs for c in (s.get("chapterStarts") or [])]
    name = {"Top": f"Topics {ROMAN[book - 1]}", "SE": "Sophistical Refutations"}[work]
    for ch in chs:
        for t, (slot, label, short) in TRANS.items():
            stem = f"{work}{book}-{int(ch):02d}-{t}"
            cut = HERE / "cuts" / f"{stem}.json"
            subprocess.run([sys.executable, "-I", str(PROD / "cut.py"), str(f), str(cut), "--chapters", ch,
                            "--slot", slot, "--translator", label], check=True, capture_output=True)
            subprocess.run([sys.executable, "-I", str(PROD / "prompt.py"), str(cut), f"{name}, chapter {ch}, {short}",
                            str(HERE / "prompts")], check=True)
            n_cuts += 1
print(f"{n_cuts} cuts, {len(list((HERE / 'prompts').glob('*.txt')))} prompts")
