# The passage beside a search hit: is it the right one? (2026-12-27)

A result shows English beside a Greek hit and Greek beside an English one. The place was found by lines: a word was
taken for the start of its line, and the line put between the Bekker numbers either side. It is now found **by the
word**, counting words between the same numbers (`shared/lib/level-window.ts`). Nothing more is downloaded.

Every hit in 47 works and 62 public translations, on the data live since 26 December (Rackham's Ethics left out):

| | Hits | Before | Now | Gained | Lost |
|---|---|---|---|---|---|
| Right English beside a Greek hit | 646,573 | 94.09% | **99.49%** | 35,692 | 774 |
| Right Greek beside an English hit | 568,802 | 94.78% | **99.00%** | 24,055 | 80 |

- **No translation is worse than before.** With "1 line" chosen the English goes from 89.7% to 99.1% (a sample of 32,311).
- **Length:** English passages average 44.6 words, from 40.2: at least 22 words stand either side of the hit's place.
- **More Greek lines:** where counting by words and by lines gives places one or two lines apart, the lines about both are shown:
  four lines instead of three for about one hit in five, seldom five.
- **Lost hits:** `worse-english.tsv` and `worse-greek.tsv` list every one. English: 358 where the translator puts the words in another
  order, 342 that stop a few words short, 74 further out. Greek: all 80 where the two ways are over two lines apart.
- **Still wrong:** English 3,270, of them 2,496 wrong before too (1,555 reordered, 956 just outside, 550 further out, 209 in columns printed
  out of order, which keep the old way). Greek 5,699, of them 1,820 where the Greek stands over the edge of the next column.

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
- `battery.mjs` reads every row of 43 searches from a served build. Two builds side by side show what changed.
