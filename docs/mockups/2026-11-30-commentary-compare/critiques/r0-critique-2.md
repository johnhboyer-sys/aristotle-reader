# Round 0 critique 2

Reviewer's task: a graduate student preparing a seminar on De anima I.1 wants to know how Themistius, Philoponus and Simplicius each read 402a1–4 and where they differ. Judged from `r0/<X>/desktop.jpg`, `r0/<X>/phone.jpg`, the sketch HTML (static, no scripts in any of the three) and `data/commentary.json`.

## 1. Scores

| | Reading | Comparison | Functionality | UI craft | Phone | Scale and honesty | Buildability | Restraint | Total /80 |
|---|---|---|---|---|---|---|---|---|---|
| A, lanes | 4 | 6 | 4 | 5 | 7 | 4 | 7 | 6 | **43** |
| B, folds | 7 | 5 | 6 | 7 | 7 | 6 | 8 | 8 | **54** |
| C, synopsis | 6 | 8 | 6 | 6 | 4 | 4 | 6 | 7 | **47** |

Defects common to all three desktops: no way back to D and no sign of having come from it (the header names the work, never the commentary or note the reader left); no "AI translation" label anywhere on the desktop pages, although both phone sketches carry one; Themistius's citation is shown raw as "1,—2,—", which reads as a typo rather than "page not yet checked".

## 2. The directions

### A, lanes

**Walk-through.** I arrive at 402a1 with three lanes open. The bar strip tells me Philoponus has a short note on a1 and a longer one on a1–4, Simplicius has three short ones, Themistius one bar down the whole passage. To learn which bar is whose I have to match colour squares at the top of the strip, which carry no names. I read Philoponus on a1: eight lines, then "40 lines more · 21,8", with no sign of where that opens. Simplicius's first note sits beside it, so a1 against a1 works. Philoponus's a1–4 note faces Simplicius's a2 note only by luck; the lanes are not tied to the Aristotle lines, and Philoponus's a6 note already sits level with Simplicius's a3. Themistius gives one truncated paragraph labelled 402a1–22, and I cannot tell which part answers a1–4, although the data has that division. I leave without knowing how to get back to D.

**Five defects.**
1. Bar strip between Aristotle and the lanes: colour alone tells the commentators apart, and dark versus light bars has no key. The brief forbids colour carrying meaning alone.
2. Lanes (right three columns): notes are stacked in their own order, not aligned to the Bekker lines, so a note and the line it discusses can be half a screen apart, and notes on different lines face each other.
3. Every note is cut at about eight lines in a 300px column, and "40 lines more", "17 lines", "Whole paragraph" give no destination. A full note cannot be read here.
4. "Add a lane" panel, lower left: offers Sophonias (Paraphrase, CAG XXIII.1), who is not in the data. That is an invented commentator and a fake control.
5. Header, right: two unlabelled Greek/Both/English switches side by side; the reader has to guess which governs Aristotle and which the commentary. There is also no previous/next passage control and no way to reorder lanes (the order Philoponus, Simplicius, Themistius is neither chronological nor explained).

Also noted: double black rule under each lane head; the note "Click a bar or a line to bring every note on it to the top of its lane" would reorder the lanes under the reader, which is disorienting.

**Strongest features.**
1. The bar strip, once keyed by name, is the quickest picture in the round of how each commentator divides 402a1–13 and where each is silent.
2. Alexander is handled honestly: "Lost. Philoponus reports his reading of 402a1", with no pretend lane.
3. Phone: Aristotle above, a bottom sheet with one tab per commentator and a count ("Philoponus 2", "Themistius ¶"), "AI translation" in the note head, and two large buttons, "Read as a book" (back to D) and "Next note · 402a1–4".

**Single change that would help most.** Align the lanes to the Aristotle lines: each note starts level with its first Bekker line, and the bar strip carries names, so that reading across the screen means reading across commentators on the same words.

### B, folds

**Walk-through.** The page opens on 402a1–4, Greek and English of Aristotle at the top, folds below in the order Themistius, Philoponus, Simplicius, Aquinas ("oldest first"). Each closed fold shows a first line and span chips, so before opening anything I can see Philoponus has notes at 402a1 and 402a1–4 and Simplicius at a1, a2, a3. I open Philoponus and Simplicius. Both read comfortably at a good measure, but the Simplicius note on a1 sits a full screen below Philoponus's, and by then Aristotle's text has scrolled away. Themistius's fold says 402a1–22 ¶ and, in the next passage, "cont. ¶", which is honest about his paragraph. To compare Philoponus a1–4 with Simplicius a2–3 I scroll up and down between them. Each note ends in "…" with no link to the full text in D.

**Five defects.**
1. Open folds stack vertically: two notes cannot be read side by side, and the right third of the page beside each open note is empty while the reader scrolls.
2. Span chips misstate the data. Simplicius shows "402a1 402a2 402a3" where the notes cover a1, a2–3 and a3–4 (the note head also says "402a3 · 7,15"); Philoponus at 402a4–7 shows "402a6 402a6" where the second note is a6–7.
3. The open fold repeats its own first line: "The preface holds a praise of…" appears as the fold summary and again as the start of the note beneath it.
4. Excerpts on the desktop end with "…" and no "read on" or "open in D" link; the phone has "Read on", the desktop does not. There is no back to D in the header and no previous/next passage control apart from scrolling.
5. No commentator is ever marked as silent on a passage, and Alexander does not appear at all; his reading survives only inside Philoponus's prose.

Also noted: the two language switches are again unlabelled (one says Original/Both/English, which hints at its job, the other does not); the phone drops Aristotle's Greek and changes the commentator order from the desktop.

**Strongest features.**
1. Aristotle's passage stays primary: Greek and English at full size above the notes, passages cut at sentences so a4 begins at "δοκεῖ δὲ καὶ" mid-line, handled well.
2. Closed folds give a compact census per passage: who comments, on which spans, with a first line of each. "All open" and "First lines only" make this a fast survey tool.
3. Plain, sturdy controls that match the site: Order "oldest first", Passages "Aristotle's sentences", Aquinas with a quiet LATIN tag, Themistius's continuation marked "cont. ¶".

**Single change that would help most.** Let two or three open folds be set side by side under a passage heading that stays at the top of the screen while the notes are read, so the reader can read Philoponus and Simplicius against each other with Aristotle's lines still in view.

### C, synopsis

**Walk-through.** The table opens with rows 402a1, 402a1–3, 402a3–4 and columns Aristotle, Themistius, Philoponus, Simplicius. This is the fastest answer to the seminar question: in one screen I see each commentator's Greek on 402a1 side by side, and the rows show that Simplicius cuts the text where Philoponus does not. But the row for 402a3–4 has an empty Philoponus cell, which tells me Philoponus is silent on a3–4. He is not: his a1–4 note should span that row, and it stops in the a1–3 row. Simplicius's a2–3 note sits in a row labelled a1–3. I switch to English to check a word and the table loses the Greek altogether, since the only choice is Original or English. Aristotle's own text is broken into lemma-sized pieces with tall gaps between them, so I cannot read the sentence through. The footer "Next rows… Simplicius 1 note · Philoponus 2" is useful, but there is no way back to D.

**Five defects.**
1. Row spans misrepresent the notes. Philoponus 402a1–4 occupies only the a1–3 row, leaving a false gap at a3–4; Simplicius's a2–3 and a3–4 notes are labelled "402a2" and "402a3". A synopsis whose point is to show division and silence must not get those wrong.
2. Aristotle column: the sentence is chopped into fragments separated by up to 300px of blank space, set by the tallest commentary cell. Aristotle stops being readable as continuous text.
3. Header, right: Original or English only, applied to everything. There is no Both, so Greek commentary and Aristotle's English cannot be seen together, and nothing in English mode would say "AI translation".
4. Width: four columns plus Aristotle already use the 1440px page at about 410px each. At 1024px, or with Aquinas ticked, the columns fall under 250px; with long notes expanded ("40 lines more") one row becomes several screens tall.
5. Phone: becomes one commentator at a time with a carousel ("Column 3 of 3 · swipe for Philoponus", page dots). That is D again; the comparison is gone on the phone.

Also noted: "No lemma 1,— Heinze" puts a raw placeholder in the first cell; reorder is by drag only, with no keyboard or button equivalent; the checkbox pills are heavier than the site's segmented controls.

**Strongest features.**
1. Side-by-side Greek of three commentators on the same lemma, at once, at a comfortable size. No other direction lets the student read Philoponus and Simplicius on 402a1 against each other without moving.
2. Rows by lemma make each commentator's division of the text visible as structure, not as a coloured mark.
3. Plain column chooser (checkboxes per commentator, Aquinas marked LATIN and off by default) and the "Next rows" footer, which counts what comes next per commentator.

**Single change that would help most.** Make every note span exactly the rows its Bekker range covers, with nested notes (Philoponus a1 inside a1–4) shown as the nested note first and the long one spanning beneath it, and an empty cell meaning silence only when it is true.

## 3. Ranking

1. **B, folds (54).** It has the sturdiest structure for this data: Aristotle stays primary, closed folds give an honest census of who comments on each passage, and the phone version is the same design in a column. Its weakness is side-by-side reading, which can be added without changing the structure.
2. **C, synopsis (47).** It answers the seminar question fastest on a wide screen, but its row spans already misstate the data on the first three rows, and it collapses into a single-commentator view on the phone. The table form fights overlapping spans, long notes and a fifth column.
3. **A, lanes (43).** The bar strip is a good idea and the phone sheet is the best phone design of the three. On the desktop the lanes float free of the lines, colour carries the meaning, notes cannot be read in full and it invents a commentator.

## 4. What the ideal comparison view would do that none of these does yet

- Return to D at the same note, and open from D at the same lines, with a visible "Back to Philoponus 21,8" in the header.
- Keep Aristotle's lines for the current passage fixed at the top while notes below are read, as D's strip does.
- Put two or three chosen notes side by side at full length, with a plain "Read in full" that expands in place or opens the note in D.
- Give a written coverage list per passage, by name: "402a1: Philoponus 21,8 · Simplicius 6,18 · Themistius ¶ 1 · Alexander, reported by Philoponus 21,8", and "no note" where a commentator is silent.
- Show each commentator's division of the passage as text (their lemmata with Bekker ranges in order), so the different cuts can be read off without colour.
- Use Themistius's `parts` to show which part of his paragraph answers the current lines, instead of one note labelled 402a1–22.
- State status on every note: excerpt with the full length in lines, or lemma only with the length, and "page to be checked" where the citation is incomplete.
- Label the two language controls "Aristotle" and "Commentaries", each with Greek/Latin, Both and English, and mark English of the Greek commentators "AI translation" on desktop as on phone.
- Previous and next passage buttons, with the keyboard doing the same.
- Encode passage, commentators, order and language in the URL so a comparison can be bookmarked or sent to a seminar.
- Copy a citation in standard form ("Philop. In De an. 22,17 ad 402a1–4") and print the comparison for a handout.
