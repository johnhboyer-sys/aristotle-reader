"""Full-width body pages: the author's prefaces, set across the page. Tesseract split
every page at the gutter, so each printed line there became two half-lines, and the
comparison with VN never saw a whole line. This joins the halves (same height on the
page) into one line, and places VN's words on the
joined lines with the comparison's own placement (compare_vn_ocr.place_vn).

t2 p. 405 is two columns, but short, and Tesseract cut it about 40 px left of the
gutter ("dic | licunt"): its words are regrouped by the true gutter (REGUTTER, measured
on the page image: no ink in the text band from x 340 to 358 but the gutter's "5") into
column-width lines, ids as cmp-kraken's (t2-p0405-L-03).

Usage: python3 -I docs/jst/sweeps/fullwidth_lines.py
Writes scan/work/fullwidth/align-lines.jsonl ({id, lbox, text, vn}, the input of
align_check.py; id t1-p0043-F-07) and lines.jsonl (as cmp-kraken's, col "F", or L/R).
"""
import collections, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "docs/jst/compare"))
import compare_vn_ocr as C

VN = ROOT / "sources/john-of-st-thomas-vetera-novis"
W = VN / "scan/work"
OUT = W / "fullwidth"
# the prefaces (t2 p. 405 was counted full-width only for its short page: it is two columns)
PAGES = [("t1", 43), ("t1", 44), ("t1", 292), ("t2", 21), ("t2", 22), ("t2", 554), ("t3", 17), ("t3", 18)]
REGUTTER = {("t2", 405): (340, 358)}   # the gap between the columns, px
# words Tesseract never read on that page, as the page image shows them (Claude, 12-09; figure
# process/img/fullwidth-gutter.png): only so VN's words are placed on their lines ("so-|lum",
# "incorrupti-|bilis."); kraken and Opus read every line cold, these words unseen
SEEN_WORDS = {"t2-p0405-L-08": ("end", "so-"), "t2-p0405-R-06": ("start", "et"), "t2-p0405-R-08": ("end", "bilis.")}


def overlap(a, b):
    return min(a[3], b[3]) - max(a[1], b[1])


def join_page(rows):
    """Half-lines -> printed lines, top to bottom: each left half with the right half beside it."""
    L = sorted((r for r in rows if r["col"] == "L"), key=lambda r: r["lbox"][1])
    R = sorted((r for r in rows if r["col"] == "R"), key=lambda r: r["lbox"][1])
    used, groups = set(), []
    for l in L:
        h = l["lbox"][3] - l["lbox"][1]
        best = max((r for r in R if r["id"] not in used), key=lambda r: overlap(l["lbox"], r["lbox"]), default=None)
        if best and overlap(l["lbox"], best["lbox"]) >= 0.5 * min(h, best["lbox"][3] - best["lbox"][1]):
            used.add(best["id"]); groups.append([l, best])
        else:
            groups.append([l])
    groups += [[r] for r in R if r["id"] not in used]
    groups.sort(key=lambda g: g[0]["lbox"][1])
    out = []
    for g in groups:
        # the halves overlap at the gutter, so a word there is read twice in part
        # ("morc rosa"): this text only hints at æ for align_check; kraken reads the box afresh
        words = [w for half in g for w in half["ocr"]]
        box = [min(h["lbox"][0] for h in g), min(h["lbox"][1] for h in g),
               max(h["lbox"][2] for h in g), max(h["lbox"][3] for h in g)]
        out.append({"col": "F", "halves": [h["id"] for h in g], "lbox": box, "ocr": words})
    return out


def regutter_page(rows, gap):
    """Half-lines cut at the wrong place -> column lines cut at the gutter: each printed
    line's words, left column top to bottom, then the right."""
    words = [(raw, b) for r in rows for raw, b in r["ocr"]]
    words = [(raw, b) for raw, b in words if not (b[0] >= gap[0] and b[2] <= gap[1])]   # the gutter's number
    left, right = min(b[0] for _, b in words), max(b[2] for _, b in words)
    out = {"L": [], "R": []}
    for g in join_page(rows):
        y0, y1 = g["lbox"][1], g["lbox"][3]
        for col, ws in (("L", [w for w in g["ocr"] if (w[1][0] + w[1][2]) / 2 < gap[0]]),
                        ("R", [w for w in g["ocr"] if (w[1][0] + w[1][2]) / 2 > gap[1]])):
            # a column with no words on a printed line still gets its box: Tesseract read
            # nothing of "bilis." (R, last line), so kraken and Opus read it here
            box = [left, y0, gap[0], y1] if col == "L" else [gap[1], y0, right, y1]
            out[col].append({"col": col, "halves": g["halves"], "lbox": box, "ocr": ws})
    return out["L"] + out["R"]


def main():
    rows = collections.defaultdict(list)
    for r in map(json.loads, open(W / "cmp-kraken/lines.jsonl", encoding="utf-8")):
        if (r["tome"], r["page"]) in PAGES or (r["tome"], r["page"]) in REGUTTER:
            rows[(r["tome"], r["page"])].append(r)
    missing = [p for p in PAGES + list(REGUTTER) if not rows[p]]
    if missing:
        raise SystemExit(f"no half-lines for {missing}: examined nothing there")
    vn_cache, lines_out, n_halves = {}, {}, 0
    for tome, page in PAGES + list(REGUTTER):
        if tome not in vn_cache:
            vn_cache[tome] = C.vn_tokens(VN, tome)
        vn = vn_cache[tome]
        joined = regutter_page(rows[(tome, page)], REGUTTER[(tome, page)]) if (tome, page) in REGUTTER \
            else join_page(rows[(tome, page)])
        n_halves += len(rows[(tome, page)])
        toks, n_col = [], collections.Counter()
        for ln in joined:
            k = n_col[ln["col"]]; n_col[ln["col"]] += 1
            lk = f"{tome}-p{page:04d}-{ln['col']}-{k:02d}"
            if lk in SEEN_WORDS:
                at, w = SEEN_WORDS[lk]
                ln["ocr"] = ln["ocr"] + [[w, ln["lbox"]]] if at == "end" else [[w, ln["lbox"]]] + ln["ocr"]
            lines_out[lk] = {"id": lk, "tome": tome, "page": page, "col": ln["col"], "line": k, "lbox": ln["lbox"],
                             "halves": ln["halves"], "ocr": ln["ocr"], "vn": []}
            for wi, (raw, wb) in enumerate(ln["ocr"]):
                toks.append({"raw": raw, "lk": lk, "wbox": wb, "eol": wi == len(ln["ocr"]) - 1})
        ocr, i = [], 0   # join words hyphenated at line ends, as compare_vn_ocr.ocr_tokens
        while i < len(toks):
            t = toks[i]
            if t["eol"] and t["raw"][-1:] in "-¬" and t["raw"][-2:-1].isalpha() and i + 1 < len(toks):
                nxt = toks[i + 1]
                t = dict(t, raw=t["raw"][:-1] + nxt["raw"], joined=True, first=t["raw"],
                         second={"lk": nxt["lk"], "wbox": nxt["wbox"]})
                i += 1
            f = C.fold(t["raw"])
            if f:
                t["f"] = f
                ocr.append(t)
            i += 1
        # VN's stretch for this page: where its unique 4-grams fall in the tome's text
        va, ob = [x[0] for x in vn], [t["f"] for t in ocr]
        anc = C.anchors(va, ob)
        if len(anc) < 5:
            raise SystemExit(f"{tome} p{page}: {len(anc)} anchors in VN; cannot place the page")
        off = sorted(i - j for i, j in anc)[len(anc) // 2]
        lo, hi = max(0, off - 60), min(len(vn), off + len(ocr) + 60)
        win = vn[lo:hi]
        C.place_vn(win, ocr, C.opcodes([x[0] for x in win], ob), lines_out)
        placed = sum(len(lines_out[k]["vn"]) for k in lines_out if k.startswith(f"{tome}-p{page:04d}-"))
        print(f"{tome} p{page}: {len(rows[(tome, page)])} half-lines -> {len(joined)} lines, "
              f"{len(ocr)} words read, {placed} VN words placed, {len(anc)} anchors")
    OUT.mkdir(exist_ok=True)
    with open(OUT / "lines.jsonl", "w", encoding="utf-8") as fl, open(OUT / "align-lines.jsonl", "w", encoding="utf-8") as fa:
        for lk, l in lines_out.items():
            fl.write(json.dumps(l, ensure_ascii=False) + "\n")
            fa.write(json.dumps({"id": lk, "lbox": l["lbox"], "text": " ".join(w for w, _ in l["ocr"]),
                                 "vn": [w for w, _ in l["vn"]]}, ensure_ascii=False) + "\n")
    empty = [k for k, l in lines_out.items() if not l["vn"]]
    print(f"{n_halves} half-lines -> {len(lines_out)} lines; {len(empty)} with no VN words: {empty}")


if __name__ == "__main__":
    main()
