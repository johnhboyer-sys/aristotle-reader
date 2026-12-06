"""Score Opus against John's rulings on a judging page (2026-12-05).

  python3 -I score_judging.py <key> <snapshot.json>     # e.g. ross ross-snap-1.json

<key>/ holds the page's cut (<key>.json) and Opus base (opus.json); both are gitignored, made
by build.py. The snapshot is packed: {"corrections": {...}, "units": {...}}.
If <key>/words-ix2.json exists (only Pickard: its page counts ":" and "=" as words), Opus and
the rulings saved without "ix": 2 are mapped onto the new numbers through its O2N list.
Prints untouched tokens, stale unit fields, English words unlinked or under two units, the
reader-visible Literal score (exact / wrong word lit / Literal word missing), and each unit
where John's labels differ from Opus.
"""
import json, sys
from pathlib import Path

key, snapf = sys.argv[1], sys.argv[2]
d = json.load(open(f"{key}/{key}.json")); form = dict(d["greek"])
order = [g for g, _ in d["greek"]]; pos = {g: i for i, g in enumerate(order)}; W = d["words"]
ix2 = Path(f"{key}/words-ix2.json")
if ix2.exists():
    P = json.loads(ix2.read_text()); W = P["W"]; rm = lambda ws: {P["O2N"][w] for w in ws}
else:
    rm = set
snap = json.load(open(snapf)); corr = snap["corrections"]
joins = {k: tuple(v["u"]) for k, v in snap["units"].items()}

ou, olab = {}, {}
for x in json.load(open(f"{key}/opus.json"))["units"]:
    u = tuple(sorted((k for k in x["g"] if k in pos), key=pos.get))
    L = rm(x["lit"]); S = rm(x.get("sup", [])) - L
    for k in u: ou[k] = u; olab[k] = (L, rm(x["loose"]) - L - S, S)
for g in order: ou.setdefault(g, (g,)); olab.setdefault(g, (set(), set(), set()))


def gold(k):
    if k not in corr: return olab[k]
    c = corr[k]; f = set if c.get("ix") == 2 else rm
    L = f(c["lit"]); S = f(c["sup"]) - L
    return (L, f(c["loose"]) - L - S, S)


unit_of = dict(ou)
for k, u in joins.items():
    for m in unit_of.get(k, (k,)):
        if m not in u: unit_of[m] = (m,) if m not in joins else joins[m]
    unit_of[k] = u
UNITS = list(dict.fromkeys(tuple(sorted(unit_of[g], key=pos.get)) for g in order))
lab = lambda m, u: tuple(set().union(*(m(k)[i] for k in u)) for i in range(3))
opus = lambda k: olab[k]
name = lambda u: " ".join(form[k] for k in u)

owners = {}
for u in UNITS:
    for i, s in enumerate(lab(gold, u)):
        for w in s: owners.setdefault(w, []).append((name(u), ("lit", "loose", "sup")[i]))
for k, c in corr.items():
    if tuple(c["unit"].split("+")) != unit_of[k]: print("stale unit field:", k, form[k], c["unit"], unit_of[k])
print("untouched:", [f"{g} {form[g]}" for g in order if g not in corr])
print("unlinked:", [f"{w}:{W[w]}" for w in range(len(W)) if w not in owners])
for w, ow in sorted(owners.items()):
    if len({x for x, _ in ow}) > 1: print("shared", w, W[w], ow)
ex = wr = mi = 0; diffs = []
ws = lambda s: " ".join(W[w] for w in sorted(s)) or "—"
for u in UNITS:
    G, M = lab(gold, u), lab(opus, u)
    ex += M[0] == G[0]; wr += bool(M[0] - G[0]); mi += bool(G[0] - M[0])
    if G != M:
        diffs.append(f"  {name(u):28} Opus lit[{ws(M[0])}] loose[{ws(M[1])}] sup[{ws(M[2])}]\n"
                     f"  {'':28} John lit[{ws(G[0])}] loose[{ws(G[1])}] sup[{ws(G[2])}]")
n = len(UNITS)
print(f"Opus vs John Literal: {100*ex/n:.0f}/{100*wr/n:.0f}/{100*mi/n:.0f} ({ex}/{wr}/{mi} of {n}); "
      f"all labels exact {sum(lab(gold, u) == lab(opus, u) for u in UNITS)}")
print("\n".join(diffs))
