# Is the right English beside a Greek hit? (2026-12-26)

The results page cut the English beside a Greek hit by the Bekker numbers. It now goes by the level-column pairs
(`shared/lib/level-window.ts`). This folder measures both against the full word matches of the word-hover track.

| 32,376 hits, seed 20261226, three lines of Greek | Right English shown | Median words from the middle |
|---|---|---|
| A, Bekker numbers alone (the new ones) | 94.0% (30,445) | 7 |
| B, level pairs, checked by the numbers | 98.5% (31,881) | 1.5 |
| A / B where the English is reordered (1,751) | 85.4% / 91.1% | 8.5 / 8.5 |
| A / B two or three lines past a number (12,888) | 93.5% / 98.8% | |
| A / B with one line of Greek | 89.7% / 97.5% | 7.5 / 1.5 |

- B gained 1,534 hits and lost 98. With last week's numbers, A was 83%.
- **The yardstick is C, the full matches,** so C scores 100% here by construction. They are not all checked. 44 hits
  were read by hand with the matches out of sight: the reading agreed on 86 of 88 passages. In the Organon, the
  Ethics and the Poetics the pairs come from the same runs as C; elsewhere they come from a separate Haiku run,
  and there B is 99.0% against A's 95.6% (17,934 hits).
- **C was not built.** Of B's 495 misses 247 are in the six works with no pairs (AthPol, MM, Plant, Prob, RhetAl,
  Spir); 158 of those are the Athenian Constitution, whose "lines" are whole sections, longer than the passage.
- Left out: Rackham's Ethics, words with no English in the matches, and four chapters at the Rhetoric's moved book starts.

## The other direction: the Greek beside an English hit

Built 26 Dec at John's word ("Build other direction"): `levelLine` in `level-window.ts` picks the line the Greek passage
is cut about. 17,088 English hits (`back.ts`), three lines of Greek:

| | Right Greek shown |
|---|---|
| Bekker numbers alone | 94.9% (16,216) |
| Level pairs, checked by the numbers | 98.5% (16,838) |

672 gained, 50 lost; the lines change for 4,119. 24 hits (48 passages) were read by hand with the matches out of sight, half of
them where the two differ: no disagreement. The row, its citation and its link stay the unit's, so the row table's counts
are untouched. Greek in the next column is not drawn: the passage stops at its own column's edge.

To run: unpack `data/` of releases `deploy/2026-11-23`, `-12-04`, `-12-06` and `-12-11` into folders `11-23`, `12-04`,
`12-06`, `12-11` (the texts the matches were made from), build the corpus, then `python3 -I yard.py <that folder>`
(writes `yard/` where it is run) and `run.sh`.
