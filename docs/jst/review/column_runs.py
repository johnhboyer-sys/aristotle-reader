"""Every printed column: our text (VN with every ledger edit made) aligned with the print's
reading of the column (John's where he ruled, kraken's elsewhere), and the runs of three or
more words that only one side has.  A card compares one line at a time and misses VN text
that the line builder put on no line, or on a line elsewhere (t2 pdf p. 543 R); this sees it.

    python3 docs/jst/review/column_runs.py OUT.jsonl

Kraken's misreads make short one-sided runs; three words in a row on one side only is the
signal.  A column whose VN stretch is far longer or shorter than its print (VN's words for it
placed far away) is reported as such, not compared.
"""
import collections, difflib, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import column_page as CP  # noqa: E402
B = CP.B


def main():
    out = Path(sys.argv[1])
    by_tome = B.load_lines()
    rt = CP.ruled_text()
    edits_all = json.load(open(CP.W / "ledger-edits.json"))
    k = lambda w: B.key(re.sub(r"[^\w]", "", B.vnconv(w)))
    recs, tally = [], collections.Counter()
    global WORDS
    vns = {}
    for tome in ("t1", "t2", "t3"):
        vns[tome] = B.VN(tome)
    WORDS = B.Words(vns)
    for tome in ("t1", "t2", "t3"):
        vn = B.VN(tome)
        vns[tome] = vn
        lines = B.map_lines(by_tome[tome], vn, collections.Counter())
        edits = [e for e in edits_all if e["tome"] == tome]
        cols = collections.defaultdict(list)
        for ln in lines:
            cols[(ln["page"], ln["col"])].append(ln)
        for (page, col), cl in sorted(cols.items()):
            cl.sort(key=lambda l: l["line"])
            toks = sorted({vn.vt2tok[x] for ln in cl for x in ln["toks"]})
            pw = []
            for li, ln in enumerate(cl):
                ws = rt[ln["id"]].split() if ln["id"] in rt else list(ln["ocr"])
                pw += [(w, li) for w in ws]
            # print halves of a split word, joined ("instru-" + "mentis")
            pj = []
            for w, li in pw:
                if pj and pj[-1][0].endswith("-") and pj[-1][1] != li:
                    pj[-1] = (pj[-1][0][:-1] + w, pj[-1][1])
                else:
                    pj.append((w, li))
            if not toks or len(pj) < 20:
                tally["columns skipped: no VN words or under 20 printed words"] += 1
                continue
            spans = collections.OrderedDict()
            for t in toks:
                _, sid, o0, o1 = vn.toks[t]
                a, b = spans.get(sid, (o0, o1))
                spans[sid] = (min(a, o0), max(b, o1))
            ours = []
            for sid, (a, b) in spans.items():
                s, tag = CP.corrected(vn, sid, a, b, edits)
                ours += CP.words(s, tag)
            if not 0.6 <= len(ours) / len(pj) <= 1.6:
                tally["columns not compared: VN's stretch for it far off the print's length"] += 1
                recs.append({"col": f"{tome}-p{page:04d}-{col}", "kind": "length", "vn_words": len(ours), "print_words": len(pj)})
                continue
            tally["columns compared"] += 1
            sm = difflib.SequenceMatcher(None, [k(w) for w, _ in ours], [k(w) for w, _ in pj], autojunk=False)
            for op, a1, a2, b1, b2 in sm.get_opcodes():
                if op == "equal":
                    continue
                nv, np_ = a2 - a1, b2 - b1
                if nv - np_ >= 3 or (op == "delete" and nv >= 3):
                    kind = "vn-only"
                elif np_ - nv >= 3 or (op == "insert" and np_ >= 3):
                    kind = "print-only"
                elif op == "replace" and min(nv, np_) >= 4:
                    kind = "both-differ"
                else:
                    continue
                one = " ".join(w for w, _ in (ours[a1:a2] if kind == "vn-only" else pj[b1:b2]))
                letters_ = [c for c in one if c.isalpha()]
                pwords = [w for w, _ in pj[b1:b2] if len(re.sub(r"[^\w]", "", w)) > 2]
                if a1 < 3 or a2 > len(ours) - 3 or b1 < 3 or b2 > len(pj) - 3:
                    why = "column edge (the neighbouring column's text)"
                elif letters_ and sum(c.isupper() for c in letters_) / len(letters_) > 0.6:
                    why = "heading (VN keeps headings as section titles)"
                elif pwords and sum(WORDS.ok(w) for w in pwords) / len(pwords) < 0.5:
                    why = "kraken misread (most print words are not Latin)"
                elif kind == "vn-only" and re.match(r"\W?\d{1,2}\)", one):
                    why = "footnote in VN's body text"
                else:
                    why = ""
                tally[kind + (": " + why if why else ": TO LOOK AT")] += 1
                recs.append({"col": f"{tome}-p{page:04d}-{col}", "kind": kind, "noise": why,
                             "line": cl[pj[min(b1, len(pj) - 1)][1]]["line"],
                             "vn": " ".join(w for w, _ in ours[a1:a2]), "print": " ".join(w for w, _ in pj[b1:b2]),
                             "before": " ".join(w for w, _ in ours[max(a1 - 4, 0):a1])})
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs))
    for kk, v in sorted(tally.items()):
        print(f"{v:6d}  {kk}")
    by_col = collections.Counter(r["col"] for r in recs if r["kind"] != "length" and not r.get("noise"))
    print(f"columns with at least one run: {len(by_col)}; with 3 or more: {sum(1 for v in by_col.values() if v >= 3)}")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
