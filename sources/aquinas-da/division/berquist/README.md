# The division redrawn on Berquist's model (2026-12-04)

John's model: Berquist's "Aquinas's Division of the Text of the Posterior Analytics" (Dumb Ox), an outline of the whole work that stops at the lecture, headings as short noun phrases in Aquinas's terms, siblings named by the term that divides them. His rule for parts: a part exists only where Aquinas says what Aristotle does ("circa hoc n facit", "primo … secundo …", with "ibi"). He wants both levels: the broad outline and every subdivision inside each lectio.

- `BRIEF.md`: the brief (the rule for parts was sent to the agent as a follow-up message, as above).
- `out-1.json`: Book I, 104 nodes, `broad` marking the outline (18). Positions (`la`, `said`, `first`, `ibi`, `from`, `greek`) from `../whole.json`; headings new; six parts dropped (n. 10's three difficulties, n. 46's three sayings of Plato). Written by `make_out1.py`; checked with `../check.py` (OK).
- `page.py` + `template.html`: the review page (https://claude.ai/artifact/8M9p8EUfBsUcfR5i6SEePe). Run from a folder holding `out-1.json`, `book1.json`, and `greek.txt` (the latter two are built by `../../build.py` inputs; see `../README.md`).

- `fix1.py`: John's first comments (2026-12-04): the examination's parts are Aristotle's objections ("disputat contra", "improbat"), so headed "Objections to …"; ten headings. Then "Six arguments that the soul is not moved per se" (n. 74, "probat … sex rationibus"): the count named, the arguments not made parts.
- `fix2.py`: John: "subdivide into list of arguments when aquinas numbers them. First argument (n. 75); Second argument (n. 78)". The 44 numbered arguments `../prune.py` dropped, and Plato's three sayings (n. 46), come back as `arg: true` children headed "First argument" …; 151 nodes, check OK. n. 10's three difficulties stay out (they sort problems, not argue).

Draft: awaiting John's reading of Book I before Books II and III.
