import sys, json, re, pickle
from pathlib import Path
SCR = Path("/private/tmp/claude-501/-Users-johnboyer-Developer-aristotle-reader/7651045c-d82a-4913-b41f-600727ddb95d/scratchpad/audit")
sys.path.insert(0, "/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn/sources/john-of-st-thomas-vetera-novis/scan/work/ww")
import wwlex
lex = wwlex.Lex()
runs = json.load(open(SCR/"emptyruns3.json"))
ST = pickle.load(open(SCR/"state.pkl","rb"))
res = []
for r in runs:
    w = [x for x in re.findall(r"[^\W\d_]+", r["joined"])]
    lw = [x for x in w if x[0].islower()]
    if len(lw) < 5: continue
    ok = sum(lex.ok(x) for x in w) / len(w)
    if ok < 0.75: continue
    if r["ids"][0].startswith("t1-p0265"): continue
    r["latin"] = round(ok, 2)
    res.append(r)
tot = 0
for r in res:
    tot += r["n"]
    print(f'{r["ids"][0]:15s} {r["n"]:2d} lines  4g {r["tri"]:6s} lat {r["latin"]} {"ROWS" if r["rows"] else ""} {"KNOWN" if r["known"] else ""} {"ruledNB:"+",".join(r["ruled_nb"]) if r["ruled_nb"] else ""}')
print(len(res), "runs", tot, "lines")
json.dump(res, open(SCR/"omissions.json","w"), ensure_ascii=False, indent=1)
