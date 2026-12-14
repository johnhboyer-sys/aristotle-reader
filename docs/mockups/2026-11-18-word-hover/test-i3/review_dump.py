"""Print John's I.3 reading unit by unit, for review.

  python3 -I review_dump.py john-snap-3 [john-db]

Columns: unit, Greek, Literal / Loose / Supplied English; '*' marks a unit whose
reading differs from the second snapshot (his first pass). Then: English words
linked to no unit, and English words linked to more than one unit.
"""
import json, sys, runpy, io, contextlib
from pathlib import Path
HERE = Path(__file__).parent

def reading(db):
    sys.argv = ["x", "--all", f"--db={db}"]
    with contextlib.redirect_stdout(io.StringIO()):
        return runpy.run_path(str(HERE / "score_i3.py"))

ARGS = sys.argv[1:]
R = reading(ARGS[0]); P = reading(ARGS[1]) if len(ARGS) > 1 else None
W = R["d"]["words"]; form = dict(R["d"]["greek"])
w = lambda s: " ".join(f"{W[i]}" for i in sorted(s)) or "·"
def key(S, u): return (S["G_lit"].get(u), S["G_lo"].get(u, set()) - S["G_sup"].get(u, set()), S["G_sup"].get(u))
punits = {k: u for u in P["scope"] for k in u} if P else {}
owner = {}
for u in R["scope"]:
    lo = R["G_lo"][u] - R["G_sup"][u]
    for i in R["G_lit"][u] | R["G_lo"][u]: owner.setdefault(i, []).append(u)
    mark = ""
    if P:
        pu = punits.get(u[0])
        if pu != u: mark = "*u"
        elif key(P, pu) != key(R, u): mark = "*"
    print(f"{mark:2} {'+'.join(u):20} {' '.join(form[k] for k in u):30} L[{w(R['G_lit'][u])}] O[{w(lo)}] S[{w(R['G_sup'][u])}]")
    if mark and P and pu:
        print(f"{'':23} first pass {'+'.join(pu)}: L[{w(P['G_lit'][pu])}] O[{w(P['G_lo'][pu]-P['G_sup'][pu])}] S[{w(P['G_sup'][pu])}]")
print("\nUNLINKED English:", ", ".join(f"{i}:{W[i]}" for i in range(len(W)) if i not in owner))
print("\nSHARED English:", "; ".join(f"{i}:{W[i]} ← " + " | ".join('+'.join(u) for u in us) for i, us in owner.items() if len(us) > 1))
