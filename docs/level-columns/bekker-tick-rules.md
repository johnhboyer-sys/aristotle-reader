# Bekker tick placement in the English: the rules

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

**R3. A column's first line.** The tick goes as far into the English sentence as the line break falls in the
Greek sentence (the *sentence fraction*). Code: `audit/rules3/rules3.py` `frac_rule`.

**R4. Opening words moved later.** When the line's first linked English word comes after most of the line's other
English (method flag `first-after-bulk`), use the sentence fraction.

**R5. A short sentence ending pulled back.** When a line opens with at most four words
that close the previous sentence, and at least 8 words of the previous line's English still follow the R1 tick:
with one or two such words, the tick moves to the English of the next clause (the first Greek word after the
sentence end); with three or four, to the sentence fraction. Code: `rules-pilot/test5d.py` `place(c, "trail", 8, 4)`.

**R6. Clause start.** When the English clause holding the tick opens with words linked to the same Greek line, and
most of the linked words before the tick are that line's, the tick moves back to the clause start (at most 15
words). Code: `rules-pilot/test5.py` `r6`.

Order: R5 if it fires; else R3 (column's first line) or R4 (flag) with the fraction; else R1/R2, then R6.

## Evidence

Agreement within 2 words of John's tap:

| | Round 3 (68 cards) | Pilot (64 ticks, fresh chapters) | All 132 |
|---|---|---|---|
| Live ticks on the site | — | — | 37 |
| R1–R4 | 50 | 51 | 101 |
| R1–R4 + R6 | 51 | 53 | 104 (103 after the Cat-14b10 re-tap) |
| R1–R6 | | | 106; off by more than 5 words: 11 |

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
- Discussion of each card John explained: `HANDOFF-BEKKER-PLACEMENT.md` at the worktree root.
