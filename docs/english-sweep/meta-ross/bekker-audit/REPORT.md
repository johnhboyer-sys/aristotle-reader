# The Bekker numbers of Ross's Metaphysics: audit, 2026-12-23

Every number was placed by two readers working apart, by R1-R7 (`docs/level-columns/bekker-tick-rules.md` on `claude/level-space`), blind to the
present place and the script's place. **All readers are one model family, so their agreement counts for less than that of independent people.**
Nothing live has changed. The proposal is `anchors-proposed.yaml`; `result.json` has every number with its place, rule, reason, readers and distances.

## Result

1,846 numbers: 1,837 of the site's 1,838, and nine lines (1, 5, 10 ...) that have no number on the site now: 996b1, 1008a30, 1019a35, 1022a1, 1029b1, 1029b10,
1041b20, 1041b25, 1041b30. Left out are 1063b35, whose Greek line is empty, so the site's number has nothing to mark, and 1070a20, which Ross moves up between
1070a10 and 1070a15, so that no place keeps the order (the site has none either).

| Proposed place against | same word | 1-2 words | 3-5 | 6-11 | over 11 | furthest |
|---|---|---|---|---|---|---|
| the site (1,830 with a place in the same chapter) | 809 | 315 | 273 | 222 | 211 | 100 (1008a35) |
| the script, every Greek stop (1,842) | 1,476 | 259 | 57 | 41 | 9 | 35 |
| the script, full stop only (1,842) | 1,359 | 326 | 92 | 55 | 10 | 35 |

- 706 numbers move by more than two words. Of the column starts, 201 of 221 do: on the site a column's first word is an even-spacing estimate.
- The first two readers were within two words of each other on 1,821 of 1,847 (1070a20 was read too). A third reader saw 139, 90 of them because the script stood elsewhere.
- **23 numbers are for John**: one where the readings split (1060a25), two unsettled (986b5, 995a30), 13 where the readers think another word than the rules' is better, and 7 column starts where one
  blind reader and the third agree on a better word than R3's. The file has the rules' word at the 22, and the word with most readings at 1060a25. The page adds two samples of the R5 pattern below, so it has 25 cards:
  https://claude.ai/artifact/KU2Gw9UgaGsAEUgs6YeWwu (answers in its db, `answers/`).

By book, moved over two words from the site: I 84 of 189, II 13 of 28, III 57 of 120, IV 55 of 155, V 81 of 219, VI 10 of 42, VII 76 of 206, VIII 24 of 65, IX 42 of 110,
X 39 of 118, XI 63 of 166, XII 40 of 114, XIII 80 of 189, XIV 42 of 109.

## End check

Fresh readers, no options shown, settled numbers at random.

1. 100 numbers: 93 on the same word, 96 within two, **4 apart (4%)**: 980a25, 996b10, 1012a25, 1022a10.
2. The last three share a cause. The line opens with a word that ends the last sentence, two or three words of the line before follow, and whether R7 moves the number turns on
   whether "the" or "to" is counted. So all 161 numbers with a count that close were read again by two fresh readers with the count spelled out (`R7-COUNT.md`: as the
   rule code counts, a tie stays). They agreed on 148; a third took 13.
3. 100 other numbers after that: 89 on the same word, 99 within two, **1 apart (1%)**: 1088b30, changed afterwards (`later.json`).

These readers had the counting rule too, so check 3 does not test the rule itself, only whether it is applied alike. The four of check 1 stand as they were.

## The numbers that rested on one deciding reader

The end checks drew few of these, and in the Meteorology audit such numbers were wrong far more often than those two readers agree on. There were 112. Twenty are on John's page and were
left. The other 92 got one more blind reading, and the 17 where it was over two words from the settled place got a second. A word with three readings within two words of it stands; where two
places both had three, it is a split.

- 75 of 92 were confirmed at once. Of the 17, nine kept their place (within a word), seven moved, and one is a split for John (1060a25).
- Moved: 987b30 (435 to 425), 993b10 (153 to 150), 995a20 (266 to 271), 1039b10 (309 to 297), 1046b30 (10 to 20), 1091b15 (400 to 409), 1091b25 (537 to 542). So the deciding reader alone was over two words out on 7 of 92, or 8%.
- Four of the nine stand by three readings to two, both new readers being against: 1034a10, 1038a10, 1082b30, 1089a25. They are the weakest places in the file that are not on the page.

The end check figures above were taken before this step.

## By rule: how often the script was overturned (over two words, script counting every stop)

| R1 | R3 | R4 | R5 | R6 | R7 | all |
|---|---|---|---|---|---|---|
| 53 of 1,267 | 9 of 222 | 11 of 57 | 1 of 23 | 10 of 118 | 23 of 155 | 107 of 1,842 |

- **R3**: all nine are places where both blind readers objected and agreed within two words, so their word stands, as John ordered: 982a1, 986a1, 999b1, 1003b1, 1005b1, 1021b1,
  1030b1, 1051b1, 1069a1. In none did both object and differ. Seven more had one objector and the third with it; they are on the page. R3 drew no objection from the blind readers on the other 208 of the 224 column starts.
- **R1** goes wrong mostly where R7 should have moved it (over a third of the 53). When **R7** is overturned, the number mostly goes back to the line's first words (they were not looked into one by one).

## Every stop or only the full stop

The two counts give the script a different word at 161 numbers. The settled word is nearer the every-stop word at 146, nearer the full-stop word at 14. The readers were
told to count every stop, so this is not independent evidence for that choice. `result.json` has both (`script`, `script_dot`). The count also sees a stop after a closing
quotation mark or bracket, which the shared code does not.

## Patterns John may want to rule on

1. **R5 with three or four closing words.** Eleven lines: 984b15, 986b10, 988a20, 989a15, 997b30, 1009b25, 1058a5, 1059a35, 1064a15, 1073a5, 1090b20. In all eleven the fraction falls
   inside the line before's English, three to seven words short of the next clause. No reader here objected. 986b10 and 1059a35 are on the page as samples.
2. **A line that opens a chapter.** Where Ross puts other words first, R1 leaves the chapter's first words before its first number: 993a11 (11 words), 1073a14 (18), 1086b14 (4), on the page; also
   1031a15, 1041a6 and 1045b27 (3 each), not on it. At 993a11 and 1086b14 all three readers wanted the chapter's first word; at 1073a14 two wanted word 11, "But we must not ignore".

## What the site cannot show yet

A trial build of the text stage, with this file and `anchor_cuts: true` in the manifest, put 1,842 of the 1,846 on the proposed word, with the English unchanged at 112,107 words. The other four
are in the lines Ross moves, 1029b3-12. Their English is at the end of VII.3, before 1029b1 at the start of VII.4, and the pipeline cannot open a column twice. The site now has 1029b3 and 1029b5 on the opening of VII.4,
which is wrong. This needs a change to the code, not to the anchors.

The chapters also part differently at 1069b3-7: the Greek file ends XII.1 at 1069b7, Ross opens XII.2 at 1069b3. The audit reads those lines with XII.2.

Two numbers mark a chapter that opens inside their line, 1061b17 and 1077b17. They stay at the chapter's first word, as on the site.

## Checks

- 1,846 numbers, none missing or doubled; none runs back in the order of the Greek; each in its chapter (`settle.py`).
- Every phrase is found once in the work but one: 1020b25 is the last word of its chapter, "purpose.", found once in its chapter. The trial build put it right.
- The word links' source hashes match the live book files (14 of 14).
- The page: 390 and 1200 px wide, no sideways scroll, picks kept over a reload in a stand-in database; a write to the live database was tried and removed.

## Method notes

- Ross's text writes many dashes as hyphens ("fevers-this is a matter"). The cutter takes such a pair as one word. `tok.py` parts them, so word numbers here are not the cutter's.
- 1,575 numbers rest on the first two readings, 147 on the second pair, 75 on a deciding reader and a blind reading that confirms it, 16 on three readings, nine on two R3 objections, one on the end check, 20 on a deciding reader alone (all on John's page), and three are open (986b5, 995a30, 1060a25). 

## Files

`tok.py`, `prep.py` (places and links), `packets.py`, `check.py`, `BRIEF.md` (blind readers), `compare.py`, `third.py`, `THIRD.md`, `again.py`, `again3.py`, `R7-COUNT.md` (close counts), `lone.py` (numbers that rested on one reader), `sample.py` (end checks), `settle.py`
(result and checks), `page.py`, `page-template.html`, `lookup.py` (John's page), `save.sh`, `data/` (all answers).
