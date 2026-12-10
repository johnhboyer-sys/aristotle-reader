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
def ptext(lid):
    if lid in ST["ruled"]: return ST["ruled"][lid]["detail"]
    t, i = idx[lid]; return " ".join(ST["lines"][t][i]["ocr"])
hits = []
for r in rows:
    if r["kind"] not in ("missing word", "word", "missing line"): continue
    lids = rl.get(r["n"]) or []
    if not lids or lids[0] not in idx: continue
    t, i = idx[lids[0]]; ls = ST["lines"][t]
    pw = re.sub(r"[-¬]\s+", "", " ".join(ptext(l["id"]) for l in ls[max(i-1,0):i+2]))
    pf = [C.fold(w) for w in pw.split() if C.fold(w)]
    m = re.match(r"(.*)\[\[(.*)\]\](.*)", r["vn_context"])
    before = [C.fold(w) for w in m.group(1).split() if C.fold(w)][-4:]
    after = [C.fold(w) for w in m.group(3).split() if C.fold(w)][:4]
    old = [C.fold(w) for w in r["vn_reads"].split() if C.fold(w)]
    new = [C.fold(w) for w in r["should_read"].split() if C.fold(w)]
    for w in set(new):
        if len(w) < 2: continue
        after_n = before.count(w) + after.count(w) + new.count(w)
        before_n = before.count(w) + after.count(w) + old.count(w)
        if after_n > before_n and after_n >= 2 and pf.count(w) < after_n:
            hits.append((r["n"], r["kind"], r["print_location"][:46], w, pf.count(w), after_n, r["source_file"], r["status"][:50], r["vn_context"][:100], r["should_read"][:40]))
for h in hits: print(h)
print(len(hits))
