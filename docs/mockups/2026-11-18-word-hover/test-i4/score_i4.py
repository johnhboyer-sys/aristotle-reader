"""Score the v6 aligners on NE I.4 (Ostwald), the held-out chapter, against John's reading.

  python3 -I score_i4.py [--db=john-snap-3]   # snap-1: before the Supplied restore; snap-2: before the I.4 rulings cards

John's reading = Opus v6 for each token (the review page's base, Supplied included), his
`corrections` laid over it, and his `units` docs (joins and splits) over Opus's units.
He touched 303 of 306 tokens. Opus is the page's base, so Opus is anchored and scores
high by construction; Codex and Sonnet are the fair comparison. Columns: exact (Literal,
Loose and Supplied all match), exact with Supplied folded into Loose (comparable with I.2
and I.3 tables), and P/R for each label.
"""
import json, sys
from pathlib import Path

HERE = Path(__file__).parent
DB = HERE / next((a[5:] for a in sys.argv if a.startswith("--db=")), "john-snap-3")
d = json.loads((HERE / "i4.json").read_text())
order = [g for g, _ in d["greek"]]; pos = {g: i for i, g in enumerate(order)}
W = d["words"]; nwords = len(W); form = dict(d["greek"])


def load(f):
    r = json.loads((HERE / f).read_text())
    lit, loose, sup, units = {}, {}, {}, []
    for x in r["units"]:
        g = [k for k in x["g"] if k in pos]
        if len(g) > 1: units.append(tuple(sorted(g, key=pos.get)))
        for k in g:
            lit[k] = {w for w in x["lit"] if 0 <= w < nwords}
            sup[k] = {w for w in x.get("sup", []) if 0 <= w < nwords} - lit[k]
            loose[k] = {w for w in x["loose"] if 0 <= w < nwords} - lit[k] - sup[k]
    return lit, loose, sup, units


RUNS = {"Opus 5.5": "out6-i4-claude-opus-5-5.json", "GPT-6.1 Sol": "out6-i4-codex.json", "GPT-6.2 Sol": "out6-i4-codex62.json", "Sonnet 5.5": "out6-i4-claude-sonnet-5-5.json", "Haiku 5.5": "out6-i4-claude-haiku-5-5.json",
        "Opus 5.5 r2": "out6-i4-claude-opus-5-5-r2.json", "Fable 5.2": "out6-i4-claude-fable-5-2.json", "Fable 5.2 r2": "out6-i4-claude-fable-5-2-r2.json"}
runs = {l: load(f) for l, f in RUNS.items()}
blit, bloose, bsup, bunits = runs["Opus 5.5"]

sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); from snapshot import coll
corr = coll(DB, "corrections")
joins = {k: tuple(v["u"]) for k, v in coll(DB, "units").items()}
assert corr, f"{DB}/corrections is empty: snapshot the page's store first"
unit_of = {k: u for u in bunits for k in u}
for k, u in joins.items():
    for m in unit_of.get(k, (k,)):
        if m not in u: unit_of[m] = (m,) if m not in joins else joins[m]
    unit_of[k] = u
UNITS = list(dict.fromkeys(tuple(sorted(unit_of.get(g, (g,)), key=pos.get)) for g in order))
assert sorted(k for u in UNITS for k in u) == sorted(order), "units must cover every token once"

glit, gloose, gsup = {}, {}, {}
for g in order:
    if g in corr:
        c = corr[g]; glit[g] = set(c["lit"]); gsup[g] = set(c.get("sup", [])) - glit[g]; gloose[g] = set(c["loose"]) - glit[g] - gsup[g]
    else:
        glit[g], gloose[g], gsup[g] = set(blit.get(g, ())), set(bloose.get(g, ())), set(bsup.get(g, ()))
U = lambda m, u: set().union(*(m.get(k, set()) for k in u))
G = {u: (U(glit, u), U(gloose, u) - U(glit, u) - U(gsup, u), U(gsup, u) - U(glit, u)) for u in UNITS}


def prf(m, g):
    mp = {(u, w) for u in UNITS for w in m[u]}; gp = {(u, w) for u in UNITS for w in g[u]}
    p = len(mp & gp) / len(mp) if mp else 0; r = len(mp & gp) / len(gp) if gp else 0
    return p, r


if __name__ == "__main__":
    untouched = [g for g in order if g not in corr]
    print(f"NE I.4 Ostwald (held out): {len(UNITS)} units, {len(order)} tokens; he touched {len(corr)} tokens"
          f" (untouched: {' '.join(f'{g} {form[g]}' for g in untouched) or 'none'}); {len(joins)} unit docs")
    print(f"gold: {sum(len(x[0]) for x in G.values())} Literal, {sum(len(x[1]) for x in G.values())} Loose, {sum(len(x[2]) for x in G.values())} Supplied links\n")
    multi = [u for u in UNITS if len(u) > 1]
    print(f"{'aligner':12} {'exact':>9} {'exact s→l':>10} {'joins':>6} {'lit P':>6} {'lit R':>6} {'loose P':>8} {'loose R':>8} {'sup P':>6} {'sup R':>6}")
    rows = []
    for label, (ml, mo, ms, mu) in runs.items():
        M = {u: (U(ml, u), U(mo, u) - U(ml, u) - U(ms, u), U(ms, u) - U(ml, u)) for u in UNITS}
        ex = sum(M[u] == G[u] for u in UNITS)
        ex2 = sum(M[u][0] == G[u][0] and M[u][1] | M[u][2] == G[u][1] | G[u][2] for u in UNITS)
        jn = sum(any(set(u) <= set(m) for m in mu) for u in multi)
        (lp, lr), (op, orr), (sp, sr) = (prf({u: M[u][i] for u in UNITS}, {u: G[u][i] for u in UNITS}) for i in range(3))
        print(f"{label:12} {ex:4}/{len(UNITS):<4} {ex2:5}/{len(UNITS):<4} {jn:3}/{len(multi):<2} {lp:6.2f} {lr:6.2f} {op:8.2f} {orr:8.2f} {sp:6.2f} {sr:6.2f}")
        rows.append({"aligner": label, "exact": ex, "exact_sup_as_loose": ex2, "units": len(UNITS), "joins": jn, "multi": len(multi),
                     "lit_p": lp, "lit_r": lr, "loose_p": op, "loose_r": orr, "sup_p": sp, "sup_r": sr})
    # how much he changed, and whether the dotted list (Opus != Codex) pointed at it
    cl, co, cs, _ = runs["GPT-6.1 Sol"]; bu = {k: u for u in bunits for k in u}
    changed = [u for u in UNITS if (U(blit, u), U(bloose, u) - U(blit, u) - U(bsup, u), U(bsup, u) - U(blit, u)) != G[u] or any(bu.get(k, (k,)) != u for k in u)]
    dotted = {k for g in order for k in [g] if (blit.get(g), bloose.get(g), bsup.get(g)) != (cl.get(g), co.get(g), cs.get(g))}
    hit = [u for u in changed if set(u) & dotted]
    print(f"\nHe changed {len(changed)} of {len(UNITS)} units from Opus v6; the dotted list (Opus ≠ Codex) touched {len(hit)} of them.")
    owners = {}
    for u in UNITS:
        for kind, s in zip(("lit", "loose", "sup"), G[u]):
            for w in s: owners.setdefault(w, []).append(("+".join(u), kind))
    unl = [w for w in range(nwords) if w not in owners]
    print("English words linked to no unit:", " ".join(f"{w}:{W[w]}" for w in unl) or "none")
    multi_o = {w: o for w, o in owners.items() if len({x for x, _ in o}) > 1}
    print(f"English words under more than one unit: {len(multi_o)}")
    for w, o in sorted(multi_o.items()):
        print(f"  {w:3} {W[w]:14} " + " | ".join(f"{x} {' '.join(form[k] for k in x.split('+'))}:{k}" for x, k in o))
    json.dump({"rows": rows, "changed": ["+".join(u) for u in changed], "unlinked": unl},
              open(HERE / f"scores-i4-{DB.name}.json", "w"), ensure_ascii=False, indent=1)
