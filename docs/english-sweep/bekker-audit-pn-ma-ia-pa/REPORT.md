# The English Bekker numbers of the Parva Naturalia, Movement, Progression and Parts of Animals: audit, 2026-12-24

All 1,877 numbers were placed by at least two readers working apart, by R1-R7, blind to the present place and to the script's. **All readers are one
model family**, and most are the same model, so their agreement with each other proves less than it looks. Nothing live has been changed:
the places are in `proposed/*.yaml`, one file a work.

## Result: the proposed place against the live site

| | numbers | same word | 1-2 words | 3-5 | 6-11 | over 11 | furthest | no live number | open | within 2 of the script |
|---|---|---|---|---|---|---|---|---|---|---|
| Sens | 192 | 54 | 24 | 32 | 30 | 49 | 89 | 3 | 1 | 155 of 192 |
| Mem | 60 | 18 | 7 | 5 | 10 | 18 | 127 | 2 | 0 | 50 of 60 |
| Somn | 71 | 32 | 14 | 7 | 6 | 11 | 61 | 1 | 0 | 60 of 71 |
| Insomn | 62 | 21 | 8 | 14 | 11 | 8 | 55 | 0 | 0 | 52 of 62 |
| DivSomn | 31 | 13 | 5 | 8 | 3 | 2 | 25 | 0 | 0 | 28 of 31 |
| Long | 44 | 31 | 2 | 6 | 3 | 2 | 26 | 0 | 0 | 42 of 44 |
| Juv | 209 | 97 | 32 | 30 | 26 | 24 | 51 | 0 | 1 | 190 of 208 |
| MA | 104 | 48 | 16 | 16 | 14 | 10 | 28 | 0 | 0 | 89 of 104 |
| IA | 159 | 80 | 27 | 23 | 15 | 14 | 31 | 0 | 0 | 142 of 159 |
| PA | 945 | 426 | 134 | 137 | 111 | 135 | 334 | 2 | 3 | 784 of 941 |
| all | 1877 | 820 | 269 | 278 | 229 | 273 | 334 | 8 | 5 | 1592 of 1872 |

- 780 numbers move by more than two words. The worst live number is PA 652a35, 334 words off and in the wrong chapter. Next are 453a1 (127) and 452b1 (117).
- **Open: 5** (439a5, 471b25, 641a5, 645a35, 687a20). Six to eight readings of each split. The file has one of the two words.
- The English is too free to fix the line's start within about three words on 646b35, 657b20, 667b25, 668b5, 677b10 and 680b15.
- The live number 678a20 is left out: our Greek has no line of that number. See `DATA-FAULTS.md`.
- Review page, 23 cards: https://claude.ai/artifact/QHweZ4QmQFfPVea9WL7n3V (answers in its db, `answers/`).

## How a number was settled

The two blind readers were within two words on 1,801 of the 1,868 numbers away from a chapter's edge (1,731 on the same word). A number stands on their word if no
later reading contradicts it. Otherwise it needs three readings within two words of each other, and it is open if a second place also has three.

| | |
|---|---|
| two readers agree | 836 |
| three or more readings, all agree | 672 |
| three or more within two words, against others | 87 |
| a column start where the readers' word stands over R3 | 138 |
| a chapter's first line, on the chapter's first word (a convention, not a reading) | 124 |
| at a chapter's edge, where the Greek and the English divide differently | 8 |
| 673b1, on its true words in the chapter before | 1 |
| moved by the second readings | 6 |
| open | 5 |

- 84 numbers had rested on a deciding reader with at least one blind reader against. One or two more blind readings were added. **16 of them moved** by more than two words.
- R7 was read again with its count spelled out (`R7-COUNT.md`) on the 357 close calls. In the short works 6 of 163 came out elsewhere.
- **Second readings.** The 74 disputed numbers no second model had read were read once more by each model (`../bekker-second-model-check/moves/`). **6 moved**: 440b5, 470b15, 479b15, 703b25, 713a25 and 675b35, all but
  470b15 by the R7 count. Both words are recorded for 437b25, 461a20, 679a15 and 679a35, which turn on R4 or R5. 657b20 stays.
- 142 numbers whose first words come late in the English (R4 or not) were read again after the first PA check. 4 came out elsewhere, and none of them moved in the end.

## End checks: settled numbers at random, a fresh reader, no options shown

| | on another place altogether | more: a column start, R3's word given instead of ours |
|---|---|---|
| short works, 100, same model | 2 (2%) | 5 |
| short works, 100, other model | 2 (2%) | 4 |
| PA, 60, same model | 1 (2%) | 3 |
| PA, 60, other model | 4 (7%) | 3 |
| PA, 60 others, other model, after the reread | **5 (8%)** | 3 |

- On most of those column starts (14 of 18) the fresh reader names our word as the better one.
- **The PA rate by the other model stays above 4 percent.** All five in the last check already had three to five readings, so another reread by the same model would only repeat them.
- The doubt sits in the hard numbers. Column starts apart, the other model differs on 2 of 126 numbers that two readers settled alone, and on 9 of 66
  that had needed three or more. The same model: 0 of 97 and 3 of 45.
- The checks that turn on it: whether a line's words are "moved later" (R4), and whether words the translator adds count (R5, R7). Both are on the page.
- The other model is a smaller one. The checks cannot say whether it is the more independent reader or the less exact one. 689a10 is on this list although it names our word as better.

## By rule: how often the script was overturned (over two words)

Chapter openings left out. The script counts a full stop, `·` and `;` as sentence ends.

| R1 | R3 | R4 | R5 | R6 | R7 |
|---|---|---|---|---|---|
| 79 of 1013 | 75 of 227 | 35 of 114 | 8 of 46 | 14 of 129 | 53 of 220 |

- **R3.** Both blind readers objected to its word on 138 of 237 column starts and their word stands, 75 of them by more than two words. The brief asked for a judgement at every column
  start; other audits asked less and got fewer. `rules_word` in `result.json` keeps R3's word.
- **R4.** On 17 of 69 numbers two or more readers think another word better, by more than two words: the fraction falls in another line's English or inside a phrase. The file has the rule's word.
- **R5 with three or four closing words.** The same on 9 of 12. The readers mostly want the next clause, as R5 does for one or two words. The file has the rule's word.
- **R6.** "After any punctuation mark" cuts off short openers ("On the other hand,"): 12 numbers, `sentence_opener`.
- **R7.** Whether words the translator adds count decides 23 close calls. R7 also stops at a full stop, dash or bracket with most of the line's English beyond it (703a5, 706b25, 711b15).
- **Chapter openings.** By the readers' reading of the rules the number would land four to seven words into the chapter on seven: 440b26, 449b4, 467b10, 706b17, 711a8, 713a26, 690b11. Both words are kept.

## What ends a Greek sentence

The two ways of counting put the script's place more than two words apart on 71 numbers. Counting every stop is nearer the settled word on 52, only the full stop on 18. The readers' packets
counted every stop, so this favours that way and does not decide it. `script` and `script_full_stops` in `result.json` have both.

## Checks on the whole set

None missing or doubled; order never runs back; each in its chapter and column, but for five put in the neighbouring chapter on purpose; every phrase found once in its work, except 684b5
("concerning Animals."), which is too near its chapter's end and is found once in its chapter. `trial.py` puts the proposed files through the real text stage (claude/ross-moved-lines, with `anchor_cuts: true`): all ten works run, every number comes out real,
on its phrase and in its own column, none runs back, and no letter of the English changes. 673b1 needs the move declared in `moved-lines.json` and the unnumbered entry 673b4 (`DATA-FAULTS.md`). A full site build has not been made.

## Files

`prep.py` (script places, both ways), `packets.py`, `check.py`, `compare.py`, `third.py`, `chapters.py`, `recount.py`, `moved.py`, `sample.py` (readers' packets and checks), `settle.py` (result and
checks), `page.py`, `page.html`, `cards.json`, `lookup.py` (the page), `BRIEF.md`, `THIRD.md`, `R7-COUNT.md` (briefs), `result.json` (every number: both words, all readings), `data/answers/` (a, b: the blind
readers; c: later readings; d: the other model). The packets for pn-1 to pn-4 went out with a sentence count that missed a stop after a bracket or quotation mark; the 18 numbers this touched are
named in `compare.py`, and those the count mattered to were read again.
