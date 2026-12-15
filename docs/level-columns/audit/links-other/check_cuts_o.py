"""Does each cut's English (and Greek, and tick list) still equal the current build/dist book?
python3 -I check_cuts_o.py  -> cut_vs_dist.json + stdout summary"""
import sys, json; sys.path.insert(0, '.')
from common_o import *
res = {}
for key, t in TARGETS.items():
    bk = {}; rows = []
    for stem, p in cut_files(t):
        b = book_no(stem); c = json.load(open(p))
        if b not in bk: bk[b] = json.load(open(DIST/t["work"]/f"book-{b:02d}.json"))
        r = rebuild(bk[b], c["chapters"], t["slot"])
        issues = []
        if r["words"] != c["words"]:
            # first differing word
            i = next((i for i, (x, y) in enumerate(zip(r["words"], c["words"])) if x != y), min(len(r["words"]), len(c["words"])))
            issues.append(f"english words differ at {i} (cut {len(c['words'])} words, dist {len(r['words'])}): cut '{' '.join(c['words'][max(0,i-2):i+4])}' dist '{' '.join(r['words'][max(0,i-2):i+4])}'")
        if r["greek_ids"] != [g for g, _ in c["greek"]]: issues.append("greek token ids differ")
        if [(a, o, rl) for a, o, rl, _, _ in r["ticks"]] != [(a, o, rl) for a, o, rl in c["ticks"]]:
            la = [(a, rl) for a, _, rl, _, _ in r["ticks"]]; lb = [(a, rl) for a, o, rl in c["ticks"]]
            issues.append("ticks differ" + ("" if la == lb else " (labels/real flags too)"))
        rows.append(dict(stem=stem, issues=issues))
    bad = [x for x in rows if x["issues"]]
    res[key] = dict(cuts=len(rows), mismatched=len(bad), detail=bad)
    print(key, "cuts", len(rows), "mismatched", len(bad))
    for x in bad[:6]: print("   ", x["stem"], x["issues"])
json.dump(res, open("cut_vs_dist.json", "w"), ensure_ascii=False, indent=1)
