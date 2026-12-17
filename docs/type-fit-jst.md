# Type fit on John of St. Thomas: the current type against a five-page type

2026-12-17. Tome 1 of Reiser's edition. Page numbers are PDF pages of the tome 1 scan.

Question: how much does the check lose if its type is learned from five corrected pages instead of 74?

## Result

Each planted error stood alone on its line. Both types got the same 2,950 errors, on the same 1,026 lines (24 columns).

| Type | Wrong letter | Wrong accent or mark | Stop for comma | Wrong digit | False flags per column |
|---|---|---|---|---|---|
| Current (74 pages) | 1,017 of 1,024 | marks 124 of 124; accents 211 of 1,024 (see below) | 507 of 507 | 37 of 37 | 3.3 (79 in 24 columns) |
| 5-page | 1,010 of 1,024 | marks 124 of 124; accents 199 of 1,024 (see below) | 507 of 507 | 9 of 37 | 5.5 (132 in 24 columns) |

- **Letters, marks, and stops:** nearly level. Nine letters were caught only by the current type, two only by the 5-page type. Both also caught all 234 commas planted for stops.
- **Digits:** the 5-page type fails. It has no 0, 4, or 8, and fewer than five samples of every other digit but 1 and 3. The sample is small (37).
- **False flags:** the 5-page type raises two thirds more. 24 of its 132 come from one bad letter picture: its « carries part of a neighboring capital.
- **Accents: not a real test.** Reiser's Latin has almost none (8 accented letters in our text of tome 1), so neither type has an accented letter to compare with. Both gave the notice "never seen" at all 1,024 planted accents. The 211 and 199 are places where something else near the accent was flagged too.

Missed letters, current type: `u` read as `n` 4, `e` as `c` 3. 5-page type: `i` as `l` 4, `e` as `c` 3, `u` as `n` 2, and one each of `s` as `a`, `c` as `e`, `æ` as `œ`, and two of `f` as `t`.

### How it was counted

- Errors were planted only on lines where our text, kraken, and Opus agree to the letter, one error at a time. A line was used again for each kind of error it could hold.
- Wrong letters were look-alikes (`e`/`c`, `u`/`n`, `b`/`h`, `i`/`l`, `t`/`r`, and so on). Wrong marks were `;`/`:`, `«`/`„`, and `»`/`”`.
- Caught means a flag within 45 pixels (about two letters) that was not there when the same line was set without the error.
- A false flag is any flag on those agreed lines with nothing planted. Nobody has looked at each one. Nine of the current type's 79 are one italic word the program took for roman (*Fundamentum*, p. 658 R line 28). Over all lines, agreed or not, the figures are 5.5 and 7.5 a column; some of those flags are true differences.
- "Never seen" notices are not counted as flags or as catches.

## Pages

**Text.** No page was raw kraken output, and John has proofread no page from top to bottom. The text is ours: Vetera Novis with the corrections made so far. kraken gave only the rough place of each letter on its line.

**Current type: 74 pages.** Not corrected pages. It learned only from lines where our text, kraken, and Opus agree to the letter; on the first two groups that is 2,189 of 2,298 lines, 23 of them also ruled on by John.

- Ordinary letters, 24 pages, one column each: 62, 98, 131, 160, 192, 222, 262, 300, 331, 363, 397, 428, 455, 490, 520, 552, 588, 612, 645, 680, 716, 750, 780, 856.
- Rare capitals, digits, and marks, 25 pages, one column each: 74, 268, 269, 304, 319, 324, 371, 391, 444, 485, 519, 565, 580, 595, 620, 636, 639, 640, 679, 681, 688, 746, 786, 792, 827.
- The joined `œ` (35 lines), 25 more pages: 57, 60, 164, 267, 299, 312, 356, 374, 423, 447, 448, 464, 466, 501, 581, 582, 583, 592, 600, 673, 726, 828, 838, 869, 870. One of the lines is on p. 679.
- Italics and small capitals: the columns among these 74 pages that have them.

141 sorts from 35,568 letters.

**5-page type:** 82, 231, 370, 862, 869, both columns. Corrected here means that every line of the page is either agreed on by our text, kraken, and Opus, or passed by John. 32 pages of tome 1 meet that; these five were chosen because together they have the widest range of letters and marks. 497 of their 498 lines were used, 9 of the 498 John's. 104 sorts from 14,613 letters. Page 869 is also one of the current type's `œ` pages.

**Tested on:** 103, 115, 138, 161, 187, 337, 512, 569, 579, 647, 658, 695, both columns. Drawn by lot from 530 pages. Neither type learned from any of them, and no setting was tried on them.

## Sorts the 5-page type never saw

37 of the current type's 141:

- Roman: `0` `4` `8` `ffi` `B` `j` `Æ` `?` `—` and the note numbers `¹` `²` `³` `⁴` `⁵`
- Italic: `B C F M N O P S T U V b f h v x y æ` and `fi`
- Small capitals: `B H Q Æ`

Another 37 it saw fewer than five times, among them the digits 2, 5, 6, 7, and 9. (The current type has 14 such sorts.)

How they were handled: nothing was borrowed from the current type or drawn by hand. A sort never seen is left blank in the overlay, so its ink stands unmatched. A sort seen fewer than five times is drawn, but not trusted to judge. At both, the program says "never seen" instead of raising a flag. It said so 289 times on the agreed lines with nothing planted (12.0 a column), against 3 times for the current type (0.1 a column). Those notices fall on right letters as well as wrong ones, so they catch nothing: a reader must check each place.

## Scan and settings

**Scan:** color JPEGs in the PDF. Pages 6-289 are 1150 × 1811 pixels, marked 200 ppi; pages 292-882 are 1094 × 1639, marked 182 ppi. Of the pages here, 82, 103, 115, 138, 161, 187, and 231 are of the first kind, the rest of the second. Reiser's line pitch is about 30 pixels.

The defaults are those of `bonitz_pipeline/type_fit.py` in bonitz-text. Both types ran with the same settings.

| Setting | Default | Here |
|---|---|---|
| Strip depth, above and below the baseline | 46 and 34 rows | same, on the enlarged page |
| Enlargement of the page | none | 1.83 times, to bring Reiser's line pitch to Bonitz's 55 pixels |
| Samples a sort needs to be learned in the first pass | 6 | 20; rarer sorts are learned afterwards, the others held still |
| Another letter fits better (`SWAP`) | 6 | same |
| Share of the letter found in the ink (`HELD`) | .45 | same |
| Ink no letter explains (`LOOSE`) | 14 | same |
| Samples a sort needs to judge (`MIN_CHECK`) | 5 | same |

Checks added for Reiser, with no default: dots, which tell `in` from `m` and `ri` from `n` (`DOT` .5); letters closer than metal type can stand, which tells `oe` from `œ` (`TIGHT` 7 pixels); and worn letters, told by the room they leave (`ROOM` 7 pixels, `ALIEN` .1). Italics and small capitals are found from the ink and have sorts of their own.

The current type was learned at 11:24, before bold was added to the program. The 5-page type was learned after that, without bold. The test ran both through the program as it stood at about 13:00.

## Paths

The code is on git, on the branch `claude/jst-vetera-novis`. The fonts and results are not: they are in the `jst-vn` worktree on John's Mac.

- Code: `docs/jst/overlay/type_fit.py` (the method), `columns.py`, `learn.py`, `pick.py`, `measure.py`
- This comparison: `docs/jst/overlay/compare.py` (`pick`, `learn`, `test`)
- Overlay script: `docs/jst/overlay/page.py`
- Working files, which git ignores, in `sources/john-of-st-thomas-vetera-novis/scan/work/overlay/`:
  - current type: `type-now-1124.npz` (a locked copy; `type.npz` is now the later one with bold)
  - 5-page type: `compare/type-5.npz`, its letters in `compare/type-5-sheet.png`
  - pages and results: `compare/pages.json`, `compare/result.json`, `compare/test.txt`
