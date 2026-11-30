"""Opus against Sonnet on the baseline outputs, by work and translation.

  python3 -I agree.py            # prints a table
  python3 -I agree.py --write    # also writes agree.json (once the run is done)

For each Greek token: same unit members, and the same Literal and Loose word
sets. "exact" = all three match; "lit" = same unit and Literal set only.
Also reports progress: which outputs exist and pass the stamp (have a header).
"""
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
idx = json.loads((HERE / "cuts" / "index.json").read_text())
TR = list(idx["translations"])
MODELS = ("opus", "sonnet")


def load(cid, t, m):
    f = HERE / "out" / f"{cid}-{t}-{m}.json"
    if not f.exists(): return None
    d = json.loads(f.read_text())
    if "words_sha256" not in d: return None          # not yet validated
    tok = {}
    for u in d["units"]:
        key = (tuple(sorted(u["g"])), frozenset(u["lit"]), frozenset(u["loose"]))
        for g in u["g"]: tok[g] = key
    return tok


done = defaultdict(int)
agg = defaultdict(lambda: [0, 0, 0, 0, 0])   # tokens, exact, lit, both-empty, chunks
for c in idx["chunks"]:
    for t in TR:
        a, b = (load(c["id"], t, m) for m in MODELS)
        for m, x in zip(MODELS, (a, b)):
            if x: done[(c["work"], m)] += 1
        if not (a and b): continue
        r = agg[(c["work"], t)]
        r[4] += 1
        for g in a:
            r[0] += 1
            r[1] += a[g] == b[g]
            r[2] += a[g][:2] == b[g][:2]
            r[3] += not (a[g][1] or a[g][2]) and not (b[g][1] or b[g][2])
print("validated outputs:", {f"{w}-{m}": n for (w, m), n in sorted(done.items())},
      f"of {sum(1 for c in idx['chunks'] if c['work']=='Cat')*3} Cat and {sum(1 for c in idx['chunks'] if c['work']=='Int')*3} Int per model")
print(f"{'work':5} {'translation':9} {'cols':>4} {'tokens':>7} {'exact':>6} {'unit+lit':>8} {'both empty':>10}")
out = {}
for (w, t), (n, ex, li, em, ch) in sorted(agg.items()):
    print(f"{w:5} {t:9} {ch:4} {n:7} {ex/n:6.2f} {li/n:8.2f} {em/n:10.2f}")
    out[f"{w}-{t}"] = {"columns": ch, "tokens": n, "exact": round(ex / n, 4), "unit_lit": round(li / n, 4), "both_empty": round(em / n, 4)}
import sys
if "--write" in sys.argv: (HERE / "agree.json").write_text(json.dumps(out, indent=1))
