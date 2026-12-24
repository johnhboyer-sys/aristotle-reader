"""Second reading, Metaphysics and Politics (2026-12-24): cut every chapter from the repaired text, write its v6
prompts, and say which chapters differ from the 2026-12-11 cuts the Opus outputs in production/fable/out/ count on.

  python3 -I prep.py <new book files> [<old cuts>]     # both folders: see REPORT.md, "The text"

Same cutter, prompt and stems as production/fable/prep.py. A chapter is "same" when its Greek tokens (id and form),
its numbered English words and its parts are all equal; then the old Opus output stands. Writes changed.json;
without <old cuts> it only rebuilds cuts/ and prompts/. The book files must match src-2026-12-24.sha256.
"""
import difflib, hashlib, json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent; PROD = HERE.parents[1]; REPO = PROD.parents[3]
SRC, OLD = Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None
for l in (HERE / "src-2026-12-24.sha256").read_text().splitlines():
    h, n = l.split(); assert hashlib.sha256((SRC / n).read_bytes()).hexdigest() == h, f"{n} is not the text the outputs were read from"


def names(work):
    y = (REPO / "manifests" / f"{work}-public.yaml").read_text()
    title = re.search(r'^\s*title:\s*"([^"]+)"', y, re.M).group(1)
    eng = re.search(r'^\s*english_translation:\s*"([^"]+)"', y, re.M).group(1)
    sec = re.search(r'^\s*secondary:\s*\n(?:\s+.*\n)*?\s+name:\s*"([^"]+)"', y, re.M)
    return title, {"english": eng, "ross": sec.group(1) if sec else None}


for d in ("cuts", "prompts"):
    (HERE / d).mkdir(exist_ok=True)
    for f in (HERE / d).iterdir(): f.unlink()
changed, same = {}, 0
for work in ("Meta", "Pol"):
    title, label = names(work)
    for f in sorted(SRC.glob(f"{work}-[0-9][0-9].json")):
        book = f.stem.rsplit("-", 1)[1]; segs = json.loads(f.read_text())["segments"]
        for slot in sorted({k for s in segs for k, v in s.items() if k in ("english", "ross") and v}):
            for ch in dict.fromkeys(c["chapter"] for s in segs for c in (s.get("chapterStarts") or [])):
                stem = f"{work}-{book}-{int(ch):02d}-{slot}"; cut = HERE / "cuts" / f"{stem}.json"
                subprocess.run([sys.executable, "-I", str(PROD / "cut.py"), str(f), str(cut), "--chapters", str(ch), "--slot", slot,
                                "--translator", label[slot]], check=True, capture_output=True)
                short = label[slot].split(" (")[0].split(",")[0].split()[-1]
                subprocess.run([sys.executable, "-I", str(PROD / "prompt.py"), str(cut),
                                f"{title}, book {int(book)}, chapter {ch}, {short}", str(HERE / "prompts")], check=True, capture_output=True)
                if not OLD: continue
                new = json.loads(cut.read_text()); old = json.loads((OLD / f"{stem}.json").read_text())
                diff = {}
                for part, get in (("greek", lambda d: [" ".join(x) for x in d["greek"]]), ("words", lambda d: d["words"])):
                    a, b = get(old), get(new)
                    if a != b:
                        diff[part] = [[" ".join(a[i:j]), " ".join(b[k:l])] for op, i, j, k, l in
                                      difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if op != "equal"]
                if old["parts"] != new["parts"]: diff["parts"] = [list(map(len, old["parts"])), list(map(len, new["parts"]))]
                if diff: changed[stem] = {"prompts": len(new["parts"]), **diff}
                else: same += 1
if not OLD: sys.exit(print(f"{len(list((HERE / 'cuts').glob('*.json')))} cuts, {len(list((HERE / 'prompts').glob('*.txt')))} prompts"))
old_stems = {f.stem for f in OLD.glob("Meta-*.json")} | {f.stem for f in OLD.glob("Pol-*.json")}
assert old_stems == {f.stem for f in (HERE / "cuts").glob("*.json")}, "the two sets of cuts name different chapters"
(HERE / "changed.json").write_text(json.dumps(changed, ensure_ascii=False, indent=1) + "\n")
print(f"{same} chapters the same, {len(changed)} changed ({sum(v['prompts'] for v in changed.values())} prompts); "
      f"{len(list((HERE / 'prompts').glob('*.txt')))} prompts in all")
