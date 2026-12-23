# Should the raised dot end a Greek sentence in the Bekker rules?

2026-12-23. Read-only test. `rules.py` and `rules3.py` are unchanged. The choice is John's.

## The slip

`rules3.py` looks for U+00B7 and U+003B. The corpus writes the raised dot as U+0387 (21,810 times) and the question mark as U+037E
(3,021 times), in every work but De Plantis, which has the other two characters (126 and 7). So in the code only a full stop ends a sentence.
All eight works tested here (Cat, Int, APr, APo, Top, SE, Poet, EN) use U+0387 and U+037E alone.

## Score against John's taps

| | full stop only (now) | every stop |
|---|---|---|
| 132 cards (round 3 and pilot), within 2 words | 113 | 115 |
| the same, off by more than 5 | 7 | 8 |
| 80 cards (spot-check), within 2 words | 67 | 68 |
| the same, off by more than 5 | 10 | 8 |

The plain run gives the recorded 113 and 67 exactly.

The two runs differ on 22 of the 212 cards. Every stop is closer to John's word on 12, further on 8, the same on 2. Within 2 words: five gained,
two lost. That is a small gain, and with 20 cards deciding it, it could be chance. It does not show that counting every stop hurts. On the 80, John
was shown the plain run's tick, which if anything favours the plain run.

Across all 5,840 ticks of the ten translations tested, 403 would move, 161 by more than two words, the furthest 24.

## The 22 cards

Words each run starts at, and John's. The last two columns are the distance from John's word.

| Card | Rule | Full stop only | Every stop | John | now | every |
|---|---|---|---|---|---|---|
| Cat/Edghill 2a30 | R4 | definition is never predicable there | in certain cases to prevent | the definition is never predicable | 1 | 8 |
| Cat/Edghill 8b1 | R3 | does not know at all | also to which it is | relation to something is a | 21 | 12 |
| NE/Peters 1102b1 | R3 | this kind even when they | faculty of this kind even | even when they are embryos | 2 | 4 |
| NE/Peters 1104b20 | R4 | and concerned with those things | relative to and concerned with | essentially relative to and concerned | 3 | 1 |
| NE/Peters 1136a25 | R4 | there further conditions necessary for | conditions necessary for suffering as | as there are for doing | 6 | 4 |
| NE/Ostwald 1097a1 | R3 | of attaining and realizing in | purpose of attaining and realizing | for the purpose of attaining | 3 | 2 |
| NE/Ostwald 1099b1 | R3 | the help of instruments as | performed with the help of | with the help of instruments | 1 | 1 |
| NE/Ostwald 1100a30 | R4 | descendants did not affect the | did not affect the ancestors | the fortunes of their descendants | 4 | 5 |
| NE/Ross 1161a1 | R3 | ruling in virtue of his | not ruling in virtue of | not ruling in virtue of | 1 | 0 |
| Int/Edghill 18b1 | R3 | Again if it is white | of necessity not be white | must necessarily be white if | 17 | 12 |
| Poet/Butcher 1449b1 | R3 | at first treated seriously It | not at first treated seriously | at first treated seriously It | 0 | 1 |
| Poet/Butcher 1450a1 | R3 | that we qualify actions themselves | qualify actions themselves and these- | we qualify actions themselves and | 1 | 1 |
| Cat/Edghill 14a35 | R5 | the other depends is called | other depends is called 'prior' | is called 'prior' to that | 3 | 2 |
| Cat/Edghill 14b1 | R3 | elements are prior to the | the alphabet are prior to | to the propositions in reading | 3 | 10 |
| NE/Ostwald 1100a1 | R3 | of participating in an activity | capable of participating in an | of participating in an activity | 0 | 1 |
| NE/Ross 1125b5 | R4 | the grand scale but both | scale but both dispose us | but both dispose us as | 3 | 1 |
| Top/Owen 115a1 | R3 | and if to injure is | good and if to injure | good and if to injure | 1 | 0 |
| Int/Edghill 24a1 | R3 | is that it is good | contrary judgement is that it | that it is not good | 8 | 6 |
| APr/Jenkinson 27b1 | R3 | is predicated also of all | all N M must belong | belong to all O but | 8 | 4 |
| NE/Peters 1123a1 | R3 | may also be displayed on | private occasions when they are | when they are such as | 7 | 2 |
| Poet/Butcher 1450b1 | R3 | in painting The most beautiful | is seen in painting The | in painting The most beautiful | 0 | 2 |
| Poet/Butcher 1452b1 | R3 | fear and actions producing these | and actions producing these effects | or fear and actions producing | 1 | 2 |

## How it was run

The word cuts are only on John's laptop. They were made again here from the built corpus with the repo's own scripts:
- Organon: `organon/prep.py` at commit 04c53856b3. 203 of 204 columns have the saved word hashes. APr 69a has the same number of words, some different.
- Topics, Sophistical Refutations, Poetics, Ethics: `recut.py` here, by `production/cut.py`. In all 628 cuts every Greek token and every English word
  number of the saved links is there.

To run: put `docs/level-columns` and `sources` from `claude/level-space` and `production/` from `main` (as `wh/`) in one folder, a built corpus beside it as
`dist-before/`, the Organon cuts and `cut-index.json` in `home/Developer/word-hover-cuts/organon/`, and point the laptop paths in the scripts at them.
