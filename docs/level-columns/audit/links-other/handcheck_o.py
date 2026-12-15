"""Dump 5 random 'differs' rows (non-first-line) per target for hand checking.  python3 -I handcheck_o.py"""
import sys, json, random; sys.path.insert(0, '.')
from common_o import *
out = []
for key in ["Top-owen", "SE-owen", "EN-peters", "Poet-butcher"]:
    t = TARGETS[key]; rows = [r for r in json.load(open(f"out/{key}.json")) if r.get("class") == "differs" and not r["first_line"]]
    random.seed(11); pick = random.sample(rows, 5)
    for r in pick:
        c = json.load(open(next(p for s, p in cut_files(t) if s == r["stem"])))
        W = c["words"]; units, _ = load_units(t, r["stem"], len(c["parts"]))
        lo = max(0, min(r["cur_pos"], r["pos"])-6); hi = min(len(W), max(r["cur_pos"], r["pos"])+14)
        eng = " ".join(("[CUR>>]" if i == r["cur_pos"] else "") + ("[PROP>>]" if i == r["pos"] else "") + W[i] for i in range(lo, hi))
        lids = list(c["lines"]); i = lids.index(r["bekker"])
        links = []
        for u in units:
            if any(g.rsplit(".", 1)[0] == r["bekker"] for g in u["g"]):
                gt = " ".join(dict(c["greek"])[g] for g in u["g"])
                links.append(f"{gt} -> {' '.join(W[w] for w in u['lit'])}")
        out.append(f"=== {key} {r['bekker']} stem={r['stem']} delta={r['delta']} run={r['run_words']}w wt={r['run_weight']}/{r['ntok']}tok\n"
                   f"prev: {c['lines'].get(lids[i-1],'') if i else ''}\nLINE: {c['lines'][r['bekker']]}\nnext: {c['lines'].get(lids[i+1],'') if i+1<len(lids) else ''}\n"
                   f"ENG: {eng}\nLINKS: " + " | ".join(links) + "\n")
open("handcheck_dump.txt", "w").write("\n".join(out)); print("\n".join(out))
