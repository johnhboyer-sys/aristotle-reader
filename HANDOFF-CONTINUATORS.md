# Handoff: the divisions made by those who finished Aquinas's commentaries

Written 2026-12-23, brought up to date 2026-12-25. Branch `claude/aquinas-continuators-divisions`, on top of `claude/gifted-hawking-miqo0s` (the divisions of Aquinas's own eleven, `HANDOFF-DIVISIONS.md`). No merge, no pull request, no deploy, and no change to the site. Everything is in `sources/aquinas-divisions/continuators/`; its README says what each file is.

## Where it stands

- **All five are drafted**: 2,787 parts, every one with its author named (`by`), its Latin found by script, and a Bekker reference. `check.py` passes. Aquinas's outlines are not changed.
- **John has read none of it**, but he has answered the first question (below). Only Claude models have worked on it. Grok and Codex could not be reached from the cloud. A model of another family must check it before it is called done.
- **Two blind readers agree closely.** Pilot: 147 parts each, all the same. Then 22 lectures taken at random (one in six): 478 and 476 parts, 471 the same by script, and 4 more that are the same when read (each reader quoted other words). All begin in the same paragraph. The three left over are small steps in Cajetan (II, 14). Both readers are one model, so this shows that the instructions are clear. It does not show that the parts are right.
- **A second reader judged every part against the Latin.** 99 headings were changed on its word, two missing parts were added (Politics IV, 15), and one misplaced list was moved (Peri hermeneias II, 12). Another 35 headings were changed to keep one English word for one Latin word, or because "these" or "this" had no noun.
- **All 21 parts that Aquinas announced and never reached are taken up** by a part here, with the Latin that shows it (`joins.json`).

## Answered: steps the author never announced

**John, 2026-12-25, in this track's session: "Make them parts."** The question was put for the 17 steps of Meteora IV that open with a bare "Deinde cum dicit ...", where many lectures announce no plan. They are now parts (`joins.json`, `add`), marked `unannounced`, and the doubt is taken off the five parts that a lecture merely opens with (`settled`). "Imperfect boiling" and "Imperfect roasting" stand beside boiling and roasting, not beneath them.

He was told that the other 38 such steps, in the five works, would stay inside the part before them, and they do. Each is still in the notes (`pointer`) with its heading (`en`) and place (`under`). 41 parts in all are marked `unannounced`.

## What else is doubtful

The whole list is `DOUBTFUL.md`, 117 parts. The ones that matter most:
- **Who the unnamed authors were.** No source read says that the two are one man, and they worked from different books, so tell them apart. The De generatione is mostly drawn from Albert, though the Leonine excepts its divisions of the text. Meteora II and III are nearly all drawn from Peter of Auvergne, so the division there may be Peter's. Book IV divides in another manner. `lectures.json` calls both "Anonymous".
- **Where Aquinas stops in the Peri hermeneias.** The three manuscripts the Leonine of 1882 ranks highest break off at 19b26, in II, lect. 2, n. 14; the print goes on to 19b31. So two paragraphs now given to Aquinas may not be his. The 1989 Leonine would settle it and was not read. `lectures.json` agrees with the print and was not changed.
- **The Politics is not in Peter's own words.** The print, and so our text, is a rewriting of 1492. Its divisions seem whole, but lemmas are often wrong. Lanza's edition (2021) is the critical text.
- **Peter began both his commentaries at the start of Book III**, not where Aquinas stops. The print leaves out what overlaps.
- **Lemmas out of place** in Politics III, 14 (two exchanged), IV, 2, VII, 9, and VIII, 1. The parts stand where the matter is.
- **Politics IV, 10 and 11** answer to no announced member. They hang by the order Peter gives in IV, 1.

## Where the plans differ

`joins.json`, `differs`, has each with both quotations. In short: Peter puts the kinds of polity one by one from Book III (kingship), where Aquinas has them from Book IV; he makes the setting up of polities one part, Books VI to VIII, where Aquinas sets the best polity (VII-VIII) against all that goes before. In the De caelo he joins the number of the elements with their generation. The author of the Meteora takes only the beginning of Book III as the "consequent passions" Aquinas announced for the whole book. Cajetan follows Aquinas's plan and says so (II, 13).

## Next

1. He may want to see a page. None is made.
2. **The headings may all have to be redone.** Since these were written, John has chosen shorter headings for Aquinas's outlines, and whether a heading asks or answers is open there (`HANDOFF-DIVISIONS.md` on `claude/gifted-hawking-miqo0s`). Wait for the manner to be settled, then bring these into it.
3. **Answers on the other track bear on this one.** "Enunciation" (question 5) stands in 43 headings here. "Intention: ..." follows the wording proposed for Aquinas's headings, not yet approved; `FORMS` in `assemble.py` changes it.
4. A check by a model of another family.
5. The display: John's rule is that the main mark goes on commentary text by another author, and that such an author's divisions may stand in the rail, marked as his. `by` carries that.

## Facts worth knowing

- **Corpus Thomisticum has all five continuations** (`xpe`, `xcm`, `xgc`, `xme210`, `xme216`, `xpo03` to `xpo07`), with paragraph numbers that go on from Aquinas's. `sources/aquinas-latin/README.md` says it has none. This work quotes from there; aquinas.cc's text agrees with it but for 14 small places.
- Peter's De caelo is unbroken in both sources, eight paragraphs, one a chapter. No edition with his lecture numbers was found; the Leonine shows that he had lectures, and the print begins with his third.
- `../anchor.py` puts later parts wrong when a lemma is misprinted. `anchor.py` here places all the lemmas of a work together, and might serve Aquinas's outlines too.
