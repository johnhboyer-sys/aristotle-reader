import sys, pickle, json, re, collections
from pathlib import Path
SCR = Path("/private/tmp/claude-501/-Users-johnboyer-Developer-aristotle-reader/7651045c-d82a-4913-b41f-600727ddb95d/scratchpad/audit")
sys.path.insert(0, "/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn/docs/jst/corrections")
sys.path.insert(0, "/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn/docs/jst/compare")
import compare_vn_ocr as C
ST = pickle.load(open(SCR/"state.pkl","rb"))
rowlines = set(l for r in ST["rows"] for l in r["lines"])
res = []
for tome, lines in ST["lines"].items():
    toks = ST["vn"][tome]["toks"]; vt2tok = ST["vn"][tome]["vt2tok"]
    i = 0
    while i < len(lines):
        if lines[i]["vn"] or "+hang" in lines[i]["id"]:
            i += 1; continue
        j = i
        while j < len(lines) and not lines[j]["vn"] and "+hang" not in lines[j]["id"]:
            j += 1
        run = lines[i:j]
        words = [w for l in run for w in l["ocr"]]
        lc = [w for w in words if re.search(r"[a-zæœ]", w)]
        if len(lc) >= 3 and i > 0 and j < len(lines):
            # is the text in VN near?
            prev, nxt = lines[i-1], lines[j]
            tk = [vt2tok[k] for k in prev["toks"] + nxt["toks"]]
            if tk:
                lo, hi = min(tk) - 5, max(tk) + 5
                near = " ".join(C.fold(toks[t][0]) for t in range(max(lo,0), min(hi,len(toks))))
            else:
                near = ""
            fw = [C.fold(w) for w in lc if len(C.fold(w)) > 3]
            found = sum(1 for w in fw if w in near.split())
            res.append({"ids": [l["id"] for l in run], "text": " ".join(" ".join(l["ocr"]) for l in run),
                        "n": len(run), "words_found_near": f"{found}/{len(fw)}", "frac": found / max(len(fw),1),
                        "ruled_neighbor": [l["id"] for l in (lines[i-1], lines[j]) if l["id"] in ST["ruled"]],
                        "row_neighbor": [l["id"] for l in (lines[i-1], lines[j]) if l["id"] in rowlines],
                        "in_rows": [l["id"] for l in run if l["id"] in rowlines]})
        i = j
json.dump(res, open(SCR/"emptyruns.json","w"), ensure_ascii=False, indent=1)
low = [r for r in res if r["frac"] < 0.5]
print(len(res), "runs of VN-less lines with 3+ lowercase words;", len(low), "whose words are mostly absent from VN near")
print("by length:", collections.Counter(r["n"] for r in low))
print("with a ruled neighbour:", sum(1 for r in low if r["ruled_neighbor"]), "already rows:", sum(1 for r in low if r["in_rows"]))
