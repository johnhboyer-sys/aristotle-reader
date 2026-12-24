# The Bekker numbers of the Nicomachean Ethics, Ostwald, Ross, Peters and Rackham: audit, 2026-12-24

**Rackham was done last and has his own section at the end.** The rest of the report is on the other three.

Every number of the three translations, 1,327 each, was placed by at least two readers working apart, by John's rules R1-R7, blind to the present place, the script's place
and his answers. The edition's printed numbers were not used. The first readers were all one model, so their agreement is weaker evidence than it looks; a second model
then read every disputed number, and John's own taps are the outside test. Nothing live has been changed: the four `anchors-*-proposed.yaml` files are proposals.

## Result

| Settled places against | same word | 1-2 words | 3-5 | 6-11 | over 11 | furthest |
|---|---|---|---|---|---|---|
| Ostwald, the live site (1,325) | 550 | 276 | 238 | 190 | 71 | 257 |
| Ostwald, the script, every stop | 989 | 152 | 104 | 68 | 10 | 39 |
| Ross, the live site (1,327) | 667 | 330 | 194 | 111 | 25 | 228 |
| Ross, the script, every stop | 1,026 | 172 | 82 | 39 | 7 | 18 |
| Peters, the live site (1,233) | 62 | 93 | 120 | 247 | 711 | 237 |
| Peters, the script, every stop | 993 | 163 | 111 | 51 | 9 | 16 |

- Unsettled: six in Ostwald (1105b1, 1109b10, 1112a20, 1148b1, 1153a10, 1172a15), none in Ross, one in Peters (1169a10). The files hold the word with more readings (1109b10 and 1169a10 have three each way).
- No English for the line: Ostwald 1108b10, 1132b10, 1143b10, 1160a20; Ross 1132b10. Each number stands at the gap, not on a translation of the line. In Peters, 1142a5 has no clear English, and
  1156b35's stands mostly at the end of his VIII.3, so its number opens VIII.4.
- The live site lacks 1137a35 and 1155a35 in Ostwald, and 94 numbers in Peters, whose live places are only estimates. All are placed.
- **Book VI opens wrong on the live site, in all three.** 1138b35-1139a15 stand 135 to 257 words late in Ostwald and Ross, 201 to 237 in Peters. See "What the site needs".

## The test on John's taps

He has ruled 24 lines in Ostwald (all book I), 23 in Ross and 23 in Peters. None was shown to a reader or used as an example for the translation it belongs to.

| Within two words of John | Ostwald, 24 | Ross, 23 | Peters, 23 |
|---|---|---|---|
| Reader a, reader b | 21, 20 | 20, 19 | 17, 18 |
| The second model, one reader | 20 | 21 | 19 |
| The script (full stop only; every stop) | 19; 20 | 19; 20 | 18; 19 |
| The live site | 5 | 12 | 1 |

**No reader is closer to John than another, and none beats the script.** Of his 70 lines reader a has 58, reader b 57, the second model 60, the script 59 (every stop). On six lines both models agree
with each other against him, by 3 to 7 words: 1100a30, 1102a30 in Ostwald; 1100b35 in Ross, and 1152b30 with one of our two readers; 1098a10, 1162b20 in Peters. More readers do not close that gap.
On some of these he keeps small words at the front of a phrase: `FRONT-WORDS.md` has the lines, a wording for the rule, and what it would move. His lines are not a random sample, so none of this is an
estimate for the whole.

His lines stand in the files as he ruled them.

## End check

Two checks per translation, 60 settled numbers each, no options shown: one by a fresh reader of the first model, one on other numbers by the second model. Apart by over two words:

| | Ostwald | Ross | Peters |
|---|---|---|---|
| Fresh reader, first model | 1 of 60 | 0 of 60 | **3 of 60 (5%)** |
| Second model | **6 of 60 (10%)** | **4 of 60 (6.7%)** | **5 of 60 (8.3%)** |

Four of the six are over the 4 percent. Those are the counts when the checks were read. **The pattern:** the misses gather on numbers that had been in dispute between our first readers.
In Ostwald and Ross the second model was apart on 2 of 98 numbers the first two readers had agreed on, and on 7 of 17 disputed ones.
So it reread every disputed number, blind (206, 141 and 182), and each reading was counted as one vote.

| | Ostwald | Ross | Peters |
|---|---|---|---|
| Disputed numbers it agreed on | 160 of 206 | 116 of 141 | 145 of 182 |
| The vote alone would move | 4 | 2 | 3 |
| Close: a tie, or ours ahead by one | 17 | 11 | 16 |
| Of these, R7 at issue: settled by the written count | 12 | 6 | 9 |
| **Moved in the end** | 2: 1148a25, 1170b30 | 1: 1119a25 | 1: 1180a30 |

- **R7 is settled by the count, not the vote**, as in the cross-check of the eight other translations: the words are counted as `R7-COUNT.md` says, and a tie leaves the number where it stands. `counts.json` has
  all 27 counts, 13 of them marked close, with what they turn on. I made the counts knowing every reading, so they are not blind. The count undid seven of the nine moves of the vote (1107b15, 1167a20, 1175b10, 1176a35; 1154a30; 1165a35, 1171a5).
- On the other rules a number moves only when the votes for another word outnumber its own. On a column start a reader who objects to R3's word votes for the better word only.
- `check-*.txt` lists the close ones with the votes. `result-*.json` keeps every reading (`votes`), the script's two places and the second model's verdict.
- **A last sample, on the final files:** 60 more numbers of each, none from the earlier checks, read by the second model. Apart by over two words: **Ostwald 3 (5%), Ross 0, Peters 6 (10%)**; 9 of 180 in all (5%).
  Ostwald 1095a1, 1107b20, 1113b10; Peters 1109a35, 1120b20, 1157a15, 1161b15, 1167b20, 1174b30. Six had been in dispute. On 1113b10 it moves the number although only two of the line's words would follow; on 1107b20 the
  count is a tie if "and" is δέ; on 1157a15 the count supports our word. 1161b15 was already close (R6), and 1120b20 can be argued. Nothing was changed after this sample. Peters is no better by this measure than before
  (5 of 60), Ostwald and Ross are (6 and 4 before); 60 numbers are too few to tell such rates apart.
- The other weak place is the column starts where both first readers left R3: the second model often keeps R3's word there. The setting says ours stands, so nothing was moved; R3 is John's question.

## How the readers agreed, and what was read again

| | Ostwald | Ross | Peters |
|---|---|---|---|
| Two readers on the same word; within two | 1,212; 1,272 | 1,245; 1,288 | 1,216; 1,284 |
| Sent to a deciding reader | 222 | 148 | 194 |
| R7 reread, with the count spelled out (`R7-COUNT.md`), by two more readers | 153 | 141 | 159 |
| Resting on fewer than three readings, so read again blind | 61 | 28 | 42 |
| of these, needed a fifth; moved over two words | 20; 16 | 7; 7 | 16; 12 |

`settle.py` lets three readings within two words carry a number, and calls it a split if another word has three as well.

## By rule: how often the script was overturned by over two words (every stop counted)

| | R1 | R3 | R4 | R5 | R6 | R7 |
|---|---|---|---|---|---|---|
| Ostwald | 64 of 808 | 49 of 173 | 15 of 51 | 4 of 24 | 15 of 97 | 35 of 170 |
| Ross | 48 of 879 | 33 of 173 | 3 of 27 | 1 of 9 | 12 of 77 | 31 of 161 |
| Peters | 58 of 830 | 44 of 172 | 12 of 35 | 1 of 18 | 18 of 105 | 38 of 167 |

- **R3.** Its word was left on 52 of 174 column starts in Ostwald, 36 in Ross and 44 in Peters. `r3-test/` shows that two agreeing objections are not a safe reason to leave it. `result-*.json` keeps
  both words (`readers` is R3's word, `i` the one chosen), so a ruling can be applied without reading again.
- **R4** goes wrong mostly when one small word comes late and the line really opens in its place, or when the line's own English runs unbroken from an earlier word.
- **R5 with three or four closing words.** It fixed the place, or a reader used it, on 11 lines. On 10 a reader preferred another word: mostly the next clause, sometimes the line's own closing word. John
  has eight taps on lines with three or four closing words where R5 did not apply: he stayed on the closing words each time.
- **R7.** Readers who count word by word and readers who read plainly come apart where the English repeats an earlier line's words to fill a gap in the Greek. The rule does not say whose those words are.

**Sentence ends.** The rule code sees only the full stop. The Greek of the Ethics has 2,054 full stops, 1,738 raised dots (U+0387) and 116 question marks (U+037E). Counting them all, also after a closing
bracket or quotation mark, moves the script on 131 numbers in Ostwald (53 by over two words) and 94 in Ross (33). Both places are in `result-*.json` (`script`, `script_every_stop`). The settled word is nearer
the every-stop place on 40 of 53 and 29 of 33, but the readers were told to count every stop, so that does not test the choice. On John's taps every stop gains one line in each translation.

## For John

One page, 23 cards: https://claude.ai/artifact/VJLksXtXFBocXzr2FRFhKN. The six open lines, then six questions about the rules with two or three cards each: repeated English (R7), three or four closing words (R5), opening
words that R7 passes over, first words that come late (R4), a sentence that opens with the translator's own words (R1), and a line whose first two words are turned round (R1). `cards.json` lists them.
The page covers Ostwald and Ross; Peters's one open line, 1169a10, is not on it.
Readers named a better word than the rule's on more lines than the page shows: 32 in Ostwald, 12 in Ross and 21 in Peters (`better` in `result-*.json`).

## What the site needs

- The files were tried in the build's text stage on `claude/ross-moved-lines` (`phrases.py --trial`): every phrase is found once, order never runs back, and all but four lines land in each of the three.
- **VI.2** has to open at 1139a17, not 1138b35. With `docs/english-sweep/en-vi2-start/` applied, all 1,327 land in all three. Without it 1139a1 stops the build and 1139a5, a10, a15 fall outside their column.
- Peters has no anchors file today. His entry in the manifest would need `anchors` and `anchor_cuts: true`; the code already reads both for him.
- 1116a15, 1135a15, 1144b1, 1157b5 and 1158a1 begin in one chapter and end in the next. The site gives the number to the later chapter, so it stands at that chapter's start, though the line begins a few words before.
- Eight of the edition's margin numbers are left inside Ostwald's sentences. Another session is taking them out. No phrase here contains one; for that reason 1155a35 stands one word late, on "and so forth".
- Where a number is a chapter's last word, one word cannot be a phrase found once, so the phrase begins one or two words earlier: Ostwald 1140b30; Ross 1108b10, 1140b30 (John's), 1146b5.

## Rackham

**His live numbers were mostly estimates and mostly wrong. All 1,327 are now placed by the same method, and the last samples found 3 of 120 more than two words out (2.5%).** John has no taps on him, so nothing from outside tests him.

**Before** (`measure.py`, `check-rackham-live.txt`). 351 live numbers are the Perseus page marks (174 column starts, 177 others, nearly all line 20); 899 are spaced out between them; 76 lines have none.

| Live number within two words of | printed marks | estimates | all |
|---|---|---|---|
| the script, every stop | 206 of 351 (59%) | 182 of 899 (20%) | 388 of 1,250 (31%) |
| the nearer of two blind readers, 30 of each at random | 22 of 30 | 7 of 30 | |

**After**

| Settled places against | same word | 1-2 words | 3-5 | 6-11 | over 11 | furthest |
|---|---|---|---|---|---|---|
| the live site (1,246) | 185 | 230 | 268 | 314 | 249 | 51 |
| the script, every stop (1,325) | 992 | 170 | 93 | 57 | 13 | 34 |

- Two readers on the same word 1,267, within two 1,300. To a deciding reader 184. R7 reread by two more 149; read a fourth time 40, a fifth 28.
- The second model read all 183 disputed numbers and agreed with our word on 149.
- **R7 by the written count:** 31 numbers, in `counts.json`, 24 of them marked close. They are the close ones of the vote and also those where the two R7 counters and the later readers came apart. As before, the counts are not blind.
- **What most of them turn on:** English that repeats the line before's to fill a gap in the Greek ("we deliberate", 1112b5; "is it of any use", 1143b30). The two counters took it as the earlier line's. I counted it for neither, as in the other
  translations. That is the R7 question on John's page; if he rules the other way, `counts.json` says where each of these numbers goes.
- Open: 1137b30, "standard, like the leaden" (503) or "can only be measured" (496). No English for the line: 1132b10.
- R3's word was left on 49 of 174 column starts; both words are kept.
- **Last samples, on the finished file:** the first model 1 of 60 apart (1140a10, already listed as close), the second model 2 of 60 (1137b5, 1177b15; on both it had given our word the first time).
- Every phrase is found once in the source, order never runs back, and all 1,327 land in the build's text stage with the VI.2 change; 1,323 without it. The build has no path yet that reads anchors for the Perseus text; the file is ready for it.

**A fault on the live site, only in Rackham.** Books V and VIII begin at line 3 of their column, and the place of chapter 1 is estimated from that. So the chapter opens about 26 words into his first sentence: "… in what sense Justice is the
observance | of a mean", "… it is one of the most | indispensable requirements of life". `prep.py` puts the words back in its own copy. The site still needs the fix: chapter 1 of a book starts at the book's first word.

## Checks

- `settle.py`: none missing or doubled, Bekker order, order never runs back, each in its chapter, each phrase found once. `verify_source.py`: the same against the source text.
- Links: every link lands on a real token and word. The texts have not changed since the links were made (the sources' history has nothing for them after 20 November). Ostwald I.3-5 were linked in `test-i3` to `test-i5`.
- Readers' files were checked: none opened its partner's answers. One reader of Ostwald VI looked at the first 600 characters of another reader's file for book I, for the format.
- Not done: a full build with the anchors in place, and a look at the numbers on the page. The trial is of the build's text stage. (The VI.2 change on its own has had a full build.)

## Faults in the briefs

- The first packets for Ostwald I counted sentences to full stops only. The same readers redid the lines whose word depends on the count.
- `BRIEF-ostwald.md` is what Ostwald's readers had. `BRIEF.md`, with R7's count spelled out, is what Ross's and Peters's readers and all deciding readers after that had.

## Files

`prep.py` (places, links, John's taps), `packets.py`, `check.py`, `compare.py`, `third.py`, `again.py`, `again3.py`, `lone.py`, `sample.py`, `second.py`, `taptest.py`, `measure.py` (packets and scores), `settle.py` (`result-*.json`), `phrases.py` (the anchors files), `counts.json` (close R7 numbers, counted), `fix-*.json` (places set by
hand, with the reason), `page.py` with `cards.json`, `r3-test/`. The readers' packets and answers are not here: they quote Ostwald at length.
