import sys, pickle, json, re, collections
from pathlib import Path
SCR = Path("/private/tmp/claude-501/-Users-johnboyer-Developer-aristotle-reader/7651045c-d82a-4913-b41f-600727ddb95d/scratchpad/audit")
ST = pickle.load(open(SCR/"state.pkl","rb"))
rowlines = set(l for r in ST["rows"] for l in r["lines"])
known = set(json.load(open("/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn/sources/john-of-st-thomas-vetera-novis/scan/work/adj-out/dropped-line-candidates.json")) and [])
cand = json.load(open("/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn/sources/john-of-st-thomas-vetera-novis/scan/work/adj-out/dropped-line-candidates.json"))
candids = {c[0] for c in cand}
out = []
for tome, lines in ST["lines"].items():
    vt2tok = ST["vn"][tome]["vt2tok"]; toks = ST["vn"][tome]["toks"]
    i = 0
    while i < len(lines):
        if lines[i]["vn"] or "+hang" in lines[i]["id"]:
            i += 1; continue
        j = i
        while j < len(lines) and not lines[j]["vn"] and "+hang" not in lines[j]["id"]:
            j += 1
        run = lines[i:j]
        lc = [w for l in run for w in l["ocr"] if re.search(r"[a-zæœ]{2}", w)]
        if len(lc) >= 3 and 0 < i and j < len(lines) and len(run) <= 12:
            a = [vt2tok[k] for k in lines[i-1]["toks"]]; b = [vt2tok[k] for k in lines[j]["toks"]]
            gap = (min(b) - max(a) - 1) if a and b else None
            out.append({"ids": [l["id"] for l in run], "n": len(run), "gap": gap, "text": " | ".join(" ".join(l["ocr"]) for l in run),
                        "prev": " ".join(lines[i-1]["vn"]), "next": " ".join(lines[j]["vn"]),
                        "vn_between": " ".join(toks[t][0] for t in range(max(a)+1, min(b))) if a and b and 0 < gap < 40 else "",
                        "ruled_nb": [l["id"] for l in (lines[i-1], lines[j]) if l["id"] in ST["ruled"]],
                        "known": [l["id"] for l in run if l["id"] in candids] , "rows": [l["id"] for l in run if l["id"] in rowlines]})
        i = j
json.dump(out, open(SCR/"emptyruns2.json","w"), ensure_ascii=False, indent=1)
zero = [o for o in out if o["gap"] is not None and o["gap"] <= 0]
print(len(out), "runs (<=12 lines);", len(zero), "with no VN token between the neighbours")
print("gap dist:", collections.Counter(min(o["gap"],5) if o["gap"] is not None else None for o in out))
for o in zero:
    print(o["n"], o["ids"][0], "known" if o["known"] else "", "rows" if o["rows"] else "", "ruledNB" if o["ruled_nb"] else "", "|", o["text"][:150])
