import sys, json, glob, re, pickle
from pathlib import Path
SCR = Path("/private/tmp/claude-501/-Users-johnboyer-Developer-aristotle-reader/7651045c-d82a-4913-b41f-600727ddb95d/scratchpad/audit")
VN = Path("/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn/sources/john-of-st-thomas-vetera-novis")
sys.path.insert(0, "/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn/docs/jst/compare")
import compare_vn_ocr as C
txt = []
for f in sorted(VN.glob("cursus-philosophicus-thomisticus-*.la-en.json")):
    d = json.load(open(f))
    def walk(xs):
        for x in xs:
            t = (x.get("texts") or {}).get("la")
            if t: txt.append(t)
            walk(x.get("children") or [])
    walk(d["sections"])
allw = [C.fold(w) for w in re.findall(r"\S+", " ".join(txt)) if C.fold(w)]
sh = set(zip(allw, allw[1:], allw[2:], allw[3:]))
runs = json.load(open(SCR/"emptyruns2.json"))
out = []
for r in runs:
    text = re.sub(r"(\w)[-¬] \| ", r"\1", r["text"]).replace(" | ", " ")
    w = [C.fold(x) for x in text.split() if C.fold(x)]
    tri = list(zip(w, w[1:], w[2:], w[3:]))
    hit = sum(t in sh for t in tri)
    r["tri"] = f"{hit}/{len(tri)}"; r["trifrac"] = hit / max(len(tri), 1); r["joined"] = text
    out.append(r)
json.dump(out, open(SCR/"emptyruns3.json","w"), ensure_ascii=False, indent=1)
for r in out:
    if r["trifrac"] < 0.5 and not r["known"] and r["ids"][0][:8] not in ("t1-p0265",):
        print(f'{r["tri"]:6s} {r["n"]:2d} {r["ids"][0]} {"ROWS" if r["rows"] else ""} {"ruledNB" if r["ruled_nb"] else ""} | {r["joined"][:140]}')
