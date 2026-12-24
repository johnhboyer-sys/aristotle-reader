"""Hand out the prompts still to be read, whole chapters together where they fit.

  python3 -I claim.py need                       # how many prompts each model still owes, by translation
  python3 -I claim.py <opus|fable> <workers>     # write scratch/claims/<tag>.txt for so many workers, print the tags
  python3 -I claim.py reset                      # after an interruption: forget claims with no valid output

A prompt needs a model when its chapter is read again by both, or when the chapter's first reading stands and was the
other model's (first() finds that file). Six to nine prompts a worker, fewer Greek words over about 1,900.
"""
import json, re, sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent; PROD = HERE.parents[1]
sys.path.insert(0, str(HERE))
from validate import check
REP = json.loads((HERE / "compare.json").read_text())
FAM = [("DA", "ross"), ("Phys", "english"), ("Cael", "english"), ("GC", "english"), ("Mete", "english"), ("PA", "english"), ("GA", "english")] + \
      [(w, "english") for w in "Sens Mem Somn Insomn DivSomn Long Juv MA IA HA".split()] + \
      [("Top", "pickard"), ("SE", "pickard"), ("Top", "owen"), ("SE", "owen"), ("Poet", "butcher"), ("Poet", "fyfe")]
CL = HERE / "scratch" / "claims"


def fam(stem): return re.match(r"[A-Za-z]+", stem).group(), stem.rsplit("-", 1)[1]


def first(stem, k):
    """(path, model) of the reading made before 2026-12-24."""
    d = {"Top": "topse", "SE": "topse", "Poet": "poetics"}.get(fam(stem)[0], "fable")
    for m in ("opus", "fable"):
        p = PROD / d / "out" / f"{stem}-p{k}-{m}.json"
        if p.exists(): return p, m
    return None, None


def need(model):
    o = {f: i for i, f in enumerate(FAM)}
    if model == "opus": o = {f: i for i, f in enumerate(FAM[1:2] + FAM[:1] + FAM[2:])}
    out = []
    for stem, v in REP.items():
        for k in range(1, v["parts"] + 1):
            if v["first_reading"] == "again" or first(stem, k)[1] != model: out.append((o[fam(stem)], stem, k))
    return [f"{s}-p{k}" for _, s, k in sorted(out)]


def have(s, m): return (HERE / "out" / f"{s}-{m}.json").exists() and not check(s, m)


if __name__ == "__main__":
    CL.mkdir(parents=True, exist_ok=True); (HERE / "out").mkdir(exist_ok=True)
    claimed = {(m, s) for f in CL.glob("*.txt") for m in [{"o": "opus", "f": "fable"}[f.stem[0]]]
               for s in re.findall(r"^\S+-p\d+$", f.read_text(), re.M)}
    if sys.argv[1] == "need":
        for m in ("opus", "fable"):
            n = need(m); c = Counter(fam(s.rsplit("-p", 1)[0]) for s in n); d = Counter(fam(s.rsplit("-p", 1)[0]) for s in n if have(s, m))
            print(m, sum(d.values()), "of", len(n), "|", ", ".join(f"{a}-{b} {d[a, b]}/{c[a, b]}" for a, b in FAM if c[a, b]))
        sys.exit()
    if sys.argv[1] == "reset":
        for f in CL.glob("*.txt"): f.unlink()
        sys.exit()
    m, n = sys.argv[1], int(sys.argv[2])
    size = lambda s: len(json.loads((HERE / "cuts" / f"{s.rsplit('-p', 1)[0]}.json").read_text())["parts"][int(s.rsplit("-p", 1)[1]) - 1])
    todo = [s for s in need(m) if (m, s) not in claimed and not have(s, m)]
    last = max([int(f.stem[1:]) for f in CL.glob(m[0] + "*.txt")], default=0)
    for i in range(1, n + 1):
        got, w = [], 0
        while todo and len(got) < 9 and (len(got) < 6 or w + size(todo[0]) <= 1900 or (todo[0].rsplit("-p", 1)[0] == got[-1].rsplit("-p", 1)[0] and todo[0].endswith("-p2") is False and len(got) < 8)):
            w += size(todo[0]); got.append(todo.pop(0))
        if not got: print("nothing left for", m); break
        tag = f"{m[0]}{last + i:03d}"
        (HERE / "scratch" / tag).mkdir(exist_ok=True)
        (CL / f"{tag}.txt").write_text(f"Follow {HERE}/WORKER.md exactly.\n\nModel tag: {m}\nScratch folder: {HERE}/scratch/{tag}/\n\nStems:\n" + "\n".join(got) + "\n")
        print(tag, len(got), "prompts", w, "Greek words", got[0], "…", got[-1])
