"""Draw 30 units of one translation where the two readings give different Literal words, spread over the books.

  python3 -I sample.py ross [seed]     # prints Greek line, English around the words, both readings; keep the output out of git
"""
import json, random, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import merge as M
slot = sys.argv[1]; seed = int(sys.argv[2]) if len(sys.argv) > 2 else 24; rows = []
for f in sorted((HERE / "cuts").glob(f"EN*-{slot}.json" if slot in ("ross", "peters", "english") else f"Rhet*-{slot[5:]}.json")):
    s = f.stem; cut = json.loads(f.read_text()); n = range(1, len(cut["parts"]) + 1); ff = [HERE / "out" / f"{s}-p{k}-fable.json" for k in n]
    if not all(x.exists() for x in ff): continue
    at = {k: u for u in M.load(ff, cut) for k in u["g"]}
    for u in M.load([M.opus_file(s, k) for k in n], cut):
        if u["lit"] != set().union(*(at[k]["lit"] for k in u["g"])): rows.append((s, u, [v for i, v in enumerate(at[k] for k in u["g"]) if v not in [at[k] for k in u["g"]][:i]], cut))
print(len(rows), "units differ in Literal"); random.seed(seed)
for i, (s, u, vs, cut) in enumerate(random.sample(rows, 30), 1):
    W, form = cut["words"], dict(cut["greek"]); ws = lambda x: " ".join(f"{W[w]}{w}" for w in sorted(x)) or "-"
    al = set().union(*(x[L] for x in [u, *vs] for L in ("lit", "loose", "sup"))); lid = u["g"][0].rsplit(".", 1)[0]; ls = list(cut["lines"]); j = ls.index(lid)
    print(f"\n{i}. {s} {u['g'][0]} «{' '.join(form[k] for k in u['g'])}»\n  GR {' / '.join(cut['lines'][x] for x in ls[max(0, j - 1):j + 3])}")
    if al: print("  EN", " ".join(f"{W[w]}{w}" if w in al else W[w] for w in range(max(0, min(al) - 14), min(len(W), min(max(al), min(al) + 40) + 14))))
    for who, us in (("Opus", [u]), ("Fable", vs)):
        for x in us: print(f"  {who} «{' '.join(form[k] for k in x['g'])}» lit[{ws(x['lit'])}] loose[{ws(x['loose'])}] sup[{ws(x['sup'])}]")
