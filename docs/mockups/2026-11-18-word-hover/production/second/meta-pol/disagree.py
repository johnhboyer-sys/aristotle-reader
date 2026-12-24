"""Draw disagreements at random and print them with their Greek and English, to be read against the Greek.

  python3 -I disagree.py <translation, e.g. Meta-english> [<how many, 30>] [<seed, 1>]

A disagreement is an Opus unit whose Literal words are not the ones Fable gives the same Greek. Merged chapters only.
"""
import json, random, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent; OLD = HERE.parents[1] / "fable" / "out"
changed = json.loads((HERE / "changed.json").read_text())
w, slot = sys.argv[1].split("-"); n = int(sys.argv[2]) if len(sys.argv) > 2 else 30; seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
pool, total = [], 0
for m in sorted((HERE / "merged").glob(f"{w}-*-{slot}.json")):
    stem = m.stem; cut = json.loads((HERE / "cuts" / m.name).read_text())
    rd = lambda d, who: [u for k in range(1, len(cut["parts"]) + 1) for u in json.loads((d / f"{stem}-p{k}-{who}.json").read_text())["units"]]
    f = {g: u for u in rd(HERE / "out", "fable") for g in u["g"]}
    for u in rd(HERE / "out" if stem in changed else OLD, "opus"):
        total += 1
        if set(u["lit"]) != set().union(*(f[g]["lit"] for g in u["g"])): pool.append((stem, u, f, cut))
print(f"{len(pool)} disagreements in {total} units; {n} drawn with seed {seed}")
for i, (stem, u, f, cut) in enumerate(random.Random(seed).sample(pool, n), 1):
    form = dict(cut["greek"]); ids = list(form); W = cut["words"]; at = sorted(ids.index(g) for g in u["g"])
    fu = []; [fu.append(f[g]) for g in u["g"] if f[g] not in fu]
    show = lambda x: " ".join(form[g] for g in x["g"]) + " | " + " ; ".join(l + ": " + " ".join(f"{W[k]}({k})" for k in sorted(x[l])) for l in ("lit", "loose", "sup") if x[l])
    nums = [k for x in [u] + fu for l in ("lit", "loose", "sup") for k in x[l]]
    print(f"\n{i}. {stem} {u['g'][0]}\n  Greek: " + " ".join(("[" + form[ids[k]] + "]") if ids[k] in u["g"] else form[ids[k]] for k in range(max(0, at[0] - 9), min(len(ids), at[-1] + 10))))
    if nums: print("  English: " + " ".join(f"{W[k]}({k})" if k in nums else W[k] for k in range(max(0, min(nums) - 10), min(len(W), max(nums) + 11)))[:900])
    print("  Opus:  " + show(u)); [print("  Fable: " + show(x)) for x in fu]
