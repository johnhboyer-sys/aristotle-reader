# The Bekker numbers of Wallace's De anima, Joachim's On Generation and Corruption and Webster's Meteorology: audit, 2026-12-23

Every number was placed by at least two readers working apart, by R1-R7 (`docs/level-columns/bekker-tick-rules.md` on `claude/level-space`), blind to
the present place and to the script's place. **All readers are one model family.** Nothing live was changed. The proposed places are in
`DA/`, `GC/` and `Mete/anchors-proposed.yaml`; `result.json` beside each has every number's place, rule, reason and readers.

## Result, against the site now

| | numbers | same word | 1-2 words | 3-5 | 6-11 | over 11 | moved over two | unsettled |
|---|---|---|---|---|---|---|---|---|
| De anima, Wallace | 489 | 69 | 64 | 86 | 100 | 170 | 356 (73%) | 4 |
| GC, Joachim | 383 | 202 | 41 | 42 | 51 | 47 | 140 (37%) | 2 |
| Meteorology, Webster | 814 | 418 | 108 | 91 | 84 | 113 | 288 (35%) | 1 |

- **The set is larger than the site's.** Wallace has no stored number at 65 column starts (their present place is where the build cuts the column, by
  estimate), and the Meteorology none at 363a25, 369b1 and 389a25. They were audited too.
- Column starts are worst: over two words out on 57 of 67 in Wallace, 41 of 50 in GC, 87 of 103 in the Meteorology.
- Unsettled: 416a25, 418b20, 427a25, 431b5; 317a1, 328b1; 356b1. The files hold the place marked A on the page.
- On 28 more the rules' word is plain but a reader thinks another is better. The files hold the rules' word.
- Both kinds are on John's page: https://claude.ai/artifact/Hpo8vnhkB5NynXQELc5W3t (35 cards, three questions on rules; answers in its db, `answers/`).

## End check

Fresh readers, 60 settled numbers at random each time, no options shown, no number drawn twice. *Apart* is over two words. At a column start a fresh reader's better word counts
as their word, as it does in the audit; counting the bare fraction instead gives the figure in brackets.

| | first check, as settled then | first check's sample, final places | second | third | all, final places |
|---|---|---|---|---|---|
| Wallace | 4 (6) of 60, 7% | 2 of 60 | 2 (4) of 60, 3% | | 4 of 120, 3.3% |
| GC | 3 (7) of 60, 5% | 2 of 59 | 4 (6) of 60, 7% | 0 (1) of 60 | 4 of 178, 2.2% |
| Meteorology | 3 (4) of 60, 5% | 1 of 60 | 2 (3) of 60, 3% | | 3 of 120, 2.5% |

What was reread between the checks:

1. **Numbers a third reader had decided were wrong far more often** (8 of 23 in the sample) than numbers the first two agreed on (2 of 157). All 241 got two more blind
   readers; three of five within two words carry a number.
2. The two misses among agreed numbers fell under R4 and R7, so all 168 of those got a third blind reader.
3. Where the readers still split and R7 was in play (56 numbers), a decider counted the words one by one (`R7-COUNT.md`, from the Metaphysics session).
   Where that count went against most readers (21), a second counted apart.
4. GC failed the second check, so its 292 numbers seen by two readers only got a third blind reading. It agreed on 288.

## The script (R1-R7 on the word links) overturned by over two words, by its own rule

| | R1 | R3 | R4 | R5 | R6 | R7 |
|---|---|---|---|---|---|---|
| Wallace | 27 of 296 | 18 of 66 | 6 of 27 | 1 of 12 | 8 of 35 | 9 of 53 |
| GC | 20 of 225 | 13 of 48 | 6 of 23 | 3 of 15 | 4 of 37 | 6 of 32 |
| Meteorology | 36 of 494 | 20 of 100 | 10 of 49 | 0 of 21 | 5 of 46 | 12 of 103 |

Greek sentences end here at a full stop, U+0387 or U+037E, also behind a closing bracket. `script1` in `result.json` is the script as its code runs, with a full stop only. The two part on
171 numbers, 78 by over two words. Counting every stop is nearer the settled places: within two words on 420 of 489, 328 of 380 and 730 of 813, against
407, 319 and 715.

## Patterns for John to rule on

- **R4, the fraction.** It fixed 43 numbers. On 11 the fraction falls in another line's English or inside a phrase, and a reader wants the place where the line's own English starts.
- **R5 with three or four closing words, the fraction.** 16 such lines. On 7 a reader found the fraction bad, on 5 of them preferring the next clause: 340a30, 359a5, 371a30, 377b30 and 406a5 (327a35 and
  380a25: the line's own first words). The Politics session found the same.
- **A line that opens a chapter** where the translator adds an opening: 338a20 and 342b25 went to the chapter's first word, 388a10 is split.
- **R3.** 45 of 220 column starts stand on the readers' word instead of the fraction's where both blind readers named the same better word (setting 3).

## Before these files can be used

- GC and Meteorology need `anchor_cuts: true` in their manifests for the column starts to take effect.
- **Wallace's column starts will not take effect yet.** He is a second translation, and `anchor_cuts` works only for the first (`build_english`; `build_overlay` ignores it).
- 389a24 and 389a25: Webster turns the two lines round, so by the rules the numbers would run backwards. They were set in order by hand (`Mete/later.json`). So was 419b5 (`DA/later.json`), which would
  share a word with 419b4.
- 346b15 is the last two words of its chapter ("that region."). They occur once in its column, where the build looks, but also in chapter 13.
- GC and the Meteorology print a plain hyphen for a dash, so a number can stand on the second part of a run ("touch-by"). The phrase then begins inside the run.
- 332a3 and 324b25 (GC) and 376b25 (Meteorology) are Greek lines the English leaves out. Their numbers stand where the text resumes.
- The build's own reader of column starts accepts all three files. **No build was run with them.**

## Checks

None missing or doubled; order never runs back; each in its chapter; each phrase found once (346b15 apart). The hashes of the book files matched the links' record at the start and the live site at the end.
The readers' tool logs show none opened a file outside its packet.

## Files

`prep.py` (places, links, both sentence counts), `packets.py`, `check.py`, `compare.py`, `third.py`, `reread.py`, `count.py`, `round3.py`, `sample.py` (packets), `settle.py` (result and checks), `rate.py` (end checks), `r5count.py`,
`page.py` (the page), `BRIEF.md`, `THIRD.md`, `R7-COUNT.md`, and each work's `answers/`. `result-first.json` is the result before the rereading.

## Five numbers moved after a second model's reading (2026-12-24)

A reader of another model and one more fresh reader reread the disputed numbers (`docs/english-sweep/bekker-second-model-check/moves/` on `claude/bekker-audit-pa-parva`). Each written count was
checked here against the Greek, and all five moves were agreed with: GC 317b15 (289 to 296) and 321a30 (1466 to 1472); Meteorology 341b35 (415 to 409), 379a10 (398 to 401) and 384b30 (65 to 69). They are in
`later.json`. None is on John's page. De anima 435b10 is held: it turns on whether words the translator supplies count, which John is being asked. The tables above were taken before this.
