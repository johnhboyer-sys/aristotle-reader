"""Score the production reading of Categories 1-4 (Edghill) against John's corrections.

  python3 -I production/score_cat.py --db=cat-snap-1

John's reading = the production merge (the review page's base, Supplied included), his
`corrections` laid over it, and his `units` docs (joins and splits) over its units; the same
gold logic as test-i5/score_i5.py. The production reading is the page's base, so it is
anchored: this measures what would ship as he left it, not a blind test.

Reader-visible columns, per unit (as for I.4 and I.5): Literal exactly right; wrong word lit
(a Literal word the gold does not have as Literal); Literal word missing (a gold Literal word
the reading lacks). Then the I.5-style exact/P/R table.
"""
import json, sys
from pathlib import Path

HERE = Path(__file__).parent
REV = HERE / "review"
DB = HERE / next((a[5:] for a in sys.argv if a.startswith("--db=")), "cat-snap-1")
d = json.loads((REV / "cat-1-4.json").read_text())
order = [g for g, _ in d["greek"]]; pos = {g: i for i, g in enumerate(order)}
W = d["words"]; nwords = len(W); form = dict(d["greek"])


def load(f):
    r = json.loads((REV / f).read_text())
    lit, loose, sup, units = {}, {}, {}, []
    for x in r["units"]:
        g = [k for k in x["g"] if k in pos]
        if len(g) > 1: units.append(tuple(sorted(g, key=pos.get)))
        for k in g:
            lit[k] = {w for w in x["lit"] if 0 <= w < nwords}
            sup[k] = {w for w in x.get("sup", []) if 0 <= w < nwords} - lit[k]
            loose[k] = {w for w in x["loose"] if 0 <= w < nwords} - lit[k] - sup[k]
    return lit, loose, sup, units


RUNS = {"Production": "cat-1-4-merged.json", "Opus 5.5": "cat-1-4-claude-opus-5-5.json", "GPT-6.1 Sol": "cat-1-4-codex.json"}
runs = {l: load(f) for l, f in RUNS.items()}
blit, bloose, bsup, bunits = runs["Production"]

sys.path.insert(0, str(HERE.resolve().parent)); from snapshot import coll
corr = coll(DB, "corrections")
joins = {k: tuple(v["u"]) for k, v in coll(DB, "units").items()}
assert corr, f"{DB}/corrections is empty: snapshot the page's store first"
assert all(k in pos for k in corr), f"corrections name unknown tokens: {[k for k in corr if k not in pos][:5]}"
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
    return (len(mp & gp) / len(mp) if mp else 0), (len(mp & gp) / len(gp) if gp else 0)


def reader(ml):
    n = len(UNITS); ex = wr = mi = 0
    for u in UNITS:
        m, g = U(ml, u), G[u][0]
        ex += m == g; wr += bool(m - g); mi += bool(g - m)
    return ex, wr, mi, n


if __name__ == "__main__":
    untouched = [g for g in order if g not in corr]
    print(f"Categories 1-4 Edghill (production): {len(UNITS)} units, {len(order)} tokens; he touched {len(corr)} tokens"
          f" ({len(untouched)} untouched); {len(joins)} unit docs")
    print(f"gold: {sum(len(x[0]) for x in G.values())} Literal, {sum(len(x[1]) for x in G.values())} Loose, {sum(len(x[2]) for x in G.values())} Supplied links\n")
    print(f"{'reading':12} {'Lit exact':>10} {'wrong lit':>10} {'missing':>9}")
    rows = []
    for label, (ml, mo, ms, mu) in runs.items():
        ex, wr, mi, n = reader(ml)
        print(f"{label:12} {100*ex/n:9.0f}% {100*wr/n:9.0f}% {100*mi/n:8.0f}%   ({ex}/{wr}/{mi} of {n})")
        rows.append({"reading": label, "lit_exact": ex, "wrong_lit": wr, "lit_missing": mi, "units": n})
    multi = [u for u in UNITS if len(u) > 1]
    print(f"\n{'reading':12} {'exact':>9} {'exact s→l':>10} {'joins':>6} {'lit P':>6} {'lit R':>6} {'loose P':>8} {'loose R':>8} {'sup P':>6} {'sup R':>6}")
    for row, (label, (ml, mo, ms, mu)) in zip(rows, runs.items()):
        M = {u: (U(ml, u), U(mo, u) - U(ml, u) - U(ms, u), U(ms, u) - U(ml, u)) for u in UNITS}
        ex = sum(M[u] == G[u] for u in UNITS)
        ex2 = sum(M[u][0] == G[u][0] and M[u][1] | M[u][2] == G[u][1] | G[u][2] for u in UNITS)
        jn = sum(any(set(u) <= set(m) for m in mu) for u in multi)
        (lp, lr), (op, orr), (sp, sr) = (prf({u: M[u][i] for u in UNITS}, {u: G[u][i] for u in UNITS}) for i in range(3))
        print(f"{label:12} {ex:4}/{len(UNITS):<4} {ex2:5}/{len(UNITS):<4} {jn:3}/{len(multi):<2} {lp:6.2f} {lr:6.2f} {op:8.2f} {orr:8.2f} {sp:6.2f} {sr:6.2f}")
        row.update({"exact": ex, "exact_sup_as_loose": ex2, "joins": jn, "multi": len(multi),
                    "lit_p": lp, "lit_r": lr, "loose_p": op, "loose_r": orr, "sup_p": sp, "sup_r": sr})
    bu = {k: u for u in bunits for k in u}
    changed = [u for u in UNITS if (U(blit, u), U(bloose, u) - U(blit, u) - U(bsup, u), U(bsup, u) - U(blit, u)) != G[u] or any(bu.get(k, (k,)) != u for k in u)]
    print(f"\nHe changed {len(changed)} of {len(UNITS)} units from the production reading.")
    owners = {}
    for u in UNITS:
        for kind, s in zip(("lit", "loose", "sup"), G[u]):
            for w in s: owners.setdefault(w, []).append(("+".join(u), kind))
    unl = [w for w in range(nwords) if w not in owners]
    print(f"English words linked to no unit: {len(unl)}", " ".join(f"{w}:{W[w]}" for w in unl[:40]))
    multi_o = {w: o for w, o in owners.items() if len({x for x, _ in o}) > 1}
    print(f"English words under more than one unit: {len(multi_o)}")
    for w, o in sorted(multi_o.items()):
        print(f"  {w:3} {W[w]:14} " + " | ".join(f"{x} {' '.join(form[k] for k in x.split('+'))}:{k}" for x, k in o))
    json.dump({"rows": rows, "changed": ["+".join(u) for u in changed], "unlinked": unl},
              open(HERE / f"scores-cat-{DB.name}.json", "w"), ensure_ascii=False, indent=1)
