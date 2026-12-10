import json, collections, sys, pickle, re
from pathlib import Path
SCR = Path("/private/tmp/claude-501/-Users-johnboyer-Developer-aristotle-reader/7651045c-d82a-4913-b41f-600727ddb95d/scratchpad/audit")
W = Path("/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn/sources/john-of-st-thomas-vetera-novis/scan/work")
sys.path.insert(0, "/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn/docs/jst/compare"); import compare_vn_ocr as C
ST = pickle.load(open(SCR/"state.pkl","rb"))
rowlines = collections.defaultdict(list)
for r in ST["rows"]:
    for l in r["lines"]: rowlines[l].append(r["n"])
by = collections.defaultdict(list)
for l in open(W/"cmp-kraken/lines.jsonl"):
    d = json.loads(l)
    if d.get("kind","body") == "body": by[(d["tome"], d["page"], d["col"])].append(d)
out = []
for k, ls in by.items():
    ls.sort(key=lambda d: d["line"])
    for i, d in enumerate(ls):
        vn = d["vn"]
        if not vn: continue
        t = 0
        while t < len(vn) and vn[len(vn)-1-t][1] is None: t += 1
        h = 0
        while h < len(vn) and vn[h][1] is None: h += 1
        last = i == len(ls) - 1
        ocrn = len(d["ocr"])
        for side, n, words in (("end", t, [w for w, _ in vn[len(vn)-t:]]), ("start", h, [w for w, _ in vn[:h]])):
            if n < 2 or (side == "end" and last) or n == len(vn): continue
            nb = ls[i+1] if side == "end" and i+1 < len(ls) else (ls[i-1] if side == "start" and i > 0 else None)
            nb_ocr = [C.fold(w) for w, _ in nb["ocr"]] if nb else []
            fw = [C.fold(w) for w in words if C.fold(w)]
            in_nb = sum(1 for w in fw if w in nb_ocr)
            gap = (nb["lbox"][1] - d["lbox"][3]) if (nb and side == "end") else ((d["lbox"][1] - nb["lbox"][3]) if nb else None)
            h_ = d["lbox"][3] - d["lbox"][1]
            out.append({"id": d["id"], "side": side, "words": " ".join(words), "n": n, "in_neighbour_ocr": f"{in_nb}/{len(fw)}",
                        "gap_px": gap, "line_h": h_, "ruled": d["id"] in ST["ruled"], "rows": rowlines.get(d["id"], []),
                        "john": ST["ruled"].get(d["id"], {}).get("detail"), "ocr": " ".join(w for w, _ in d["ocr"]),
                        "nb_id": nb["id"] if nb else None})
json.dump(out, open(SCR/"midhang.json","w"), ensure_ascii=False, indent=1)
print(len(out), "mid-column lines whose VN words hang (2+ null-box words at an end) ; by side:", collections.Counter(o["side"] for o in out))
big = [o for o in out if o["gap_px"] is not None and o["gap_px"] > 0.9 * o["line_h"]]
print("with a vertical gap to the neighbour of 0.9+ line height (an unboxed line between):", len(big))
mis = [o for o in out if o not in big]
print("neighbour holds the words (misplacement):", sum(1 for o in mis if o["in_neighbour_ocr"].split("/")[0] != "0"))
print("ruled:", sum(o["ruled"] for o in out), "ruled & gap:", sum(o["ruled"] for o in big), "rows on such lines:", sum(1 for o in out if o["rows"]))
for o in big[:60]:
    print(f'{o["id"]:16s} {o["side"]:5s} gap{o["gap_px"]:4d}/{o["line_h"]} ruled={o["ruled"]!s:5s} rows={o["rows"]} | VN hang: {o["words"][:60]} | OCR: {o["ocr"][:50]} | John: {(o["john"] or "")[:50]}')
