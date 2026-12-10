import sys, json, pickle, glob, collections, re
from pathlib import Path
ROOT = Path("/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn")
SCR = Path("/private/tmp/claude-501/-Users-johnboyer-Developer-aristotle-reader/7651045c-d82a-4913-b41f-600727ddb95d/scratchpad/audit")
sys.path.insert(0, str(ROOT / "docs/jst/corrections")); sys.path.insert(0, str(ROOT/"docs/jst/compare"))
import build_ledger as B, compare_vn_ocr as C
ST = pickle.load(open(SCR/"state.pkl","rb"))
cards = {}
for g in B.RULING_GLOBS:
    for p in (ROOT/"docs/jst/rulings").glob(g):
        for k,v in json.load(open(p)).items():
            cards.setdefault(k, []).append((p.name, v))
hit = collections.defaultdict(list)
for r in ST["rows"]: 
    for l in r["lines"]: hit[l].append(("row", r))
for r in ST["mis"]:
    for l in r["lines"]: hit[l].append(("mis", r))
out=[]
for tome, lines in ST["lines"].items():
    vn = ST["vn"][tome]; toks = vn["toks"]; vt2tok = vn["vt2tok"]
    idx = {ln["id"]: i for i, ln in enumerate(lines)}
    for i, ln in enumerate(lines):
        lid = ln["id"]
        if lid not in ST["ruled"] or lid in hit: continue
        det = ST["ruled"][lid]["detail"]
        a = [C.fold(w) for w in ln["vn"] if C.fold(w)]
        b = [C.fold(w) for w in det.split() if C.fold(w)]
        if a == b: continue
        tk = [vt2tok[k] for k in ln["toks"]]
        if not tk:
            # nearest
            for d in range(1,4):
                for j in (i-d, i+d):
                    if 0<=j<len(lines) and lines[j]["toks"]:
                        tk = [vt2tok[k] for k in lines[j]["toks"]]; break
                if tk: break
        lo, hi = (min(tk)-12, max(tk)+12) if tk else (0,0)
        near = [C.fold(toks[t][0]) for t in range(max(lo,0), min(hi, len(toks)))]
        nearset = set(near)
        miss = []
        dw = det.split()
        for n, w in enumerate(dw):
            f = C.fold(w)
            if not f: continue
            if f in nearset: continue
            if n == len(dw)-1 and w.rstrip().endswith(("-","¬")) and any(x.startswith(f) for x in near): continue
            if n == 0 and any(x.endswith(f) for x in near): continue
            miss.append(w)
        # VN words on the card John dropped
        base = None
        for fn, v in cards.get(lid, []):
            if v.get("verdict")=="accept": base = v.get("base")
        out.append({"id": lid, "detail": det, "vn_line": " ".join(ln["vn"]), "base": base, "detail_not_in_vn": miss,
                    "ocr": " ".join(ln["ocr"]), "file": ST["ruled"][lid]["file"],
                    "prev_ocr": " ".join(lines[i-1]["ocr"]) if i else "", "next_ocr": " ".join(lines[i+1]["ocr"]) if i+1 < len(lines) else "",
                    "near": " ".join(toks[t][0] for t in range(max(lo,0), min(hi,len(toks))))})
json.dump(out, open(SCR/"norow.json","w"), ensure_ascii=False, indent=1)
print(len(out), "no-row ruled lines differing;", sum(1 for o in out if o["detail_not_in_vn"]), "with a detail word not in VN nearby")
for o in out:
    if o["detail_not_in_vn"]:
        print(o["id"], o["file"], "| MISSING:", o["detail_not_in_vn"]); print("   det:", o["detail"]); print("   vn :", o["vn_line"]); print("   base:", o["base"])
