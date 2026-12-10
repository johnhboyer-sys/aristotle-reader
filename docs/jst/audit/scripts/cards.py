import json, collections, pickle
from pathlib import Path
SCR = Path("/private/tmp/claude-501/-Users-johnboyer-Developer-aristotle-reader/7651045c-d82a-4913-b41f-600727ddb95d/scratchpad/audit")
ROOT = Path("/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn")
Q = ROOT/"sources/john-of-st-thomas-vetera-novis/scan/work/john-q"
ST = pickle.load(open(SCR/"state.pkl","rb"))
ruled_files = {p.stem.replace("vn-adj-", ""): json.load(open(p)) for p in (ROOT/"docs/jst/rulings").glob("vn-adj-p*.json")}
# last body line per column
last = {}
for t, ls in ST["lines"].items():
    for l in ls:
        if "+hang" in l["id"]: continue
        k = (t, l["page"], l["col"])
        if k not in last or l["line"] > last[k]: last[k] = l["line"]
gaps = json.load(open(SCR/"vn-gaps.json"))
gap_ids = {}
for g in gaps:
    if not g["between_lines"]:
        gap_ids[g["after"]] = g; gap_ids[g["before"]] = g
om = json.load(open(SCR/"omissions.json"))
om_nb = {}
idx = {}
for t, ls in ST["lines"].items():
    for i, l in enumerate(ls): idx[l["id"]] = (t, i)
for o in om:
    if o["known"]: continue
    t, i = idx[o["ids"][0]]; j = idx[o["ids"][-1]][1]
    for k in (i - 1, j + 1):
        if 0 <= k < len(ST["lines"][t]): om_nb[ST["lines"][t][k]["id"]] = o
    for x in o["ids"]: om_nb[x] = o
mid = {m["id"]: m for m in json.load(open(SCR/"midhang.json"))}
misorder = {"t2-p0221-R-45", "t2-p0091-L-46", "t2-p0067-R-48"}
res = collections.defaultdict(lambda: collections.Counter()); ex = collections.defaultdict(list)
for d in ["p04", "p05", "p06", "p07", "p09", "p10", "p16-slips", "p20-gaps"]:
    q = json.load(open(Q/d/"queue.json")); ent = q["entries"]
    ruled = ruled_files.get(d, {})
    for e in ent:
        if e["id"] in ruled: continue
        res[d]["unruled"] += 1
        tags = []
        vn = e.get("vn") or []
        t = 0
        while t < len(vn) and vn[len(vn)-1-t][1] is None: t += 1
        h = 0
        while h < len(vn) and vn[h][1] is None: h += 1
        k = (e["tome"], e["page"], e["col"])
        if t >= 2 and last.get(k) == e["line"]: tags.append("foot-hang")
        elif t >= 2 or h >= 2:
            m = mid.get(e["id"])
            big = m and m["gap_px"] is not None and m["gap_px"] > 0.9 * m["line_h"]
            tags.append("mid-hang, unboxed line beside" if big else "mid-hang (words of the next/previous line)")
        if e["id"] in gap_ids: tags.append("VN words on no line next to it")
        if e["id"] in om_nb: tags.append("next to a VN multi-line omission")
        if e["id"] in misorder: tags.append("misordered line")
        if (e["tome"], e["page"], e["col"]) == ("t2", 370, "L"): tags.append("t2 p370 L")
        for tg in tags:
            res[d][tg] += 1; ex[tg].append((d, e["id"], e.get("base","")[:60], " ".join(w for w, _ in e["ocr"])[:50] if e.get("ocr") and isinstance(e["ocr"][0], list) else str(e.get("ocr"))[:50]))
for d, c in res.items(): print(d, dict(c))
tot = collections.Counter()
for c in res.values(): tot.update(c)
print("TOTAL", dict(tot))
for tg, xs in ex.items():
    print("==", tg, len(xs))
    for x in xs[:8]: print("   ", x)
json.dump({k: v for k, v in ex.items()}, open(SCR/"card-faults.json","w"), ensure_ascii=False, indent=1)
