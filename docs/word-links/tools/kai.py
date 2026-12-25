"""The kind a fresh reader found wrong in Book I's fifth draw: καί lighting an ‘even’ that belongs to another clause. Lists each καί alone
that lights an emphasis word, with the Greek and the English around it; the word may be right only if it stresses the same thing.
  python3 -I docs/word-links/tools/kai.py <build/dist> <book> …"""
import json, sys
from pathlib import Path
K = set("even actually fact indeed further really precisely very exactly merely simply".split()); n = 0
for b in sys.argv[2:]:
    for g in json.loads((Path(sys.argv[1]) / f"EN/word-links/ostwald-{int(b):02d}.json").read_text())["groups"]:
        U = g["units"]; W = {i: t for u in U for k in (1, 2, 3) for i, t in u[k]}
        for i, u in enumerate(U):
            if len(u[0]) > 1 or u[0][0][-1] not in ("καὶ", "καί", "κἀν", "κἂν"): continue
            w = [x for k in (1, 2, 3) for x in u[k]]; hit = [x for x in w if x[1].lower() in K]
            if not hit: continue
            n += 1; gr = " ".join(t for j in range(max(0, i - 5), min(len(U), i + 6)) for *_, t in U[j][0])
            a, z = min(x for x, _ in w), max(x for x, _ in w); on = {x for x, _ in w}
            print(f"{b}.{'-'.join(g['chapters'])} {u[0][0][0]}.{u[0][0][1]} [{gr}]", " ".join("*" + W[j] + "*" if j in on else W.get(j, "…") for j in range(max(0, a - 7), z + 8)))
print(n, "listed")
