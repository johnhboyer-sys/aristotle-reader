# Critique 6: finalists A and B, rounds 2 and 3

Tested in Playwright (Chromium) with `devices['iPhone 13']` (390×664) and `devices['iPhone SE']` (320×568), with taps by `locator.tap()`, then at 1440 and 1024. Every step was screenshotted into `rN/X/t6/` (the iPhone SE runs are in `t6/se/`). `shoot.js` output is in `rN/X/c6-*.jpg`. A "swipe" means one scroll of about 80% of the screen. All four pages were scored on one scale. I formed my view before reading NOTES.md or earlier critiques, so these scores do not follow critique-4's scale.

## 1. Scores

| Page | Reading | Comparison | Functionality | UI craft | Phone ×2 | Scale and honesty | Buildability | Restraint | Total /90 |
|---|---|---|---|---|---|---|---|---|---|
| A2 | 7 | 7 | 7 | 7 | 12 | 8 | 8 | 8 | **64** |
| A3 | 7 | 8 | 8 | 7 | 16 | 8 | 7 | 7 | **68** |
| B2 | 7 | 7 | 7 | 6 | 12 | 8 | 8 | 7 | **62** |
| B3 | 7 | 9 | 8 | 7 | 14 | 8 | 8 | 8 | **69** |

## 2. Round 2 to round 3

**A: improved.** The phone now has "Read two at once". It shows two full-width panes, one above the other, under Aristotle's line, and the ‹ › buttons step line by line. Each pane jumps to that commentator's note on the current line. In A2, Themistius and Simplicius 6,18 sat 2,300px apart in the stream, with Philoponus between them. Other gains:
- Settings now survive a fresh open as well as a reload; A2 forgot them on a fresh open without the hash.
- The Alexander link is now 44×44 (it was 26px wide).
- The note the reader came from is marked.
- The back link always names that note.

Two additions cost something:
- The desktop "peek" strip doubles the lane names when it meets the lane headers.
- The heavy black "Read two at once" block sits in a quiet page.

**B: mixed, with a net gain.** The phone chart went from 44px bars stacked about 900px deep to a compact grid on 24px rows. It now sits in the first screen on every passage, with a row of line buttons ("Who comments on a1 a2 a3 a4") that open a plain list. This is the fastest "who comments here" of the four. Settings are now one panel, and the lost reader is listed there. Two-column notes now say "Themistius is still on 402a1–4".

The loss is reading. Phone opens in "Two side by side" with notes in full. Two 172px columns hold Greek, then English, at about 22 characters a line. Philoponus 21,8 runs 3,194px (6 swipes) beside a Simplicius column that ends 1,700px earlier, which leaves half the screen blank. Other losses:
- Phone bars are no longer tappable.
- Notes in the default view have no close control.
- "Open all" and "By commentator" are gone. Nobody will miss "Open all".

## 3. Round 3 pages

### A3

**Task results (iPhone 13)**
- **(a)** Works. Options, English, In full, Done, then one swipe to "Read two at once", then pick Themistius in the upper select: 6 taps. The panes are about 200px high each, about 4 lines of text, and 153px on iPhone SE. For Greek and English: Options, Both, Done is 3 more taps. Stepping a1 to a3 is 2 taps and shows the right notes (a3: Simplicius 7,15 and 6,35).
- **(b)** About 4 swipes to Philoponus 21,8, then 1 tap on "Read the whole excerpt". After the tap, the note's head sits 290–360px above the screen, so the reader lands mid-Greek. It takes 3 swipes to the end. "Show less" puts the note's head just under the header, which is close to where the reader was. Desktop shows notes in full by default. (Phil-1 has the most text we hold. Phil-2 runs longer in print, 46 lines.)
- **(c)** Sticks after reload (hash) and after a fresh open (localStorage). Aquinas's lemma "Bonorum et honorabilium notitiam opinantes …" is tied by the range 402a1–4 in the card meta and by "The lemma is Moerbeke's Latin of 402a1–4". It also appears as a bar from a1 to a4 in the map. Honest. No Moerbeke text is invented.
- **(d)** "Alexander (lost): Reported here in Philoponus 21,8" is in the "Who comments on" list, 1 swipe down. The list carries it on every passage ("Reported on 402a1 in…"). Tapping 21,8 opens the note at its head, but the report line is about 1,900px lower: 3 more swipes.
- **(e)** On each passage the first screen shows Aristotle and only the heading of "Who comments on". It takes 1 swipe to see the list and the map ("How each divides"). The map is clear: "No note", "¶ to a22", ↓ and ↑ markers.

**Five most important remaining defects**
1. "Read the whole excerpt" drops the reader 290–360px past the note's head, below the fold and mid-paragraph (stream cards, phone; also in A2).
2. The pair-view panes are too short to read in: 199px each on iPhone 13, 153px on iPhone SE (lower half of the screen in "Read two at once"). The selects are 40px high.
3. The map needs a swipe on every passage. The first screen is all Aristotle plus a Greek/Both/English control (top third of the phone page).
4. The Alexander link opens Philoponus 21,8 at the top, not at the report, which is about 1,900px down (coverage list, then the note).
5. At 320px the header back button overflows by 2px, giving sideways scroll (header, right). At 1440 the peek strip repeats "THEMISTIUS" and "SIMPLICIUS" over the lane headers (top band while scrolling notes).

**Mismatches with the data:** none found. Ranges, print-line counts (44, 46, 17), lemma-only notes, the Themistius parts (a1–4, a4–7, a10–13, no part on a8–9), "pp. 1–2" and "pp. 7–8" with "line numbers to be checked", and the AI and draft translation labels all match `commentary.json`.

**Three strengths**
1. A line-locked pair view gives each commentator full width, with Aristotle's line pinned above.
2. The "Who comments on [line]" list names hidden commentators and the lost reader on every line.
3. Settings and the open pair survive reload and a fresh open. The back link names the note you came from.

**Most valuable change:** put the map, or the "Who comments" list, in the first phone screen, and make the pair panes taller by moving Aristotle's line into one compact row.

### B3

**Task results (iPhone 13)**
- **(a)** Works. Settings, English, Done, 2 swipes, pick Themistius in the left select: 4 taps. Reading needs about 5 swipes. The notes start side by side at a1. Simplicius 6,35 and 7,15 then run full width with "Themistius is still on 402a1–4". For Greek and English: 3 more taps. The Themistius column is then 2,016px long in a 172px column (137px on iPhone SE).
- **(b)** 2 swipes to Philoponus 21,8. It is already in full, in the left column, 3,194px long, which takes 6 swipes to the end. The right column is blank for the last 1,700px. There is nothing to open or close in the default view. With "First lines" set, "Show the whole excerpt" moves the note's head off screen in the same way as A.
- **(c)** Sticks after reload and after a fresh open. Aquinas does not appear in the default two-column view until he is chosen in a select or "By line" is tapped. There he is tied by "402a1–4" and "Moerbeke's Latin of 402a1–4", and by a bar from a1 to a4 in the chart.
- **(d)** On passage 1, "Reported in Philoponus 21,8: Alexander of Aphrodisias (commentary lost)" sits under the chart. The link is 104×42 and lands exactly on the Reports block. From passages 2–4 the only route is Settings, then scroll to "Alexander of Aphrodisias, fl. c. 200. Commentary lost. Reported in Philoponus 21,8, on 402a1": 2 taps and 1 scroll.
- **(e)** Best of the four. The chart starts at y=344 and is in the first screen on every passage with no swipe. A line button gives a plain list per commentator. Lemma-only, ↑, ↓ and "none listed" are visible at a glance.

**Five most important remaining defects**
1. The default phone reading is two 172px columns with Greek and English stacked, about 22 characters a line, and long blank half-screens beside the longer note (reading area under the pair selects).
2. Only Philoponus and Simplicius are in the pair by default. Aquinas, once added, and Themistius need a select change. "By line" is the only way to see all chosen commentators (mode switch above the selects).
3. Chart text on the phone is small: commentator names 11.5px uppercase, bar labels 12–12.5px. The dotted ↑/↓ bars and dashed lemma-only bars are hard to tell apart (span chart).
4. The back link's label changes with the passage ("Philoponus 25", "Philoponus 28") and stops naming the note the reader came from (header, right).
5. Alexander is only findable on passage 1, outside Settings. The "Reported in" link (42px) and "Show" (41×42) are under 44px (line under the chart).

**Mismatches with the data:** the chart shortens the unchecked citations to "¶ 1–2 (Heinze)" and "7–8". These read like a paragraph count or "page 7, line 8". The data has pages 1–2 and 7–8 with line numbers unchecked, and the note meta says so, but the chart does not. The key says "dashed: lemma only", but the cross-passage bars are dotted in the same grey. Nothing is invented.

**Three strengths**
1. The span chart with a line ruler, in the first phone screen on every passage, answers "who comments here and how they divide it" faster than anything else tested.
2. The one-line census of lines is plain: "Who comments on 402a3" lists each commentator, hidden ones with "Show", and "No note listed".
3. Explicit silence in the reading view: "Themistius is still on 402a1–4", "none listed", "Paragraph runs on; no part matched".

**Most valuable change:** on the phone, read two commentators one above the other at full width, grouped by the line they begin on, as "By line" already does for all. Make that, or A's line-stepped pair, the default. Drop the two narrow columns.

## 4. Which finalist becomes the final design

**B should become the final design.** Its structure is plainer: passage, then chart, then notes, with Settings in one place. The chart puts "who comments on these lines" in the first phone screen, which matters most for a reader stepping through a text on a phone. A is the better phone reader, so B must take A's reading features.

What B must take from A:
1. **A's line-stepped "two at once" for the phone**, in place of B's two narrow columns. Each commentator gets full width, one above the other, under Aristotle's line, with ‹ › to step lines. Make the panes taller than A's, for example by keeping Aristotle's line to one row. Show all chosen commentators in "By line"; Aquinas should not need a select change.
2. **A's "Who comments on [line]" list, carried on every passage**, including the lost reader ("Reported on 402a1 in Philoponus 21,8"), so Alexander is findable without opening Settings.
3. **A's back link**, which always names the note the reader came from, plus the "You came from this note" mark B already has.
4. **A's citation form for unchecked pages**: "pp. 1–2" and "pp. 7–8", in the chart as well as the note meta.

B must also fix these, whichever finalist is chosen:
- Keep the note's head in view when it is opened, and return to it on close. Both finalists lose it on open.
- Give 44px to every link, including "Reported in…" and "Show".
- Use distinct marks for lemma-only and cross-passage bars.
- Allow no sideways scroll at 320px.
