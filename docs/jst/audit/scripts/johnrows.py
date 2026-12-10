import csv, re, sys, pickle
from pathlib import Path
SCR = Path("/private/tmp/claude-501/-Users-johnboyer-Developer-aristotle-reader/7651045c-d82a-4913-b41f-600727ddb95d/scratchpad/audit")
ROOT = Path("/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn")
sys.path.insert(0, str(ROOT/"docs/jst/compare")); import compare_vn_ocr as C
csv.field_size_limit(10**8)
ST = pickle.load(open(SCR/"state.pkl","rb"))
rl = {str(r["n"]): r["lines"] for r in ST["rows"]}
idx = {}
for t, ls in ST["lines"].items():
    for i, l in enumerate(ls): idx[l["id"]] = (t, i)
rows = list(csv.DictReader(open(ROOT/"docs/jst/corrections/vn-corrections.tsv"), delimiter="\t"))
n = 0
for r in rows:
    if not r["basis"].startswith("John"): continue
    n += 1
    lids = rl[r["n"]]
    if not lids or lids[0] not in idx: continue
    t, i = idx[lids[0]]; ls = ST["lines"][t]
    # John's text of the ruled lines around, hyphens joined
    seg = []
    for l in ls[max(i-3,0): i+4]:
        seg.append(ST["ruled"][l["id"]]["detail"] if l["id"] in ST["ruled"] else " ".join(l["ocr"]) + " ⟂")
    txt = " ".join(seg)
    joined = re.sub(r"[-¬]\s+(⟂\s*)?", "", txt)
    jf = " ".join(C.fold(w) for w in joined.replace("⟂", " ").split())
    sw = [C.fold(w) for w in r["should_read"].split() if C.fold(w)]
    if not sw: continue
    if " ".join(sw) not in jf:
        print(r["n"], r["kind"], r["print_location"][:46], "|", r["vn_reads"][:40], "->", r["should_read"][:60], "|", r["status"][:40])
print(n, "John rows")
