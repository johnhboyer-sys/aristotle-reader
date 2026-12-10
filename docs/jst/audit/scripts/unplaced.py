import sys, pickle, json, collections, re
from pathlib import Path
SCR = Path("/private/tmp/claude-501/-Users-johnboyer-Developer-aristotle-reader/7651045c-d82a-4913-b41f-600727ddb95d/scratchpad/audit")
ST = pickle.load(open(SCR/"state.pkl","rb"))
res = {}
covered = {}; boxed = {}
for tome, lines in ST["lines"].items():
    vt2tok = ST["vn"][tome]["vt2tok"]
    cov = set(); nob = set()
    for ln in lines:
        for k in ln["toks"]:
            cov.add(vt2tok[k])
    covered[tome] = cov
# unit index by (sid) 
out = []
for r in ST["rows"]:
    if not r.get("edit") or r["kind"] == "punctuation": continue
    tome = r["tome"]; sid, o0, o1, new = r["edit"]
    units = ST["vn"][tome]["units"]
    if o1 <= o0: continue
    us = [u for u in units if u["sid"] == sid and u["o0"] >= o0 and u["o1"] <= o1]
    toks = sorted({u["tok"] for u in us})
    unc = [t for t in toks if t not in covered[tome]]
    if unc:
        out.append({"n": r["n"], "loc": r["print_location"], "src": r["source_file"], "vn": r["vn_reads"], "should": r["should_read"],
                    "uncovered": [ST["vn"][tome]["toks"][t][0] for t in unc], "ntok": len(toks), "status": r["status"]})
print(len(out), "rows edit VN words that lie on no printed line")
for o in out:
    print(f'{o["n"]:5d} {o["loc"][:55]:55s} {o["src"][:24]:24s} unc {len(o["uncovered"])}/{o["ntok"]} | {o["vn"][:70]!r} -> {o["should"][:50]!r}')
# runs of uncovered tokens overall
tot = collections.Counter()
runs = []
for tome in ST["lines"]:
    toks = ST["vn"][tome]["toks"]; cov = covered[tome]
    lo, hi = min(cov), max(cov)
    t = lo
    while t <= hi:
        if t in cov: t += 1; continue
        s = t
        while t <= hi and t not in cov: t += 1
        runs.append((tome, s, t - s, " ".join(toks[k][0] for k in range(s, min(t, s + 12)))))
print("uncovered VN token runs inside the mapped range:", len(runs), "by length:", collections.Counter(min(r[2], 10) for r in runs))
json.dump(runs, open(SCR/"uncovered-runs.json", "w"), ensure_ascii=False)
