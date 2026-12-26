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
- **The other direction** (`back.ts`, 17,088 English hits, not built): the Greek word is in the three lines shown
  94.9% of the time, and would be 98.5% by the pairs.

To run: unpack `data/` of releases `deploy/2026-11-23`, `-12-04`, `-12-06` and `-12-11` into folders `11-23`, `12-04`,
`12-06`, `12-11` (the texts the matches were made from), build the corpus, then `python3 -I yard.py <that folder>`
(writes `yard/` where it is run) and `run.sh`.
