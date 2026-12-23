# Second reading of the changed headings

Read `BRIEF.md` here down to "Your pack", and `../../../BRIEF.md`, rules 3 to 7. Your pack `read-<share>.txt` is laid out in sections: a parent, its parts, the parts under those, and the Latin to the end of the section. `>>` marks a heading to judge. Do not open `out-*.json`, `../short/`, or `../headings.json`: you are not told what the heading was or why it was changed. Long Latin is cut; the whole is in `../../../in/<Work>.json`. Open it whenever the cut could hide the conclusion.

For each marked heading, read the Latin to the end of the section, then ask:
1. Does it say what the section finally holds, in the same strength and scope? Not only what the opening sentence says.
2. Is a question asked only where the Latin raises one, and an answer given only where the Latin gives it?
3. Is an opponent's opinion, an objection, or a claim later corrected marked as one?
4. Is it about this part, no wider and no narrower?
5. Is it different from its parent, from the parts beside it, and from the parts under it?
6. Is it plain, a noun phrase, and at most ten words?

Be strict about 1 to 5. Do not fault a heading for taste.

Write `check-<share>.json`: a list with every marked heading once, `{"work","id","verdict":"fine"|"fault"}`, and for a fault `"why"` (one sentence), `"la"` (the deciding Latin, quoted exactly, up to 30 words), and `"better"` (one that would itself pass). Where the text leaves the matter open and John should decide, add `"open"`, one plain sentence. Then run `python3 -I validate.py check-<share>.json` until it reports 0 faults. Change no other file. No git.
