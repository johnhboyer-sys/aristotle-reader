"""Score v4 and v5 on NE I.2 (Rackham) against the amended gold (rulings-i2/gold2.py:
John's 18 Nov gold plus his 23 Nov taps on the I.2 rulings page).

  python3 -I score_i2v2.py

Units shown as worked examples in prompts v2-v4 (score2.EXAMPLES) are left out for every
prompt, so v4 and v5 are scored on the same units. "exact" and the Loose columns fold
Supplied into Loose, so v4 (which has no Supplied list) is comparable; the sup columns
score v5's own Supplied list.
"""
import json, sys, io, contextlib
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "rulings-i2"))
import gold2
EXAMPLES = {"a18.7", "a18.9", "a19.0", "a19.4", "a22.3", "a22.4", "a28.3", "a28.4", "b1.3", "b1.7", "b2.0",
            "b7.4", "b7.5", "b7.6", "b7.8", "b10.8", "b10.9", "b11.0", "b11.1", "b11.2", "b11.3", "b11.4", "b11.5", "b11.6"}
units = [u for u in gold2.UNITS if not set(u) & EXAMPLES]
G = {u: gold2.GOLD[u] for u in units}
pos = gold2.pos; nwords = len(gold2.SJ.d["words"])
joined = [u for u in units if len(u) > 1]

RUNS = {"v4": {"Opus 5.5": "out4s-i2-claude-opus-5-5.json", "GPT-6.1 Sol": "out4-i2-codex.json", "Sonnet 5.5": "out4s-i2-claude-sonnet-5-5.json"},
        "v5": {"Opus 5.5": "out5s-i2-claude-opus-5-5.json", "GPT-6.1 Sol": "out5s-i2-codex.json", "Sonnet 5.5": "out5s-i2-claude-sonnet-5-5.json"},
        "v6": {"Opus 5.5": "out6-i2-claude-opus-5-5.json", "GPT-6.1 Sol": "out6-i2-codex.json", "Sonnet 5.5": "out6-i2-claude-sonnet-5-5.json"}}


def load(f):
    r = json.loads((HERE / f).read_text())
    lit, loose, sup, mu = {}, {}, {}, []
    for x in r["units"]:
        g = tuple(k for k in x["g"] if k in pos); mu.append(set(g))
        for k in g:
            lit[k] = {w for w in x["lit"] if 0 <= w < nwords}
            sup[k] = {w for w in x.get("sup", []) if 0 <= w < nwords} - lit[k]
            loose[k] = {w for w in x["loose"] if 0 <= w < nwords} - lit[k] - sup[k]
    U = lambda m, u: set().union(*(m.get(k, set()) for k in u))
    return {u: (U(lit, u), U(loose, u), U(sup, u)) for u in units}, mu


def prf(m, g):
    mp = {(u, w) for u in units for w in m[u]}; gp = {(u, w) for u in units for w in g[u]}
    p = len(mp & gp) / len(mp) if mp else 0; r = len(mp & gp) / len(gp) if gp else 0
    return p, r


print(f"rounds applied: {gold2.applied}")
print(f"I.2 amended gold: {len(units)} units scored ({len(gold2.UNITS) - len(units)} example units left out), "
      f"{len(joined)} of them joined; gold {sum(len(g[0]) for g in G.values())} lit / {sum(len(g[1]) for g in G.values())} loose / {sum(len(g[2]) for g in G.values())} sup links\n")
print(f"{'':4} {'aligner':12} {'exact':>11} {'joins':>7} {'lit P':>6} {'lit R':>6} {'lo+sup P':>9} {'lo+sup R':>9} {'sup P':>6} {'sup R':>6}")
out = []
for pr, runs in RUNS.items():
    for label, f in runs.items():
        if not (HERE / f).exists(): print(f"{pr:4} {label:12} (no output)"); continue
        m, mu = load(f)
        lo = lambda x: {u: x[u][1] | x[u][2] for u in units}
        gl = {u: G[u][1] | G[u][2] for u in units}
        ex = sum(m[u][0] == G[u][0] and m[u][1] | m[u][2] == gl[u] for u in units)
        jn = sum(any(set(u) <= s for s in mu) for u in joined)
        lp, lr = prf({u: m[u][0] for u in units}, {u: G[u][0] for u in units})
        op, orr = prf(lo(m), gl)
        sp, sr = prf({u: m[u][2] for u in units}, {u: G[u][2] for u in units}) if pr != "v4" else (None, None)
        f2 = lambda v: "  —" if v is None else f"{v:.2f}"
        print(f"{pr:4} {label:12} {ex:4}/{len(units)} {ex/len(units):.2f} {jn:3}/{len(joined)} {lp:6.2f} {lr:6.2f} {op:9.2f} {orr:9.2f} {f2(sp):>6} {f2(sr):>6}")
        out.append({"prompt": pr, "aligner": label, "exact": ex, "units": len(units), "joins": jn, "lit_p": lp, "lit_r": lr,
                    "loose_sup_p": op, "loose_sup_r": orr, "sup_p": sp, "sup_r": sr})
json.dump(out, open(HERE / "scores-i2-gold2.json", "w"), indent=1)
