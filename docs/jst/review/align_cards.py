"""Review page for the ink check's doubts: lines where VN's word scored low against
the ink and kraken and Opus did not settle it (align_adjudicate.py's adj-john.jsonl).

    python3 -I docs/jst/review/align_cards.py OUT_DIR

Two kinds are left off the page, and listed in OUT_DIR.ids.jsonl's neighbour files:
  in-ledger   the corrections file already has a row on this line or the one above
              (the doubt is the second half of a split word already corrected)
  placement   VN's line and Opus's share under half their words and no word of one
              resembles a word of the other: the line builder put VN's words on the
              wrong printed line, which is not a VN error
  spill       VN's line starts with more words before its first word in common with
              Opus's than Opus's does: VN's words from the line (or page) above
  hyphen      a line-final doubt that Opus breaks with a hyphen as the same word, or
              a line-initial doubt that is the same word whole once joined to the
              line above (VN's half to VN's, Opus's to kraken's): only the break moved
Builds the cards with line_review.py build --ids, then puts Opus's cold reading in
row 1 and kraken's in the note, with the words the ink check doubted.
"""
import collections, csv, difflib, json, re, subprocess, sys
from pathlib import Path

W = Path("sources/john-of-st-thomas-vetera-novis/scan/work")


def main(out):
    out = Path(out)
    doubts = collections.defaultdict(list)
    rows = {}
    for x in map(json.loads, open(W / "align-out/adj-john.jsonl", encoding="utf-8")):
        doubts[x["id"]].append(x["vn"]); rows[x["id"]] = x
    if not doubts:
        raise SystemExit("adj-john.jsonl is empty: no cards to make")
    ledger = set()
    side = {"left": "L", "right": "R"}
    for r in csv.DictReader(open("docs/jst/corrections/vn-corrections.tsv", encoding="utf-8"), delimiter="\t"):
        for t, pdf, col, ln in re.findall(r"(t\d) p\. [^(]*\(pdf p\. (\d+)\), (left|right) column, lines? (\d+)", r["print_location"]):
            ledger.add(f"{t}-p{int(pdf):04d}-{side[col]}-{int(ln) - 1:02d}")
    if not ledger:
        raise SystemExit("read no line locations from vn-corrections.tsv: the in-ledger check would pass everything")
    above_of = lambda i: "-".join(i.split("-")[:3]) + f"-{int(i.split('-')[3]) - 1:02d}"
    want = set(doubts) | {above_of(i) for i in doubts}
    vn_line, kr_line = {}, {}
    for l in map(json.loads, open(W / "cmp-kraken/lines.jsonl", encoding="utf-8")):
        if l["id"] in want:
            vn_line[l["id"]], kr_line[l["id"]] = l["vn"], l["ocr"]
    core = lambda w: re.sub(r"[^a-z]", "", w.lower().replace("æ", "ae").replace("œ", "oe"))
    like = lambda a, b: any(difflib.SequenceMatcher(None, core(x), core(y)).ratio() >= 0.6 for x in a for y in b)

    def spill(i):
        vws = [core(w) for w, _ in vn_line.get(i, [])]
        ows = [core(w) for w in (rows[i]["opus"] or "").split()]
        common = [k for k, w in enumerate(vws) if w and w in ows]
        return bool(common) and common[0] > ows.index(vws[common[0]])

    def same_whole(i):
        vws, ows = [w for w, _ in vn_line.get(i, [])], (rows[i]["opus"] or "").split()
        doubted = {core(d) for d in doubts[i]}
        if (vws and ows and core(vws[-1]) in doubted and ows[-1].endswith("-") and core(ows[-1])
                and core(vws[-1]).startswith(core(ows[-1]))):
            return True
        va, ka = vn_line.get(above_of(i), []), kr_line.get(above_of(i), [])
        if not (vws and ows and va and ka and va[-1][0].endswith("-") and ka[-1][0].endswith("-")):
            return False
        return core(va[-1][0] + vws[0]) == core(ka[-1][0] + ows[0])
    left = collections.defaultdict(list)
    for i in list(doubts):
        t, p, c, n = i.split("-")
        above = f"{t}-{p}-{c}-{int(n) - 1:02d}"
        vw = {w.lower().strip(".,;:") for w, _ in vn_line.get(i, [])}
        ow = {w.lower().strip(".,;:") for w in (rows[i]["opus"] or "").split()}
        if i in ledger or above in ledger:
            left["in-ledger"].append(i)
        elif (len(vw & ow) * 2 < max(len(vw), 1) and not like(vw, ow)
              and not (vn_line.get(above_of(i)) and vn_line[above_of(i)][-1][0].endswith("-")
                       and kr_line.get(above_of(i)) and kr_line[above_of(i)][-1][0].endswith("-"))):
            left["placement"].append(i)
        elif spill(i):
            left["spill"].append(i)
        elif same_whole(i):
            left["hyphen"].append(i)
        else:
            continue
        del doubts[i]
    for k, v in left.items():
        out.with_suffix(f".{k}.json").write_text(json.dumps(sorted(v)))
    print({k: len(v) for k, v in left.items()}, "left off;", len(doubts), "lines for cards")
    ids = out.with_suffix(".ids.jsonl")
    out.parent.mkdir(parents=True, exist_ok=True)
    ids.write_text("".join(json.dumps({"id": i}) + "\n" for i in sorted(doubts)))
    subprocess.run([sys.executable, "-I", "docs/jst/review/line_review.py", "build", "--lines", str(W / "cmp-kraken/lines.jsonl"),
                    "--pdfs", "sources/john-of-st-thomas-vetera-novis/scan", "--out", str(out), "--ids", str(ids)], check=True)
    q = json.loads((out / "queue.json").read_text())
    for e in q["entries"]:
        x = rows[e["id"]]
        e["ocr"] = [[w, None] for w in (x["opus"] or "").split()]
        e["alt_name"] = "opus"
        e["agree"] = False          # the ink check doubts this line, whatever the old comparison said
        e["note"] = "kraken: " + x["kraken"] + "   ·   ink check doubts: " + ", ".join(doubts[e["id"]])
    q["n_diff"], q["n_agree"] = len(q["entries"]), 0
    q["group"] = "JST · VN against the ink · page 13 · ink check: VN's word not in the ink, readers split"
    (out / "queue.json").write_text(json.dumps(q, ensure_ascii=False, indent=0))
    print(len(q["entries"]), "cards ->", out / "queue.json")


if __name__ == "__main__":
    main(sys.argv[1])
