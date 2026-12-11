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
check("3 empty line", got.get(2) == ["An", "vero"] and got.get(0)[-1] == "componit.")

# a misread word at a line's start stays on its own line (replace block placed by proportion)
got = run("dicit quod Febifecaxis obit terras", ["dicit quod", "Febiferaxis obit terras"])
check("4 misread word at a line's start", got.get(1) == ["Febifecaxis", "obit", "terras"])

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
check("8b long replaced run apart", got == {1: ["gamma", "delta"], 0: ["alpha", "beta"]} and len(run.runs) == 1
      and run.runs[0][1][0] == "one")

if fails:
    print("FAIL:", *fails, sep="\n  ")
    sys.exit(1)
print("selftest ok")
