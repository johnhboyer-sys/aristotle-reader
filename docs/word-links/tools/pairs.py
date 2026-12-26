"""Half of a pair lighting both halves of the English: one ἐάν τε, οὔτε, εἴτε, ἤ or καί with ‘whether … or’, ‘neither … nor’,
‘either … or’, ‘both … and’, ‘not only … but’. A pair is one unit, or each half has its own word.
  python3 -I docs/word-links/tools/pairs.py <build/dist> <book> …"""
import json, sys
from pathlib import Path
P = [{"whether", "or"}, {"neither", "nor"}, {"either", "or"}, {"both", "and"}, {"only", "but"}, {"as", "so"}, {"between", "and"}]
for b in sys.argv[2:]:
    for g in json.loads((Path(sys.argv[1]) / f"EN/word-links/ostwald-{int(b):02d}.json").read_text())["groups"]:
        U = g["units"]
        for i, u in enumerate(U):
            ws = [t.lower() for k in (1, 2) for _, t in u[k]]
            if len(u[0]) == 1 and len(ws) <= 4 and any(p <= set(ws) for p in P):
                print(f"{b}.{'-'.join(g['chapters'])} {u[0][0][0]}.{u[0][0][1]} {u[0][0][2]} = {' '.join(ws)} [", " ".join(t for v in U[max(0, i - 3):i + 6] for *_, t in v[0]), "]")
