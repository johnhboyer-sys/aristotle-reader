# Round 1 critique 2

Tested in Playwright on an iPhone 13 profile (390 × 664, touch, `locator.tap()`), then at 1440 × 900 and 1024 × 800, against `data/commentary.json`. Every step was screenshotted and looked at; the scripts and shots are in `r1/t2/`. `node shoot.js r1/X/index.html r1/X/c2` reported no sideways scroll and no script errors for any page. A tap-target audit (every visible button, link, input, select and label, panels open and closed) found nothing under 44 px on the phone in any page; the only hits were checkboxes inside 44 px labels. Text under 13 px on the phone is limited to Bekker numbers, small-caps labels and the translation label in all three (10.5 to 12.5 px).

## 1. Scores

| | Reading | Comparison | Functionality | UI craft | Phone (×2) | Scale and honesty | Buildability | Restraint | Total /90 |
|---|---|---|---|---|---|---|---|---|---|
| A, lanes | 6 | 8 | 8 | 6 | 6 | 8 | 7 | 6 | **61** |
| B, folds | 8 | 7 | 8 | 7 | 7 | 7 | 8 | 8 | **67** |
| C, synopsis | 6 | 9 | 8 | 7 | 8 | 7 | 8 | 8 | **69** |

Phone taps per task (from arrival from D at Philoponus 21,8):

| Task | A | B | C |
|---|---|---|---|
| (a) who comments on 402a2, read each in full | 7, and the answer is read off the map | 8 (4 bars, 4 "Show the whole excerpt") | 1 (tap the line); 4 with Aquinas |
| (b) Simplicius first, Themistius hidden, survives reload | 5, pass | 5, pass | 4, pass |
| (c) commentaries to Original, then Both | 4, then 3 | 4, then 3 | 3, then 3 |
| (d) Alexander's reading | 2, pass | 1 from passage 1, pass; 5 from another passage | 2, pass |
| (e) Aquinas and his Latin lemma | 2, pass | 1, pass | 4, pass |

All three keep state in the address (A and B in the hash, C in the query; B also in localStorage), and (b) survived both a reload and a fresh browser opened on the copied URL. All three pass every task. They differ in how many taps it takes and how clearly the answer is shown.

## 2. The pages

### A, lanes

**Task results (phone).**
- (a) Pass, slow. Tapping 402a2 in the Greek only shades row 2 of the small map. The "Who comments on 402a2" list exists but is hidden below 700 px. On row 2 the map shows "22,17" and "6,35" and a bare Themistius bar; Aquinas is off until his chip is found. Reading each note: tap a map label, which scrolls to the card, then "Read in full". 7 taps.
- (b) Pass. Options, untick Themistius, Simplicius ↑ twice, Options. 5 taps. Reload and a fresh context keep it.
- (c) Pass. Language is inside Options on the phone. Greek and English alternate paragraph by paragraph with a quiet "AI translation" line, which reads well at 390 px.
- (d) Pass. Options, "Alexander (lost), in Philoponus 21,8" opens Philoponus in full at the top of the card; the report is a scroll further down.
- (e) Pass. Aquinas chip (scrolled off the right edge of the chip row), then his map label. The card says "lemma is Moerbeke's Latin of 402a1–4" and the four Greek lines light up.
- Desktop (a), 1440 and 1024: 1 click on the line gives the clearest list in the round: Themistius ¶ 1–2 402a1–4, Philoponus 22,17 402a1–4, Simplicius (?) 6,35 402a2–3, Aquinas (hidden) n. 3–6 402a1–4. "In full" opens every note.

**Five defects.**
1. Phone, under the Greek: the "Who comments on" list is turned off (`.cov{display:none}` below 700 px), so the phone loses the page's best answer. The map that replaces it gives CAG citations only, with no names or ranges.
2. Phone, sticky strip under the header: the commentator chips are cut off at the right edge, so Aquinas is hidden until the strip is swiped sideways. The numbers on the chips (Themistius 1, Philoponus 2) have no label, and in 402a7–10 "Themistius 0" sits beside a paragraph that runs through. Header, chips and bottom bar take about 200 of 664 px.
3. Map, desktop and phone: Philoponus 22,17 (402a1–4) is labelled on the 402a2 row because 402a1 is taken, so it reads as beginning at a2. Themistius is labelled "¶ 1–2", which reads as paragraphs 1–2; it is Heinze pages 1–2.
4. Lanes at 1440: about 180 to 250 px each, so the Greek runs four or five words a line and "In full" makes very long thin columns. At 1024 the first note starts below the fold.
5. Too many controls, some repeated: the language control in the header and again in Options, the passage selector at the top of Aristotle and again in the bottom bar, chips and checkboxes for the same choice, ‹ › × on every lane head, "Oldest first". The "AI translation" label is a red-outlined box in each lane head, which reads as a badge.

**Data mismatches.**
- Philoponus 22,17 shown as starting on 402a2 in the map (it is 402a1–4).
- "Simplicius (?)" loses its "(?)" in the chips, map heads, next-passage counts and the phone strip.
- Philoponus 21,8's four quotations (De an. 402a10, Phd. 75d, Phys. 184a10, Meta. 980a21) are not shown.
- Citation "1,—2,—" shown as "¶ 1–2".

**Strengths.**
1. Desktop "Who comments on [line]" list, which names hidden commentators ("Aquinas (hidden)") and the lost reader ("Reported by Philoponus 21,8").
2. Notes set in rows by the line they begin on, with "Still on 22,17 (402a1–4)" or "Paragraph continues; no part matched to 402a8" in a silent lane.
3. Greek and English alternate paragraph by paragraph, in every width.

**Most valuable change.** On the phone, show the "Who comments on [line]" list under the Greek when a line is tapped, with names and ranges, and drop the sticky chip strip.

### B, folds

**Task results (phone).**
- (a) Pass. The census shows all four commentators on 402a1–4 by default, with bars labelled a1–4, a1–4, a2–3 and a1–4 covering a2. Each bar tap opens that commentator and scrolls to the note, clamped to five lines; "Show the whole excerpt" opens it. 8 taps.
- (b) Pass. Options, untick Themistius, ↑ twice, Done. 5 taps. Survives reload and a fresh browser.
- (c) Pass. Greek and English alternate by paragraph in one column. The Greek is 17 px, the English 16.5 px, and both read well.
- (d) Pass, 1 tap from passage 1: the "Alexander of Aphrodisias, lost · reported" row has "In Philoponus 21,8, on 402a1", which opens the note and centres the report. From passage 3 the row is gone and the Options panel names "Philoponus 21,8 on 402a1" as plain text, not a link: 5 taps.
- (e) Pass, 1 tap. Aquinas has his own census row with a Latin tag; the note gives the Latin lemma and "Moerbeke's Latin of 402a1–4", and the line heading in the stream is the Greek of 402a1.
- Desktop (a): the census against a Bekker ruler answers at a glance. Notes open in full columns.

**Five defects.**
1. Phone "By line" stream, every note: the English carries no "AI translation" or "working draft" label. The label lives only in the column head, which this layout does not show. The brief requires it.
2. Phone census: the Bekker ruler is hidden (`.crow.ruler{display:none}`), so the bars float with no line axis, and they carry only "a1–4", with no citation or lemma. On desktop the lemma and full citation are in the bar's `title`, which only a mouse can see.
3. Desktop 1440 with four commentators open: the grid stops at three columns, so Aquinas wraps to a second row alone with two empty columns beside him.
4. Lost reader from any passage but the first: no link in the panel and no row in the census, so the reader has to know to go back to 402a1–4.
5. The census is tall: about 350 px at 1440 before any note, and at 1024 the sticky passage band (240 px) plus the census push the first note well below the fold. Aquinas is on by default although the data marks him "later".

**Data mismatches.**
- AI translation label missing for every note in the phone stream.
- Phone census omits the citation that the data gives for each note.
- Philoponus 21,8's four quotations are not shown.
- Aquinas shown by default, against `later: true`.

**Strengths.**
1. One commentator open on a wide screen gives Greek and English side by side, paragraph by paragraph. This is the best reading in the round and matches D.
2. The census shows division, overlap (a second track for Simplicius a3–4), silence ("No note on 402a1–4") and lemma-only notes (dashed), and gives the lost reader and the Attic exegetes rows that link to the report.
3. The phone stream groups notes under the Greek line they start on, clamps each to five lines and expands in place. "By commentator" is one tap away.

**Most valuable change.** On the phone, keep the line ruler above the census bars and let a tap on a Bekker line list only the notes that touch it, with the translation label on every note's English.

### C, synopsis

**Task results (phone).**
- (a) Pass, 1 tap. Tapping 402a2 in the Greek scrolls to "Notes on 402a2" and each column says "1 note on 402a2: 402a1–22", "402a1–4", "402a2–3", with the notes in full below. Aquinas is hidden by default and the result does not mention him. Turning him on takes View, tick, Done.
- (b) Pass. View, untick Themistius, Simplicius ↑, Done. 4 taps. Survives reload and a fresh browser.
- (c) Pass, but the reading is weak. Each note's Greek is set as one block and its English as another, with the data's paragraph breaks dropped. Philoponus 21,8 gives about twenty lines of Greek on the phone before the English starts.
- (d) Pass. View, "Alexander, commentary lost: reported in Philoponus 21,8 on 402a1" opens the note focused; the report is near its foot.
- (e) Pass. Aquinas appears as a fourth column; tapping his block highlights 402a1–4 in the Greek and the note gives the Latin lemma and "Moerbeke's Latin of 402a1–4".
- "Two side by side" on the phone works: two selects choose the pair and each column is 172 px with 15 px Greek. It is readable without zoom, but narrow, and the two columns drift apart as notes differ in length.
- Desktop (a), 1440: the table shows each lemma in the cell beside the Greek line it starts on, and one click on 402a2 filters the reading columns. At 1024 the Aristotle lines wrap and the lemma cells are cut to two or three words.

**Five defects.**
1. Every note: the original and the English are each one paragraph (`textHTML` puts the whole text in one `<p>`), so the data's paragraph breaks are lost and the English is far from the Greek it translates.
2. Phone with four columns: the table heads shrink to "Themis…", "Philopon…", "Simplici…", ranges wrap to "a1 / –4", blocks are 49 px wide. A fifth commentator would not fit.
3. Header, right: the button that holds both language controls and the column choice is labelled "View". The "↑ a4–7" and "↓" marks and the grey blocks are explained only in `title` text.
4. Focus result: "Notes on 402a2" lists the shown commentators only, with no hint that hidden Aquinas also comments on these lines.
5. Notes open in full by default, so the phone page runs to about 6,000 px. Each note carries "AI TRANSLATION" in red capitals, which is louder than the brief asks, and the yellow-filled blocks in the table are heavy.

**Data mismatches.**
- Paragraph breaks in `orig` and `en` dropped (Philoponus 21,8 has three).
- Otherwise the cleanest of the three: "Simplicius (?)" kept, the four quotations shown, "lines not yet checked" on 1,—2,— and 7,—8,—, Themistius's parts and unmatched lines shown as the data has them.

**Strengths.**
1. A tap on a line or a note filters the reading to the notes that touch it, with a count and ranges per commentator. It is the fastest answer to task (a) at every width.
2. At 1440 the synopsis table sets each lemma level with Aristotle's line, shows overlaps in sub-columns, and says "no note", "runs on" and "Continues to 402a22" where the data says so.
3. A real two-commentator layout at 390 px, with the pair chosen from two selects and kept in the URL.

**Most valuable change.** Keep the paragraphs and pair them: each Greek paragraph followed by its English on the phone, and side by side when one commentator is read on a wide screen.

## 3. Ranking

1. **C** (69). It answers the central question, who comments on these lines and how each divides them, in one tap at every width, and it is the only page that lets two commentators be read side by side on a phone. Its main fault, run-together paragraphs, is a small fix.
2. **B** (67). It reads best and its census is clear on a desktop. On the phone it loses the line axis and the translation label, and it cannot narrow to one line.
3. **A** (61). Its desktop "Who comments on" list and line-aligned rows are good. The phone hides that list, adds a sticky strip that clips Aquinas, and the page carries more controls and labels than it needs.

## 4. The best comparison view would combine

- C's synopsis table on wide screens: rows are Bekker lines, each note spans its lines, overlaps take a sub-column, a line with no note says so, and the lemma sits beside the line it starts on.
- C's tap on a line or a note to narrow the reading to notes that touch it, with a count and ranges per commentator, plus A's listing of hidden commentators and the lost reader in that result.
- On the phone, a visible line column with B's 44 px bars, each bar naming its range and citation.
- B's reading for one commentator: Greek and English paired paragraph by paragraph, side by side on wide screens and alternating on the phone. A and B's paragraph alternation in every layout.
- On the phone, B's stream by line with a five-line clamp and "Show the whole excerpt" as the default, and C's "Two side by side" with two selects as the option for close comparison.
- B's rows for reported readers, linking to the report, and a link from the commentators panel to that report from any passage.
- A quiet "AI translation" or "Draft translation" line on every note's English, in every layout.
- One language control for Aristotle and one for the commentaries; a commentators panel with checkboxes and up and down buttons; state in the URL; a bottom bar on the phone with the neighbouring ranges (C); "Back to [note]" in the header; "Open in the book view" on each note.
- Aquinas off by default but named as hidden wherever he comments; "Simplicius (?)" kept everywhere; lemma-only notes with their length; Themistius's parts and unmatched lines as the data gives them.
