# Second reading of the shorter headings

Read `../../../BRIEF.md` (rules 3 to 7) and `BRIEF.md` here down to "Drafting". Your pack `read-<share>.txt` has one entry to a part: the heading to judge (`>>`), the headings above, beside, and below it as they will stand, Aquinas's announcing words, and the Latin (cut at about 1,300 characters; the whole is in `../../../in/<Work>.json`). Do not open `out-*.json` or `../headings.json`: you are not told the drafter's reasons or the earlier wordings.

For each, read the Latin and ask:
1. Is it true of this part, and of the whole of it? Is it wider than the part, so that it would cover the parts beside it or something Aquinas does not say?
2. Does it name what the part is about, not a premise or an aside?
3. Is it different from its parent and its siblings?
4. Is an objection, a doubt, or an opponent's view marked as one?
5. Is it plain and brief? Does it report an act ("stated", "shown") or pack in the result?
6. Does it stand on its own beside its parent and siblings?

Be strict about 1 to 4. Do not fault a heading for taste, or for leaving out the result: John wants it left out.

Write `check-<share>.json`: a list with every entry in order, `{"work","id","verdict":"fine"|"fault"}`, and for a fault `"why"` (one sentence), `"la"` (the deciding Latin, quoted exactly, up to 30 words), and `"better"` (ten words at most, that would itself pass). Then run `python3 -I validate.py check-<share>.json` until it reports 0 faults. Change no other file. No git.
