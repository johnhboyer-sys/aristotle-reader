import sys, pickle, json, collections, re
from pathlib import Path
SCR = Path("/private/tmp/claude-501/-Users-johnboyer-Developer-aristotle-reader/7651045c-d82a-4913-b41f-600727ddb95d/scratchpad/audit")
ST = pickle.load(open(SCR/"state.pkl","rb"))
rowlines = collections.defaultdict(list)
for r in ST["rows"]:
    for l in r["lines"]: rowlines[l].append(r["n"])
out = []
for tome, lines in ST["lines"].items():
    vt2tok = ST["vn"][tome]["vt2tok"]; toks = ST["vn"][tome]["toks"]
    prev = None
    for i, ln in enumerate(lines):
        tk = [vt2tok[k] for k in ln["toks"]]
        if not tk: continue
        if prev is not None:
            pi, pmax = prev
            g = min(tk) - pmax - 1
            if 3 <= g <= 150:
                a, b = lines[pi], ln
                kind = "column break" if (a["page"], a["col"]) != (b["page"], b["col"]) else "mid-column"
                # lines in between with no VN
                between = lines[pi+1:i]
                words = " ".join(toks[t][0] for t in range(pmax+1, min(tk)))
                out.append({"tome": tome, "after": a["id"], "before": b["id"], "kind": kind, "ntok": g, "words": words,
                            "between_lines": [x["id"] for x in between], "between_ocr": " | ".join(" ".join(x["ocr"]) for x in between),
                            "rows_near": sorted(set(rowlines.get(a["id"], []) + rowlines.get(b["id"], []))),
                            "ruled": [x for x in (a["id"], b["id"]) if x in ST["ruled"]]})
        prev = (i, max(tk))
json.dump(out, open(SCR/"vn-gaps.json","w"), ensure_ascii=False, indent=1)
c = collections.Counter((o["kind"], bool(o["between_lines"])) for o in out)
print(len(out), "places where 3+ VN tokens sit on no line;", c)
nob = [o for o in out if not o["between_lines"]]
print("no printed line between (VN words have no line at all):", len(nob))
for o in nob:
    print(f'{o["after"]:15s} -> {o["before"]:15s} {o["kind"]:12s} {o["ntok"]:3d} rows{o["rows_near"]} ruled{o["ruled"]} | {o["words"][:110]}')
