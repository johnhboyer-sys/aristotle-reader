# The Bekker numbers of the Nicomachean Ethics, Ostwald and Ross: audit, 2026-12-24

Every number of both translations, 1,327 each, was placed by at least two readers working apart, by John's rules R1-R7, blind to the present place, the script's place
and his answers. The edition's printed numbers were not used. **All readers are one model family**, so agreement between them is weaker evidence than it looks; John's own
taps are the outside test. Nothing live has been changed: `anchors-ostwald-proposed.yaml` and `anchors-ross-proposed.yaml` are proposals.

## Result

| Settled places against | same word | 1-2 words | 3-5 | 6-11 | over 11 | furthest |
|---|---|---|---|---|---|---|
| Ostwald, the live site (1,319) | 549 | 276 | 236 | 188 | 70 | 257 |
| Ostwald, the script, every stop | 986 | 152 | 103 | 66 | 10 | 39 |
| Ross, the live site (1,327) | 666 | 330 | 195 | 111 | 25 | 228 |
| Ross, the script, every stop | 1,027 | 172 | 81 | 39 | 7 | 18 |

- Unsettled: six in Ostwald (1105b1, 1109b10, 1112a20, 1148b1, 1153a10, 1172a15), none in Ross. The files hold the word with more readings (1109b10 has three each way).
- No English for the line: Ostwald 1108b10, 1132b10, 1143b10, 1160a20; Ross 1132b10. Each number stands at the gap, not on a translation of the line.
- The live site lacks 1137a35 and 1155a35 in Ostwald. Both are placed.
- **Book VI opens wrong on the live site, in both.** 1138b35-1139a15 stand 135 to 257 words late. See "What the site needs".

## The test on John's taps

He has ruled 24 lines in Ostwald (all book I) and 23 in Ross. None was shown to a reader or used as an example for the translation it belongs to.

| Within two words of John | Ostwald, 24 | Ross, 23 |
|---|---|---|
| Reader a, reader b | 21, 20 | 20, 19 |
| Where the two readers agree | 21 of 24 | 18 of 20 |
| The script (full stop only; every stop) | 19; 20 | 19; 20 |
| The live site | 5 | 12 |

His lines stand in the files as he ruled them.

## End check

60 settled numbers at random per translation, a fresh reader, no options shown.

- Ostwald: same word 58, within two words 59, **1 apart (1.7%)**: 1128a1. This was taken before the extra readings below. The same answers against the final places: **2 apart (3.3%)**, 1128a1 and 1140a10.
- Ross, against the final places: same word 59 and within two words 60, **none apart**. On one of them, 1181a1, the fresh reader gave R3's word and named ours as the better.

Both are under the 4 percent that would have called for a wider reread.

## How the readers agreed, and what was read again

| | Ostwald | Ross |
|---|---|---|
| Two readers on the same word; within two | 1,212; 1,272 | 1,245; 1,288 |
| Sent to a deciding reader | 222 | 148 |
| R7 reread, with the count spelled out (`R7-COUNT.md`), by two more readers | 153 | 141 |
| Resting on fewer than three readings, so read again blind | 61 | 28 |
| of these, the fourth reading agreed; needed a fifth; moved over two words | 41; 20; 16 | 21; 7; 7 |

`settle.py` lets three readings within two words carry a number, and calls it a split if another word has three as well.

## By rule: how often the script was overturned by over two words (every stop counted)

| | R1 | R3 | R4 | R5 | R6 | R7 |
|---|---|---|---|---|---|---|
| Ostwald | 65 of 808 | 49 of 173 | 15 of 51 | 4 of 24 | 15 of 97 | 34 of 170 |
| Ross | 48 of 879 | 33 of 173 | 3 of 27 | 1 of 9 | 11 of 77 | 31 of 161 |

- **R3.** Its word was left on 52 of 174 column starts in Ostwald and 36 of 174 in Ross. `r3-test/` shows that two agreeing objections are not a safe reason to leave it. `result-*.json` keeps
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
Readers named a better word than the rule's on more lines than the page shows: 32 in Ostwald and 12 in Ross (`better` in `result-*.json`).

## What the site needs

- The files were tried in the build's text stage on `claude/ross-moved-lines` (`phrases.py --trial`): every phrase is found once, order never runs back, and all but four lines land.
- **VI.2.** Our Greek opens the chapter at 1138b35; both translators open it at 1139a16-17. With it as it is, 1139a1 stops the build and 1139a5, a10, a15 fall outside their column. With the chapter opened at 1139a16
  (tried in memory, not committed), all 1,327 land in both. That break is also why the live site is so far out there. It would go in the manifest's `chapters` (`skip` and `extra`), and touches every translation of the work.
- 1116a15, 1135a15, 1144b1, 1157b5 and 1158a1 begin in one chapter and end in the next. The site gives the number to the later chapter, so it stands at that chapter's start, though the line begins a few words before.
- Eight of the edition's margin numbers are left inside Ostwald's sentences. Another session is taking them out. No phrase here contains one; for that reason 1155a35 stands one word late, on "and so forth".
- Where a number is a chapter's last word, one word cannot be a phrase found once, so the phrase begins one or two words earlier: Ostwald 1140b30; Ross 1108b10, 1140b30 (John's), 1146b5.

## Checks

- `settle.py`: none missing or doubled, Bekker order, order never runs back, each in its chapter, each phrase found once. `verify_source.py`: the same against the source text.
- Links: every link lands on a real token and word. The texts have not changed since the links were made (the sources' history has nothing for them after 20 November). Ostwald I.3-5 were linked in `test-i3` to `test-i5`.
- Readers' files were checked: none opened its partner's answers. One reader of Ostwald VI looked at the first 600 characters of another reader's file for book I, for the format.
- Not done: a full build, and a look at the numbers on the page.

## Faults in the briefs

- The first packets for Ostwald I counted sentences to full stops only. The same readers redid the lines whose word depends on the count.
- `BRIEF-ostwald.md` is what Ostwald's readers had. `BRIEF.md`, with R7's count spelled out, is what Ross's readers and all deciding readers after that had.

## Files

`prep.py` (places, links, John's taps), `packets.py`, `check.py`, `compare.py`, `third.py`, `again.py`, `again3.py`, `lone.py`, `sample.py` (packets and scores), `settle.py` (`result-*.json`), `phrases.py` (the anchors files), `fix-*.json` (places set by
hand, with the reason), `page.py` with `cards.json`, `r3-test/`. The readers' packets and answers are not here: they quote Ostwald at length.
