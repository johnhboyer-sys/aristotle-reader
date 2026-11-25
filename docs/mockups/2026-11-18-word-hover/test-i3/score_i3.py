"""Score the v4 aligners on NE I.3 (Ostwald) against John's reading.

  python3 -I score_i3.py          # only the stretch he has reviewed: up to his last corrected token
  python3 -I score_i3.py --all    # the whole chapter (once he says I.3 is done)
  python3 -I score_i3.py --db=john-snap-3   # score another snapshot folder (default john-db)
  python3 -I score_i3.py --all --db=john-snap-7 --prompt=v5   # score the v5 outputs (out5-i3-*.json)

John's reading is what the review page calls "Yours": Opus v4 for each token,
his `corrections` docs laid over it, his `units` docs (joins) laid over Opus's
units, plus τε … καί (b26.3 + b27.0) as one unit (his 2026-11-19 ruling).
Snapshot: john-db/. Supplied counts as Loose in every column, and the
"sup →" column shows how each aligner labelled his Supplied words.

The page started from Opus v4, so Opus is anchored and scores high by
construction; Codex and Sonnet are the fair comparison. The triage lines ask
how many of the units he changed lists A, B, and A ∪ B (triage-i3.json, made
before his review) would have shown him.
"""
import json, sys
from pathlib import Path

HERE = Path(__file__).parent
DB = HERE / next((a[5:] for a in sys.argv if a.startswith("--db=")), "john-db")   # --db=john-snap-3 for another snapshot
d = json.loads((HERE / "i3.json").read_text())
order = [g for g, _ in d["greek"]]
pos = {g: i for i, g in enumerate(order)}
nwords = len(d["words"])
TE_KAI = ("b26.3", "b27.0")


def load(f):
    """Per-token (lit, loose, sup) and multi-token units from one aligner's output.
    v5 outputs carry "sup"; it is also folded into loose, so columns stay comparable with v4."""
    r = json.loads((HERE / f).read_text())
    lit, loose, sup, units = {}, {}, {}, []
    for x in r["units"]:
        g = [k for k in x["g"] if k in pos]
        if len(g) > 1: units.append(tuple(g))
        for k in g:
            lit[k] = {w for w in x["lit"] if 0 <= w < nwords}
            sup[k] = {w for w in x.get("sup", []) if 0 <= w < nwords} - lit[k]
            loose[k] = ({w for w in x["loose"] if 0 <= w < nwords} | sup[k]) - lit[k]
    return lit, loose, sup, units


V4 = {"Opus 5.5": "out4s-i3-claude-opus-5-5.json", "GPT-6.1 Sol": "out4-i3-codex.json",
      "Sonnet 5.5": "out4s-i3-claude-sonnet-5-5.json"}
PROMPT = next((a[9:] for a in sys.argv if a.startswith("--prompt=")), "v4")
RUNS = V4 if PROMPT == "v4" else {"Opus 5.5": f"out{PROMPT[1:]}-i3-claude-opus-5-5.json", "GPT-6.1 Sol": f"out{PROMPT[1:]}-i3-codex.json",
                                  "Sonnet 5.5": f"out{PROMPT[1:]}-i3-claude-sonnet-5-5.json"}
runs = {label: load(f) for label, f in RUNS.items() if (HERE / f).exists()}
blit, bloose, _, bunits = load(V4["Opus 5.5"])   # the review page's base, whatever prompt is scored

# --- John's reading ---------------------------------------------------------
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); from snapshot import coll
corr = coll(DB, "corrections")
joins = {k: tuple(v["u"]) for k, v in coll(DB, "units").items()}
assert corr, "john-db/corrections is empty: snapshot the page's store first"
unit_of = {k: u for u in bunits for k in u}
for k, u in joins.items():             # a join or split doc overrides the base unit of each member
    for m in unit_of.get(k, (k,)):
        if m not in u: unit_of[m] = (m,) if m not in joins else joins[m]
    unit_of[k] = u
merged = tuple(sorted(set(unit_of.get(TE_KAI[0], (TE_KAI[0],))) | set(unit_of.get(TE_KAI[1], (TE_KAI[1],))), key=pos.get))
for k in merged: unit_of[k] = merged
units = list(dict.fromkeys(tuple(sorted(unit_of.get(g, (g,)), key=pos.get)) for g in order))

glit, gloose, gsup = {}, {}, {}
for g in order:
    if g in corr:
        c = corr[g]
        glit[g] = set(c["lit"]); gsup[g] = set(c.get("sup", [])) - glit[g]; gloose[g] = set(c["loose"]) - glit[g] - gsup[g]
    else:
        glit[g] = set(blit.get(g, ())); gloose[g] = set(bloose.get(g, ())); gsup[g] = set()

# --- scope ------------------------------------------------------------------
last = max(corr, key=pos.get)
cut = len(order) - 1 if "--all" in sys.argv else pos[last]
scope = [u for u in units if all(pos[k] <= cut for k in u)]
U = lambda m, u: set().union(*(m.get(k, set()) for k in u))
G_lit = {u: U(glit, u) for u in scope}
G_sup = {u: U(gsup, u) - G_lit[u] for u in scope}
G_lo = {u: (U(gloose, u) | G_sup[u]) - G_lit[u] for u in scope}     # Supplied scored as Loose


def prf(model, gold):
    mp = {(u, w) for u in scope for w in model[u]}; gp = {(u, w) for u in scope for w in gold[u]}
    p = len(mp & gp) / len(mp) if mp else 0; r = len(mp & gp) / len(gp) if gp else 0
    return p, r, (2 * p * r / (p + r) if p + r else 0)


where = "whole chapter" if "--all" in sys.argv else f"through {last} (his last correction; chapter ends at {order[-1]})"
print(f"NE I.3 Ostwald, {where}: {len(scope)} of {len(units)} units scored; gold {sum(map(len, G_lit.values()))} Literal"
      f" + {sum(map(len, G_lo.values()))} Loose links ({sum(map(len, G_sup.values()))} of them Supplied)\n")
print(f"prompt {PROMPT}: {', '.join(runs) or 'no outputs yet'}")
print(f"{'aligner':12} {'lit P':>6} {'lit R':>6} {'loose P':>8} {'loose R':>8} {'all F1':>7} {'exact':>9}  {'units':>5}  sup → lit/loose/none  sup P/R")
multi = [u for u in scope if len(u) > 1]
rows = []
for label, (ml, mo, ms, mu) in runs.items():
    L = {u: U(ml, u) for u in scope}; O = {u: U(mo, u) - L[u] for u in scope}
    lp, lr, _ = prf(L, G_lit); op, orr, _ = prf(O, G_lo)
    _, _, af = prf({u: L[u] | O[u] for u in scope}, {u: G_lit[u] | G_lo[u] for u in scope})
    exact = sum(L[u] == G_lit[u] and O[u] == G_lo[u] for u in scope)
    found = sum(1 for u in multi if any(set(u) <= set(m) for m in mu))
    sup = [(u, w) for u in scope for w in G_sup[u]]
    s_l = sum(w in L[u] for u, w in sup); s_o = sum(w in O[u] for u, w in sup)
    sp_, sr_, _ = prf({u: U(ms, u) - L[u] for u in scope}, G_sup)
    print(f"{label:12} {lp:6.2f} {lr:6.2f} {op:8.2f} {orr:8.2f} {af:7.2f} {exact:4}/{len(scope):<4}  {found:2}/{len(multi):<2}  {s_l}/{s_o}/{len(sup) - s_l - s_o:<12}  {sp_:.2f}/{sr_:.2f}")
    rows.append({"aligner": label, "lit_p": lp, "lit_r": lr, "loose_p": op, "loose_r": orr, "all_f1": af, "sup_p": sp_, "sup_r": sr_,
                 "exact": exact, "units": len(scope), "multi_found": found, "multi": len(multi)})

# --- triage: did list A / B show him the units he changed? -----------------
base_units = {k: u for u in bunits for k in u}
changed = [u for u in scope if U(blit, u) != G_lit[u] or (U(bloose, u) - U(blit, u)) != G_lo[u]
           or any(base_units.get(k, (k,)) != u for k in u)]
t = json.loads((HERE / "triage-i3.json").read_text())
A = {k for u in t["A"] for k in u}; B = {k for u in t["B"] for k in u}
in_scope = {k for u in scope for k in u}
print(f"\nHe changed {len(changed)} of {len(scope)} units (vs Opus v4, the page's base).")
for name, toks, n in [("A  Opus≠Codex", A, t["A"]), ("B  comparison", B, t["B"]), ("A∪B", A | B, t["A"] + t["B"])]:
    shown = len({tuple(u) for u in n if set(u) <= in_scope})
    hit = [u for u in changed if set(u) & toks]
    print(f"{name:14} shows {shown:3} of {len(scope)} units; catches {len(hit):3}/{len(changed)} = {len(hit) / len(changed):.2f}")
missed = [u for u in changed if not set(u) & (A | B)]
print("missed by A∪B:", " ".join("+".join(u) for u in missed))
json.dump({"scope": where, "rows": rows, "changed": ["+".join(u) for u in changed],
           "missed_by_AB": ["+".join(u) for u in missed]},
          open(HERE / f"scores-i3{'-all' if '--all' in sys.argv else ''}{'' if DB.name == 'john-db' else '-' + DB.name}{'' if PROMPT == 'v4' else '-' + PROMPT}.json", "w"), ensure_ascii=False, indent=1)
