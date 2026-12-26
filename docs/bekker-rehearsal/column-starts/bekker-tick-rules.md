# Bekker tick placement in the English: the rules

> A corrected copy, 2026-12-24, of `docs/level-columns/bekker-tick-rules.md` on `claude/level-space`, which this branch can't push to. It differs in
> R3, R4, the order of the rules, and one line of the evidence.

Where a Bekker line number goes in an English translation. Ruled by John by tap; the record is in the files named below.

Scope so far: translations with Opus (or Opus + Codex) word links: Cat and Int Edghill, APr Jenkinson, APo Mure,
Top and SE Owen, NE Peters, Ross and Ostwald, Poetics Butcher. Works with only Haiku links (natural philosophy,
Metaphysics, Politics) are not covered: the links are too sparse for these rules (see `haiku-pilot/`).

Every rule names the English word that gets the tick.

**R1. Line start.** The tick goes where the Greek line starts in the English: the earliest English word linked to
the line's first linked Greek words (postpositives skipped), stepping back over up to three short function words
("with", "the", "for") that open the phrase. Code: `audit/linestart/ls.py` `place_line`, round 1.

**R2. No spillover skip.** When a line opens by finishing the previous sentence or clause, the tick stays on those
opening words; it does not skip ahead to the new sentence. (R5 is the one exception.)

**R3. Withdrawn, 2026-12-24.** It put the number of a column's first line at the sentence fraction. Asked "Shall I drop the special rule for
column starts and treat them like every other line?", John answered: "Yeah column starts are just like any other bekker line." A column's first line
follows R1, R2 and R4 to R7, as any other line does. (Shown fifteen column starts blind, he chose the readers' word on 12, the fraction on 2, another on 1.)

**R4. Opening words moved later.** *Provisional.* When the line's first linked English word comes after most of the line's other
English (method flag `first-after-bulk`), put the number at the line's own first words. If that would leave much of the English on the wrong
side of the number, go by the percentage: the number goes as far into the English sentence as the line break falls in the Greek sentence
(`audit/rules3/rules3.py` `frac_rule`).
John, 2026-12-24, asked about that wording: "Basically yes." He added: "Best we have so far that is."
*Much*, until something better: at least 0.64 as many words on the wrong side as the line has words of its own; from 0.30 to 0.64 a person reads it.
On the wrong side are earlier lines' words after the number and this line's own before it (`docs/bekker-rehearsal/r4/`).

**R5. A short sentence ending pulled back.** When a line opens with at most four words
that close the previous sentence, and at least 8 words of the previous line's English still follow the R1 tick:
with one or two such words, the tick moves to the English of the next clause (the first Greek word after the
sentence end); with three or four, to the sentence fraction. Code: `rules-pilot/test5d.py` `place(c, "trail", 8, 4)`.

**R6. Clause start.** When the English clause holding the tick opens with words linked to the same Greek line, and
most of the linked words before the tick are that line's, the tick moves back to the clause start (at most 15
words). Code: `rules-pilot/test5.py` `r6`.

**R7. After the earlier line's English.** When the words after an R1 or R6 tick are mostly English of earlier
lines, up to the sentence end or a later line's English, the tick goes just after the last of them, so long as at
least three of the line's own words follow in that sentence. Adopted 2026-12-21 (`apply/r7/taps.json`: 25 after,
6 first word, 1 both). Code: `apply/rules.py` `r7`.

Order: R5 if it fires; else R4 (flag); else R1/R2, then R6, then R7.

## Evidence

Agreement within 2 words of John's tap (measured with R3 still in force):

| | Round 3 (68 cards) | Pilot (64 ticks, fresh chapters) | All 132 |
|---|---|---|---|
| Live ticks on the site | — | — | 37 |
| R1–R4 | 50 | 51 | 101 |
| R1–R4 + R6 | 51 | 53 | 104 (103 after the Cat-14b10 re-tap) |
| R1–R6 | | | 106; off by more than 5 words: 11 |
| R1–R7, with John's R7 rulings | | | 113 (100 under R1–R6 on the same answers); 80 spot-check taps: 67 (58) |

Round 3 cards were chosen where methods disagreed, so they are harder than a random line. The pilot is ten whole
chapters, one per translation, with no round-3 card. R5's limits (8 words, four words) were fitted to these 132
ticks. Most remaining misses are in the Ethics (Peters, Ross, Ostwald).

## Record

- Round 3 rulings (86 cards): `taylor-page-3/db-snapshot.json`, `rulings-2026-12-*.json`; key `answer-key.json`;
  cards `index.v4.html`; scorer `score.py`.
- R1–R4 rulings (all adopted 2026-12-15): `audit/rules3/page/rulings-2026-12-15.json`; page builder `page/build.py`.
- Pilot rulings (64 ticks): `rules-pilot/db-snapshot.json`, `rulings-2026-12-15{a,b,c,d}.json` (d: Cat-14b10
  re-tapped "Such," → "Yet"); cards `index.full.html`; key `key.json`; builder `build.py`.
- R5 (revised) and R6 adopted by tap 2026-12-15: `rules-pilot/rules2-rulings-2026-12-15.json`; page `rules2.html`, builder `page2.py`.
- Tests: `audit/rules3/rules3.py` (round 3), `rules-pilot/test5.py`, `test5b.py`, `test5c.py`, `test5d.py`.
- R7: `apply/r7/` (page, key, taps), `apply/r7why/` (notes), `apply/test7.py` (scores). Spot-check of R1–R6:
  `apply/spotcheck/` (80 taps); critique `apply/critique/`; R7 spot-check `apply/r7check/`.
- Process, with screenshots: `bekker-placement-process.md`.
- Discussion of each card John explained: `HANDOFF-BEKKER-PLACEMENT.md` at the worktree root.
