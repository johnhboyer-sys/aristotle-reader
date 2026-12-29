# The passage beside a search hit: is it the right one? (2026-12-27)

A result shows English beside a Greek hit and Greek beside an English one. The place was found by lines: a word was
taken for the start of its line, and the line put between the Bekker numbers either side. It is now found **by the
word**, counting words between the same numbers (`shared/lib/level-window.ts`). Nothing more is downloaded.

Every hit in 47 works and 62 public translations, on the data live since 26 December (Rackham's Ethics left out):

| | Hits | Before | Now | Gained | Lost |
|---|---|---|---|---|---|
| Right English beside a Greek hit | 646,573 | 94.09% | **99.50%** | 35,696 | 743 |
| Right Greek beside an English hit | 568,802 | 94.78% | **99.01%** | 24,057 | 33 |

- **No translation is worse than before.** With "1 line" chosen the English goes from 89.7% to 99.1% (a sample of 32,311).
- **Length:** English passages average 44.6 words, from 40.2: at least 22 words stand either side of the hit's place.
- **More Greek lines:** where counting by words and by lines gives places one or two lines apart, the lines about both are shown:
  four lines instead of three for 12 hits in 100, five for 2.
- **Lost hits:** `worse-english.tsv` and `worse-greek.tsv` list every one. English: 355 where the translator puts the words in another
  order, 339 that stop a few words short, 49 further out. Greek: 30 where the two ways are over two lines apart, three beside 70a10 and 68a10.
  The Greek ones are nearly all one line off, and none is a likely search. "Third man" (*Sophistical Refutations* 178b36) is
  among them for the word *man* by itself; searched as a phrase it shows τρίτος ἄνθρωπος. Of the English, Wallace's "images" sentence (*De Anima* 431b2-4) stops one to four words short.
- **Still wrong:** English 3,235, of them 2,492 wrong before too (with the lost: 1,550 reordered, 953 just outside, 523 further out, 209 in columns
  printed out of order, which keep the old way). Greek 5,659, of them 1,820 where the Greek stands over the edge of the next column.

## What a reader saw (29 December)

The 99.00% above takes **one translation at a time**: each word beside the Greek its own translator's text finds. That is what the page
showed only where one translation had the word. Where two or more did, it drew the Greek of the first translation in the work's list,
whichever name was on show, and choosing another name changed the English alone. Each translation's row now has its own Greek.

One English word in four, each searched by itself over the whole corpus; a result is right if the Greek it shows holds the line of the
translator on show (`shown.ts`):

| The Greek on show is right | Judged | By lines (live since 26 Dec) | By words, first translation's | Now, its own |
|---|---|---|---|---|
| As a result opens | 107,789 | 94.67% | 98.30% | **98.95%** |
| Those with several translations | 15,913 | 91.98% | 95.15% | **99.49%** |
| Those opening on another than the first | 11,287 | 90.51% | 93.43% | **99.55%** |
| After another name is chosen | 18,508 | 93.16% | 96.46% | **99.30%** |

So 99.00% did not quite hold for what a reader saw: 98.30% as the results opened, and 95.15% where there was a choice of translators. In
23 of 100 of those the first translation's passage was not the one the shown translator's words call for. Ostwald's Ethics is not in this
table, nor Rackham's.

**Lines printed out of number order.** Ross sets *Prior Analytics* 70a10 before 3, and 68a9-10 after 16, and no translation's text says so.
Until 57a83f8e a number was tied to its line where it is printed, and the good numbers after it were passed over: *enthymeme* at 70a10
found the sentence on probability, and 50 of the 80 Greek losses first listed were in these two columns. A translation whose own numbers
rise there now has the column in number order (`numberOrder`); Owen's at 68a run 5, 15, 10, 20, as Ross prints it, and are left so.

**Lines that stand twice** (*Physics* 227a10 and six more) are not in any of these figures. The matches name a word by column, number,
letter and place, so the two lines share one answer. The tools count them apart (`repeated`). They are 53 Greek words and 31 English of 1.2 million
and move no percentage here (0.01%); those lines rest on tests of the real books, `shared/__tests__/repeated-lines-search.test.ts`.

## Why not the level-column pairs

The first version (3f31897e, 7ef5cc19) loaded the level-column files. Tried again once words were counted: the pairs add 0.3 points at
the same length of passage, and nothing that 4 more words of English don't, but cost 0.26 to 0.33 MB a page and **1.1 to 1.8 s before the
first results** on a slow phone. They are kept for the one work whose Bekker numbers are guesses, the *Isagoge* (61% without, 95% with;
`PAIRED_WORKS`). `level-window.test.ts` checks that list against the built corpus.

## How far to trust the figures

- **The yardstick** is the full word matches of the word-hover track, made by models and not all checked.
- **Read by hand:** 100 results each way, spread over the translations, by the session and by a second reader who saw neither its verdicts
  nor the matches. They agreed on all 200. English: 97 right, 1 miss, 2 words the translator leaves out. Greek: 97 right, 3 misses, each over a column's edge.
- **The new Bekker numbers were themselves placed with word matches,** so the two are not wholly independent. The reading is.

## Tools

- `yard.py <releases folder>` writes `yard/`, the yardstick. It needs `data/` of releases `deploy/2026-11-23`, `-12-04`, `-12-06` and `-12-11`
  as folders `11-23`, `12-04`, `12-06`, `12-11`: the texts the matches were made from.
- `run.sh measure` and `run.sh back` judge each way; `all` in place of a share, or `SHARE=1`, takes every hit. `PAIRS=1` gives every work its pairs.
- `shown.ts` judges the Greek a result shows, translators together: `OUT=part.json run.sh shown <build/dist> <yard> [works]`, then
  `run.sh shown sum part.json …`. `ONE_IN=4` takes one word in four.
- `battery.mjs` reads every row of 43 searches from a served build. Two builds side by side show what changed.
