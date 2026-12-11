"""Fable 5.2 corpus run (John 2026-12-11: "let's do fable ... the whole corpus that opus hasn't done", "every
translation"). Cuts each chapter of every translation without an Opus v6 alignment and writes v6 prompts, as
corpus/prep.py did for the Haiku run, but from the book files of any work the live data host serves.

  python3 -I production/fable/prep.py <src dir> [--only=Work,Work]

<src dir> holds the live book files as <Work>-<book, 2 digits>.json (fetched 2026-12-11; sha256 list in
src-2026-12-11.sha256). Stems: <Work>-<book>-<chapter>-<slot>, e.g. Phys-02-03-english. Translator names come
from the work's manifest, the -public variant where there is one. Pairs with Opus v6 runs are skipped.
"""
import json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent; PROD = HERE.parent; REPO = HERE.parents[4]
args = [a for a in sys.argv[1:] if not a.startswith("--only")]
only = next((a.split("=", 1)[1].split(",") for a in sys.argv[1:] if a.startswith("--only=")), None)
SRC = Path(args[0])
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
n = fails = 0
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
                if not cut.exists():
                    r = subprocess.run([sys.executable, "-I", str(PROD / "cut.py"), str(f), str(cut), "--chapters", str(ch),
                                        "--slot", slot, "--translator", label[slot]], capture_output=True, text=True)
                    if r.returncode: fails += 1; print("CUT FAILED", stem, r.stderr.strip()[-300:]); continue
                short = label[slot].split(" (")[0].split(",")[0].split()[-1]
                subprocess.run([sys.executable, "-I", str(PROD / "prompt.py"), str(cut),
                                f"{title}, book {int(book)}, chapter {ch}, {short}", str(HERE / "prompts")], check=True, capture_output=True)
                n += 1
print(f"{n} cuts, {fails} failed, {len(list((HERE / 'prompts').glob('*.txt')))} prompts")
