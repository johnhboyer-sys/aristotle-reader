"""Draw disagreements about Literal English to read against the Greek (seeded, so the draw can be repeated).

  python3 -I differ.py <work> <slot> <n>       # e.g. DA ross 20

A disagreement is an Opus unit for whose Greek the two readings give different Literal English.
"""
import json, random, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from claim import REP, fam
from merge_all import files

work, slot, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); pool = []; total = 0
for stem in REP:
    if fam(stem) != (work, slot): continue
    r = files(stem)
    if not r: print("unfinished:", stem); continue
    d = json.loads((HERE / "cuts" / f"{stem}.json").read_text()); ids = [g for g, _ in d["greek"]]; at = {g: i for i, g in enumerate(ids)}
    U = {m: [u for f in r[m] for u in json.loads(f.read_text())["units"]] for m in r}
    F = {g: u for u in U["fable"] for g in u["g"]}
    for u in U["opus"]:
        total += 1
        fs = {id(F[g]): F[g] for g in u["g"]}.values()
        if set(u["lit"]) != set().union(*(x["lit"] for x in fs)): pool.append((stem, d, at, u, list(fs)))
print(f"{work} {slot}: {len(pool)} of {total} Opus units differ in Literal English; {n} drawn")
for i, (stem, d, at, u, fs) in enumerate(random.Random(20261224).sample(pool, n), 1):
    W = d["words"]; form = [f for _, f in d["greek"]]; t = lambda ws: " ".join(f"{W[w]}{w}" for w in sorted(ws)) or "-"
    gs = sorted(at[g] for g in u["g"]); ws = sorted({w for x in [u, *fs] for L in ("lit", "loose", "sup") for w in x[L]}) or [0]
    show = lambda x: " ".join(form[at[g]] for g in sorted(x["g"], key=at.get)) + f" | lit {t(x['lit'])} | loose {t(x['loose'])} | sup {t(x['sup'])}"
    print(f"\n{i}. {stem} {u['g'][0]}\n  Gk: {' '.join(form[max(0, gs[0] - 9):gs[-1] + 10])}\n  En: {' '.join(f'{W[w]}{w}' if w in ws else W[w] for w in range(max(0, ws[0] - 12), min(len(W), ws[-1] + 13)))[:900]}\n  O: {show(u)}")
    for x in fs: print("  F:", show(x))
