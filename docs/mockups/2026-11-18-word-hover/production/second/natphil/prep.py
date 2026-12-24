"""Second reading of natural philosophy, Topics, SE and Poetics (2026-12-24): cut every chapter from the repaired
text and from the text the first reading was made on, compare, and write v6 prompts from the repaired cut.

  python3 -I prep.py <old src dir> <new src dir>     # both hold <Work>-<book, 2 digits>.json

cuts-old/ and cuts/ (new) are gitignored, as are prompts/. compare.json (tracked) says for each cut: same / differs,
and what differs. The first reading stands where the token ids are the same and every word, Greek and English, is the
same word: a medial ς put right to σ, a capital, or a quotation mark at a word's edge does not make another word
(those are listed under "respelled"). Then the old parts are kept too, so its part files still line up. Anything
else is read again by both models.

Two printed lines can carry one Bekker number (a transposed or bracketed line: DA 430b20; Phys. 205a25, 205b1,
226b23, 226b27, 227a10). cut.py then gave two words one id and lost the first line's text. Before cutting, the
second such line gets the sub-line letter "_2" (ids 205a25_2.0 ...), which cut.py already carries into the id. Smith's De anima (DA english) is another session's.
Stems as in the first reading: fable/ <Work>-<bk>-<ch>-<slot>, topse/ Top1-01-pickard, poetics/ Poet-01-fyfe.
"""
import difflib, json, re, subprocess, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent; PROD = HERE.parents[1]; REPO = HERE.parents[5]
OLD, NEW = Path(sys.argv[1]), Path(sys.argv[2])
WORKS = "Phys Cael GC Mete DA PA GA Sens Mem Somn Insomn DivSomn Long Juv MA IA HA Top SE Poet".split()
ROMAN = "I II III IV V VI VII VIII".split()
SP = {"Top": {"pickard": ("english", "W. A. Pickard-Cambridge, 1928", "Pickard-Cambridge"), "owen": ("ross", "O. F. Owen, 1853", "Owen")},
      "Poet": {"fyfe": ("english", "W. H. Fyfe, 1932", "Fyfe"), "butcher": ("ross", "S. H. Butcher, 1907", "Butcher")}}
SP["SE"] = SP["Top"]


def names(work):
    y = (REPO / "manifests" / f"{work}.yaml").read_text()
    title = re.search(r'^\s*title:\s*"([^"]+)"', y, re.M).group(1)
    eng = re.search(r'^\s*english_translation:\s*"([^"]+)"', y, re.M).group(1)
    sec = re.search(r'^\s*secondary:\s*\n(?:\s+.*\n)*?\s+name:\s*"([^"]+)"', y, re.M)
    return title, {"english": eng, "ross": sec.group(1) if sec else None}


def jobs(src):
    for work in WORKS:
        for f in sorted(src.glob(f"{work}-[0-9][0-9].json")):
            bk = f.stem.rsplit("-", 1)[1]; segs = json.loads(f.read_text())["segments"]
            for ch in dict.fromkeys(c["chapter"] for s in segs for c in (s.get("chapterStarts") or [])):
                if work in SP:
                    for t, (slot, lab, short) in SP[work].items():
                        stem = f"Poet-{int(ch):02d}-{t}" if work == "Poet" else f"{work}{int(bk)}-{int(ch):02d}-{t}"
                        head = {"Top": f"Topics {ROMAN[int(bk) - 1]}", "SE": "Sophistical Refutations", "Poet": "Poetics"}[work]
                        yield stem, f, ch, slot, lab, f"{head}, chapter {ch}, {short}"
                else:
                    title, label = names(work)
                    for slot in (["ross"] if work == "DA" else ["english"]):
                        short = label[slot].split(" (")[0].split(",")[0].split()[-1]
                        yield f"{work}-{bk}-{int(ch):02d}-{slot}", f, ch, slot, label[slot], f"{title}, book {int(bk)}, chapter {ch}, {short}"


def cut(job, d):
    stem, f, ch, slot, lab, _ = job
    r = subprocess.run([sys.executable, "-I", str(PROD / "cut.py"), str(f), str(d / f"{stem}.json"), "--chapters", str(ch),
                        "--slot", slot, "--translator", lab], capture_output=True, text=True)
    return f"{stem}: {r.stderr.strip()[-200:]}" if r.returncode else None


def unrepeat(src, dst):
    """Copy the book files, marking the second line of a repeated number."""
    dst.mkdir(parents=True, exist_ok=True)
    for f in sorted(src.glob("*-[0-9][0-9].json")):
        d = json.loads(f.read_text())
        for s in d["segments"]:
            seen = Counter()
            for l in s["greek"]:
                k = (l["n"], l.get("sub", "")); seen[k] += 1
                if seen[k] > 1: l["sub"] = f"{k[1]}_{seen[k]}"; print("repeated line", f.name, s["id"], l["n"], "->", l["sub"])
        (dst / f.name).write_text(json.dumps(d, ensure_ascii=False))
    return dst


def norm(w):
    return re.sub(r"ς(?=\w)", "σ", w).strip("'’").lower()


def alike(a, b):
    """[(old, new)] of respelled words when the lists are the same words, else None."""
    if len(a) != len(b) or any(norm(x) != norm(y) for x, y in zip(a, b)): return None
    return [[x, y] for x, y in zip(a, b) if x != y]


NEW = unrepeat(NEW, HERE / "scratch" / "src-new")
for d in ("cuts-old", "cuts", "prompts"): (HERE / d).mkdir(exist_ok=True)
J = {}
for src, d in ((OLD, "cuts-old"), (NEW, "cuts")):
    js = list(jobs(src)); J[d] = {j[0]: j for j in js}
    with ThreadPoolExecutor(4) as ex: errs = [e for e in ex.map(lambda j: cut(j, HERE / d), js) if e]
    print(d, len(js), "cuts;", len(errs), "failed", *errs, sep="\n  ")
print("only in one:", sorted(J["cuts-old"].keys() ^ J["cuts"].keys()))
rep = {}
for stem, job in J["cuts"].items():
    nf = HERE / "cuts" / f"{stem}.json"; of = HERE / "cuts-old" / f"{stem}.json"
    n = json.loads(nf.read_text())
    e = {"tokens": len(n["greek"]), "words": len(n["words"])}
    c = Counter(g for g, _ in n["greek"]); dup = sorted(k for k, v in c.items() if v > 1)
    if dup: e["repeated"] = dup
    if of.exists():
        o = json.loads(of.read_text())
        ids = [k for k, _ in o["greek"]] == [k for k, _ in n["greek"]]
        g = alike([f for _, f in o["greek"]], [f for _, f in n["greek"]]) if ids else None
        w = alike(o["words"], n["words"])
        if g is not None and w is not None:
            e["first_reading"] = "stands"
            if g or w: e["respelled"] = g + w
            if o["parts"] != n["parts"]:
                n["parts"] = o["parts"]; nf.write_text(json.dumps(n, ensure_ascii=False, indent=1)); e["old_parts_kept"] = True
        else:
            e["first_reading"] = "again"
            e["differs"] = [[lab, " ".join(x[i:j])[:80], " ".join(y[k:l])[:80]]
                for lab, x, y in (("greek", [f for _, f in o["greek"]], [f for _, f in n["greek"]]), ("english", o["words"], n["words"]))
                for op, i, j, k, l in difflib.SequenceMatcher(None, [norm(v) for v in x], [norm(v) for v in y], autojunk=False).get_opcodes() if op != "equal"]
            if not ids and not any(d[0] == "greek" for d in e["differs"]): e["differs"].append(["greek", "repeated token ids", "ids made unique"])
    else: e["first_reading"] = "again"
    e["parts"] = len(n["parts"]); rep[stem] = e
    subprocess.run([sys.executable, "-I", str(PROD / "prompt.py"), str(nf), job[5], str(HERE / "prompts")], check=True, capture_output=True)
(HERE / "compare.json").write_text(json.dumps(rep, ensure_ascii=False, indent=0))
print(len(rep), "cuts,", len(list((HERE / "prompts").glob("*.txt"))), "prompts,", sum(v["first_reading"] == "again" for v in rep.values()), "to read again")
