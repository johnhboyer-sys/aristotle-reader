# Critique 12: r6/D (book view) and r6/B (compare view)

## Method

I prepared De anima I.1 on both pages: Themistius on 402a1–4 against Philoponus 22,17 and Simplicius 6,35 and 7,15; εἴδησις, ἀκρίβεια and ἱστορία in the lens; Aquinas n. 3–6 against 402a1–4; Alexander through Philoponus 21,8; long notes read in both languages; references copied; reloads; every control used once. Devices: Playwright `devices['iPhone 13']`, `['iPhone SE']` (320×568), `['Pixel 7']` with `tap()`, then 1440×900 and 1024×768. WebKit is not installed here, so the iPhone profiles ran in Chromium; Safari's own line clamping and clipboard were not tested. Shots are in `r7/t12/` (`D-*`, `B-*`, `X-*`), scripts and logs in `r7/t12s/`. Literata loads with its greek-ext subset, and all polytonic forms render in Literata (`document.fonts.check` true). No page has sideways scroll or a script error at any size.

The pages carried the work. Themistius, Philoponus and Simplicius all rank sciences by exactness and by the worth of the object, and only Themistius says the science of the soul wins on both because the other sciences take their exactness from soul. Philoponus's pair is astronomy and medicine. Simplicius has geometry more exact than astronomy and astronomy higher than optics. On εἴδησις the lens shows the real split: Themistius has all cognition, Philoponus all cognition in its third sense, Simplicius scientific cognition only, Aquinas *notitia* as speculative science, and Alexander's reading is reported. On ἱστορία, Simplicius takes it as science and Aquinas as a summary treatment, and Philoponus has no passage held. The gaps are below.

## 1. Scores

### D, one commentary as a book

| Criterion | Score |
|---|---|
| Reading | 8 |
| Comparison | 8 |
| Functionality | 7 |
| UI craft | 8 |
| Phone (×2) | 8 → 16 |
| Scale and honesty | 8 |
| Buildability | 8 |
| Restraint | 9 |
| **Total** | **72 / 90** |

### B, commentaries compared

| Criterion | Score |
|---|---|
| Reading | 7 |
| Comparison | 8 |
| Functionality | 6 |
| UI craft | 7 |
| Phone (×2) | 7 → 14 |
| Scale and honesty | 7 |
| Buildability | 8 |
| Restraint | 8 |
| **Total** | **65 / 90** |

## 2. What must be true for a 10

Each item can be checked on the page. "Tension" marks an item that pulls against another criterion, with the way the brief tips.

### D, Reading (8)

1. Greek and English look the same size. In a note with both languages, the Greek is set about 1px larger than the English (for example 18.5px against 17px on desktop) so that α and a have the same x-height within 5%. At present the Greek at 17.5px looks smaller than the English at 17px (D-d1440-01).
2. On a 1024×768 screen, the sticky header and Aristotle strip together take no more than 30% of the height once the reader scrolls into the note. Now the strip ends at 367px of 768 (48%), and at 1440×900 it ends at 295px (33%). The strip may fold to one line, as it does on the phone, and open on a tap. Tension: Aristotle must stay primary. The brief tips to a folded strip that still shows the range and the first words, since it can be opened in one tap.
3. No Greek block runs more than about 12 lines on a 390px phone before its English. Long notes are split into paragraphs in the data, with a blank line at the same place in `orig` and `en`, so the existing pairing by paragraph works. Themistius 402a1–4 is now 20 lines of Greek and then 18 of English (D-i13-05). Tension with Buildability: this is an editing step in the data, but it needs no word alignment, so the brief allows it.
4. A Bekker number in a heading cannot be misread. "On 402a1–4" sets the number in Sofia Sans, or with a figure 1 that does not look like l. In Literata at 24px it reads "402al–4" (D-i13-03).

### D, Comparison (8)

1. Changing commentator keeps the starting line. From Themistius on 402a1–4, choosing Simplicius opens 6,18 on 402a1. The rule is the note that starts on the current note's first line, or the nearest after it. Now it opens 6,35 on 402a2–3 and skips his note on 402a1 (D-d1440-03).
2. "Also on these lines" gives one row per commentator, listing his notes in order with their ranges, for example "Simplicius (?) 6,18 a1 · 6,35 a2–3 · 7,15 a3–4 · pp. 7–8 a4–7". The number of rows equals the number of commentators plus reported readers. Now Simplicius takes four rows and the list runs to ten (D-i13-14).
3. Aquinas's Latin lemma is tied to Aristotle's words. In aq-1, *notitiam* in the lemma or the Latin text opens the lens on εἴδησις, and *historiam* opens it on ἱστορία, using the `latin` field the lens already holds. Now nothing on the Aquinas page links his Latin word to the Greek one.

### D, Functionality (7)

1. Every note has a Copy reference control that gives the same string as B (with B's faults fixed, see B Functionality 4). For example, phil-1 copies "Philoponus, In De an. 21,8 (CAG XV, ed. Hayduck 1897), on Aristotle, De anima 402a1". D has no way to cite a note now.
2. The lens word is kept in the hash (`lens=εἴδησις`). Reloading with the lens open reopens it on the same word. Now the lens closes on reload.
3. "2 lines before and after" keeps the sentence greying. At 402a4, "δοκεῖ δὲ καὶ" stays grey once the lines are added. Now it turns black (D-i13-06 against D-i13-07).
4. Choosing Alexander in the commentator menu shows the same notice as `#by=alexander`: "The commentary of Alexander of Aphrodisias is lost. This is the passage of Philoponus that reports his reading, from Plutarch." Now the menu route shows only the general line "Philoponus reports … here".

### D, UI craft (8)

1. No interface text on the phone is smaller than 12px. Now the quotation tags are 11.5px, the Bekker marks on the word buttons 11.5px and "Editor's summary" 11px.
2. On a 390px phone, the rows of "Also on" are laid out the same way. Now the Themistius rows put the range on a second line and the others keep it inline (D-i13-05).
3. On the phone, the Compare button in the header has the ink border it has on desktop. It is grey now.
4. In the lens sheet on a 320×568 phone, the fixed top (title, words and the ordering note) is no more than 25% of the screen height. It is 172px now (30%). The ordering note can sit under the first entry.

### D, Phone (8)

1. Every D item above holds at 320, 390 and 412, including Copy reference, which is reachable at the end of the note with a 44px target.
2. Reading 3 (no Greek block of more than about 12 lines before its English) holds at 320px, where Themistius part 1 is now 26 lines.
3. Moving to the next note in the same commentator takes one tap from the end of the note's text, without passing the whole "Also on" list. Now the next-note link comes after ten rows of "Also on" (D-i13-05). The link can go just under the text, with "Also on" after it. Tension with Comparison: "Also on" moves down a little. The brief tips to reading the commentary as a book.

### D, Scale and honesty (8)

1. The parts of Themistius say they are this reader's division in D, as they do in B. In the note header: "part 1 of 3 of his paragraph on 402a1–22; the division into parts is ours". The contents heading says the same.
2. A reported reader's row cannot be misread as a citation of the source. "lost; reported by Philoponus, from Plutarch 21,8" becomes "lost; reported by Philoponus 21,8, who cites Plutarch" (D-i13-14).
3. Where a lemma's wording differs from the Aristotle text shown, the differing words are marked and Ross's reading is given. Elision alone does not count. The cases in the data are phil-6 ἔπειτα for εἶθ’, phil-10 δὴ for δὲ, simp-3 περὶ ψυχῆς for περὶ τῆς ψυχῆς, and phil-8 χαλεπώτατόν ἐστι for ἐστὶ τῶν χαλεπωτάτων. The strip highlight covers only the words that match. Now the strip highlights the whole span as if lemma and text agree.
4. "… marks a cut" appears only when the text shown has a "…". simp-1 has none and still says it (D-i13-16).

### D, Buildability (8)

1. A reported reader's source ("from Plutarch") comes from a data field such as `reports[].via`. Now D finds it with a regular expression run on the English translation, and B hard-codes it.
2. D and B load one shared script for Bekker numbers, note units, citations and reports. Each page now has its own copy of about 150 lines.
3. The lemma check in Honesty 3 compares the lemma's words with the lines in the note's own range, which needs no word alignment.

### D, Restraint (9)

1. The explanatory line "Red tags give the source of a quotation; dotted text is the quotation…" appears once per visit, or goes into the lens and Text sheet. It now appears under every note that has quotes.
2. Each label is said once. "Compare them on one word" and the lens subtitle "what each commentator says on one word" say the same thing. Keep one of them.

### B, Reading (7)

1. When a long note is shortened, nothing at its end looks like the editor's ellipsis. A shortened paragraph ends in a fade or in a grey interface mark, and the button reads "Read in full (14 lines)". Now line clamping ends in the same "…" the data uses for a cut, sometimes in the middle of a word: "τῇ τιμιότητι τῶ…" (B-i13-21). This also belongs under Honesty.
2. On desktop, once the reader scrolls past the chart, the sticky passage band folds to one line holding the picked line or the range. Header, band and column heads together are no more than 25% of the screen. Now they take 233px of 900 at 1440 and 275px of 768 at 1024 (36%), before the column heads are added. Tension: Aristotle stays primary. The brief tips to a one-line band, since the line the reader picked stays on screen.
3. Greek and English look the same size, as in D Reading 1. In the columns the Greek is 16px and the English 15.5px.
4. A shortened note on the phone lines up with its lemma. Now shortened paragraphs sit about 4px to the right of the lemma and the meta line (B-i13-04 against B-i13-06).

### B, Comparison (8)

1. On desktop, notes in different columns that begin on the same Bekker line begin at the same height. phil-2 (from a1) sits level with simp-1 (a1), and simp-2 (a2) sits below it. Rows are keyed by the starting line. Tension with UI craft: this leaves gaps in short columns. The brief tips to comparison ("read two or three notes against each other").
2. At 1024 with four commentators open, no column wraps onto a second row. Either all four sit side by side or the page opens only what fits and says "Aquinas is open below" or "3 columns fit". Now Aquinas drops under Themistius, about 3,000px down (B-d1024-09).
3. On a 390px phone, two notes on the same lines can be read against each other with less than one screen of scrolling between their heads. For example, Philoponus 22,17 and Simplicius 6,35 on 402a2 are now in different line groups, about 1,000px apart. One way is a status line under each group that names the other notes on that line with a link straight to them, which the line status already nearly does.

### B, Functionality (6)

1. Arriving from D opens at the note the reader came from. Its head sits just under the sticky bars on first paint at every size. Now `#by=simplicius&note=simp-3` puts it 4,205px down on an iPhone 13 (6.3 screens), 4,386px on an SE and 1,406px at 1440. r5/B/NOTES.md claims "within two screens", which holds only for notes on 402a1.
2. A reload returns to the same place on the phone. Notes opened with "Read in full" are kept in the hash (for example `exp=phil-1`), and the place is kept as a note id, not a pixel offset. Now phil-1 closes again on reload, and the same scroll offset lands on Simplicius and Aquinas (B-i13-21 against B-i13-22).
3. A picked line keeps the highlight while the pointer rests on a bar, as the code comment says it should. After the jump from "De an. 402a10", 402a10 is picked but 402a11–12 are highlighted under the pointer (B-d1440-25).
4. Copy reference keeps every caution in the data and repeats nothing. It reads "Themistius, In De an. pp. 1–2, line numbers to be checked (CAG V.3, ed. Heinze 1899), paraphrase of De anima 402a1–22, part on 402a1–4". It now gives "Themistius, In De an. pp. 1–2 (Heinze) (CAG V.3, ed. Heinze 1899), on Aristotle, De anima 402a1–4", which drops the check flag, names Heinze twice and presents our part as his note. simp-4 also loses its flag.
5. Each tap lands on what it hits. Playwright's `tap()` on the visual centre of every inline text button reaches that button at 320, 390 and 412. On a Pixel 7, in the footer under the chart on 402a7–10, the second "21,8" covers the first because the 44px padding overlaps the line above.
6. On the phone, Back names where it goes ("‹ Philoponus 21,8"). It reads "‹ Back" now, and after several jumps the reader cannot tell which note it opens.

### B, UI craft (7)

1. A short column never leaves a blank area taller than one screen beside a long one. Now, at 1440 with three columns open, the Themistius column ends and two thirds of the screen is blank while the others run on (B-d1440-16). Tension with Comparison 1, which also makes gaps. The brief tips to alignment, with a "No more notes from Themistius on these lines" end mark so the gap reads as an end, not a hole.
2. A column's sticky header and its rule go away when the column ends. Now a loose rule hangs under the passage band (B-d1440-16, right edge).
3. Punctuation after an inline button has normal spacing. Now Settings shows "21,8 ." (B-i13-13) and the chart footer shows "21,8 · Attic" with a wide gap.
4. In the phone chart, no text is smaller than 13px. The citations and the commentator names are 12px now.
5. In the phone chart, a cell that runs on into the next passage shows its range ("a4–7 ↓"), not a bare arrow in an empty box (B-i13-03).

### B, Phone (7)

1. Functionality 1, 2, 5 and 6 hold at 320, 390 and 412.
2. Comparison 3 holds at 390 and 320.
3. UI craft 4 and 5 hold at 320.
4. A reader arriving from D sees on the first screen the passage label, the chart heading and a one-line pointer to their note ("Your note, Simplicius 7,15, is under 402a3"), or lands on the note itself as in Functionality 1. Now the first screen is all Aristotle (B-i13-01).

### B, Scale and honesty (7)

1. The chart tells "no note in what we hold" apart from silence. Cells after a commentator's last held note read "not held here", and the key gives each commentator's held range, for example "Simplicius: notes held on 402a1–7 only". Now passage 4 shows "none listed" for Simplicius and Aquinas on every line, which a reader can take to mean they are silent there (B-d1440-21).
2. Reading 1 (a shortened note does not end in the editor's "…") and Functionality 4 (the copied reference keeps "line numbers to be checked").
3. Bars that run in from or on to another passage keep the dashed border for lemma-only notes. Aquinas n. 7–8 on 402a4–7 is lemma-only but is drawn solid in passage 3 (B-i13-18).
4. Lemma variants against the printed Aristotle are marked, as in D Honesty 3.
5. The reported-reader line reads "Alexander of Aphrodisias (commentary lost), reported by Philoponus 21,8 on 402a1, who cites Plutarch". Now it reads "reported by Philoponus, from Plutarch, on 402a1, 21,8".

### B, Buildability (8)

1. The `VIA` map (`'phil-1:alexander': 'Plutarch'`) moves from the page into the data, as in D Buildability 1.
2. B and D share one script, as in D Buildability 2. Row alignment (Comparison 1) uses only the starting Bekker line of each note.

### B, Restraint (8)

1. On desktop, a line is picked in one way. Now both the Aristotle lines and the row of line buttons above the chart do the same job. Keep the Aristotle lines as the control and make the row above the chart a plain ruler. On the phone the 44px row can stay, since the wrapped Greek lines are an awkward target. Tension with Phone. The brief tips to a single control on desktop and the row on the phone.
2. Reported readers appear on the passage whose lines they are reported on, and in Settings, not under the chart of every passage. Tension: the brief asks that they be findable. Settings and the commentator list in D keep them findable.
3. The key under the chart keeps the symbols (dashed, ↑ ↓, none) and drops the instruction "pick a line to see who comments on it", which the line hover and focus already show.

## 3. Defects, with steps

### D

1. **Greying lost when lines are added.** Open `r6/D/index.html#by=themistius&note=them-1-p1` at any size. Open the strip on a phone. "δοκεῖ δὲ καὶ" at 402a4 is grey. Tap "2 lines before and after". It turns black, though it lies outside 402a1–4 (D-i13-06, D-i13-07).
2. **Commentator change skips a note.** Open `#by=themistius&note=them-1-p1` at 1440. Open the commentator menu. Simplicius reads "his note on 402a2–3", and choosing him skips 6,18 on 402a1 (D-d1440-03).
3. **Lost-commentary notice depends on the route.** From any note, choose Alexander in the commentator menu: the notice reads "Philoponus reports Alexander of Aphrodisias … here." Open `#by=alexander` instead: the notice reads "…'s commentary is lost. This is the passage…". The same reader gets two messages.
4. **Citation that reads as Plutarch's.** Open `#by=philoponus&note=phil-2`, scroll to "Also on". The row reads "lost; reported by Philoponus, from Plutarch 21,8" (D-i13-14, D-d1440-15).
5. **"… marks a cut" with no cut.** Open `#by=simplicius&note=simp-1`. The text has no "…", but the line under it says "… marks a cut" (D-i13-16).
6. **No way to cite.** D has no Copy reference or citation control on any note.
7. **Lens lost on reload.** At 1440, open the lens on εἴδησις from the strip and reload. The lens is closed, and the hash has no lens field.
8. **Strip covers half the screen at 1024.** At 1024×768, open `#by=themistius&note=them-1-p1` and scroll 600px. The sticky strip ends at 367px of 768.
9. **Text under 12px on the phone.** On an iPhone 13, the quotation tags (`.rt`) and the Bekker marks on the word buttons are 11.5px, and "Editor's summary" is 11px.
10. **Themistius parts not marked as ours.** Open `#by=themistius&note=them-1-p2`. The header says "part 2 of 3 of his paragraph" with no note that the division is the reader's, which B says.

### B

1. **Arrival far from the note.** On an iPhone 13, open `r6/B/index.html#by=simplicius&note=simp-3&cm=both&ar=both` (as D's Compare link builds it). The note's top is at 4,205px, 6.3 screens down. It is 4,386px on an SE and 1,406px at 1440 (`r7/t12s/m2.js`).
2. **Reload loses the place on the phone.** On an iPhone 13, open `#by=philoponus&note=phil-1`, tap "Read in full" on Philoponus 21,8, and scroll to its Reports. Reload: the note is shortened again, and the screen shows Simplicius 6,18 and Aquinas (B-i13-21, B-i13-22).
3. **Copied reference drops the check flag.** On the Themistius part on 402a1–4, tap Copy reference. The clipboard reads "Themistius, In De an. pp. 1–2 (Heinze) (CAG V.3, ed. Heinze 1899), on Aristotle, De anima 402a1–4". The page says "line numbers to be checked", but the copy does not.
4. **Fourth column wraps at 1024.** At 1024×768, Commentators: tick Aquinas, then Open him. Three columns sit in a row and Aquinas starts under Themistius, far down the page (B-d1024-09).
5. **Hover beats the picked line.** At 1440 with the pointer resting on a chart bar, use "De an. 402a10" in Philoponus 21,8. 402a10 is picked (red number, underline), but 402a11–12 are highlighted (B-d1440-25).
6. **Overlapping tap areas.** On a Pixel 7, open `#by=themistius&note=them-1-p1&p=3`. Tap the first "21,8" under the chart: Playwright reports that the second "21,8" button intercepts the tap (`r7/t12s/px7probe.js`). Both links open phil-1 here, so no harm is done this time, but the overlap will send a tap to the wrong place wherever two different links stack.
7. **"none listed" past the held data.** Step to passage 4 (402a10–13). Simplicius and Aquinas read "none listed" on all four lines, and "Who comments on 402a10" says "No note listed". The data simply stops at 402a7 for both (B-d1440-21, B-d1440-25).
8. **Clamp ellipsis looks like an editorial cut.** On an iPhone 13 with long notes as first lines, Themistius part 1 ends "τῇ τιμιότητι τῶ…" and Simplicius 6,35 ends "φαινομένων…" in the text's own colour and glyph (B-i13-04, B-i13-21).
9. **Shortened text shifted.** On an iPhone 13, compare Simplicius 6,35 shortened (B-i13-04) with the full note (B-i13-06). The shortened Greek and English start about 4px right of the lemma.
10. **Blank area and loose rule.** At 1440, pick line 402a4 and use "Read it here" on Themistius 402a4–7. Two thirds of the screen are blank beside the Themistius column, and a column-head rule hangs under the passage band on the right (B-d1440-16).
11. **Stray space.** On an iPhone 13, open Settings and scroll to the end: "on 402a1: 21,8 ." (B-i13-13).
12. **Lemma-only bar drawn solid.** On an iPhone 13, step to passage 3 (402a7–10). Aquinas's ↑ bar for n. 7–8, a lemma-only note, is solid, not dashed (B-i13-18).
13. **12px text in the phone chart.** On an iPhone 13, the chart's citations (`.ct`) and commentator names (`.nm`) are 12px.

## Items per criterion

| Criterion | D | B |
|---|---|---|
| Reading | 4 | 4 |
| Comparison | 3 | 3 |
| Functionality | 4 | 6 |
| UI craft | 4 | 5 |
| Phone | 3 | 4 |
| Scale and honesty | 4 | 5 |
| Buildability | 3 | 2 |
| Restraint | 2 | 3 |
