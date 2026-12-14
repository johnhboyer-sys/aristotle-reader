"""The Poetics under v6 (John, 2026-12-04: "Once ethics is done, let's start on poetics."): cut every
chapter in both translations with production/cut.py and write v6 prompts with production/prompt.py.

  python3 -I production/poetics/prep.py [<book file>]   # default ~/Developer/word-hover-cuts/poetics/src-2026-12-04/Poet-book-01.json

The book file is the live Poet/book-01.json frozen 2026-12-04. Writes cuts/<stem>.json and
prompts/<stem>-p<k>.txt, stem = Poet-<chapter, 2 digits>-<trans>, e.g. Poet-01-fyfe. Fyfe is the
per-page "english" slot; Butcher the per-chapter slot the corpus names "ross".
"""
import json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent; PROD = HERE.parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Developer/word-hover-cuts/poetics/src-2026-12-04/Poet-book-01.json"
TRANS = {"fyfe": ("english", "W. H. Fyfe, 1932", "Fyfe"), "butcher": ("ross", "S. H. Butcher, 1907", "Butcher")}
(HERE / "cuts").mkdir(exist_ok=True)
segs = json.loads(SRC.read_text())["segments"]
chs = [c["chapter"] for s in segs for c in (s.get("chapterStarts") or [])]
for ch in chs:
    for t, (slot, label, short) in TRANS.items():
        stem = f"Poet-{int(ch):02d}-{t}"
        cut = HERE / "cuts" / f"{stem}.json"
        subprocess.run([sys.executable, "-I", str(PROD / "cut.py"), str(SRC), str(cut), "--chapters", ch,
                        "--slot", slot, "--translator", label], check=True, capture_output=True)
        subprocess.run([sys.executable, "-I", str(PROD / "prompt.py"), str(cut), f"Poetics, chapter {ch}, {short}",
                        str(HERE / "prompts")], check=True)
print(f"{len(chs) * len(TRANS)} cuts, {len(list((HERE / 'prompts').glob('*.txt')))} prompts")
