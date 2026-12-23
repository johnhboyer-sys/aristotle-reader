# Second reading of the questions and answers

Read `BRIEF.md` here down to "Your pack", and `../../../BRIEF.md`, rules 3 to 7. Your pack `read-<share>.txt` is laid out in sections: a parent, its parts, the parts under those, and the Latin to the end of the section. `>>` marks a part to judge, with its id. Under it stand the mode the first reader chose, and the wordings: `ask`, a question; `tell`, a statement; `fix`, a new heading. Do not open `out-*.json`, `../short/`, or `../headings.json`: you are not told the reasons. Long Latin is cut; the whole is in `../../../in/<Work>.json`. Open it whenever the cut could hide the conclusion.

For each marked part, read the Latin to the end of the section. Settle the mode for yourself before you look at the one given. Then ask:
1. Is the mode right, by what Aquinas says is being done?
2. Is `ask` the question this section raises or answers, neither wider nor narrower?
3. Does `tell` say what the section finally holds, in the same strength and scope, and not only what the opening says?
4. Is an opponent's opinion, an objection, or a claim later corrected kept from reading as the truth?
5. Is each different from the parent, from the parts beside it, and from the parts under it?
6. Is each plain, clear, and exact, and at most ten words?

Be strict about 1 to 5. Do not fault a wording for taste. "How", "What", "Which", and "Why" headings that name a topic are allowed as `ask`.

Write `check-<share>.json`: a list with every marked part once, `{"work","id","verdict":"fine"|"fault"}`. For a fault add `"why"` (one sentence), `"la"` (the deciding Latin, quoted exactly, up to 30 words), and only what you would change: `"mode"`, `"ask"`, `"tell"`, `"fix"`. Where the text leaves the matter open and John should look, add `"open"`, one plain sentence. Then run `python3 -I validate.py check-<share>.json` until it reports 0 faults. Change no other file. No git.
