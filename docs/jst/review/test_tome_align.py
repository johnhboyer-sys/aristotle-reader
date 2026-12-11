"""Tests for tome_align.place: our words set on the printed lines by one alignment over the
whole tome.

    python3 -I docs/jst/review/test_tome_align.py      -> "selftest ok"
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

if fails:
    print("FAIL:", *fails, sep="\n  ")
    sys.exit(1)
print("selftest ok")
