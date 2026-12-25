# The divisions made by those who finished Aquinas's commentaries: provisional drafts (2026-12-23)

Aquinas left five commentaries on Aristotle unfinished. The parts written by others have divisions of the text of their own, drafted here in the same shape as Aquinas's in `../<Work>.json`. **Nothing here is Aquinas's**, and his outlines are not changed. John has not read any of it. Only Claude models have worked on it: no model of another family has checked it.

| Work | From | Author | Parts | Broad | Listed | Notes |
|---|---|---|---:|---:|---:|---:|
| `Int.json` | II, lect. 3 | Cajetan | 188 | 19 | 28 | 84 |
| `Cael.json` | III, 302b10 | Peter of Auvergne | 241 | 28 | 55 | 67 |
| `Pol.json` | III, lect. 7 | Peter of Auvergne | 1,794 | 176 | 369 | 257 |
| `GC.json` | I, lect. 18 | unnamed | 295 | 47 | 48 | 86 |
| `Mete.json` | II, end of 10, 11-12, 16 on | unnamed, perhaps another man | 269 | 54 | 86 | 101 |

`AUTHORSHIP.md` has the boundaries and the authors, with the sources read, and what is disputed. `DOUBTFUL.md` has every place a reader doubted.

## The fields

As in Aquinas's outlines (`../BRIEF.md`, `../README.md`), and:
- `by`: whose division it is, spelled as in `../lectures.json`. It is on every part.
- `takes_up`: ids of parts Aquinas announced and did not reach (`unreached` in `../<Work>.json`) that this part takes up. All 21 such parts of the five works are taken up. `joins.json` has the Latin that shows it (`takes_up`), and where the continuator's plan differs from Aquinas's, both quoted (`differs`).
- `unannounced: true`: a part the author does not announce, kept because he counts or divides something beneath it, because a lecture opens with it, or because John ruled so for Meteora IV (41 in all).
- `from`, `from_how`: the Bekker reference (`anchor.py`). "greek" is the real line. "cue" is the start of the block of Moerbeke's Latin that holds the lemma, so approximate. "near" is the last lemma placed before it.
- `unsure`: the drafter's doubt. `en_draft`: the heading before the second reader.

The parts at the top have the parent `W`, the root of Aquinas's outline. `<Work>.notes.json` keeps what is **not** a part, each with its Latin: steps never announced (`pointer`, with the heading and place each would have), closings, corollaries, the commentators' own doubts and explanations, and faults of the text.

De caelo keys: `3.ch4.2` is the second of the pieces into which `prep.py` cuts Peter's text of chapter 4, which the sources print unbroken. The last number is ours, not a lecture or paragraph of Peter's. To point to a place, use the chapter and the quoted words.

## The Latin

`prep.py` fetches Corpus Thomisticum's pages of the continuations into `in/` (not tracked) and stops if one has changed. (`../../aquinas-latin/README.md` says that Corpus Thomisticum has no continuations. It has all five.) Compared with aquinas.cc's Latin in `../../aquinas-latin/continuations/`, word by word: about 278,000 words, with 14 places that differ. The only ones longer than five words are an epigraph before Politics III, 7 and part of Cajetan's colophon, which aquinas.cc alone has. So the text is whole. The outlines quote 4 to 9 percent of each work; the full text is not copied here.

## How it was made

1. `BRIEF.md`: the instructions, corrected after a pilot of eight lectures drafted twice (`drafts/pilot-*`).
2. `drafts/<run>/`: one reader a run, the whole of each continuation. They are not changed afterwards.
3. `drafts/second-*`: 22 lectures chosen at random, drafted again by readers who did not see the first drafts. `compare.py` counts how far they agree.
4. `REVIEW.md`, `review/`: a second reader's verdict on every part against the Latin. `corrections.py` turns the changes into `headings.json`.
5. `joins.json`: the runs joined to each other and to Aquinas's outlines, and the corrections of structure.
6. `assemble.py` → `<Work>.json`, `<Work>.notes.json`. It writes nothing for a work that fails `check.py` (every quotation found by script in its paragraph; `test_check.py` tests the checker).

To rebuild: `python3 -I ../prep.py`, `python3 -I prep.py`, `python3 -I corrections.py`, `python3 -I assemble.py`, `python3 -I doubtful.py`. `show.py` prints an outline to read.
