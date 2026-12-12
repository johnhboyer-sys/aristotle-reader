"""Tests for tome_align.place: our words set on the printed lines by one alignment over the
whole tome.

    uv run -q --with pillow python -I docs/jst/review/test_tome_align.py   -> "selftest ok"
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tome_align as T  # noqa: E402

fails = []


def check(name, ok):
    if not ok:
        fails.append(name)


def run(ours, lines):
    """ours: a string of our words; lines: the print's lines as strings."""
    got, runs = T.place([(w, "") for w in ours.split()], [ln.split() for ln in lines])
    run.runs = [(li, [w for w, _ in ws]) for li, ws in runs]
    return {k: [w for w, _, _ in v] for k, v in got.items()}


# words go to the line the print has them on, whatever column the line build gave them
got = run("alpha beta gamma delta epsilon zeta eta theta", ["alpha beta gamma", "delta epsilon", "zeta eta theta"])
check("1 equal text, three lines", got == {0: ["alpha", "beta", "gamma"], 1: ["delta", "epsilon"], 2: ["zeta", "eta", "theta"]})

# a line-end hyphen: our word split where the print splits it, across lines or columns
got = run("sed hypotheticam propositionem componit. An vero", ["sed hypotheticam propositionem com-", "ponit.", "An vero"])
check("2 split word", got == {0: ["sed", "hypotheticam", "propositionem", "com-"], 1: ["ponit."], 2: ["An", "vero"]})

# a line no reader read: the hyphen is not joined across it; the rest of our word stays with its head
got = run("sed propositionem componit. An vero", ["sed propositionem com-", "", "An vero"])
check("3 empty line", got == {0: ["sed", "propositionem", "componit."], 2: ["An", "vero"]})

# a misread word at a line's start stays on its own line (replace block placed by proportion)
got = run("dicit quod Febifecaxis obit terras", ["dicit quod", "Febiferaxis obit terras"])
check("4 misread word at a line's start", got == {0: ["dicit", "quod"], 1: ["Febifecaxis", "obit", "terras"]})

# our extra word (VN adds it) goes with the word before it
got = run("alpha beta EXTRA gamma delta", ["alpha beta", "gamma delta"])
check("5 extra word", got == {0: ["alpha", "beta", "EXTRA"], 1: ["gamma", "delta"]})

# æ counts as one letter where the print splits our word
got = run("præter vadit", ["præ-", "ter vadit"])
check("6 split with æ", got == {0: ["præ-"], 1: ["ter", "vadit"]})

# many lines: the anchors carry the alignment (unique 4-grams), a dropped print line costs nothing after it
words = [f"w{i}" for i in range(400)]
lines = [" ".join(words[i:i + 8]) for i in range(0, 400, 8)]
got = run(" ".join(words[:80] + words[88:]), lines)
check("7 dropped line in ours", got.get(10) is None and got.get(11) == words[88:96] and got.get(49) == words[392:])

# a run of our words the print has no line for (a missing line, an excluded page) is not piled
# on the line before: it is listed apart, after that line
got = run("alpha beta one two three four five six gamma delta", ["alpha beta", "gamma delta"])
check("8 long run apart", got == {0: ["alpha", "beta"], 1: ["gamma", "delta"]}
      and run.runs == [(0, ["one", "two", "three", "four", "five", "six"])])
# the same where the print has a word or two there (a replaced run much longer than the print's)
got = run("alpha beta one two three four five six seven gamma delta", ["alpha beta xx", "gamma delta"])
check("8b long replaced run apart", got == {1: ["gamma", "delta"], 0: ["alpha", "beta"]}
      and run.runs == [(0, ["one", "two", "three", "four", "five", "six", "seven"])])

# reading order: a heading across both columns (its halves at one height, after a gap in each)
# splits the page into bands, read upper L, upper R, then lower L, lower R
def ln(col, line, y):
    return {"page": 1, "col": col, "line": line, "_y": y, "_h": 20, "id": f"{col}{line}"}
L = [ln("L", i, 100 + 30 * i) for i in range(6)] + [ln("L", 6, 400), ln("L", 7, 440), ln("L", 8, 470)]
R = [ln("R", i, 100 + 30 * i) for i in range(6)] + [ln("R", 6, 401), ln("R", 7, 440), ln("R", 8, 470)]
got = [x["id"] for x in T.reading_order(L + R)]
check("11 spanning heading bands the page", got == [f"L{i}" for i in range(6)] + [f"R{i}" for i in range(6)]
      + ["L6", "L7", "L8", "R6", "R7", "R8"])
# gaps at the same height, but the lines below them at different heights: two headings, no band
R2 = [ln("R", i, 100 + 30 * i) for i in range(6)] + [ln("R", 6, 430), ln("R", 7, 470), ln("R", 8, 500)]
got = [x["id"] for x in T.reading_order(L + R2)]
check("12 two separate gaps: columns in turn", got == [f"L{i}" for i in range(9)] + [f"R{i}" for i in range(9)])
# a line with no box keeps its place after the line before it
U = L[:3] + [{"page": 1, "col": "L", "line": 2.1, "_y": None, "_h": None, "id": "L2+u"}] + L[3:]
got = [x["id"] for x in T.reading_order(U + R)]
check("13 unboxed line stays", got[:5] == ["L0", "L1", "L2", "L2+u", "L3"] and got.index("R0") == 7)

# a citation number at the gutter edge that the line build took for a margin number comes back;
# a bare margin number does not
check("14 citation number restored (L)", T.edge_numbers("L", ["q."], ["q.", "95."]) == ["q.", "95."])
check("14b citation number restored (R)", T.edge_numbers("R", ["q.", "1."], ["23.", "q.", "1."]) == ["23.", "q.", "1."])
check("14c margin number stays out", T.edge_numbers("L", ["hu-"], ["hu-", "10"]) == ["hu-"])
check("14d other differences: line build kept", T.edge_numbers("L", ["a", "b"], ["a", "c", "95."]) == ["a", "b"])
check("14e a note mark read as a number stays out", T.edge_numbers("L", ["dicetur"], ["dicetur", "1."]) == ["dicetur"])
check("14f a citation after a citation word", T.edge_numbers("L", ["Aristoteles", "in"], ["Aristoteles", "in", "6."])
      == ["Aristoteles", "in", "6."])
check("14g a margin number fused to a citation stays out (R)", T.edge_numbers("R", ["Poster."], ["401.", "Poster."]) == ["Poster."])
check("15 a lone margin number is not text", T.margin_only(["30"]) and T.margin_only([";29"]) and T.margin_only(["30¹"])
      and not T.margin_only(["30."]) and not T.margin_only(["in", "30"]) and not T.margin_only([]))
# a line-end hyphen kraken did not read: the halves still join when they make one of our words
got = run("de regulis sunt", ["de re", "gulis sunt"])
check("16 hyphen kraken missed", got == {0: ["de", "re-"], 1: ["gulis", "sunt"]})
# ... but not when both halves are words of ours
got = run("se cundum secundum", ["se", "cundum secundum"])
check("16b no join of two words", got == {0: ["se"], 1: ["cundum", "secundum"]})
# a margin number fused after the hyphen ("ter-2o", "gene-o") is not part of the word
got = run("de terminum sunt", ["de ter-2o", "minum sunt"])
check("17 margin number after the hyphen", got == {0: ["de", "ter-"], 1: ["minum", "sunt"]})
# a period kraken read as a hyphen ("Caietani-" for "Caietani."): two words of ours, not one
got = run("nomine Caietani. Omnes istae", ["nomine Caietani-", "Omnes istae"])
check("18 stop read as a hyphen", got == {0: ["nomine", "Caietani."], 1: ["Omnes", "istae"]})
check("19 margin number after a line's hyphen", T.unfuse(["Explicat", "defi-3o"]) == ["Explicat", "defi-"]
      and T.unfuse(["ut", "ter-o"]) == ["ut", "ter-"] and T.unfuse(["q.", "14."]) == ["q.", "14."]
      and T.unfuse([]) == [])
check("20 marks glued to their word", T.glue_marks(["dicas", "«", "homo", "est", "animal", "»,", "debet"])
      == ["dicas", "«homo", "est", "animal»,", "debet"]
      and T.glue_marks(["iectum", "»²,", "quod"]) == ["iectum»²,", "quod"]
      and T.glue_marks(["«", "Ab"]) == ["«Ab"] and T.glue_marks(["a", "—"]) == ["a—"] and T.glue_marks([]) == [])

# Grok review 12-11 (code-review-grok-2026-12-11-tomealign.md)
got = run("præter vadit", ["pra-", "eter vadit"])        # the print's cut falls inside our æ
check("21 cut inside a ligature", got == {0: ["præ-"], 1: ["ter", "vadit"]})
got = run("alpha . beta gamma", ["alpha", "beta", ".", "gamma"])   # mark-only words match no other
check("22 mark-only words", got.get(1) == ["beta"] and got.get(3) == ["gamma"] and "." in got.get(0, []))
got = run("componit EXTRA sed", ["com-", ".", "ponit sed"])        # a line of marks alone: no join
check("23 no join across a mark-only line", got == {0: ["componit"], 2: ["EXTRA", "sed"]})
got = run("hello EXTRA world", ["hello-", ".", "world"])     # a speck takes none of our words
check("23b a mark-only line holds none of ours", got == {0: ["hello", "EXTRA"], 2: ["world"]})
got = run("ex-professo sed", ["ex-", "professo sed"])
check("24 our own hyphen at the cut", got == {0: ["ex-"], 1: ["professo", "sed"]})
got = run("12345 sed", ["123-", "45 sed"])
check("25 a number split at the line end", got == {0: ["123-"], 1: ["45", "sed"]})
got, runs = T.place([(w, "") for w in "sed componit one two three four five six An vero".split()],
                    [["sed", "com-"], ["An", "vero"]], breaks={1})   # a left-out page between
check("26 no join across a break", {k: [w for w, _, _ in v] for k, v in got.items()} == {0: ["sed"], 1: ["An", "vero"]}
      and [[w for w, _ in ws] for _, ws in runs] == [["componit", "one", "two", "three", "four", "five", "six"]])
got = run("præter one two three four five six sed", ["pra-", "eter sed"])
check("27 run after a split word: its rest's line", got == {0: ["præ-"], 1: ["ter", "sed"]}
      and run.runs == [(1, ["one", "two", "three", "four", "five", "six"])])
check("28 no number restored with no word before it", T.edge_numbers("L", [], ["1."]) == []
      and T.edge_numbers("L", ["q."], ["q.", "95."]) == ["q.", "95."])
got = run("q. 6. § 2. Alii vero", ["q. 6. §", "2. Alii vero"])   # § and a dash are words of the text
check("29 § keeps its line", got == {0: ["q.", "6.", "§"], 1: ["2.", "Alii", "vero"]})
got = run("speciem, — Sed contra", ["speciem,", "— Sed contra"])
check("29b a dash keeps its line", got == {0: ["speciem,"], 1: ["—", "Sed", "contra"]})
check("30 a number with stop and comma restored", T.edge_numbers("L", ["solutione", "ad"], ["solutione", "ad", "3.,"])
      == ["solutione", "ad", "3.,"])

# a move (build_ledger's ledger-moves.json): a span cut from section A and pasted at the end of
# section B, with an edit inside it; our words follow the print's order, the edit made and tagged
class FakeVN:
    tome = "t0"

    def __init__(self, texts):
        self.sections = {sid: {"text": t} for sid, t in texts.items()}


A = "Aa bb.\n\n## HEAD\n\nCc dd ee."
vn = FakeVN({1: A, 2: "Ff gg.", 3: "Hh ii."})
o0, o1 = A.index("\n\n## HEAD"), len(A)
mv = [{"id": "m", "tome": "t0", "src": 1, "o0": o0, "o1": o1, "dst": 2, "at": len(vn.sections[2]["text"]),
       "head": A[o0:o0 + 9], "tail": A[o1 - 6:o1], "anchor": "Ff gg."}]
ed = [{"sid": 1, "o0": A.index("dd"), "o1": A.index("dd") + 2, "new": "DD", "review": ""}]
got = T.ours_of(vn, ed, mv)
check("31 move spliced", [w for w, _ in got] == ["Aa", "bb.", "Ff", "gg.", "HEAD", "Cc", "DD", "ee.", "Hh", "ii."]
      and dict(got)["DD"] == "ok")
check("31b no move: VN's order", [w for w, _ in T.ours_of(vn, ed, [])]
      == ["Aa", "bb.", "HEAD", "Cc", "DD", "ee.", "Ff", "gg.", "Hh", "ii."])


def stops(f):
    try:
        f()
    except SystemExit:
        return True
    return False


def ed1(sid, a, b, new="x"):
    return [{"sid": sid, "o0": a, "o1": b, "new": new, "review": ""}]


def order(v, edits, moves):
    """Our words, or the stop's message."""
    try:
        return [w for w, _ in T.ours_of(v, edits, moves)]
    except SystemExit as x:
        return str(x)


check("32 an edit across the cut stops", stops(lambda: T.ours_of(vn, ed1(1, A.index("bb"), A.index("HEAD")), mv)))
vz = FakeVN({1: A + "\n\nZz.", 2: "Ff gg.", 3: "Hh ii."})      # the cut ends a paragraph, not its section
check("32a an edit across the cut's end stops", stops(lambda: T.ours_of(vz, ed1(1, o1 - 1, o1 + 3), mv)))
check("32a2 a paragraph after the cut stays", [w for w, _ in T.ours_of(vz, [], mv)]
      == ["Aa", "bb.", "Zz.", "Ff", "gg.", "HEAD", "Cc", "dd", "ee.", "Hh", "ii."])
check("32b an insertion at the paste point stops", stops(lambda: T.ours_of(vn, ed1(2, 6, 6, " x"), mv)))
# an edit that ends at the paste point, wholly before it, is made, and the span follows it
check("32b1 an edit ending at the paste point, then the span", order(vn, ed1(2, 3, 6, "GG."), mv)
      == ["Aa", "bb.", "Ff", "GG.", "HEAD", "Cc", "dd", "ee.", "Hh", "ii."])
# a paste point inside its section: an edit that starts at it or crosses it stops
vp = FakeVN({1: A, 2: "Ff gg.\n\nJj kk.", 3: "Hh ii."})
mp = [dict(mv[0], at=6)]
check("32b2 a paste inside a section", [w for w, _ in T.ours_of(vp, ed1(2, 0, 2, "FF"), mp)]
      == ["Aa", "bb.", "FF", "gg.", "HEAD", "Cc", "dd", "ee.", "Jj", "kk.", "Hh", "ii."])
check("32b3 an edit starting at the paste point stops", stops(lambda: T.ours_of(vp, ed1(2, 6, 9), mp)))
check("32b4 an edit ending at the paste point is made, then the span", order(vp, ed1(2, 3, 6, "GG."), mp)
      == ["Aa", "bb.", "Ff", "GG.", "HEAD", "Cc", "dd", "ee.", "Jj", "kk.", "Hh", "ii."])
check("32b5 an edit across the paste point stops", stops(lambda: T.ours_of(vp, ed1(2, 3, 9), mp)))
moved = FakeVN({1: A, 2: "Ff gg." + A[o0:], 3: "Hh ii."})       # VN's text already holds the paste
check("32c text already at the target stops", stops(lambda: T.ours_of(moved, [], mv)))
gone = FakeVN({1: "Aa bb.", 2: "Ff gg." + A[o0:], 3: "Hh ii."})     # ... or the whole move
check("32d text no longer at the source stops", stops(lambda: T.ours_of(gone, [], mv)))
# a stale ledger-moves.json: the span no longer reads as it did at its start or its end, or the
# cut no longer ends a paragraph
check("32d2 the span's start changed", stops(lambda: T.ours_of(FakeVN({1: A.replace("HEAD", "HXAD"), 2: "Ff gg."}), [], mv)))
check("32d3 text added before the cut", stops(lambda: T.ours_of(FakeVN({1: "X" + A, 2: "Ff gg."}), [], mv)))
check("32d4 the span's end changed", stops(lambda: T.ours_of(FakeVN({1: A.replace("ee.", "EE."), 2: "Ff gg."}), [], mv)))
check("32d5 the cut no longer ends a paragraph", stops(lambda: T.ours_of(FakeVN({1: A + " Zz.", 2: "Ff gg."}), [], mv)))
# the target already holds the span as corrected (an edit inside it), or holds its end only
check("32e the corrected span already at the target", stops(lambda: T.ours_of(
    FakeVN({1: A, 2: "Ff gg." + A[o0:].replace("dd", "DD")}), [], mv)))
check("32e2 the span's end already at the target", stops(lambda: T.ours_of(
    FakeVN({1: A, 2: "Ff gg." + A[o0:].replace("HEAD", "HXAD")}), [], mv)))
# ... or holds it with both its ends changed (a span longer than head and tail together)
L2 = " ".join(f"Verbum{i:02d}" for i in range(20)) + "."
A2 = "Aa bb.\n\n## HEAD\n\n" + L2
p0 = A2.index("\n\n## HEAD")
ml = [{"id": "ml", "tome": "t0", "src": 1, "o0": p0, "o1": len(A2), "dst": 2, "at": 6,
       "head": A2[p0:p0 + 60], "tail": A2[len(A2) - 60:], "anchor": "Ff gg."}]
both = A2[p0:].replace("Verbum01", "VERBUM01").replace("Verbum18", "VERBUM18")
check("32e3 the span with both ends changed already at the target", len(A2) - p0 > 120 and stops(lambda: T.ours_of(
    FakeVN({1: A2, 2: "Ff gg." + both}), [], ml)))
check("32e4 ... and the same span not there yet moves", order(FakeVN({1: A2, 2: "Ff gg."}), [], ml)[:4]
      == ["Aa", "bb.", "Ff", "gg."])
# a stale paste point: the target's text before it, or the paragraph's end after it, changed
check("32h text added after the paste point stops", stops(lambda: T.ours_of(FakeVN({1: A, 2: "Ff gg. Hh ii."}), [], mv)))
check("32h2 text added before the paste point stops", stops(lambda: T.ours_of(FakeVN({1: A, 2: "X" + "Ff gg."}), [], mv)))
check("32h4 a paragraph added before the paste point stops", stops(lambda: T.ours_of(FakeVN({1: A, 2: "Zz yy.\n\nFf gg."}), [], mv)))
check("32h3 a paragraph added after the paste point is no stop", order(FakeVN({1: A, 2: "Ff gg.\n\nNn."}), [], mv)
      == ["Aa", "bb.", "Ff", "gg.", "HEAD", "Cc", "dd", "ee.", "Nn."])
# two moves that share a section stop; two in sections of their own both move
m2 = {"id": "m2", "tome": "t0", "src": 1, "o0": 0, "o1": 6, "dst": 3, "at": 6, "head": "Aa", "tail": "bb.", "anchor": "Hh ii."}
check("32f two moves from one section stop", stops(lambda: T.ours_of(vn, [], mv + [m2])))
m2b = {"id": "m2b", "tome": "t0", "src": 3, "o0": 0, "o1": 6, "dst": 2, "at": 6, "head": "Hh", "tail": "ii.", "anchor": "Ff gg."}
check("32f2 two moves into one section stop", stops(lambda: T.ours_of(vn, [], mv + [m2b])))
C3 = "Hh ii.\n\nJj."
v4 = FakeVN({1: A, 2: "Ff gg.", 3: C3, 4: "Kk."})
m3 = {"id": "m3", "tome": "t0", "src": 3, "o0": 6, "o1": len(C3), "dst": 4, "at": 3, "head": "\n\nJj", "tail": "Jj.", "anchor": "Kk."}
check("32g two moves, sections of their own", [w for w, _ in T.ours_of(v4, [], mv + [m3])]
      == ["Aa", "bb.", "Ff", "gg.", "HEAD", "Cc", "dd", "ee.", "Hh", "ii.", "Kk.", "Jj."])

# column_page.align_column (and column_runs, through T.stretches) read a column's VN text in
# our order: on a column holding the target's last words and then the moved span, the span
# comes after them, and no word from before the cut is pulled in (t1 pdf p. 564)
import re  # noqa: E402
import column_page as CP  # noqa: E402


class VNtok(FakeVN):
    def __init__(self, texts):
        super().__init__(texts)
        self.toks = [(None, sid, m.start(), m.end()) for sid, t in texts.items() for m in re.finditer(r"\S+", t)]
        self.vt2tok = {i: i for i in range(len(self.toks))}


S8 = "Aa bb.\n\nKk ll mm."
v8 = VNtok({1: S8, 2: "Ff gg.", 3: "Hh."})
m8 = [{"id": "m", "tome": "t0", "src": 1, "o0": 6, "o1": len(S8), "dst": 2, "at": 6, "head": "\n\nKk", "tail": "mm.", "anchor": "Ff gg."}]
cl = [{"id": "a", "toks": [5, 6], "ocr": ["Ff", "gg."]}, {"id": "b", "toks": [2, 3, 4], "ocr": ["Kk", "ll", "mm."]}]
by_line, _ = CP.align_column(v8, cl, [], {}, moves=m8)
check("33 a column with moved text: our order", {k: [w for w, _, _ in v] for k, v in by_line.items()}
      == {0: ["Ff", "gg."], 1: ["Kk", "ll", "mm."]})
# a column that starts with the span, or ends before the paste point, is widened only within
# its piece: the word before the cut (printed on its old page) is not pulled in, nor the target's
# word after the paste point
by_line, _ = CP.align_column(v8, [{"id": "b", "toks": [2, 3, 4], "ocr": ["bb.", "Kk", "ll", "mm."]}], [], {}, moves=m8)
check("33c no word from before the cut", [w for w, _, _ in by_line[0]] == ["Kk", "ll", "mm."])
v9 = VNtok({1: S8, 2: "Ff gg.\n\nJj.", 3: "Hh."})
by_line, _ = CP.align_column(v9, [{"id": "a", "toks": [5, 6], "ocr": ["Ff", "gg.", "Jj."]}], [], {}, moves=m8)
check("33d no word from after the paste point", [w for w, _, _ in by_line[0]] == ["Ff", "gg."])
check("33b stretches in our order", T.stretches(v8, [2, 3, 4, 5, 6], T.pieces_of(v8, [], m8))
      == [(2, 0, 6, 0, 6), (1, 8, len(S8), 6, len(S8))])

if fails:
    print("FAIL:", *fails, sep="\n  ")
    sys.exit(1)
print("selftest ok")
