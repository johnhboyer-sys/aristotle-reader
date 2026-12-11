"""Tests for build_ledger's round trip (round_trip, regap, find_replace) and column_page's
align_column, one per fault found in Grok's review of 12-10 (docs/jst/audit/
code-review-grok-2026-12-10-roundtrip.md) and in the tome 1 line check.

    uv run -q --with pillow python -I docs/jst/corrections/test_round_trip.py   -> "selftest ok"
"""
import collections, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "compare"), str(HERE.parent / "review")]
import build_ledger as B  # noqa: E402


class Sec:
    def __init__(self, texts):
        self.sections = {sid: {"text": t} for sid, t in texts.items()}


def trip(text, edits, print_lines):
    """round_trip on one section ("s") and one run of printed lines; returns the rows."""
    lines = [{"id": f"t1-p0001-L-{i:02d}", "ocr": ln.split()} for i, ln in enumerate(print_lines)]
    rows = [{"tome": "t1", "edit": None if e is None else ("s", *e), "lines": [lines[0]["id"]]} for e in edits]
    B.round_trip(rows, {"t1": Sec({"s": text})}, {"t1": lines}, {}, collections.Counter())
    return rows


fails = []


def check(name, ok):
    if not ok:
        fails.append(name)


# 1. a deletion passed when the word after it occurred anywhere in the excerpt
r, = trip("homo est animal", [(5, 9, "")], ["homo est animal sed animal"])
check("1 deletion checked against the print", r.get("review"))

# 2. a later copy of the edit's words ("sit. animal") beat the true place ("homo sit animal")
r, = trip("homo, est. animal", [(6, 9, "sit")], ["homo sit animal xxx sit. animal"])
check("2 full window wins", not r.get("review") and r["edit"][3] == " sit ")

# 3a. the edit's own first word (no word before it) was matched a letter or two off
r, = trip("canis latrat", [(0, 5, "felis")], ["feris latrat"])
check("3a edit word exact at the window's start", r.get("review"))
# 3b. with no word after the edit, a match on the word before alone, at the excerpt's end, passed
r, = trip("homo est canis", [(9, 14, "felis")], ["homo canis est"])
check("3b edit word must be in the match", r.get("review"))
# the fixes must not hold a right row: the edit is in the print, word before and after too
r, = trip("homo est canis latrat", [(9, 14, "felis")], ["homo est felis latrat"])
check("3c right row passes", not r.get("review"))
# the print starting just after the word before (that line unread) is still allowed
r, = trip("homo est canis latrat", [(9, 14, "felis")], ["felis latrat bene"])
check("3d print starts after the word before", not r.get("review"))

# 4. regap keeps VN's markup where VN had it
check("4a note after the stop stays after it", B.regap(".^[n] ", ";") == ";^[n] ")
check("4b note before the stop stays before it", B.regap("^[n]. ", ";") == "^[n]; ")
check("4c italics closing after the stop kept", B.regap(".* ", ";") == ";* ")
check("4d italics closing before the stop kept", B.regap("*. ", ";") == "*; ")
check("4e a note past the space keeps its place", B.regap(". ^[De anima 2] ", ";") == "; ^[De anima 2] ")
check("4f a dash or hyphen is not placed by guess", B.regap(" ", "-") is None)
check("4g no space in VN's gap: not rewritten", B.regap(".", ";") is None)
check("4h plain comma", B.regap(" ", ",") == ", ")
check("4i stop removed", B.regap(", ", "") == " ")
check("4j closing quote and stop", B.regap("» ", '".') == "». ")
check("4k paragraph break", B.regap(".\n\n", ";") is None)
check("4l opening quote kept", B.regap(", «", '"') == " «")

# 5. overlapping edits in one section are held, not applied with stale offsets
rs = trip("aa bb cc dd ee", [(3, 8, "BB"), (6, 8, "CCCC")], ["aa BB dd ee"])
check("5 overlapping edits held", all("overlaps" in (r.get("review") or "") for r in rs))

# Grok's second review (code-review-grok-2026-12-10-fixes.md)
# G1. the widen's "word after" was inside a note: regap dropped "^[" and the note's text spilled
r, = trip("xx homo ^[De anima 2]. animal", [(3, 7, "vir")], ["xx vir; animal"])
check("G1 a note's opening is never cut", r.get("review") or r["edit"][3].count("^[") == r["edit"][3].count("]"))
check("G1 regap refuses an unclosed note", B.regap(" ^[", ";") is None)
# G2. two places in the excerpt with different punctuation: the row is held, not decided by score
r, = trip("homo, est. animal", [(6, 9, "sit")], ["sit. animal xxx homo sit animal"])
check("G2 ambiguous place held", r.get("review"))
r, = trip("homo, est. animal", [(6, 9, "sit")], ["homo sit animal xxx homo sit. animal"])
check("G2 ambiguous place held (2)", r.get("review"))
# G3. a mark between two spaces, and a note between two marks
check("G3 spaced dash: not a guess", B.regap(" - ", ",") is None)
check("G3 note between stop and quote, new stop", B.regap(".^[n]» ", ';"') == ";^[n]» ")
# G4. a deletion with one neighbour, or whose neighbours meet again later, is not taken
r, = trip("est animal sed", [(0, 4, "")], ["est animal sed"])
check("G4 deletion at a section's start, word still printed", r.get("review"))
r, = trip("homo est animal", [(5, 9, "")], ["homo est animal sed homo animal"])
check("G4 deletion passing on a chance pair", r.get("review"))
r, = trip("ille homo est animal bonum", [(10, 14, "")], ["ille homo animal bonum"])
check("G4 a right deletion passes", not r.get("review"))
# G5. an edit glued to a suffix: the word after it is still checked
r, = trip("homoque est", [(0, 4, "feli")], ["felique sed"])
check("G5 word after a glued suffix checked", r.get("review"))
r, = trip("homoque est", [(0, 4, "feli")], ["felique est"])
check("G5 right glued edit passes", not r.get("review"))

# Grok's third review (code-review-grok-2026-12-10-fixes2.md)
# T1. a note between two marks, the print with another number of marks: no guess
check("T1 note between marks, counts differ", B.regap(".^[n]» ", '"') is None)
r, = trip("xx homo.^[*]; animal", [(3, 7, "vir")], ["xx vir, animal"])
check("T1 stop does not cross the note", r.get("review") or ";" in r["edit"][3].split("^[*]")[1])
# T2. two places whose maps differ only by a key one lacks: no match
r, = trip("homo, est animal", [(6, 9, "sit")], ["homo, sit. animal xxx homo, sit"])
check("T2 longer map does not win", r.get("review"))
# T3. a deletion whose old reading stands twice, with different stops, is still held
r, = trip("homo est animal", [(5, 9, "")], ["homo est animal sed homo est. animal homo animal"])
check("T3 deletion held when the print reads as VN twice", r.get("review"))
# T6. a note between the edit and its neighbour stays in the gap; the stop is taken
r, = trip("xx ^[De anima 2] homo, animal", [(17, 21, "vir")], ["xx vir animal"])
check("T6 punctuation fix keeps the note", not r.get("review") and "^[De anima 2]" in r["edit"][3]
      and r["edit"][3].rstrip().endswith("vir"))

# 9. a row with no edit is held, not exported unexamined
rs = trip("homo est animal", [None, (5, 8, "sit")], ["homo sit animal"])
check("9 row with no edit held", rs[0].get("review") and not rs[1].get("review"))


# align_column (column_page.py)
import column_page as CP  # noqa: E402


class VNcol:
    """VN for align_column: one section, one token per word."""
    def __init__(self, text):
        import re
        self.sections = {"s": {"text": text}}
        ms = list(re.finditer(r"\S+", text))
        self.toks = [(None, "s", m.start(), m.end()) for m in ms]
        self.vt2tok = {i: i for i in range(len(ms))}


def col(text, print_lines, toks=None, head="", tail=""):
    vn = VNcol(text)
    toks = list(range(len(vn.toks))) if toks is None else toks
    cl = [{"id": f"x-{i}", "toks": toks if i == 0 else [], "ocr": ln.split()} for i, ln in enumerate(print_lines)]
    by_line, _ = CP.align_column(vn, cl, [], {}, head, tail)
    return {k: [w for w, _, _ in v] for k, v in by_line.items()}


# 7a. a word after the previous column's broken word went to line -1 and vanished
got = col("instrumentis OMISSA nova", ["mentis nova"], head="instru-")
check("7a no word on line -1", -1 not in got or got[-1] == ["instru-"])
check("7a OMISSA shown", "OMISSA" in got.get(0, []))
# 7b. an unmatched last word that is no padding word stays
got = col("alpha beta", ["alpha"])
check("7b real edge word kept", got.get(0) == ["alpha", "beta"])
# the padding word at each end is still dropped
got = col("zeta alpha beta eta", ["alpha beta"], toks=[1, 2])
check("7c padding words dropped", got.get(0) == ["alpha", "beta"])

# G6. padding cut through a note: the real edge word stays
got = col("alpha ^[hello world] beta", ["ZZZZ"], toks=[2, 3])
check("G6 padding inside a note", got.get(0) == ["beta"])

# 8. æ is one letter in both counts of the split
got = col("præter vadit", ["præ-", "ter vadit"])
check("8a split counts æ alike", got.get(0) == ["præ-"] and got.get(1) == ["ter", "vadit"])
got = col("praeter vadit", ["præ-", "ter vadit"])
check("8b VN's ae against the print's æ", got.get(0) == ["prae-"] and got.get(1) == ["ter", "vadit"])

# 10. a printed line kraken read as empty: a line-end hyphen is not joined across it
# (t1 pdf p. 50 R 36-38: "com-" / [ponit., unread] / "An vero")
# (print_units joins across it on purpose: repair_splits case 2 mends the join for the ledger)
got = col("sed componit. An vero", ["sed com-", "", "An vero"])
check("10 align_column: no join across an empty line", got.get(2) == ["An", "vero"])

# 11. footnotes at a column's foot: an unread line's height is blla's box, not the print's
# type, so a tall one must not end the small-type run (t1 pdf p. 699 R: footnotes R 38-44,
# then +u1-+u3 small, +u4 a tall box); unread body lines below a body line stay body
def ln11(i, h, y, vn=True, uid=None):
    return {"id": uid or f"t1-p0001-R-{i:02d}", "page": 1, "col": "R", "_h": h, "_y": y, "_fw": False,
            "vn": ["w"] if vn else [], "ocr": ["w"]}
body = [ln11(i, 26, 100 + 30 * i) for i in range(8)]
foot = [ln11(8 + i, 16, 360 + 22 * i, vn=False) for i in range(3)]
hang = [ln11(0, 16, 430 + 22 * k, vn=False, uid=f"t1-p0001-R-10+u{k + 1}") for k in range(3)]
tall = [ln11(0, 37, 500, vn=False, uid="t1-p0001-R-10+u4")]
got = B.footnote_lines(body + foot + hang + tall)
check("11 a tall unread box does not end the footnotes",
      got == {x["id"] for x in foot + hang + tall})
ubody = [ln11(0, 30, 340 + 30 * k, vn=False, uid=f"t1-p0001-R-07+u{k + 1}") for k in range(4)]
check("11b unread body lines below a body line stay body", B.footnote_lines(body + ubody) == set())
speck = [ln11(8, 16, 340, vn=False)]                 # one small speck ("-") at the foot, then body
ubody2 = [ln11(0, 50, 362, vn=False, uid="t1-p0001-R-08+u1")]
check("11c a lone speck over a tall unread line: nothing marked (it may be a short body line)",
      B.footnote_lines(body + speck + ubody2) == set())
small_u = [ln11(0, 10, 20 + 3 * k, uid=f"t1-p0001-R-00+u{k + 1}") for k in range(12)]   # VN words, blla heights
check("11d unread lines do not set the page's body height",
      B.footnote_lines(body + foot + small_u) == {x["id"] for x in foot})

# (Grok 12-11) small lines with VN words are no anchor for notes
vsmall = [ln11(8, 16, 340), ln11(9, 16, 360)]
vhang = [ln11(0, 30, 400 + 30 * k, vn=False, uid=f"t1-p0001-R-09+u{k + 1}") for k in range(3)]
check("11e tall unread lines under small lines with VN words stay body", B.footnote_lines(body + vsmall + vhang) == set())
# a foot all of unread lines: the tall one in the run of notes is a note too
ufoot = [ln11(0, 16, 340 + 20 * k, vn=False, uid=f"t1-p0001-R-07+u{k + 1}") for k in range(3)]
utall = [ln11(0, 37, 410, vn=False, uid="t1-p0001-R-07+u4")]
check("11f a tall box in a run of unread notes", B.footnote_lines(body + ufoot + utall) == {x["id"] for x in ufoot + utall})
# only unread lines carry VN words on the page: their heights still give the body height
tess = [ln11(i, 26, 100 + 30 * i, vn=False) for i in range(4)]
uvn = [ln11(0, 26, 220, uid="t1-p0001-R-03+u1")]
notes3 = [ln11(4 + i, 16, 400 + 20 * i, vn=False) for i in range(3)]
check("11g no Tesseract line with VN words: unread ones set the height", B.footnote_lines(tess + uvn + notes3) == {x["id"] for x in notes3})
# a +tN line (above a column's first line) is a blla box too
tl = [ln11(0, 10, 60 + 5 * k, uid=f"t1-p0001-R-00+t{k + 1}") for k in range(2)]
check("11h +t lines do not set the body height", B.footnote_lines([ln11(0, 26, 100)] + tl + notes3) == {x["id"] for x in notes3})

if fails:
    print("FAIL:", *fails, sep="\n  ")
    sys.exit(1)
print("selftest ok")
