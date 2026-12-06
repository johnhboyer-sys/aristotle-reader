"""Every public translation not yet aligned, for level columns (John 2026-12-05 21:32, "Do it": Haiku 5.5 by
Batch over the rest of the corpus). Cuts each chapter of each book with production/cut.py and writes v6 prompts
with production/prompt.py, as parva/prep.py does.

  python3 -I production/corpus/prep.py [<src dir>] [--only Work,Work]

<src dir> (default ~/Developer/word-hover-cuts/corpus/src-2026-12-05) holds the live book files fetched
2026-12-05 as <Work>-<book, 2 digits>.json. Stems: <Work>-<book>-<chapter>-<slot>, e.g. Pol-03-07-ross.
Translator names come from the work's manifest, the -public variant where there is one (the live data is
the public build). Pairs already aligned (Ethics Ostwald/Ross/Peters, the Organon, Topics, SE, Poetics) are skipped.
"""
import json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent; PROD = HERE.parent
REPO = Path("/Users/johnboyer/Developer/aristotle-reader")
args = [a for a in sys.argv[1:] if not a.startswith("--only")]
only = next((a.split("=", 1)[1].split(",") for a in sys.argv[1:] if a.startswith("--only=")), None)
SRC = Path(args[0]) if args else Path.home() / "Developer/word-hover-cuts/corpus/src-2026-12-05"
DONE = {("EN", "third"), ("EN", "ross"), ("EN", "peters"), ("Top", "english"), ("Top", "ross"), ("SE", "english"),
        ("SE", "ross"), ("Poet", "english"), ("Poet", "ross")} | {(w, s) for w in ("Cat", "Int", "APr", "APo") for s in ("english", "ross", "owen", "third")}


def names(work):
    m = REPO / "manifests" / f"{work}-public.yaml"
    if not m.exists(): m = REPO / "manifests" / f"{work}.yaml"
    y = m.read_text()
    title = re.search(r'^\s*title:\s*"([^"]+)"', y, re.M).group(1)
    eng = re.search(r'^\s*english_translation:\s*"([^"]+)"', y, re.M).group(1)
    sec = re.search(r'^\s*secondary:\s*\n(?:\s+.*\n)*?\s+name:\s*"([^"]+)"', y, re.M)
    return title, {"english": eng, "ross": sec.group(1) if sec else None}


for d in ("cuts", "prompts"): (HERE / d).mkdir(exist_ok=True)
n = 0
works = sorted({f.name.rsplit("-", 1)[0] for f in SRC.glob("*-[0-9][0-9].json")})
for work in works:
    if only and work not in only: continue
    title, label = names(work)
    for f in sorted(SRC.glob(f"{work}-[0-9][0-9].json")):
        book = f.stem.rsplit("-", 1)[1]
        segs = json.loads(f.read_text())["segments"]
        slots = {k for s in segs for k, v in s.items() if k in ("english", "ross") and v}
        for slot in sorted(slots):
            if (work, slot) in DONE: continue
            assert label.get(slot), f"no translator name for {work} {slot}"
            for ch in dict.fromkeys(c["chapter"] for s in segs for c in (s.get("chapterStarts") or [])):
                stem = f"{work}-{book}-{int(ch):02d}-{slot}"
                cut = HERE / "cuts" / f"{stem}.json"
                r = subprocess.run([sys.executable, "-I", str(PROD / "cut.py"), str(f), str(cut), "--chapters", str(ch),
                                    "--slot", slot, "--translator", label[slot]], capture_output=True, text=True)
                if r.returncode: print("CUT FAILED", stem, r.stderr.strip()[-300:]); continue
                short = label[slot].split(" (")[0].split(",")[0].split()[-1]
                subprocess.run([sys.executable, "-I", str(PROD / "prompt.py"), str(cut),
                                f"{title}, book {int(book)}, chapter {ch}, {short}", str(HERE / "prompts")], check=True)
                n += 1
print(f"{n} cuts, {len(list((HERE / 'prompts').glob('*.txt')))} prompts")
