"""Second reading of the Ethics (Ross, Rackham, Peters) and the Rhetoric (Roberts, Freese), 2026-12-24.

  python3 -I prep.py <new books> <live books> <Rhetoric books of claude/rhetoric-book-starts>

Each folder holds book files as <Work>-<book, 2 digits>.json. Cuts every chapter twice with production/cut.py:
from the text with the pending repairs in it (cuts/) and from the text the old Opus output was made from
(cuts-old/), then compares the two. Same tokens, same parts and same English words: the old output stands and only
Fable reads. A Greek word whose only difference is the shape of a sigma (ς or σ) is the same word; those chapters
are listed under "sigma_only". Anything else: the chapter goes under "changed" and both models read it (changed.json). Writes v6 prompts
(production/prompt.py) to prompts/. Stems are those of the old outputs (EN2-01-ross, EN-02-01-english,
Rhet-01-02-ross). Checks that every old output fits the cut it is supposed to have been made from.
"""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent; PROD = HERE.parents[1]
NEW, LIVE, RBS = map(Path, sys.argv[1:4])
ROMAN = "I II III IV V VI VII VIII IX X".split()
REDONE = {"Rhet-01-15", "Rhet-02-01", "Rhet-02-26", "Rhet-03-01"}      # read again 2026-12-23 from RBS
LABEL = {("EN", "ross"): ("W. D. Ross, 1925", "Ross"), ("EN", "peters"): ("F. H. Peters, 1893", "Peters"),
         ("EN", "english"): ("H. Rackham (Loeb, 1926)", "Rackham"),
         ("Rhet", "ross"): ("W. Rhys Roberts", "Roberts"), ("Rhet", "english"): ("J. H. Freese", "Freese")}
for d in ("cuts", "cuts-old", "prompts", "out", "scratch"): (HERE / d).mkdir(exist_ok=True)

jobs = {}                                                              # stem -> work, book, chapters, slot
for f in (PROD / "ethics/out").glob("*-opus.json"):
    s = re.sub(r"-p\d+-opus$", "", f.stem); m = re.fullmatch(r"EN(\d+)-([\d-]+)-(\w+)", s)
    jobs[s] = ("EN", int(m[1]), [str(int(c)) for c in m[2].split("-")], m[3])
for f in (PROD / "fable/out").glob("*-opus.json"):
    s = re.sub(r"-p\d+-opus$", "", f.stem); m = re.fullmatch(r"(EN|Rhet)-(\d+)-(\d+)-(\w+)", s)
    if m: jobs[s] = (m[1], int(m[2]), [str(int(m[3]))], m[4])


def cut(src, stem, out):
    w, b, chs, slot = jobs[stem]
    subprocess.run([sys.executable, "-I", str(PROD / "cut.py"), str(src / f"{w}-{b:02d}.json"), str(out), "--chapters", *chs,
                    "--slot", slot, "--translator", LABEL[w, slot][0]], check=True, capture_output=True)
    return json.loads(out.read_text())


def old_out(stem): return PROD / ("ethics" if re.match(r"EN\d", stem) else "fable") / "out"


fold = lambda gs: [[g, f.replace("ς", "σ")] for g, f in gs]
changed, sigma, misfit = {}, [], []


def one(stem):
    w, b, chs, slot = jobs[stem]
    new = cut(NEW, stem, HERE / "cuts" / f"{stem}.json")
    old = cut(RBS if stem.rsplit("-", 1)[0] in REDONE else LIVE, stem, HERE / "cuts-old" / f"{stem}.json")
    files = sorted(old_out(stem).glob(f"{stem}-p*-opus.json"))
    if len(files) != len(old["parts"]): misfit.append(f"{stem}: {len(files)} outputs, {len(old['parts'])} parts")
    for k, part in enumerate(old["parts"], 1):
        f = old_out(stem) / f"{stem}-p{k}-opus.json"
        if not f.exists(): continue
        us = json.loads(f.read_text())["units"]; seen = [g for u in us for g in u["g"]]
        top = max([x for u in us for L in ("lit", "loose", "sup") for x in u[L]], default=0)
        if sorted(seen) != sorted(part) or top >= len(old["words"]): misfit.append(f"{stem}-p{k}: does not fit the old cut")
    diff = [k for k in ("greek", "parts", "words") if (fold(new[k]) != fold(old[k]) if k == "greek" else new[k] != old[k])]
    if not diff and new["greek"] != old["greek"]: sigma.append(stem)
    if diff: changed[stem] = {"differs": diff, "greek": [len(old["greek"]), len(new["greek"])], "words": [len(old["words"]), len(new["words"])],
                              "parts": [len(old["parts"]), len(new["parts"])]}
    title = (f"Nicomachean Ethics {ROMAN[b - 1]}.{'–'.join(chs)}" if re.match(r"EN\d", stem) else
             f"{'Nicomachean Ethics' if w == 'EN' else 'Rhetoric'}, book {b}, chapter {chs[0]}") + f", {LABEL[w, slot][1]}"
    subprocess.run([sys.executable, "-I", str(PROD / "prompt.py"), str(HERE / "cuts" / f"{stem}.json"), title, str(HERE / "prompts")],
                   check=True, capture_output=True)


for f in (HERE / "prompts").glob("*.txt"): f.unlink()
with ThreadPoolExecutor(4) as ex: list(ex.map(one, sorted(jobs)))
(HERE / "changed.json").write_text(json.dumps({"changed": dict(sorted(changed.items())), "sigma_only": sorted(sigma)}, indent=1))
print(f"{len(jobs)} chapters cut, {len(list((HERE / 'prompts').glob('*.txt')))} prompts; {len(changed)} chapters changed, {len(sigma)} in the shape of a sigma only; {len(misfit)} old outputs do not fit their cut")
print("\n".join(misfit))
