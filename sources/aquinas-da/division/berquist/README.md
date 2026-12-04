# The division redrawn on Berquist's model (2026-12-04)

John's model: Berquist's "Aquinas's Division of the Text of the Posterior Analytics" (Dumb Ox), an outline of the whole work that stops at the lecture, headings as short noun phrases in Aquinas's terms, siblings named by the term that divides them. His rule for parts: a part exists only where Aquinas says what Aristotle does ("circa hoc n facit", "primo … secundo …", with "ibi"). He wants both levels: the broad outline and every subdivision inside each lectio.

- `BRIEF.md`: the brief (the rule for parts was sent to the agent as a follow-up message, as above).
- `out-1.json`: Book I, 104 nodes, `broad` marking the outline (18). Positions (`la`, `said`, `first`, `ibi`, `from`, `greek`) from `../whole.json`; headings new; six parts dropped (n. 10's three difficulties, n. 46's three sayings of Plato). Written by `make_out1.py`; checked with `../check.py` (OK).
- `page.py` + `template.html`: the review page (https://claude.ai/artifact/8M9p8EUfBsUcfR5i6SEePe). Run from a folder holding `out-1.json`, `book1.json`, and `greek.txt` (the latter two are built by `../../build.py` inputs; see `../README.md`).

- `fix1.py`: John's first comments (2026-12-04): the examination's parts are Aristotle's objections ("disputat contra", "improbat"), so headed "Objections to …"; ten headings. Then "Six arguments that the soul is not moved per se" (n. 74, "probat … sex rationibus"): the count named, the arguments not made parts.
- `fix2.py`: John: "subdivide into list of arguments when aquinas numbers them. First argument (n. 75); Second argument (n. 78)". The 44 numbered arguments `../prune.py` dropped, and Plato's three sayings (n. 46), come back as `arg: true` children headed "First argument" …; 151 nodes, check OK. n. 10's three difficulties stay out (they sort problems, not argue).

- Books II and III (`BRIEF-23.md`, `out-2.json` 285 nodes, `out-3.json` 221 nodes, by `make_out2.py`, `make_out3.py`): drawn on finished Book I with John's rules; `check2.py` (with `book23.json` and the `context-bookN.json` ancestors) OK. Each agent's doubts are in the session report; the main ones: counts of divisions, conclusions, impediments, signs, questions, doubts, and middle terms listed like arguments; Book II restored two draft parts that `prune.py` had wrongly dropped (n. 214's two divisions; the voice subtree, n. 466–475); n. 565 and n. 309 disagree on where the intellective part hangs (kept n. 309).
- `page.py` builds the whole work as one tree (children sorted by paragraph) from whichever `out-N.json` exist.

Draft: awaiting John's reading of Books II and III.

## 2026-12-04, John's comments on the Finder mock-up (`fix3.py`)
Sixteen headings renamed, each from the Latin it renders: the philosophers' "diverse ways" into the soul (n. 31, 33: "a motu", "a cognitione seu sensu", "ex utroque"); "Sense in all animals _simpliciter_" (n. 851), with `_word_` marking a Latin word that the page prints in italics (his rule: where the Latin says simpliciter, print it); "the principle of local motion" in place of "the mover in place" (n. 796, 808), and Book III's fourth part "The part of the soul that moves the animal locally" (n. 309); "Objections to some philosophers' division of the soul's powers", "The division stated", "Objections to the division" (n. 796). `page.py` renders `_word_` in italics, and writes lectio ranges "Book I, lect. 3–14" (John: I.2, III.13 are kept for Aristotle's chapters). checks: OK on all three books.
