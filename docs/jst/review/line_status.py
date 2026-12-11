"""Every printed line of a tome: does our text (VN with every ledger edit made, set to the
printed lines as column_page.py sets it) read as the print?  The print's reading is John's
where he ruled the line, kraken's elsewhere.

    python3 docs/jst/review/line_status.py t1 OUT.jsonl [--reread reread-empty/reread.jsonl]

--reread: reread_empty.py's reads of lines kraken left empty; a read at confidence 0.9 or
more stands for kraken's empty line (src "reread").

Each line gets one status:
  same        our words and punctuation are the print's reading
  punct       the same words, punctuation differs
  differ      the words differ
Kraken misreads, so "differ" on an unruled line is a line to look at, not a VN error.
"""
import collections, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import column_page as CP  # noqa: E402
B = CP.B


def k(w):
    return B.key(re.sub(r"[^\w]", "", B.vnconv(w)))


def pun(ws):
    """The punctuation after each word, quotation marks of every style one mark."""
    return [B.punct(re.sub(r"^.*?(?=[^\w]*$)", "", B.vnconv(w))).translate(B.QUOTES) for w in ws]


def main():
    tome, out = sys.argv[1], Path(sys.argv[2])
    reread = {}
    if sys.argv[3:4] == ["--reread"]:
        for l in open(sys.argv[4], encoding="utf-8"):
            r = json.loads(l)
            if r["text"].strip() and r["conf"] >= 0.9:
                reread[r["id"]] = r["text"]
    by_tome = B.load_lines()
    vn = B.VN(tome)
    lines = B.map_lines(by_tome[tome], vn, collections.Counter())
    edits = [e for e in json.load(open(CP.W / "ledger-edits.json")) if e["tome"] == tome]
    john = CP.ruled_text()
    rt = {**reread, **john}
    cols = collections.defaultdict(list)
    for ln in lines:
        cols[(ln["page"], ln["col"])].append(ln)
    recs, tally = [], collections.Counter()
    order = sorted(cols)
    text = lambda ln: rt[ln["id"]].split() if ln["id"] in rt else list(ln["ocr"])
    for ci, (page, col) in enumerate(order):
        cl = sorted(cols[(page, col)], key=lambda l: l["line"])
        if (tome, f"p{page:04d}") in B.EXCLUDE_PAGES:
            tally["lines on excluded pages (" + B.EXCLUDE_PAGES[(tome, f"p{page:04d}")][:40] + "...)"] += len(cl)
            continue
        if not any(ln["toks"] for ln in cl):
            tally["lines on columns with no VN words (title pages, indices)"] += len(cl)
            continue
        prev = sorted(cols[order[ci - 1]], key=lambda l: l["line"]) if ci else []
        nxt = sorted(cols[order[ci + 1]], key=lambda l: l["line"]) if ci + 1 < len(order) else []
        head = next((text(l)[-1] for l in reversed(prev) if text(l)), "")
        tail = next((text(l)[0] for l in nxt if text(l)), "")
        by_line, _ = CP.align_column(vn, cl, edits, rt, head, tail)
        for li, ln in enumerate(cl):
            pr = text(ln)
            ours = [w for w, _, _ in by_line.get(li, [])]
            src = "john" if ln["id"] in john else "reread" if ln["id"] in rt else "kraken"
            a, b = [k(w) for w in ours if k(w)], [k(w) for w in pr if k(w)]
            pl = [c for c in " ".join(pr) if c.isalpha()]
            if not b and not a:
                status = "empty"
            elif a != b and pl and sum(c.isupper() for c in pl) / len(pl) > 0.6 and not [x for x in ours if x.lower() != x.upper() and not x.isupper()]:
                status = "heading"   # VN keeps headings as section titles, outside its text
            elif a != b:
                status = "differ"
            elif pun(ours) != pun(pr):
                status = "punct"
            else:
                status = "same"
            tally[(status, src)] += 1
            recs.append({"id": ln["id"], "status": status, "src": src, "ours": " ".join(ours), "print": " ".join(pr),
                         "edited": any(st for _, st, _ in by_line.get(li, []))})
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs))
    n = len(recs)
    print(f"{tome}: {n} lines on columns with VN text")
    for key_, v in sorted(tally.items(), key=lambda x: str(x[0])):
        print(f"{v:7d}  {key_}")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
