# The Bekker numbers of the Generation of Animals (Platt) and the History of Animals (Thompson): audit, 2026-12-24

Every number was placed by at least two readers working apart, by R1-R7 (`docs/level-columns/bekker-tick-rules.md` on `claude/level-space`), blind to the present place and to the script's
place. No printed edition was used. **All readers are one model family, so their agreement counts for less than that of independent people.** The transcripts of all 110 readers were
checked: each opened only its own packets, the briefs and its own answers.

Nothing live has changed. The proposals are `GA/anchors-proposed.yaml` and `HA/anchors-proposed.yaml`; `result.json` beside each has every number with its place, rule, reason, readings and distances.

## Result

| | Generation of Animals | History of Animals |
|---|---|---|
| Numbers | 1,222 | 2,294 |
| Read by two blind readers | 1,212 | 2,248 |
| The rest mark a chapter that opens inside their line; they stay on its first word | 10 | 46 |
| First two readings within two words of each other | 1,187 (98%) | 2,186 (97%) |
| Sent to a deciding reader | 145 | 252 |
| Unsettled | 1 (757b25) | 1 (628a1) |
| Faults in the set (missing, doubled, out of order, phrase not found once) | 0 | 0 |

**Against the live site** (settled numbers that have a live place)

| | compared | same word | 1-2 words | 3-5 | 6-11 | over 11 | furthest |
|---|---|---|---|---|---|---|---|
| Generation of Animals | 1,192 | 589 | 199 | 147 | 98 | 159 | 444 |
| its column starts | 143 | 11 | 6 | 8 | 22 | 96 | 146 |
| History of Animals | 2,233 | 1,197 | 323 | 249 | 221 | 243 | 101 |
| its column starts | 290 | 17 | 25 | 29 | 62 | 157 | 101 |

404 numbers of the Generation and 713 of the History move by more than two words.

**Since then the disputed numbers have been read again by both models** (`../bekker-dispute-check-2/`): 8 of the Generation's and 10 of the History's moved, and the files and the table above have them. The tables below are from before. In a fresh sample after that, the second model was apart on 2 of 60 in the Generation (both column starts) and 1 of 60 in the History.

**Against the script** (R1-R7 on the word links, every Greek stop ending a sentence): Generation, 1,201 compared; the script is overturned by over two words as below. `script_full_stop_only` in `result.json` has the
other count.

| Script overturned, by its rule | R1 | R3 | R4 | R5 | R6 | R7 |
|---|---|---|---|---|---|---|
| Generation of Animals | 45 of 761 | 41 of 144 | 9 of 54 | 1 of 14 | 7 of 79 | 22 of 148 |
| History of Animals | 82 of 1462 | 60 of 290 | 14 of 48 | 3 of 36 | 17 of 151 | 44 of 255 |

## End checks

A fresh reader, no options shown, settled numbers at random, scored on the day.

| Check | Numbers | Same word | Over two words apart |
|---|---|---|---|
| Generation 1 | 60 | 59 | 0 |
| Generation 2, after the close R7 numbers were reread | 60 | 52 | **4 (6.7%)**: 747b30, 748a30, 757a30, 765b10 |
| Generation 3, after the close R6 numbers were reread | 60 | 54 | **3 (5.0%)**: 744a25, 751b1, 757b25 |
| History 1 | 100 | 90 | 4 (4.0%): 513b25, 515a20, 535a20, 577b1 |
| Generation, **a different model** | 60 | 51 | 1 (1.7%): 747a1 |
| History, **a different model** | 60 | 50 | 3 (5.0%): 489b35, 495a1, 582a25 |

- Over the three checks of the Generation, 7 of 180 are apart (3.9%), but the last two were over the 4 percent line. Say so when it is used.
- The different model's four are three to five words out: two are column starts where it doubts R3's word, one is a close R7 count, one is the last word of a sentence (582a25).
- Of the eleven in the first four checks, ten are numbers that had already gone to a third reading or a reread; only 751b1 rested on the first two readings alone. So the plain numbers hold, and the close ones stay close however often they are read.
- What was done about it: the numbers where R7 turns on a few words were read again by two fresh readers with the count spelled out (178 in the Generation; 57 in the History, in books 1 to 3, whose readers had
  not had that count). So were those where R6 does (24 and 50). After check 2, the R6 reread changed next to nothing. No further pattern was found. 757b25 was made unsettled after check 3. The others stand; 765b10 and 577b1
  have the readers' other word noted.
- A number with fewer than three readings within two words of its place got one more blind reading, and a fifth where that disagreed. This moved 7 numbers in the Generation and 10 in the History.

## R3 at column starts

R3 stood as the starting point. In 40 column starts of the Generation and 61 of the History both blind readers turned its word down and agreed within two words on another; that word stands. Where only one doubted it and the deciding reader agreed, the file keeps
R3's word and the number is on John's page. `R3.md` has the two words side by side for all of them. Of the overruled ones, 80 of 106 land within two words of R1's place, the line's own first words.

## Patterns John may want to rule on (all on the page)

1. **R5 with three or four closing words.** 23 lines. On 14 the readers say the fraction falls in the line before's English and the next clause is better. The file has the rule's word.
2. **R4.** On 12 of 50 lines the fraction gives a word in another line's English, and the readers would have the first of the line's words that stand together. The file has the rule's word.
3. **A line that opens a chapter.** On ten lines the rules name a later word than the chapter's first. The file has the rule's word.
4. **R3**, as above.

Page: https://claude.ai/artifact/UX7GoJUtZMMrprzURzUAHG (answers in its db, `answers/`; the four rule questions save as `rule-R5`, `rule-R4`, `rule-open`, `rule-R3`). 88 cards: 4 questions, 28 single numbers, and the 56
lines behind the questions, which he can skip.

## Chapter seams

32 numbers stand where the Greek chapter and the English chapter part at different places, or where a line runs from one chapter into the next. They were read again with both chapters shown (`seams.py`).
- A 1, 5, 10 number goes with its words, on whichever side they are.
- A number that is there only to mark a chapter's opening stays on the chapter's first word. `TEXT-FAULTS.md` lists where its own English is.
- HA 590b20: Thompson moves the line's first words below the next number, so it stands on the line's next words, to keep the order.

## A trial build

`trial_build.py` runs the text stage with the proposed anchors and `anchor_cuts: true`, in memory. The English comes out unchanged, word for word (68,388 and 128,553 words). With the
pipeline on main, 3,507 of the 3,511 proposed anchors stand on the proposed word; the other four (716a1, 722a1, 755b1, 511b1) are column starts whose English closes the chapter before, where that pipeline cannot begin a
column. **With the pipeline on `claude/ross-moved-lines` (05e40ff) all 3,511 stand on the proposed word.** The site also keeps estimated numbers at 719b35 and 726b25, which Platt leaves untranslated, and at 535a25 and 610a35, which are not in the Greek text.

**What applying these files needs:**

- The pipeline of `claude/ross-moved-lines`, and `anchor_cuts: true` in each manifest.
- The `moved_lines` entry in `GA/moved-lines.yaml` and `HA/moved-lines.yaml`, copied into the manifest: 755b1 stands in column 755a, and 511b1 in column 511a.
- The two entries already in the anchors files that only begin a column and show no number: 755b2 at “A proof that these fish also are oviparous” and 511b2 at “In sanguineous animals the homogeneous” (`cut: true`, `number: false`). The pipeline on main does not know `number: false`.

## Left out of the anchors

719b35 and 726b25 (Platt leaves the bracketed Greek out), and 752a9, 595b4 and 596b19, chapter openings that share their word with the next number.

## Every stop or only the full stop

The two counts give the script a different word at 89 numbers of the Generation and 163 of the History. The settled word is nearer the every-stop word at 78 and 139, nearer the full-stop word at 10 and 23. The readers were told to
count every stop, so this is no independent evidence. The count here also sees a stop after a closing bracket, quotation mark, dagger or the asterisks of a gap; the first packets did not, and the numbers that touched were read again where the count was used.

## Faults met in the English

`TEXT-FAULTS.md`. None has been changed.

## The text used

The word links' source hashes match the live book files (GA 5 of 5, HA 9 of 9). The History has nine books here: Book X is left out, and Thompson's numbering is the Greek's.

## Files

`prep.py` (places and links), `packets.py`, `BRIEF.md`, `compare.py`, `third.py`, `THIRD.md`, `again.py`, `clauses.py`, `again3.py` (close R7 and R6), `seams.py`, `sample.py` (end checks and extra readings), `settle.py` (result and checks), `r3.py`,
`trial_build.py`, `page.py`, `page-template.html`, `lookup.py` (the page), `TASK*.md` (what each reader was told), `GA/data`, `HA/data`, `seams/` (all answers).
