# Critique 3: rounds 1 and 2 on one scale

Method. Each page was shot with `shoot.js` (c3-desktop, c3-mid, c3-phone in each folder) and driven on an iPhone 13 profile with Playwright, tapping with `locator.tap()`. Step shots are in `rN/X/t3/` (`p-…` phone, `d-…` desktop at 1440). Note text, lemmata, line counts and Themistius parts were checked against `data/commentary.json` by script; spans, citations and silences were checked by eye on all four passages. Scores were set before any NOTES.md or earlier critique was read.

## 1. Scores

| Page | Reading | Comparison | Functionality | UI craft | Phone (x2) | Scale and honesty | Buildability | Restraint | Total /90 |
|---|---|---|---|---|---|---|---|---|---|
| A1 | 6 | 7 | 7 | 5 | 5 (10) | 7 | 7 | 7 | **56** |
| A2 | 7 | 8 | 8 | 7 | 7 (14) | 8 | 7 | 8 | **67** |
| B1 | 8 | 8 | 7 | 7 | 7 (14) | 8 | 8 | 7 | **67** |
| B2 | 8 | 9 | 9 | 7 | 8 (16) | 8 | 7 | 6 | **70** |
| C1 | 7 | 8 | 7 | 6 | 6 (12) | 8 | 7 | 6 | **61** |
| C2 | 7 | 8 | 8 | 6 | 7 (14) | 7 | 7 | 8 | **65** |

No page scrolls sideways at 1440, 1024 or 390. No script errors on any page.

## 2. Did round 2 improve on round 1?

**A, lanes: yes (56 to 67).**
Better: the phone strip of commentator chips that ran off the right edge (Aquinas unreachable without a sideways swipe) is gone; a "Who comments on 402a…" table now answers the line question in one tap on phone and desktop, including hidden Aquinas and lost Alexander; desktop opens with notes in full in three columns; Aristotle has its own Greek, Both, English control on the phone; silences are worded honestly ("No note listed", "Paragraph runs on; no part matched").
Worse: the phone lane map now carries one-word lemmata that wrap and make rows uneven; tapping a line leaves the yellow highlight on the previously selected note, so two marks sit on the text at once; the back button relabels itself after every note you open.

**B, folds: yes, by a small margin (67 to 70).**
Better: line chips (a1 to a4) give "Notes on 402a2" with each commentator's covering note in one tap; the phone has a real two-up "Side by side" with the Aristotle line pinned above the columns; chart bars now carry the citation and a short lemma; carried notes are marked "↑ 402a1–4" with "Read it here" and "Go to passage 1"; empty cells say "no note".
Worse: the phone now stacks about fifteen controls between the chart and the first note (Open all, Close all, four chips, per-row Open and Close, a three-way Show notes, a two-way Length, two pickers); the phone defaults to first lines; the narrow side-by-side columns leave long blank stretches, hyphenate the English and clip the breathing on initial capitals.

**C, synopsis: mixed (61 to 65).**
Better: grey fills replace the solid yellow blocks; the whole passage shows by default instead of only 402a1; a census list ("Notes on 402a1–4, the whole passage") and a short legend sit under the grid; "you came from this note" marks the starting note; Themistius's parts are labelled "Part 1, on 402a1–4".
Worse: notes now open as first lines, so the phone compare task went from about 3 taps to 8; the second column still defaults to Themistius; at 1440, passage 402a7–10 squeezes the Simplicius column to about 120px; phone grid cells are too narrow for their labels.

## 3. Round 2 pages in detail

Task, phone: compare Philoponus and Simplicius on 402a1–4 reading every note in full; find who comments on 402a2; go to 402a4–7; set commentaries to Greek and English; go back to the single-commentary view. Then the compare task again at 1440.

### A2, lanes

**Task results**
- Phone compare: 5 taps (one "Read the whole excerpt" per note), or 3 by Options › In full › Done. Works. Notes are stacked one under another by starting line (Philoponus 21,8, Philoponus 22,17, Simplicius 6,18, 6,35, 7,15), so reading Simplicius against Philoponus 21,8 means scrolling past about four screens of Philoponus.
- Who comments on 402a2: 1 tap on the line. The table lists Themistius (part on 402a1–4), Philoponus 22,17, Simplicius 6,35 and hidden Aquinas. Correct. The table sits partly under the bottom bar and needs a scroll.
- To 402a4–7: 1 tap ("a4–7 ›"). Works.
- Greek and English: already the default (Both). Checked it works: Options › English › Both › Done, 4 taps.
- Back: 1 tap. Goes to `d-solo.html#phil-3` labelled "Philoponus 25" (first Philoponus note of the current passage). After opening Simplicius 7,15 it had become "Simplicius (?) 7,15".
- Phone total for the task: 6 to 8 taps. No failures.
- 1440 compare: 0 clicks. Three columns, notes in full, lane map aligned with Aristotle's lines.

**Five most important defects**
1. Phone, notes stream: no way to set two commentators side by side; comparison is by scrolling a single column of long notes.
2. Phone, Aristotle block: after tapping 402a2 the red underline marks the tapped line while the yellow highlight still marks lines 3 and 4 from the last opened note (`p-a2-11-line-a2.jpg`).
3. Phone, "How each divides" lane map: lemmata cut to one word (μᾶλλον, δι’, δοκεῖ), rows of uneven height (402a6 is twice the height of 402a5), column names scroll out of view, so bars stop reading as line spans (`p-a2-14-p2-s1.jpg`).
4. Header, back button: its label and target follow the last note opened, not the note you came from; nothing says it changed.
5. Phone, small targets and text: "21,8" in the who table is 26px wide; several meta lines are 11.5px.

**Data mismatches**: none in note text, lemmata, line counts or Themistius parts. Short citations "pp. 1–2" and "pp. 7–8" are derived from "1,—2,—" and "7,—8,—" and are flagged "line numbers to be checked", which is honest.

**Three strengths**
- The per-line "Who comments on" table, with hidden and lost readers listed and no extra screen.
- Desktop at 1440 is the calmest of the six: lanes beside the text, three full columns below, nothing to open.
- The most careful wording about what the data lacks ("No note listed that begins in 402a7–10", "Paragraph runs on; no part matched").

**Single change that would raise it most**: a phone mode that sets two chosen commentators in two columns aligned by Bekker line, with the current Aristotle line pinned above them.

### B2, folds

**Task results**
- Phone compare: 2 taps (Side by side, In full). The pair defaults to Philoponus and Simplicius because the reader came from Philoponus. Works. The Aristotle line stays pinned above the columns as you scroll.
- Who comments on 402a2: 1 tap on the "a2" chip. "Notes on 402a2" lists Themistius 1–2 (Heinze) on 402a1–4 (part 1), Philoponus 22,17 on 402a1–4, Simplicius 6,35 on 402a2–3, Aquinas (not shown) n. 3–6 with Show. Correct.
- To 402a4–7: 1 tap. Works.
- Greek and English: already the default. Checked Options › Notes English › Both › Done, 4 taps.
- Back: 1 tap, to `d-solo.html#phil-1` ("‹ Philoponus 21,8"); on passage 2 it becomes "Philoponus 25".
- Phone total: 5 taps. No failures. (Tapping the Greek of a line in By line mode also narrows; the chips are the reliable route.)
- 1440 compare: 0 clicks. Philoponus and Simplicius open side by side in full; Themistius and Aquinas stay folded.

**Five most important defects**
1. Phone, Side by side: columns about 170px wide leave half the screen blank for long stretches (Simplicius empty while Philoponus 21,8 runs on), the English hyphenates ("hon-ourable", "ei-ther"), and the rough breathing on initial capitals is clipped (Ἡ ὅλη shows as Η ὅλη) (`p-b2x-03-sbs-2.jpg`, `p-b2-10-a2.jpg`).
2. Phone, between chart and notes: about fifteen controls before the first note. Three ways to show notes plus a separate Length toggle plus Open all and per-row Open are more than the task needs.
3. Phone defaults: By line and First lines. The pair comparison, which is what the page is for, is two taps away; the line chips scroll away once you are reading.
4. Chart, passages 3 and 4: Simplicius cells read "no note" on 402a8 to 402a13. The data simply holds no Simplicius notes after 402a7; the page states a silence the data does not establish.
5. 1024px, Aristotle band: the margin number "402a1" sits at the page edge, about 2px in; on phone the Aquinas "Show" link is 33px wide and the borderless "Options" reads as plain text beside a boxed back button.

**Data mismatches**
- "no note" for Simplicius on 402a8–13 (see defect 4).
- Philoponus 26 (402a7–8, lemma-only) does not appear in the 402a4–7 chart although it begins on 402a7; B divides by sentence, while A and C show it as running on. Defensible, but inconsistent across the three.
- Text, lemmata, line counts, citations: none.

**Three strengths**
- The span chart shows at a glance how each commentator divides the lines, which notes are carried in from earlier, and where a commentator has nothing.
- The only phone design where two commentaries can be read against each other with the Aristotle line in view.
- The line chips with their census answer "who comments on this line" in one tap, hidden Aquinas included.

**Single change that would raise it most**: cut the phone control stack to the pair pickers and a single Line or Pair switch, open the pair in full by default, and keep the line chips pinned while reading.

### C2, synopsis

**Task results**
- Phone compare: 8 taps (Two side by side; second picker from Themistius to Simplicius, counted as 2 on iOS; five "Show the whole excerpt"). Works. No Aristotle line is pinned in this mode, so you lose which Bekker line you are reading against.
- Who comments on 402a2: 1 tap on the line. "Notes on 402a2" lists Themistius 402a1–22, Philoponus 402a1–4, Simplicius 402a2–3, Aquinas (hidden). Correct. The state is kept in the URL.
- To 402a4–7: 1 tap. Works.
- Greek and English: already the default (Options holds Aristotle and Commentaries toggles).
- Back: 1 tap, to `d-solo.html#phil-3` ("Philoponus 25") on passage 2.
- Phone total: 11 taps. No failures.
- 1440 compare: 0 clicks at passage 1. Three columns in full, census at left.

**Five most important defects**
1. 1440, passage 402a7–10: when Philoponus needs two sub-columns, the Simplicius column collapses to about 120px; its heading and the note column below wrap word by word (`d-dP3-01-p3.jpg`).
2. Phone, Two side by side: second column defaults to Themistius; notes open as first lines; no pinned Aristotle line; long blank stretches in the shorter column.
3. Phone grid: cells too narrow for their labels ("a6–7 25" wraps over three lines; "7–8" cut at the top of the Simplicius column on 402a4–7) (`p-c2c-04-p2-grid.jpg`).
4. Census under the grid: "Notes on 402a4–7, the whole passage" omits Philoponus 22,17 and Simplicius 7,15, which cover 402a4 and are drawn in the grid with ↑.
5. Note cards on phone: "English: AI translation" is printed above the Greek, before the text it labels; the first-lines clamp clips initial breathings (Ἡ shows as Η).

**Data mismatches**
- Census for passages after the first leaves out notes carried in from earlier lines (defect 4).
- "Simplicius (?) no note" and "No note on 402a10–13" on passages 3 and 4: the data has no Simplicius notes after 402a7, which is not the same as Simplicius being silent.
- Text, lemmata, line counts, citations: none.

**Three strengths**
- The grid with a census list beside it gives the most compact answer to "who is on these lines, and with what span".
- Restrained colour: grey fills, the commentator colour only as a rule on the box edge.
- Small honest touches: "you came from this note", "Part 1, on 402a1–4", "lines not yet checked".

**Single change that would raise it most**: hold every commentator column to a minimum reading width (stack Philoponus's overlapping notes in one column instead of splitting it), and on the phone open the Philoponus and Simplicius pair in full.

## 4. Ranking of the round 2 pages

1. **B2 (70)**, 2. **A2 (67)**, 3. **C2 (65)**.

B2 is the only page where two commentaries can be read side by side on a phone with Aristotle's line in view, and its span chart shows each commentator's division of the lines most plainly. A2 is the calmest and most careful on desktop but compares only by scrolling on the phone, and C2 is held back by the column collapse at 402a7–10 and an 11-tap phone compare.

## 5. If one design is to be finished

Finish **B, folds**. It is the only direction that already meets the phone test for comparing two commentators.

It must take:
- From A: the "Who comments on 402a…" table as the answer to a line tap, set beside Aristotle on desktop; A's wording for gaps in the data ("No note listed", "Paragraph runs on; no part matched") in place of B's bare "no note"; the back button keeping the note the reader came from.
- From C: the short census list under the chart ("Notes on 402a1–4: Philoponus 402a1, 402a1–4 …"), including carried-in notes; "you came from this note" on the starting note; "Part 1, on 402a1–4" for Themistius's paragraph.

It must fix, without adding anything new:
- Phone: one switch between Line and Pair; the pair opens in full for the commentator you came from and the next lemma commentator; drop "By commentator" and the separate Length toggle; keep the line chips pinned.
- Phone pair columns: no hyphenation; no clipping of breathings; when one column runs on, start the next line's notes after the longer of the two so the blank half-screen does not repeat note after note.
- 1024: move the Bekker margin number inside the page edge. Phone: make "Show" and "Options" full 44px targets.
