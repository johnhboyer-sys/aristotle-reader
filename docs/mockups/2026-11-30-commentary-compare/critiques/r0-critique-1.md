# Round 0, critique 1

Pixel positions are at 1440px (half the 2x render).

## Scores

| | Reading | Comparison | Function | UI craft | Phone | Scale and honesty | Buildability | Restraint | Total /80 |
|---|---|---|---|---|---|---|---|---|---|
| A, lanes | 5 | 6 | 4 | 5 | 7 | 3 | 7 | 6 | **43** |
| B, folds | 8 | 5 | 6 | 6 | 6 | 6 | 8 | 8 | **53** |
| C, synopsis | 6 | 7 | 5 | 6 | 5 | 4 | 5 | 7 | **45** |

## A, lanes

### Defects

1. **The span bars show notes that are not in the data.** In the strip between the Greek and the lanes, the second Simplicius column has bars on 402a7–10 and 402a11–13. The data has no Simplicius note after 402a7. Three other bars are one line short: Philoponus 402a7–8 and 402a11–12 are drawn on one line each, and Simplicius 402a2–3 is drawn on 402a2 only (its chip also says "402a2"). The bars are meant to answer "who comments on these lines". A reader who trusts them will be wrong.
2. **The lanes do not line up with the text.** Philoponus's note on 402a6 sits about 460px below line 6, beside nothing. The only link between a line and its notes is a 7px coloured bar. The bars are told apart only by colour and opacity, and the only key is three unlabelled squares above the strip. The page needs a printed instruction ("Click a bar or a line to bring every note on it to the top of its lane"), which shows the link is not visible.
3. **There is no way back to D and no way to the next passage on desktop.** The header has the work, book and chapter but no Back or Read as a book control, and nothing below the text moves on to 402a13. The phone mockup has both buttons and the desktop has neither.
4. **A note cannot be read here.** The lanes are about 220px wide and each note is cut after seven lines, sometimes mid-word ("the thing kno…"). The notes are shown in English only, with no Greek, and there is no "AI translation" label anywhere on the desktop. To read a note in full the reader must follow "40 lines more · 21,8" away from the page.
5. **The header controls and rules are muddled.** The header has two identical "Greek / Both / English" segmented controls, and the first has no label. Commentary in Latin also needs "Original" rather than "Greek". Every lane head has two black rules, set about 18px and 33px below Aristotle's single rule, so the column heads do not share a baseline.

### Keep

- Aristotle's Greek is primary: set in Bekker lines, with margin numbers and the lemma highlighted.
- The "Add a lane" panel. It lists Alexander as lost, with his reported readings linked from Philoponus, and gives Aquinas as later, headed by Moerbeke's Latin. This is the only honest handling of the lost reader in the round.
- The phone bottom sheet: a tab for each commentator with a note count, and "Read as a book" and "Next note · 402a1–4" placed where a thumb can reach them.

### Change that would raise it most

Draw each note in its lane at the height of the line it starts on, with its span bar inside that lane and generated from the note's Bekker range. Then the separate colour strip and the click-to-reorder step can go.

## B, folds

### Defects

1. **Notes on the same lines are read one after another, not side by side.** Philoponus on 402a1 is at the top of the passage and Simplicius on 402a1 is about 450px further down. To weigh one against the other the reader has to scroll back and forth.
2. **The range chips give only where each note starts.** Simplicius's chips read "402a1 402a2 402a3", which hides that his notes run 402a2–3 and 402a3–4 and overlap at a3. In passage 2, Philoponus shows "402a6 402a6" for notes on a6 and on a6–7. Nothing on the page shows how each commentator divides the lines.
3. **Open folds leave a hole on the right.** The note text stops at about 1050px and the chips sit alone at about 1340px, so a strip roughly 290px wide is empty down every open fold. An open fold also repeats, in grey, the first sentence of the note printed directly below it.
4. **Honesty and navigation gaps.** There is no "AI translation" label on the desktop. The commentator's Greek is hidden in the state shown. There is no Back to D control and no control for the next passage. Alexander appears only inside Philoponus's prose, so the lost reader cannot be found.
5. **Passages by sentence break up notes that cross a sentence.** Philoponus's note on 402a7–8 runs across the end of passage 2 at "τῶν ζῴων.", and the sketch does not show where it goes. Aristotle's English for passage 1 is labelled "402a1" although it covers a1–4, and it starts below the first line of the Greek. On the phone, Aristotle appears in English only, with no Greek.

### Keep

- Each passage is headed by Aristotle's Greek in Bekker lines beside the English, so Aristotle stays primary.
- An open note is set at a full, comfortable measure, with the red lemma and the citation on one line. This is the best reading of a single note in the round.
- Plain, useful controls: "All open / First lines only", Order, Passages, "Original / Both / English". Aquinas fits in with a LATIN tag and his Latin lemma in italic. Themistius's paragraph is split by the parts in the data and marked "cont."

### Change that would raise it most

When two or more folds are open on one passage, set the open notes side by side in columns, each headed by its full Bekker range.

## C, synopsis

### Defects

1. **The table says Philoponus is silent where he comments.** His 402a1–4 note sits only in the row labelled 402a1–3, and his cell in row 402a3–4 is empty. That is false silence, the one thing a synopsis must not show. Simplicius's 402a2–3 note also sits in a row labelled 402a1–3.
2. **Aristotle is cut into phrases.** Row 402a1 holds only "Τῶν καλῶν … ὑπολαμβάνοντες," with about 240px of blank paper beneath it. The Bekker lines are gone and the passage cannot be read as continuous Greek. Splitting a line at a lemma also needs word positions in Aristotle's text, and the site will have only Bekker ranges per note.
3. **The language toggle is "Original / English", with no Both, and one toggle serves Aristotle and the commentators alike.** A reader cannot check the AI translation against the Greek, and no "AI translation" label is shown.
4. **The table will not scale.** At 1440 the four text columns are already about 300px each. Ticking the Aquinas checkbox that is on offer makes five at about 250px, and at 1024 they fall to about 180px. Columns can be reordered only by dragging the ⋮⋮ handle. Opening "40 lines more" inside a cell would stretch the whole row for every column.
5. **No navigation, no Alexander, and a phone view that drops the comparison.** There is no Back to D. "Next rows: …" at the foot is grey text, not a control. Alexander does not appear. The phone shows one commentator at a time behind dots and "swipe", with Aristotle in grey, so the phone cannot compare anything.

### Keep

- Notes on the same lemma sit side by side on one baseline, so Philoponus and Simplicius on 402a1 can be read across. This is the comparison the brief asks for.
- Themistius's single paragraph runs down through every row and ends "Runs on to 402a22", which is an honest picture of a paraphrase with no lemmata.
- The "Columns" checkboxes show at a glance who is on the page. The commentators' Greek is given at length, with lemma, citation and line count.

### Change that would raise it most

Make the rows whole Bekker lines or line groups, and let every note span all the rows its range covers. This keeps Aristotle intact, ends the false silences, and needs only the data the site will have.

## Ranking

1. **B, 53.** B is the only direction where Aristotle and a single note can both be read in comfort, and it handles Latin, the Themistius parts and passage-by-passage reading with plain controls. Its weakness is comparison, which can be fixed by laying open folds side by side.
2. **C, 45.** C gives the truest side-by-side reading of two notes on one lemma. Its row model breaks Aristotle's text, shows silences that are not there, and will not hold five columns.
3. **A, 43.** A has the right idea for showing how each commentator divides the text, and the best phone design. Its bars contain spans that are not in the data, and its lanes cannot be read against the lines.

## Ideas to borrow

- **To all three:** a Back to D control in the desktop header, taken from A's phone ("Read as a book"), plus a real next-passage button. C's "Next rows" summary, made clickable, would serve as that button.
- **To all three:** every chip gives the note's full range (402a2–3, not 402a2), and every English text of a Greek commentator carries the "AI translation" label, as both phone mockups already do.
- **To B and C:** A's "Add a lane" listing, which shows Alexander as lost, with reported readings linked from Philoponus's notes.
- **To B:** C's arrangement of open notes side by side, and A's span bars drawn within each passage block, labelled by commentator name, with the colour only as a secondary cue.
- **To A and C:** B's "Original / Both / English" commentary toggle, kept separate from Aristotle's "Greek / Both / English" and labelled.
- **To A and B:** C's visible commentator checkboxes in place of the "3 open" and "4 chosen" dropdowns, with a keyboard-friendly way to move a commentator up or down instead of dragging.
- **To B and C on the phone:** A's bottom sheet with one tab per commentator over Aristotle's Greek, in place of B's English-only head and C's swipe carousel.
