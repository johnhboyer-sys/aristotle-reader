# The disputed numbers read again by two models, 2026-12-24

Generation of Animals, History of Animals, Problems, Rhetoric to Alexander, and the short works. The method is that of `docs/english-sweep/bekker-second-model-check/` on `claude/bekker-audit-pa-parva`.
Every number that two of its blind readings had put over two words apart, or that rested on a deciding reader or on R5, was read once more by a second model and once by a fresh reader of the first model. Both were blind, and neither was told that
the numbers had been in dispute. The transcripts were checked: no reader opened anything but the briefs, its own packets and its own answers.

**711 numbers were read again. 651 hold, 40 move, 12 wait on John's answers, 8 stay.**

| Work | read again | at least one later reader keeps the word | move, by the count | move, by all the readings | both words | stay |
|---|---|---|---|---|---|---|
| GA | 114 | 98 | 7 | 1 | 3 | 5 |
| HA | 237 | 223 | 10 | 0 | 3 | 1 |
| Prob | 151 | 136 | 9 | 5 | 0 | 1 |
| RhetAl | 83 | 79 | 3 | 0 | 1 | 0 |
| Oec | 11 | 11 | 0 | 0 | 0 | 0 |
| Mech | 27 | 25 | 1 | 0 | 1 | 0 |
| Phgn | 10 | 9 | 1 | 0 | 0 | 0 |
| Mirab | 8 | 5 | 0 | 1 | 2 | 0 |
| VV | 2 | 2 | 0 | 0 | 0 | 0 |
| MXG | 16 | 13 | 1 | 0 | 1 | 1 |
| Col | 21 | 19 | 1 | 0 | 1 | 0 |
| Aud | 8 | 8 | 0 | 0 | 0 | 0 |
| Lin | 14 | 14 | 0 | 0 | 0 | 0 |
| Spir | 9 | 9 | 0 | 0 | 0 | 0 |
| **all** | **711** | **651** | **33** | **7** | **12** | **8** |


- **Holds:** at least one of the two later readers gives the file's word, within two words.
- **Moves by the count:** neither does, and R7 is in play. The words were counted, and a tie leaves the number where the line's own words begin. In 30 cases both later readers wrote out the count or the place it leads to and agree; in two (`counts.json`: HA 505a20, 532b30) and in Mechanics 848b25 the count was made from the text.
- **Moves by the readings:** no R7. The number moves only where another place has more of all the readings, old and new.
- **Both words:** R4 or R5 decides one of the two words. Those rules wait on John's answers, so nothing moved.

Every case, with its reason, is in `moves/README.md`; the JSON files beside it have every reading. The moves are in the works' own `later.json`, `result.json` and `anchors-proposed.yaml`.

**Left out:** On Plants, whose places are only a fair guess, since its English follows the Latin; column starts, whose two words are already listed for John; numbers at chapter seams; what is open; and lines without English. The Winds had no disputed number.

## A fresh sample by the second model, after the moves

| | numbers | over two words apart | which |
|---|---|---|---|
| Generation of Animals | 60 | 2 (3.3%) | 732a1, 771a1: both column starts, where it gave R3's word |
| History of Animals | 60 | 1 (1.7%) | 626b20 |
| Problems | 60 | 0 | |
| Rhetoric to Alexander | 60 | 2 (3.3%) | 1439b20, 1445b20 |
| The short works, by size | 60 | 2 (3.3%) | Things Heard 802a1 (a column start), Melissus 976a15 |
| **all** | **300** | **7 (2.3%)** | 4 of 7 are not column starts |

Before the moves it had been apart on 21 of 327 in the Problems, the Rhetoric to Alexander and the short works, On Plants included. The earlier samples and these are of different numbers, so the drop is a guide and no more.
None of the seven was changed.

## John's page for GA and HA

Three of its single-number cards are settled by this: GA 787a5 (now the card's second word, “in like manner”), GA 736b30 (now “Now it is true that the faculty”, which the card does not offer) and HA 505a20 (now “as found in fishes”, not offered either).
John had answered no card, so the three were taken off the page on 24 December (85 cards are left: 4 rule questions, 25 single numbers, 56 lines behind the questions). Nothing else on the page changed.

## Phrases to reword on `claude/bekker-rehearsal`

All 3,967, 1,219 and 2,292 proposed numbers land against the live text. On the rehearsal branch some English words have been corrected, and ten GA and HA phrases no longer match there: GA 718a20, 754a10, 780a30, 783a15; HA 493b5, 506b15, 510a35, 527a5, 579a25, 620b10.
Their places are right; the phrase needs the corrected words.

## Files

`pool.py` (which numbers), `draw.py` (packets), `TASK.md`, `weigh.py`, `counts.json`, `apply.py`, `listing.py`, `score.py`; `data/` has the answers.
