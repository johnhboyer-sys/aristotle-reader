# Second reading of the drafts by Grok (2026-12-06)

`sample.py 25 5` drew 25 parts a work (a third from the broad outline; listed members left out), 275 in all, each with its heading, its parent's and siblings' headings, Aquinas's announcing words and an excerpt of the paragraph, in five batches (`items-N.txt`). Grok read each batch against `BRIEF.md` (static read, `run.sh`), and wrote `verdicts-N.txt`.

Verdicts: OK 237 (86%), HEADING 32, PART 4, PLACE 2. Each finding was checked against the Latin:
- HEADING, all 32 accepted (most: the heading said more or less than the Latin announces, e.g. "Order and position of the stars" for "de ordine earum"; a pronoun without its noun; "against the man" for _ad hominem_). Grok's wording taken, a few trimmed. In `fixes.json`, applied by `../assemble.py`, which keeps the draft heading as `en_draft`.
- PLACE: Meta `M4:2.2.2.2.1.1.1.1.1.2` is where Grok wants it; the fault was the parent's heading, which dropped "and what kind of being it is", and a first child that repeated it: both headings fixed. Sens `2.1.2.1.2.2` (1.5.8, "accedit ad principale propositum") left as drafted, already marked unsure.
- PART: the four were the Prooemium nodes (Int, GC, Mete, APo), which the brief makes on purpose so the outline covers Aquinas's own opening; declined.

So about one heading in eight in the unsampled parts likely needs the same kind of change; the parts themselves held up (6 of 275 questioned, none confirmed as a wrong part).
