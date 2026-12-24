"""Where one model stands alone.  python3 -I habits.py

For each merged unit and English word on which exactly two models agree (same label, or both no link), what the third gives.
The two are not thereby right; this counts habits, it does not score. Also: how often each model joins τε with καί."""
import json, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import KINDS, MODELS, chapters, groups
odd = {m: Counter() for m in MODELS}; tk = {m: Counter() for m in MODELS}; size = {m: Counter() for m in MODELS}
for stem, cut, runs in chapters():
    ids = [g for g, _ in cut["greek"]]; form = dict(cut["greek"]); gs, at = groups(ids, runs)
    for m, us in runs.items():
        for u in us:
            f = [form[k] for k in u["g"]]
            if any(x in ("τε", "τέ", "τ'") for x in f): tk[m]["τε in a unit with καί" if any(x in ("καὶ", "καί") for x in f) else "τε otherwise"] += 1
    for g in gs:
        v = {m: {w: L for i in dict.fromkeys(at[m][k] for k in g) for L in reversed(KINDS) for w in runs[m][i][L]} for m in MODELS}
        for m in MODELS: size[m]["larger"] += any(set(runs[m][i]["g"]) > set(g) for i in {at[m][k] for k in g}); size[m]["split"] += len({at[m][k] for k in g}) > 1
        for w in set().union(*v.values()):
            L = {m: v[m].get(w, "none") for m in MODELS}
            for m in MODELS:
                a, b = (L[n] for n in MODELS if n != m)
                if a == b != L[m]: odd[m][f"{a} -> {L[m]}"] += 1
print(json.dumps({"alone (others' label -> its label)": {m: dict(c.most_common()) for m, c in odd.items()}, "te kai": tk, "its unit against the merged one": size}, ensure_ascii=False, indent=1))
