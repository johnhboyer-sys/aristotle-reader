# The Bekker numbers of the English Politics: audit, 2026-12-24

Jowett (dist slot `english`, 1,609 numbers) and Ellis (slot `ross`, 1,603). Every number was placed by at least two readers working apart, by R1-R7, blind to today's
place and to the script's. Those readers are one model. The numbers in dispute were then read by a second, smaller model of the same family and by a fresh reader. Nothing live was changed. The proposals are `jowett/anchors-proposed.yaml` and `ellis/anchors-proposed.yaml`; every
number, with its place, rule, reason and readings, is in the `result.json` beside each. The page with the open questions: https://claude.ai/artifact/RoGjY85SQ33kfkLSbBUuMA (answers in its db, `answers/`, ids `J-<number>` and `E-<number>`).

## Result

| Proposed place against | same word | 1-2 words | 3-5 | 6-11 | over 11 | furthest |
|---|---|---|---|---|---|---|
| Jowett, today | 853 | 305 | 151 | 149 | 144 | 437 |
| Jowett, the script | 1157 | 216 | 134 | 67 | 24 | 26 |
| Ellis, today | 56 | 108 | 168 | 258 | 999 | 245 |
| Ellis, the script | 1159 | 213 | 129 | 70 | 17 | 29 |

- Ellis has no anchors today: his numbers are spread evenly within each chapter. That is why nearly all of them move.
- Numbers the site lacks today: Jowett 1257b1, 1322a1; Ellis 1280a1, 1280a5, 1336a1.
- Today's Jowett order runs back at six places (1276a1, 1277a1, 1277a5, 1287a5, 1298b1, 1300b25). The proposal has two, both real moves of his (below).
- **Open:** Jowett 5 (1260a15, 1263a25, 1288b5, 1313b20, 1324a10), Ellis 7 (1296a15, 1304a1, 1319b30, 1322b5, 1327a10, 1335b1, 1339b5). They stand on the likeliest word until the page is answered.
- **No English:** Ellis leaves out 1311b6-23 and 1335b21-26 (dots in his text), so 1311b10, b15, b20 and 1335b25 have no entry in his file.

## End checks

A fresh reader, 60 settled numbers at random, no options shown. Over two words apart:

| | first | after rereading, 60 new numbers |
|---|---|---|
| Jowett | 4 (7%) | 1 (2%): 1263a35 |
| Ellis | 6 (10%) | 1 (2%): 1314b20 |

Ellis had a third check of 60 more after the second model’s reading (below): 58 on the same word, 1 apart (2%), 1263b40. There the fresh reader took R4 and gave the settled word as the better one. Jowett had no check after his nine moves.

Both first checks failed the 4% limit. Eight of the ten misses turn on **R7**, and in six of them the settled reading had passed it over: a line opens by closing the last sentence, a few earlier words follow, and the reader stops at R1. One was R4 against R1,
and one was Ellis 1256a1, which opens its chapter and its column and is now on the chapter's first word. What was reread (`pattern.py`, `votes.py`):

- Jowett: 218 numbers that fit the pattern, by two fresh readers, a third where they differed (24). The two moved 12 between them.
- Ellis: the pattern and the weak numbers together (next line).
- Both: every number that rested on a single deciding reader, or on fewer than three readings within two words, got one more blind reading, and a second where that differed. Jowett 51, 10 moved. Ellis 136, 15 moved.

The second checks came after Jowett's pattern rereading but before his 51; for Ellis, after everything.

## The disputed numbers, read by a second model

A number counts as disputed if the first two readers were over two words apart or it went to a deciding reader. Column starts, open numbers and numbers set by hand are left out. A number holds if either new reader gives the settled word. Where neither does: with R7 in play the count of
own and earlier words decides, a tie leaving the number on the line's first words; with R4 or R5 in play both words are recorded; otherwise it moves only if all the readings together outvote its place. The counts were made by one reader who could see both words. They are written out in `after-check.json`.

| | read | hold | move | recorded for R4 or R5 | stay |
|---|---|---|---|---|---|
| Jowett (by the session on `claude/bekker-audit-pa-parva`, `bekker-second-model-check/`) | 163 | 142 | 9 | 7 | 5 |
| Ellis (`second.py`, `BRIEF-second.md`) | 224 | 197 | 12 | 8 | 7 |

- **Jowett:** 1253a30, 1277b20, 1278a25, 1300a15, 1302b30, 1303a20, 1303b20, 1319b35, 1333a10. Each count was checked again here and all nine agreed with. 1319b35 is close: it holds only because R7 stops at the semicolon.
- **Ellis:** 1254a25, 1262b30, 1267a25, 1268a5, 1268b40, 1274a30, 1277b15, 1297b20, 1307b40, 1310b20, 1316a40, 1330a25. Eleven by the R7 count, 1267a25 by the readings (4 to 3). 1277b15 is close.
- Of these 21, fifteen undo an R7 move that the count does not support: the earlier readers had moved on at a tie, or with too few of the line's own words to follow.
- Recorded for Ellis: `r4-waiting-ellis.json`, eight numbers that turn on R4. Jowett's seven are in the other session's `moves/Pol.json`.

## By rule: how often the script was overturned (over two words)

| | R1 | R3 | R4 | R5 | R6 | R7 | could not place |
|---|---|---|---|---|---|---|---|
| Jowett | 74 of 1005 | 53 of 180 | 49 of 108 | 1 of 20 | 18 of 100 | 32 of 188 | 8 |
| Ellis | 81 of 1021 | 50 of 180 | 30 of 76 | 8 of 23 | 13 of 91 | 36 of 201 | 11 |

- **R3.** The script counts it right (over two words off on 3 and 1). Nearly all its overturns are the readers' better word: 56 of Jowett's 182 column starts and 50 of Ellis's stand where the line's own English begins, because both blind
  readers objected and agreed, or three readings did. `r3` in `result.json` keeps the rule's word.
- **R4** is again the script's weakest rule. It calls a line reordered when one of its first words comes late. On 18 more (10 and 8) R4 holds, but the readers want the first word of the line's own English, not the fraction.
- **R5** with three or four closing words: the fraction falls inside the line before. The readers want another word on 16 lines, on 15 of them the next clause. He is answering that rule on another page, so there are no cards; `r5-waiting.json` lists them.
- **R7** and a semicolon: Ellis 1319b30 turns on whether R7 stops at one. On the page.

## Sentence ends

The Greek sentence ends at `.` U+0387 U+037E or `:`, also with a closing bracket or quotation mark before it: `)·` and `".` are missed by the rule code and were missed by my first fix. The script's place under the full stop alone is kept in `result.json`
(`script_full_stop`). Where the two script places are over two words apart, the settled word is nearer every stop on 63 in Jowett and 49 in Ellis, nearer the full stop on 13 and 16. The readers were given the every-stop counts, so for R3-R5 this does not test the choice.

## Moved lines, and lines across a chapter break

- Jowett puts the sentence of 1300b24-26 after 1300b30, and the clause of 1315a1 before the English of 1314b40. Both stand on their true words, marked `moved line`. They need the declared moves of `claude/ross-moved-lines`; the second crosses a column.
- Four lines have their English in the neighbouring chapter in both translations, because the English breaks the chapter elsewhere: 1313a15, 1319b30, 1341b15 (chapter before), 1327b20 (chapter after). `cross.py`.
- 1301a40 in Jowett: the fraction would stand after 1301b1. It is on 258, the word all three readers named.
- 1334a10 is only the end of σχολάζειν, broken over the line; it has a number and no word of its own.
- 1289a25 in Ellis and 1288b5 in Jowett fall on a chapter's last word. Their phrases start a little earlier so that each is found once.

## To put the files in

Both need `anchor_cuts: true`, or the column starts miss: the build cuts a column's English by estimate. `trial.py` runs the site's own first build step on them in a scratch copy:

| | without | with |
|---|---|---|
| Jowett | 112 off their word, 1 without a tick | 1 off: 1314b40, until its move is declared |
| Ellis | 157 off their word | none off |

Ellis is a second translation, and `anchor_cuts` does not reach those yet; the trial ran him through the first translation's code. He also needs an `anchors:` line in the manifest.
The full site build has not been run.

## Faults in the English text, seen on the way (not mended)

Jowett: II.2 no stop after "military alliance"; II.5 "whom we most we most", no stop after "hostile to the other"; II.7 (1266b35) "there ought to be in be in having", the words before repeated and οὐδὲν ὄφελος lost; III.3 no stop before "Or shall we say";
III.12 "may be measured wealth and against freedom"; IV.8 no stop after "constitution"; VI.4 "in the in the previous discussion"; VI.7 (1321a20) "being lightly armed, they fight with advantage against cavalry and heavy" twice;
VII.17 (1336b1) "five" for "live"; VIII.1 no stop after "constitution"; VIII.3 "merry and The banqueters". Ellis: III.5 "there will no inconvenience"; II.8 "each . other"; VIII.5 a stray "13406" after "grief"; dashes printed as hyphens join two words in many places ("exercise-and").

## Files

`prep.py` (places and links), `packets.py`, `compare.py`, `third.py`, `cross.py`, `pattern.py`, `again.py`, `votes.py`, `blind.py`, `sample.py`, `second.py` (packets and checks), `settle.py` (result and checks; for Ellis with `--partial`), `trial.py`, `cards.py`, `page.py` (the page), the briefs
(`BRIEF.md`, `BRIEF-second.md`, `BRIEF-ellis.md` with the two slips added after his book 2, `THIRD.md`, `AGAIN.md`), and per translation `after-check.json` (hand decisions, each with its reason) and `data/` (all answers). The packets are remade by the scripts. `BRIEF.md` names R2 in R7, as R7.md does.
