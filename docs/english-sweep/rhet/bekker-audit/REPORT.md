# The Bekker numbers of the Rhetoric, Roberts and Freese: audit, 2026-12-23

All 1,026 numbers that have a Greek line were placed by hand in both translations, by R1-R7 (`docs/level-columns/bekker-tick-rules.md` on
`claude/level-space`), by at least two readers working apart, blind to the present place and to the script's. **All readers but one are one model family**; the second model that read the disputed
numbers (below) is a smaller one from the same maker.
The result is `ross/anchors-proposed.yaml` (Roberts) and `english/anchors-proposed.yaml` (Freese). Nothing reads these files; the live numbers are untouched.

## Result

Distance in words between the proposed place and:

| | same word | 1-2 | 3-5 | 6-11 | over 11 | furthest | not comparable |
|---|---|---|---|---|---|---|---|
| Roberts, the live site | 38 | 58 | 89 | 176 | 650 | 432 | 15 |
| Freese, the live site | 136 | 164 | 185 | 264 | 257 | 80 | 20 |
| Roberts, the script | 756 | 145 | 56 | 45 | 9 | 25 | 15 |
| Freese, the script | 781 | 133 | 57 | 34 | 4 | 26 | 17 |

- Roberts: 915 of 1,011 move by more than two words from the live site; the median move is 18. All his live numbers are estimates.
- Freese: 706 of 1,006 move by more than two; the median is 6. Of his 260 numbers that the Perseus file marks itself, 164 stand within two words of the
  proposed place.
- "Not comparable" to the live site: the live number stands in another chapter, or is not on the site. To the script: the line has no word links.
- 30 numbers are for John (19 Roberts, 11 Freese): https://claude.ai/artifact/KS6AYgvhXPTMJA2PoqgkgQ (answers in its db, `answers/`). Until he answers, the file has the rules' word on
  27 of them, and on the three splits the place shown as A.

## How each number was settled

| | Roberts | Freese |
|---|---|---|
| two blind readers within two words, no objection, script not elsewhere | 865 | 894 |
| a deciding reader, then a fourth blind reader within two words | 96 | 67 |
| five readings, three of them within two words | 7 | 16 |
| R7's words counted one by one, after two more readings | 8 | 5 |
| most of seven readings | - | 1 |
| column start where two blind readers object to R3's word and agree on a better one | 31 | 32 |
| for John: the rules' word is plain, a better one is proposed | 17 | 10 |
| for John: the readings split | 2 | 1 |

Four numbers settled by two readers were challenged in the end checks and read once more (`disputed/`): 1400a25, 1361b20 and 1404a20 stand, three to one. 1359b15 in Roberts is two
against two, so it is John's (`ross/fixes.json`).

## The end checks, and the reread between them

A fresh reader took 60 settled numbers at random, with no options shown. Rates are for places more than two words apart.

| | first check | second check, 60 other numbers |
|---|---|---|
| Roberts | 1 of 60 (1.7%) | 2 of 60 (3.3%) |
| Freese | **6 of 60 (10%)** | 3 of 60 (5%) |

- The first check showed where the doubt sits. Numbers a third reader had decided missed 6 of 21 in the two samples; numbers two blind readers
  agreed on missed 1 of 99. So all 211 of the first kind were read again blind, and the 33 where that reader differed a fifth time. Seven moved by more than two
  words in Roberts and eight in Freese (`before-reread/` has the earlier results).
- Freese was still over the 4% limit, so his disputed numbers had two more blind readings (next section). **A third check, 60 other numbers: 1 of 60 apart (1.7%).** The one, 1377a30, was a plain
  R7 count and has been moved since. Roberts has had no new check since his eight moved.
- On a column start whose word the readers had replaced, a fresh reader who gives R3's word and objects with ours counts as agreeing: 1396b1 in Freese's first
  check, 1360a1 and 1376b1 in Roberts's second, 1389b1 and 1397b1 in Freese's second.

## The disputed numbers, read by a second model and a fresh reader

- **Roberts** (108 numbers, read in `docs/english-sweep/bekker-second-model-check/` on `claude/bekker-audit-pa-parva`): eight move, all on the R7 count, each count checked here: 1357a10, 1373a35, 1374a20, 1382b30, 1388a35, 1396a25,
  1396b25, 1418b10. 1360b30 and 1377a25 are held: they turn on whether words the translator supplies count, which is John's question.
- **Freese** (89 numbers, `second.py`): both new readings on the settled word on 56, one of them on 23, neither on 10. Of the ten, five move: 1365b35, 1371a35, 1376a20 and 1415b10 by the count, 1381b30 by four readings to three.
  Three stay (1397b15, 1418a25, 1419b15). Two turn on R4, so both words are only recorded (1356a35, 1419b30: `english/second-notes.json`). 1377a30 moved after the third check.
- A tie in the count leaves the number on the line's own words. None of the fourteen is on John's page. His Roberts card 1376a20 puts the same question as Freese's 1376a20, which moved.

## Do the files work in the site?

Tried on `claude/ross-moved-lines` (74e417d4) with `claude/rhetoric-book-starts` (0387f3c), merged in a scratch copy and not pushed (`landed.py`).

- **Roberts: all 1,026 numbers land on the proposed word**, none doubled, the text unchanged, preflight passes. `manifests/Rhet.yaml` needs two lines under `english.secondary`: `anchors: "rhet-roberts/anchors.yaml"` and
  `anchor_cuts: true`. One test must change with it: `test_the_check_sees_the_old_boundaries_lose_freese` builds the old book boundaries on purpose, and the file refuses them (1377b1). The other 81 tests run pass.
- **Freese: no code reads an anchors file for him.** His text comes from the Perseus page marks (`stage1_english.py`), and that path takes no anchors. By the archive route (a trial manifest, `model: perseus_tei`) all 1,026
  land too, but it drops his 639 notes and 903 paragraph breaks. So he needs a small change in `stage1_english.py` first.

## By rule: how often the script was overturned (over two words)

| | R1 | R3 | R4 | R5 | R6 | R7 |
|---|---|---|---|---|---|---|
| Roberts | 43 of 631 | 27 of 130 | 8 of 35 | 1 of 16 | 6 of 87 | 25 of 112 |
| Freese | 34 of 666 | 27 of 131 | 9 of 30 | 0 of 11 | 8 of 80 | 17 of 91 |

- **R5 with three or four closing words gives a poor place every time.** Ten lines: Roberts 1372a5, 1380a35, 1384a15, 1389b15, 1415a25, 1419a25; Freese 1357b10,
  1372a5, 1399b10, 1415a25. The sentence fraction lands in the English of the line before on all ten. The readers want the start of the next sentence, or on 1372a5 the
  line's own first words. The Politics audit found the same. The file has the rule's word.
- **R4 draws the same objection on four lines, in both translations**: 1360b10, 1373b20, 1376b5, 1405a5. R4 fixed 30 places in all. The better word is not of one kind, so
  no change of rule is offered.
- **R3**: 63 of 266 column starts carry a word the readers preferred. On 1398b1 in Freese only one blind reader objected, so it is John's.
- **R1 against the start of the sentence**, Roberts 1362a15, 1386b25, 1393a20: the Greek line opens a sentence, the English sentence opens with a later line's words. R1 skips
  them; the readers would not.

## What ends a Greek sentence

`result.json` has the script's place both ways: `script` counts `.`, the raised dot (U+0387) and the question mark (U+037E), also after a closing bracket or quotation mark;
`script_full_stops` counts full stops only, as the shared code does. The two differ on 96 numbers in Roberts (44 by over two words) and 92 in Freese (37). Where they
differ, counting every stop is nearer the settled place on 84 and further on 12 in Roberts, nearer on 77 and further on 13 in Freese. The readers
themselves counted every stop, so this favours it and is no proof.

## Faults on the live site

- **Books II and III began a page late in the Greek**: 1378a16 and 1404a6 for 1377b16 and 1403b6. In Freese, 609 words of English were missing. Fixed on
  `claude/rhetoric-book-starts`, not merged. Fifteen numbers in each translation can be used only with that fix: 1377b20, 1377b25, 1377b30, 1378a1, 1378a5, 1378a10, 1378a15, 1403b10,
  1403b15, 1403b20, 1403b25, 1403b30, 1403b35, 1404a1, 1404a5. The texts here are word for word those of that build (`fixed_build.py`).
- **1377b15 and 1403b5 have no Greek line** (the numbering goes from 12 to 16 and from 3 to 6). The live site shows them. No place is proposed.
- **Freese divides two chapters elsewhere than the Greek.** The English of 1365b20 opens his I.8, and that of 1382a20 closes his II.4. The proposed places are there, one
  chapter from the Greek line's own.

## Checks

- 1,026 numbers in each, none missing or double; order never runs back; each in the chapter that has its English; every phrase found once in the translation (`settle.py`).
- In the corrected build, 83 of Roberts's numbers and 62 of Freese's fall on a word the site files under the neighbouring column. 55 and 62 of these are a column's first line.
  Whoever builds from these files should place them by the phrase in the whole chapter, not in one column's piece.

## Not done

Not on the site, and not looked at in the reader. The rules, the shared code and the live anchors are unchanged.

## Files

`prep.py` (places, links, sentence counts), `packets.py`, `check.py`, `BRIEF.md` (blind readers), `compare.py`, `third.py`, `THIRD.md` (deciding reader), `reread.py`,
`settle.py` (result and checks), `sample.py` (end checks), `fixed_build.py`, `second.py`, `BRIEF2.md`, `landed.py`, `cards.py`, `page.py`, `page-template.html`, `lookup.py` (John's page). In `ross/` and `english/`:
`result.json` (every number: place, rule, reason, readers, distances), `answers/` (a, b blind; c deciding; e, g reread; d end checks; p, q the last two readings), `fixes.json`, `second-notes.json`.
Roberts I went out before stops after a bracket or quotation mark were counted. The count changed on 14 of its numbers, none a column start, and the one that used it was read again.
