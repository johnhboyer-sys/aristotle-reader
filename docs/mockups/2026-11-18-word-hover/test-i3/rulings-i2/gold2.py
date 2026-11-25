"""John's I.2 gold brought up to the I.3 rules: his 2026-11-23 taps on the I.2 rulings
page (db/rulings, 50 cards) laid over test-i2/score_john.py's gold.

  python3 -I rulings-i2/gold2.py     # self-check; prints what changed

Import it for UNITS (tuples of token ids, in text order) and GOLD {unit: (lit, loose, sup)}.
A ruled row replaces the units its tokens were in: its tokens become one unit with the
row's labels. Tokens of a replaced unit that the row leaves out keep their own old labels
as single units (none do today; the check says so).
"""
import json, sys, io, contextlib
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[2])); from snapshot import coll, exists
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "test-i2"))
with contextlib.redirect_stdout(io.StringIO()):
    import score_john as SJ

order = [g for g, _ in SJ.d["greek"]]
pos = {g: i for i, g in enumerate(order)}
# Round 1 (50 cards, ruled 2026-11-23) and round 2 (page-r2: the I.3 rule for repeats), if ruled.
ROUNDS = [("items.json", "db", 50), ("items-r2.json", "db-r2", 1), ("items-r3.json", "db-r3", 12)]

old = {u: (set(SJ.G_lit[u]), set(SJ.G_all[u]) - set(SJ.G_lit[u]), set()) for u in SJ.units}
unit_of = {k: u for u in SJ.units for k in u}
def apply_rows(rows):
    for cid, toks, p in rows:
        for u in {unit_of[t] for t in toks}:
            if u in gold:
                del gold[u]
                for t in set(u) - set(toks):
                    leftover.append((cid, t))
                    gold[(t,)] = old[u]   # only reached if a row splits a unit; reported below
        gold[toks] = (p["lit"], p["loose"] - p["lit"], p["sup"] - p["lit"] - p["loose"])


gold, leftover, rul, applied = dict(old), [], {}, []
for itf, dbd, n in ROUNDS:
    if not exists(HERE / dbd): continue
    items = {i["id"]: i for i in json.loads((HERE / itf).read_text())["items"]}
    r_ = {k: v["choice"] for k, v in coll(HERE / dbd, "rulings").items()}
    assert len(r_) == len(items) == n and set(r_) == set(items), (dbd, len(r_), len(items))
    rul.update({f"{dbd}:{k}": v for k, v in r_.items()}); applied.append(dbd)
    rows = []
    for cid, ch in sorted(r_.items()):
        if ch == "keep": continue
        for r in items[cid]["rows" if ch == "take" else "codex"]:
            rows.append((cid, tuple(sorted(r["toks"], key=pos.get)), {k: set(v) for k, v in r["prop"].items()}))
    seen = {}
    for cid, toks, _ in rows:
        for t in toks:
            assert t not in seen, f"token {t} ruled twice in {dbd}: {seen[t]} and {cid}"
            seen[t] = cid
    unit_of = {k: u for u in gold for k in u}; old = dict(gold)
    apply_rows(rows)

UNITS = sorted(gold, key=lambda u: pos[u[0]])
assert sorted(t for u in UNITS for t in u) == sorted(order), "units do not cover the chapter exactly once"
GOLD = {u: tuple(frozenset(s) for s in gold[u]) for u in UNITS}

if __name__ == "__main__":
    W = SJ.d["words"]
    print(f"rounds applied: {applied}; {sum(c != 'keep' for c in rul.values())} cards applied of {len(rul)}; {len(SJ.units)} units -> {len(UNITS)}")
    print("rows that split an old unit:", leftover or "none")
    owners = {}
    for u in UNITS:
        for kind, s in zip(("lit", "loose", "sup"), GOLD[u]):
            for w in s: owners.setdefault(w, []).append((u, kind))
    unl = [w for w in range(len(W)) if w not in owners]
    print("unlinked English words:", [(w, W[w]) for w in unl] or "none")
    multi = {w: o for w, o in owners.items() if len({u for u, _ in o}) > 1}
    print(f"words under more than one unit: {len(multi)}")
    for w, o in sorted(multi.items()):
        print(f"  {w:3} {W[w]:12} " + " | ".join(f"{'+'.join(u)}:{k}" for u, k in o))
    print("totals: lit", sum(len(g[0]) for g in GOLD.values()), "loose", sum(len(g[1]) for g in GOLD.values()),
          "sup", sum(len(g[2]) for g in GOLD.values()))
