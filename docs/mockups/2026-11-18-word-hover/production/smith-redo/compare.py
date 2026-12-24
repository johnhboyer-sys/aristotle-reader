"""Compare the three raw sets.  python3 -I compare.py [--places N]

Per model: words of each kind, Greek words with no English, English words no unit has. Per pair, for each label:
  same  = share of Greek words whose set of English words is the same in both (Greek words empty in both left out)
  links = 2 x shared links / all links, a link being one Greek word with one English word
--places N prints N places where the three differ, drawn with a fixed seed, spread over the chapters.
"""
import json, random, sys
from collections import Counter
from itertools import combinations
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import KINDS, MODELS, chapters, groups

per = {m: Counter() for m in MODELS}; pair = {p: Counter() for p in combinations(MODELS, 2)}; places = {}; tot = Counter()
for stem, cut, runs in chapters():
    ids = [g for g, _ in cut["greek"]]; form = dict(cut["greek"]); order = {k: i for i, k in enumerate(ids)}
    tot["chapters"] += 1; tot["tokens"] += len(ids); tot["words"] += len(cut["words"]); tot["parts"] += len(cut["parts"])
    of = {m: {k: {**{L: set(u[L]) for L in KINDS}, "g": frozenset(u["g"])} for u in us for k in u["g"]} for m, us in runs.items()}
    for m, us in runs.items():
        for L in KINDS: per[m][L] += sum(len(u[L]) for u in us)
        per[m]["units"] += len(us); per[m]["joined_units"] += sum(len(u["g"]) > 1 for u in us)
        per[m]["no_english"] += sum(not any(x[L] for L in KINDS) for x in of[m].values())
        per[m]["no_literal"] += sum(not x["lit"] for x in of[m].values())
        per[m]["words_unlinked"] += len(cut["words"]) - len({w for u in us for L in KINDS for w in u[L]})
    for (a, b), c in pair.items():
        for k in ids:
            x, y = of[a][k], of[b][k]; c["unit_same"] += x["g"] == y["g"]; c["all_same"] += x == y
            for L in KINDS:
                if x[L] or y[L]: c[L + "_n"] += 1; c[L + "_same"] += x[L] == y[L]
                c[L + "_shared"] += len(x[L] & y[L]); c[L + "_all"] += len(x[L]) + len(y[L])
    for g in groups(ids, runs)[0]:
        views = {m: sorted({(tuple(sorted(of[m][k]["g"], key=order.get)), *(tuple(sorted(of[m][k][L])) for L in KINDS)) for k in g}, key=lambda t: order[t[0][0]]) for m in MODELS}
        same = len(set(map(str, views.values())))
        tot["places"] += 1; tot[f"places_{same}_readings"] += 1
        if same > 1: places.setdefault(stem, []).append((g, views, cut, form))
        odd = [m for m in MODELS if views[m] not in [views[n] for n in MODELS if n != m]]
        if same == 2: tot["alone_" + odd[0]] += 1
assert tot["chapters"], "no finished chapter: nothing compared"
r = lambda a, b: round(100 * a / b, 1) if b else None
print(json.dumps({"total": tot, "per_model": per, "pairs": {"-".join(p): {
    "unit_same": r(c["unit_same"], tot["tokens"]), "all_same": r(c["all_same"], tot["tokens"]),
    **{L: {"same": r(c[L + "_same"], c[L + "_n"]), "links": r(2 * c[L + "_shared"], c[L + "_all"])} for L in KINDS}} for p, c in pair.items()}}, indent=1))
if "--places" in sys.argv:
    n = int(sys.argv[sys.argv.index("--places") + 1]); rnd = random.Random(412); stems = sorted(places)
    pool = {s: rnd.sample(v, len(v)) for s, v in places.items()}; i = 0
    while n and any(pool.values()):
        s = stems[i % len(stems)]; i += 1
        if not pool[s]: continue
        g, views, cut, form = pool[s].pop(); n -= 1; lids = list(cut["lines"]); at = lids.index(g[0].rsplit(".", 1)[0])
        ws = sorted({w for v in views.values() for u in v for q in u[1:] for w in q}); W = cut["words"]
        print(f"\n### {s} {g[0]} " + " ".join(form[k] for k in g)); print("  GK " + " / ".join(cut["lines"][x] for x in lids[max(0, at - 1):at + 2]))
        for lo, hi in ([(ws[0], ws[-1])] if ws and ws[-1] - ws[0] < 40 else [(w, w) for w in ws]): print("  EN " + " ".join(f"{j}:{W[j]}" for j in range(max(0, lo - 7), min(len(W), hi + 8))))
        for m, v in views.items(): print(f"  {m:6}", " || ".join(" ".join(form[k] for k in u[0]) + " → " + "; ".join(L + ": " + " ".join(f"{w}:{W[w]}" for w in q) for L, q in zip(KINDS, u[1:]) if q) for u in v))
