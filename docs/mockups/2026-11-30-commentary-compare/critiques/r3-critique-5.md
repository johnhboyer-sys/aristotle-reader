# Critique 5: round 2 against round 3, finalists A and B

All four pages were scored on one scale before NOTES.md or earlier critiques were read. Phone tests ran in Chromium with the `iPhone 13` (390×664) and `iPhone SE` (320×568) descriptors, using locator.tap(). Screenshots are in `rN/X/t5/`; full-page renders are `rN/X/c5-*.jpg`. Every page starts as if arriving from D on Philoponus 21,8 (`from=phil-1`).

## 1. Scores

| Page | Reading | Comparison | Functionality | UI craft | Phone (×2) | Scale and honesty | Buildability | Restraint | Total /90 |
|---|---|---|---|---|---|---|---|---|---|
| A2 | 7 | 7 | 7 | 7 | 5 (10) | 8 | 8 | 8 | **62** |
| A3 | 8 | 8 | 7 | 7 | 6 (12) | 7 | 7 | 7 | **63** |
| B2 | 7 | 7 | 8 | 6 | 6 (12) | 6 | 7 | 7 | **60** |
| B3 | 8 | 9 | 8 | 7 | 7 (14) | 9 | 7 | 8 | **70** |

## 2. Did round 3 improve?

**A: barely (62 to 63).**
Better: the phone has a "Read two at once" view with two chosen commentators, Aristotle's line pinned above, and line-by-line stepping. Before this, A could only compare two notes on a phone by scrolling between them. The desktop has a compact sticky strip that keeps Aristotle's lines and the lane names in view while you read. A note now says "You came from this note".
Worse: the two panes are each 199px tall on iPhone 13 and 153px on SE, so reading Philoponus 21,8 in full takes 11 pane scrolls (17 on SE). Pane cards drop the excerpt status. The back link always goes to Philoponus 21,8. In A2 it went to Philoponus on the passage you were reading. The 2px overflow at 320px is still there.

**B: clearly (60 to 70).**
Better: the phone opens straight on Philoponus and Simplicius side by side and in full. That takes 0 taps where B2 needed a scroll to the controls and 2 taps. Tapping a line now gives a plain "Who comments on 402a2" list that includes hidden Aquinas and reported readers. B2's false "No note on 402a4" for Philoponus is fixed: B3 says "Philoponus is still on 402a1–4, 22,17". Themistius's unchecked citation is flagged in every list. Alexander and the Attic exegetes take one line instead of two chart rows. Phone settings sit in one sheet. The sticky chip row no longer covers text.
Worse: on the phone the chart bars are inert spans 24px high, where B2's were tappable. At 1024px the sticky commentator headers now hide 43px under the sticky passage (22px in B2). On the phone the sticky chrome grew.

## 3. Round 3 pages

### A3

**Phone tasks (taps / scrolls)**

| Task | iPhone 13 | iPhone SE |
|---|---|---|
| 1. Philoponus and Simplicius on 402a1–4, both in full | Pair view: 1 tap, 16 scrolls (1 page, 11 upper pane, 4 lower pane). Stream: 2 taps, 9 scrolls, read one after the other. | Pair view: 1 tap, 26 scrolls (1, 17, 8). Stream: 2 taps, 12 scrolls. |
| 2. Who is on 402a2; who is silent on 402a5 | 3 taps, 2 scrolls. Correct: Themistius part, Philoponus 22,17, Simplicius 6,35, Aquinas hidden; Philoponus "No note listed" on a5. | 3 taps, 2 scrolls. Same result. |
| 3. Step to 402a4–7 and compare | 3 taps (open pair, step to a6, a7), then several pane scrolls per note. "No note listed on 402a5. The next note begins at 402a6" is clear. | Same taps. Panes show two lines of text. |
| 4. Back to the single view | 1 tap. Lands on Philoponus 21,8 (402a1), not on his note for 402a6. | 1 tap. Same. |

**Five most important defects**
1. The pair view's panes are keyholes: 199px each on iPhone 13 and 153px on SE, below a 109px pinned line. A 44-line note cannot be read in comfort there. (Pair view, both panes.)
2. Pair-view cards drop "Excerpt; the full note runs 44 lines in print", so excerpts read as whole notes. (Pane card meta line.)
3. The back link always reads "Philoponus 21,8" and returns to 402a1, even after you move to 402a4–7. (Header, right.)
4. At 320px the page is 322px wide. The header back button and the bottom passage bar touch or pass the right edge. (Header right edge, bottom bar.)
5. In the stream, Philoponus 21,8 and Simplicius 6,18 are 468px apart with Philoponus 22,17 between them. After tapping a line, the who-comments table is cut at the fold. The pair selects are 40px tall. (Phone stream; table under Aristotle; pane headers.)

**Mismatches with the data**
- Pair view: excerpt status missing, as above.
- "On 402a6: 25, 25" and "On 402a7: 26, 25": two Philoponus notes share the citation "In De an. 25", and nothing tells them apart. This is faithful to the data but ambiguous.
- Otherwise all 17 notes, lemmata, line counts, reports, quotes and the Aquinas lemma note are shown, in every passage.

**Three strengths**
- The phone lane map: tappable 80×44 labels on each note's first line, and a who-comments table that lists hidden Aquinas and lost Alexander.
- The desktop sticky strip keeps Aristotle's lines and the lane names in view while you read.
- Silence is stated precisely: "Paragraph runs on; no part matched", "No note listed", "Still running".

**Single change that would raise it most:** make the pair view one full-width scroll. Show the pinned line, then the first commentator's note, then the second's, with line stepping kept, instead of two split panes.

### B3

**Phone tasks (taps / scrolls)**

| Task | iPhone 13 | iPhone SE |
|---|---|---|
| 1. Philoponus and Simplicius on 402a1–4, both in full | 0 taps, 7 scrolls for 21,8 beside 6,18; 5 more for 22,17, 6,35 and 7,15. Columns are 172px. | 0 taps, 11 scrolls (6 more for the rest). Columns are 137px, about three Greek words a line. |
| 2. Who is on 402a2; who is silent on 402a5 | 3 taps, 1 scroll. The page jumps to an explicit list; Philoponus "No note listed" on a5. | 3 taps, 1 scroll. The a1–a4 buttons are 43px wide. |
| 3. Step to 402a4–7 and compare | 1 tap ("Show the whole passage"), 3 scrolls. States "Philoponus is still on 402a1–4, 22,17" beside Simplicius 7–8. | 1 tap, 5 scrolls. |
| 4. Back to the single view | 1 tap. Lands on Philoponus 25 (phil-3), his note for the passage you are on. | 1 tap. Same. |

**Five most important defects**
1. On the phone the sticky chrome is large: header 56, pair selectors 54, line head 66–90 and passage bar 64. That is 240px of 664 on iPhone 13 and 264px of 568 on SE, leaving about 300px for two narrow columns. (Top and bottom of the reading area.)
2. The phone chart bars are inert and 24px high. Tapping "a3–4 7,15" does nothing, and on SE labels are clipped ("a1 21,…", "a4–7 ↓" cut). (How each divides chart.)
3. At 1024px the column headers stick at 232px under a 275px sticky passage, so the commentator names vanish while you read. The offset is measured before the fonts load. (Under the Aristotle strip.)
4. The key says "dashed: lemma only", but the a4–7 bars carried to the next passage are dotted. They read as lemma-only. (Chart bars and key.)
5. Targets under 44px: the a1–a4 buttons are 43px wide on SE, and "Philoponus 21,8" and "Show" in the reported line are 42px tall. Chart commentator names are set at 11.5px. (Chart.)

**Mismatches with the data:** none in content. All 17 notes, lemmata, line counts, reports, quotes and the Aquinas lemma note are shown. The only inaccuracy is visual: the dashed and dotted key in defect 4.

**Three strengths**
- Coming from Philoponus, the phone opens on Philoponus beside Simplicius, chosen because his lemma starts on the same line, in full, with 0 taps.
- One tap on a line gives a plain who-comments list that covers hidden and reported readers.
- The back link returns to the same commentator at the passage you are reading, and its label says which note.

**Single change that would raise it most:** cut the phone's sticky chrome to one 44px row: pair selectors and current line together, with the header not sticky. This roughly doubles the reading height on SE.

## Desktop, Task 1

| Page | 1440 | 1024 |
|---|---|---|
| A3 | 0 clicks, about 2 scrolls. Three lanes at 456px each; Themistius takes a third of the width by default. | 0 clicks, about 4 scrolls. Columns are 317px. |
| B3 | 0 clicks, about 2 scrolls. Two columns at 654px each. | 0 clicks, about 3 scrolls. Columns are 458px; the names are hidden (defect 3). |

## 4. Choice

B should be the final design. It is the only finalist where a phone reader compares Philoponus and Simplicius without setup, and it states overlaps and silences accurately. From A it must take three things: the compact sticky Aristotle strip on desktop, in place of B's 173–215px passage; tappable 44px note labels in the phone chart; and the plain rule that the reading area is never squeezed by sticky controls.
