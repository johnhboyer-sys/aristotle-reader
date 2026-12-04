"""The Parva Naturalia under v6 (John, 2026-12-04: "after poetics, let's work through the authentic
works systematically. Parva naturalia next."): cut every chapter with production/cut.py and write v6
prompts with production/prompt.py. One translation each, the per-page "english" slot.

  python3 -I production/parva/prep.py [<src dir>]   # default ~/Developer/word-hover-cuts/parva/src-2026-12-04

<src dir> holds the live book files frozen 2026-12-04 (<Work>-book-01.json). Writes cuts/<stem>.json
and prompts/<stem>-p<k>.txt, stem = <Work>-<chapter, 2 digits>-<trans>, e.g. Sens-01-beare.
"""
import json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent; PROD = HERE.parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Developer/word-hover-cuts/parva/src-2026-12-04"
WORKS = {  # in Bekker order
    "Sens": ("Sense and Sensibilia", "beare", "J. I. Beare, 1908", "Beare"),
    "Mem": ("On Memory", "beare", "J. I. Beare, 1908", "Beare"),
    "Somn": ("On Sleep", "beare", "J. I. Beare, 1908", "Beare"),
    "Insomn": ("On Dreams", "beare", "J. I. Beare, 1908", "Beare"),
    "DivSomn": ("On Prophecy in Sleep", "beare", "J. I. Beare, 1908", "Beare"),
    "Long": ("On Length and Shortness of Life", "ross", "G. R. T. Ross, 1908", "Ross"),
    "Juv": ("On Youth, Old Age, Life and Death, and Respiration", "ross", "G. R. T. Ross, 1908", "Ross"),
}
(HERE / "cuts").mkdir(exist_ok=True)
n = 0
for work, (title, t, label, short) in WORKS.items():
    f = SRC / f"{work}-book-01.json"
    segs = json.loads(f.read_text())["segments"]
    for ch in [c["chapter"] for s in segs for c in (s.get("chapterStarts") or [])]:
        stem = f"{work}-{int(ch):02d}-{t}"
        cut = HERE / "cuts" / f"{stem}.json"
        subprocess.run([sys.executable, "-I", str(PROD / "cut.py"), str(f), str(cut), "--chapters", ch,
                        "--slot", "english", "--translator", label], check=True, capture_output=True)
        subprocess.run([sys.executable, "-I", str(PROD / "prompt.py"), str(cut), f"{title}, chapter {ch}, {short}",
                        str(HERE / "prompts")], check=True)
        n += 1
print(f"{n} cuts, {len(list((HERE / 'prompts').glob('*.txt')))} prompts")
