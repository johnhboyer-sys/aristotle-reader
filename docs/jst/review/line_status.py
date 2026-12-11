"""Every printed line of a tome: does our text (VN with every ledger edit made) read as the
print?  Our words are set on the printed lines by one alignment over the whole tome
(tome_align.py), not column by column.  The print's reading is John's where he ruled the
line, a reread's where kraken read nothing, kraken's elsewhere.

    python3 docs/jst/review/line_status.py t1 OUT.jsonl [--reread reread-empty/reread.jsonl]

Runs of our words that no printed line holds (tome_align.RUN or more words beyond the print's
there) go to OUT with "-runs" before its suffix: the line before, and the words.  Each is a
line the line list lacks, a page left out, or text VN has and the print does not.
Columns holding none of our words go to OUT with "-cols": front matter and indices, but also
printed text VN lacks or sets elsewhere (12-11: the Isagoge summaries, t1 pdf pp. 419-420).

Each line gets one status:
  same        our words and punctuation are the print's reading
  punct       the same words, punctuation differs
  differ      the words differ
  heading     a heading VN keeps as a section title, outside its text
  empty       no words on either side
Kraken misreads, so "differ" on an unruled line is a line to look at, not a VN error.

--reread: reread_empty.py's reads of lines kraken left empty; a read at confidence 0.9 or
more stands for kraken's empty line (src "reread").
"""
import collections, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import column_page as CP  # noqa: E402
import tome_align as T  # noqa: E402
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
    lines = by_tome[tome]
    edits = [e for e in json.load(open(CP.W / "ledger-edits.json")) if e["tome"] == tome]
    john = CP.ruled_text()
    rt = {**reread, **john}
    recs, tally = [], collections.Counter()
    raw = {}      # kraken's own lines, before the line build stripped gutter numbers
    with open(CP.W / "read-ft2" / f"{tome}.jsonl", encoding="utf-8") as f:
        for l in f:
            r = json.loads(l)
            raw[r["id"]] = r["text"].split()
    text = lambda ln: (rt[ln["id"]].split() if ln["id"] in rt
                       else T.unfuse(T.edge_numbers(ln["col"], list(ln["ocr"]), raw.get(ln["id"], []))))
    keep = []
    for ln in lines:
        why = B.EXCLUDE_PAGES.get((tome, f"p{ln['page']:04d}"))
        if why:
            tally["lines on excluded pages (" + why[:40] + "...)"] += 1
        else:
            keep.append(ln)
    keep = T.reading_order(keep)
    # a page left out (or with no lines) between two lines: no hyphen joins across it
    breaks = {i for i in range(1, len(keep)) if keep[i]["page"] - keep[i - 1]["page"] > 1}
    by_idx, runs = T.place(T.ours_of(vn, edits), [text(ln) for ln in keep], breaks)
    has_ours = {(ln["page"], ln["col"]) for i, ln in enumerate(keep) if by_idx.get(i)}
    no_ours = {}
    for i, ln in enumerate(keep):
        if (ln["page"], ln["col"]) not in has_ours:
            tally["lines on columns with none of our words (listed in -cols)"] += 1
            no_ours.setdefault((ln["page"], ln["col"]), []).append(" ".join(text(ln)))
            continue
        pr = text(ln)
        placed = by_idx.get(i, [])
        ours = [w for w, _, _ in placed]
        src = "john" if ln["id"] in john else "reread" if ln["id"] in rt else "kraken"
        a, b = [k(w) for w in ours if k(w)], [k(w) for w in pr if k(w)]
        pl = [c for c in " ".join(pr) if c.isalpha()]
        if not a and (not b or T.margin_only(pr)):
            status = "empty"
        elif a != b and pl and sum(c.isupper() for c in pl) / len(pl) > 0.6 and not [x for x in ours if x.lower() != x.upper() and not x.isupper()]:
            status = "heading"   # VN keeps headings as section titles, outside its text
        elif a != b:
            status = "differ"
        elif pun(T.glue_marks(ours)) != pun(T.glue_marks(pr)):
            status = "punct"
        else:
            status = "same"
        tally[(status, src)] += 1
        recs.append({"id": ln["id"], "status": status, "src": src, "ours": " ".join(ours), "print": " ".join(pr),
                     "edited": any(st for _, st, _ in placed)})
    with open(out.with_name(out.stem + "-runs" + out.suffix), "w", encoding="utf-8") as f:
        for li, ws in runs:
            f.write(json.dumps({"after": keep[li]["id"] if li >= 0 else None, "n": len(ws),
                                "words": " ".join(w for w, _ in ws)}, ensure_ascii=False) + "\n")
    with open(out.with_name(out.stem + "-cols" + out.suffix), "w", encoding="utf-8") as f:
        for (page, col), ts in no_ours.items():
            f.write(json.dumps({"page": page, "col": col, "lines": len(ts), "start": " ".join(ts)[:200]},
                               ensure_ascii=False) + "\n")
    tally[f"runs of our words no printed line holds ({sum(len(ws) for _, ws in runs)} words)"] = len(runs)
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs))
    n = len(recs)
    print(f"{tome}: {n} lines on columns with VN text")
    for key_, v in sorted(tally.items(), key=lambda x: str(x[0])):
        print(f"{v:7d}  {key_}")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
