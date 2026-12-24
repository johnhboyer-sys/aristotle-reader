# The English Bekker numbers of the Eudemian Ethics (Solomon) and Magna Moralia (Stock): audit, 2026-12-24

All 1,134 numbers were placed by at least two readers working apart, by R1-R7, blind to the present place and to the script's. **All readers are one model family**, and
most are the same model. Nothing live has been changed: the places are in `proposed/ee-solomon.yaml` and `proposed/mm-stock.yaml`. Method as in `../bekker-audit-pn-ma-ia-pa/`, with its
lessons built into the brief from the start. No review page: the two open numbers and the patterns are listed here, until John's rulings on the rules are in.

## Result: the proposed place against the live site

| | numbers | same word | 1-2 words | 3-5 | 6-11 | over 11 | furthest | no live number | open | within 2 of the script |
|---|---|---|---|---|---|---|---|---|---|---|
| EE | 617 | 319 | 102 | 67 | 53 | 71 | 451 | 5 | 2 | 557 of 605 |
| MM | 517 | 79 | 117 | 158 | 120 | 40 | 80 | 3 | 0 | 473 of 516 |
| all | 1134 | 398 | 219 | 225 | 173 | 111 | 451 | 8 | 2 | 1030 of 1121 |

- 509 numbers move by more than two words: 191 in the EE, 318 in the MM. The live MM numbers are Stock's printed margin numbers, most of them 3 to 11 words off.
- The worst place on the live site is EE 1239b: seven numbers running, 1239b5 to b35, stand crammed into about 35 words, up to 451 words from their lines.
- **Open: 2**, each three readings to three.

| | A | B |
|---|---|---|
| EE 1232b20, γὰρ οὐ τῷ πλήθει τῶν τιμώντων οὐδὲ τῷ ποιῷ μόνον, ἀλλὰ | For it is made great (496) | not merely by the number (501) |
| EE 1243a1, ἕνεκα, ἠθικὴν δὲ ποιοῦσιν ὡς ἐπιεικεῖς, διὸ ὡς πιστεύοντες (R3's better word) | for the sake of utility (1039) | but representing their friendship as (1044) |

The file has 501 and 1039. No line of either translation stands out of the order of its neighbours, so no `moved_lines` is needed.

## How a number was settled

The two blind readers were within two words on 1,105 of 1,121 numbers (chapter edges apart). A number stands on their word if no later reading contradicts it; otherwise it
needs three readings within two words of each other, and it is open if a second place also has three.

- 149 soft numbers had one more blind reading: every one still open, close R7 counts, and lines whose first words come late. 4 that two readers had settled came out elsewhere; none is open now, and one of them (1237a5) moved.
- 20 numbers had rested on a deciding reader with at least one blind reader against. All now have at least four readings. 4 moved: 1221a25, 1231a5, 1235a30, 1243a35.
- The 20 disputed numbers no second model had read were read once more by each model (`../bekker-second-model-check/moves/`). None moved. Both words are recorded for 1230b10 and 1193a5, which turn on R4; 1184b15 and 1191b15 stay on a tie.
- 13 numbers at chapter edges were read twice with both chapters' English joined. Both readings gave the same word every time.

## End check: 120 settled numbers at random, no options shown

| | on another place altogether | more: a column start, R3's word given instead of ours |
|---|---|---|
| 60, same model | 2 (3%): 1215a15, 1183a10 | 2 |
| 60 others, a different and smaller model | 1 (2%): 1193a30 | 1 |

Counted by the bare word given, the rates are 7% and 3%. On Parts of Animals the smaller model had been apart on 7-8%.

## By rule: how often the script was overturned (over two words), chapter openings left out

| R1 | R3 | R4 | R5 | R6 | R7 |
|---|---|---|---|---|---|
| 33 of 756 | 21 of 124 | 6 of 24 | 2 of 13 | 6 of 60 | 23 of 100 |

`result.json` has both words for each number (`rules_word`, `readers_better`), so either can be applied without rereading.

- **R3.** Both blind readers objected on 64 of 127 column starts and their word stands, 23 of them by more than two words.
- **R4.** On 14 of 18 two or more readers think another word better, 7 of them by more than two words: 1216a20, 1217a40, 1222b10, 1233a20, 1183b5, 1190b20, 1193a5.
- **R5 with three or four closing words.** All 5: 1214a30, 1230b30, 1198a15, 1204b25, 1207a30. The readers want the next clause.
- **R6.** No short opener cut off by a comma was found.

## What ends a Greek sentence

The two ways of counting put the script more than two words apart on 21 numbers. Counting every stop is nearer the settled word on 20, only the full stop on 1. The readers counted every stop.

## Checks

None missing or doubled; order never runs back; each in its chapter and column, but for the 13 at chapter edges; every phrase found once. `trial.py` puts both files through the real text stage
(claude/ross-moved-lines, `anchor_cuts: true` set in memory): every number comes out real, on its phrase and in its column, none runs back, and no letter of the English changes. A full site build has
not been made. To apply them, both manifests need `anchor_cuts: true`. EE 1241a1 stands on its true word, marked `cut: true`: see `DATA-FAULTS.md`. Every chapter-edge number is reached.
