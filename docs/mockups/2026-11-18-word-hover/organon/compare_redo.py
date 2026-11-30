"""Old batch Sonnet (effort medium, kept in out-batch-sonnet-medium/) against the
subagent redo now in out/, each scored against Opus on the same 209 files.

  python3 -I compare_redo.py .
"""
import json, sys
from collections import defaultdict
from pathlib import Path
H = Path(sys.argv[1]); OLD = H / "out-batch-sonnet-medium"
def toks(f):
    d = json.loads(f.read_text()); tok = {}
    for u in d["units"]:
        k = (tuple(sorted(u["g"])), frozenset(u["lit"]), frozenset(u["loose"]))
        for g in u["g"]: tok[g] = k
    return tok, d.get("via", "")
agg = defaultdict(lambda: defaultdict(int))
for f in sorted(OLD.glob("*-sonnet.json")):
    name = f.name; base = name[: -len("-sonnet.json")]
    work = base.split("-")[0][:3]; t = base.rsplit("-", 1)[1]
    o, _ = toks(H / "out" / f"{base}-opus.json")
    old, _ = toks(f); new, via = toks(H / "out" / name)
    a = agg[(work, t)]; a["files"] += 1; a["redone"] += via == "subagent"
    for g in o:
        a["n"] += 1
        a["old_exact"] += old[g] == o[g]; a["new_exact"] += new[g] == o[g]
        a["old_ul"] += old[g][:2] == o[g][:2]; a["new_ul"] += new[g][:2] == o[g][:2]
        e = lambda k: not (k[1] or k[2])
        a["opus_empty"] += e(o[g]); a["old_empty"] += e(old[g]); a["new_empty"] += e(new[g])
print(f"{'work':4} {'trans':9} {'files':>5} {'redone':>6} {'exact old→new':>14} {'unit+lit old→new':>17} {'empty opus/old/new':>20}")
for (w, t), a in sorted(agg.items()):
    n = a["n"]; p = lambda k: f"{a[k]/n:.2f}"
    print(f"{w:4} {t:9} {a['files']:5} {a['redone']:6} {p('old_exact'):>6} → {p('new_exact'):5} {p('old_ul'):>8} → {p('new_ul'):5}   {p('opus_empty')}/{p('old_empty')}/{p('new_empty')}")
