"""Check the Aristotle citations in the footnotes against the Bekker chapter ranges of our
Aristotle corpus (John 2026-12-09: the print of the notes is too poor to read some digits).

    python3 -I docs/jst/sweeps/bekker_notes.py [--selftest]

A Bekker reference "(1027 b 25)" names a page, a column, and a line; the page names the
work (a page shared by two works is tried against both). Each reference is tested:
  column  — the page and column exist in some work;
  line    — the line is no higher than that column's last line in our text (+2: line
            counts differ a little between editions);
  chapter — where the note says "c. N." just before the reference, the reference falls in
            a chapter N of that work (any book: the notes name the book in many ways).
Run over VN's notes and over the print's readings of the note lines (Opus page-wide where
there is one, else kraken). A reference that fails in VN but passes in the print is a VN
error the print settles; one that fails in both is a print or reader doubt.
Writes scan/work/sweeps/bekker-notes.jsonl.
"""
import collections, glob, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIST = Path("/Users/johnboyer/Developer/aristotle-reader/build/dist")   # the main checkout's corpus
W = ROOT / "sources/john-of-st-thomas-vetera-novis/scan/work"
sys.path.insert(0, str(HERE))

REF = re.compile(r"(?:c\.\s*(\d{1,2})\.?,?\s*)?\(?(\d{1,4})\s*([ab])\s*(\d{1,2})\b")
BEK = re.compile(r"(\d+)([ab])(\d+)")


def bekker_index():
    """(page, column) -> [(work, book, chapter, start, end)] for every chapter touching it,
    and (page, column) -> highest line in our text."""
    chap, top = collections.defaultdict(list), collections.Counter()
    for f in DIST.glob("*/chapters.json"):
        work = f.parent.name
        for book, cs in json.load(open(f)).items():
            for c in cs:
                m = c.get("bekker", "").split("–")
                if len(m) != 2:
                    continue
                a = BEK.fullmatch(m[0])
                if not a:
                    continue
                s = (int(a[1]), a[2], int(a[3]))
                # the end is written short inside one page or column: "430a10–25", "1022b1–b3"
                b = BEK.fullmatch(m[1]) or re.fullmatch(r"()([ab])(\d+)", m[1]) or re.fullmatch(r"()()(\d+)", m[1])
                if not b:
                    continue
                e = (int(b[1]) if b[1] else s[0], b[2] or s[1], int(b[3]))
                p, col = s[0], s[1]
                while (p, col) <= (e[0], e[1]):
                    chap[(p, col)].append((work, book, c["chapter"], s, e))
                    p, col = (p, "b") if col == "a" else (p + 1, "a")
    for k, v in json.load(open(DIST / "bekker.json")).items():
        m = re.fullmatch(r"(\d+)([ab])", k)
        if m:
            top[(int(m[1]), m[2])] = max(x[3] for x in v)
    return chap, top


def check(ch, page, col, line, chap, top):
    key, ref = (page, col), (page, col, line)
    if key not in chap:
        return "column"
    if top[key] and line > top[key] + 2:
        return "line"
    if ch is not None and not any(c == str(ch) and s <= ref <= e for _, _, c, s, e in chap[key]):
        return "chapter"
    return None


# a reference to John of St. Thomas's own Cursus in Reiser's volumes ("q. 10. art. 4.
# (I. 449 a 35)", "q. 4. art. 1. (110 a 42)": his columns run to 50 lines) or to another
# author's questions: not Aristotle. The citation it belongs to runs back to the last ";"
# or the note's start.
OWN = re.compile(r"\b(q|art|dist|p|tract|Log|Logica|Phil|nat)\.|\((?:I{1,3}|IV)\.\s*$")


def refs(text):
    for m in REF.finditer(text):
        page = int(m[2])
        if page < 1 or page > 1462:
            continue
        cite = re.split(r"[;—]", text[:m.start(2)])[-1]
        if OWN.search(cite) or re.search(r"\b(?:I{1,3}|IV)\.\s*\(?$", cite):
            continue
        yield (int(m[1]) if m[1] else None, page, m[3], int(m[4]), m[0])


def selftest(chap, top):
    assert check(4, 1027, "b", 25, chap, top) is None            # Metaph. E 4 runs 1027b17-1028a6
    assert check(3, 1027, "b", 25, chap, top) == "chapter"
    assert check(None, 1027, "b", 95, chap, top) == "line"
    assert check(None, 1500, "a", 1, chap, top) == "column"
    assert [r[:4] for r in refs("c. 4. (1027 b 25); c. 5. (1031 a 2)")] == [(4, 1027, "b", 25), (5, 1031, "a", 2)]
    assert check(5, 430, "a", 13, chap, top) is None             # De An. III 5 is "430a10–25"
    assert list(refs("Logica 2. p. q. 10. art. 4. (I. 449 a 35).")) == []
    assert list(refs("q. 4. art. 1. (110 a 42).")) == []
    print("selftest passed")


def main():
    import os
    os.chdir(ROOT)
    from notes_compare import vn_notes
    chap, top = bekker_index()
    if not chap:
        raise SystemExit(f"no chapter ranges under {DIST}: examined nothing")
    selftest(chap, top)
    if "--selftest" in sys.argv:
        return
    tally, out = collections.Counter(), []
    for tome in ("t1", "t2", "t3"):
        for sid, text in vn_notes(tome):
            for ch, page, col, line, raw in refs(text):
                tally["VN references"] += 1
                bad = check(ch, page, col, line, chap, top)
                if bad:
                    tally[f"VN fails: {bad}"] += 1
                    out.append({"source": "VN", "tome": tome, "section": sid, "ref": raw, "fails": bad, "note": text[:160]})
    op = {}
    for f in sorted(glob.glob(str(W / "opus-read/notes*/chunk-*.jsonl"))):
        for l in open(f, encoding="utf-8"):
            try:
                r = json.loads(l); op[r["id"]] = r["text"]
            except ValueError:
                pass
    import badbox_triage as BT
    run = BT.load(W / "notes-ink/run")
    for i, r in run.items():
        text = op.get(i) or r.get("read") or ""
        for ch, page, col, line, raw in refs(text):
            tally["print references"] += 1
            bad = check(ch, page, col, line, chap, top)
            if bad:
                tally[f"print fails: {bad}"] += 1
                out.append({"source": "print", "id": i, "reader": "Opus" if i in op else "kraken", "ref": raw, "fails": bad, "line": text})
    (W / "sweeps").mkdir(exist_ok=True)
    with open(W / "sweeps/bekker-notes.jsonl", "w") as f:
        for x in out:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    for k, v in sorted(tally.items()):
        print(f"{v:>6}  {k}")


if __name__ == "__main__":
    main()
