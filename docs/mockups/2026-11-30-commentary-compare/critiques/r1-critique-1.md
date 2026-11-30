# Round 1, critique 1

Judged at 1440, 1024 and on an iPhone 13 (390px) in Playwright, by tapping through the task, and against `data/commentary.json`. None of the three pages has sideways scroll or script errors. Screenshots and scripts are in `r1/crit/`.

## 1. Scores

Phone is scored 1–10 and counted twice in the total.

| | Reading | Comparison | Functionality | UI craft | Phone (×2) | Scale and honesty | Buildability | Restraint | Total /90 |
|---|---|---|---|---|---|---|---|---|---|
| A, lanes | 6 | 7 | 8 | 6 | 7 | 7 | 7 | 6 | **61** |
| B, folds | 8 | 8 | 8 | 8 | 8 | 7 | 8 | 8 | **71** |
| C, synopsis | 7 | 8 | 8 | 7 | 7 | 8 | 7 | 7 | **66** |

## 2. Per page

### A, lanes

**Phone task.** You arrive on 402a1–4 with Themistius, Philoponus and Simplicius on.
1. Tap the Themistius chip to hide him (1 tap; this step is optional).
2. Tap "Read in full" on phil-1, phil-2, simp-1, simp-2 and simp-3 (5 taps). The other route is Options, then In full, then Options again (3 taps).
3. Tap Next in the bottom bar (1 tap). The page goes to 402a4–7 and the notes opened on 402a1–4 stay open.
4. Tap the back button (1 tap). It goes to `d-solo.html#phil-1`.

That makes 8 taps, or 6 by the Options route. Nothing failed. Every target is 44px or more and nothing depends on hover. The notes come in one column ordered by the line each note begins on, so phil-1, phil-2 and simp-1 follow one another under "Notes beginning at 402a1". You read one note after another and never see two side by side. Aristotle's English is hidden on the phone by default; you turn it on in Options. The Aquinas chip sits off the right edge of the chip strip and nothing shows that the strip scrolls.

**Desktop task.** × on the Themistius lane (1), Notes "In full" (1), the Next button (1), Back (1): 4 clicks. The × is 30×30px.

**Five defects**
1. Lane width on desktop. Each lane is about 238px with three commentators and about 150px with four (lanes right of Aristotle). The Greek runs four or five words to a line. With "First lines" on, notes are cut after three lines.
2. Holes. Rows are aligned by start line, so phil-1 (44 lines) leaves the Simplicius lane empty for about 1,500px and the Philoponus lane is then empty beside simp-2 and simp-3. At 1440 the Aristotle column is also blank below the "Who comments" table (left column, below the fold).
3. Commentators are controlled from three places: header checkboxes, × and ‹ › in each lane head, and on the phone the chips as well. These are three ways to do one job.
4. The phone map (under the chips) shows only citation numbers: "21,8", "6,18". On 402a4–7 it shows "25" twice for phil-3 and phil-4, so the two notes cannot be told apart.
5. Themistius is labelled "¶ 1–2" in the map, the Who comments table and the "Still on" lines. This reads as paragraphs 1–2. In the data, 1–2 are Heinze page numbers whose lines are not yet checked (`1,—2,—`), and the map does not say so.

**Data mismatches**
- Simplicius loses his "(?)" on the phone chips, the phone map heads, the next-passage counts and the Back label. The data's name is "Simplicius (?)" because the attribution is in doubt.
- "Excerpt of 44 lines in print" reads as if the excerpt were 44 lines long. In the data, 44 is the length of the whole note, and the excerpt is shorter.
- Spans, lemmata, citations, lemma-only status, Themistius's parts and the silences all match. Lemma-only notes say "Only the lemma is in this reader so far. The note runs N lines in print."

**Strongest features**
- The "Who comments on 402a1" table (left column, desktop). It lists every commentator, hidden ones included, with Alexander as "Reported by Philoponus 21,8".
- Notes beginning on the same line face each other, and a lane with nothing new says "Still on 22,17 (402a1–4)" or "No note listed on 402a8".
- Sticky chips on the phone show each commentator's note count for the passage.

**Single change.** Drop the row alignment and the clamp on desktop: give each lane its notes in full, top to bottom, and give the lane more width. The map already shows where the notes line up.

### B, folds

**Phone task.** You arrive with Philoponus and Simplicius already open. The page opens the commentator you came from, and Simplicius because his lemma starts on the same line.
1. Choosing the commentators takes 0 taps.
2. Tap "Show the whole excerpt" on phil-1, simp-1, phil-2, simp-2 and simp-3 (5 taps).
3. Tap Next in the bottom bar (1 tap). On 402a4–7 the excerpts are cut short again, and simp-4 and phil-3 need 2 more taps.
4. Tap the back button (1 tap). It goes to `d-solo.html#phil-1`.

That makes 7 taps. Nothing failed, every target is 44px or more, and nothing depends on hover. The "By line" stream puts each Aristotle line as a heading over the notes that begin on it. This is the best phone reading order of the three. Before the first note you scroll past the passage and the census, about 1,500px. On the phone the passage does not stay at the top.

**Desktop task.** No setup, then Next (1) and Back (1): 2 clicks. The notes are in full in two 634px columns.

**Five defects**
1. On the phone's default "By line" view there is no "AI translation" label anywhere on the page. The label is only in the column heads, and those appear only in "By commentator" mode.
2. "Show the whole excerpt" (phone, under each note) has no way back. The expanded state carries across passages for those notes and is lost for new ones.
3. Philoponus's long first note pushes his column far below Simplicius's (reading columns, desktop). Nothing marks which notes are on the same lines once you scroll past the census.
4. With four commentators open at 1440, Aquinas wraps under Themistius (reading columns). The page stops being side by side.
5. The census bars show the range and the citation, and the lemma appears only in a `title` tooltip (census, desktop). A mouse user sees it on hover. On touch it never appears in the census.

**Data mismatches**
- On 402a7–10 the census says "Simplicius (?): No note on 402a7–10" and "Aquinas: No note on 402a7–10". Their notes simp-4 and aq-2 run 402a4–7, so both end on 402a7, a line this passage shares. A marks this as "Still on 7–8" and C as "↑ 402a4–7".
- On 402a7–10 the Themistius placeholder is headed "402a7–10 · In De an. 1–2 (Heinze)", which looks like a span of his. The message under it corrects this.
- All other spans, lemmata, citations, line counts, lemma-only notes, "part 1 of 3" for Themistius and the "(line numbers to be checked)" flags match. Alexander and the Attic exegetes appear as reported rows ("In Philoponus 21,8, on 402a1"), and neither is presented as a commentary.

**Strongest features**
- Arriving from D sets up the comparison without a tap, and the choice is kept from passage to passage.
- The census is the clearest view of how each commentator divides the lines: one row per commentator, bars against a line ruler, a second track for overlaps, and Open and Close beside each row.
- The phone stream is grouped under Aristotle's own lines.

**Single change.** Put "AI translation" (or "English: working draft") on each note on the phone, and give the expanded note a "Show less". The first is an honesty failure on the device the owner reads on.

### C, synopsis

**Phone task.** You arrive focused on 402a1 only. The reading area shows phil-1, phil-2 and simp-1 but not simp-2 or simp-3.
1. Tap "Show the whole passage" (1 tap). It is easy to miss, and without it two of Simplicius's three notes are absent.
2. Tap "Two side by side" (1 tap). The default pair is Philoponus and Themistius.
3. Change the right-hand select to Simplicius (2 taps on a phone). Instead of steps 2 and 3, you can tap View, untick Themistius and tap Done (3 taps).
4. Tap the next-passage button in the bottom bar (1 tap).
5. Tap the back button (1 tap).

That makes 6 taps. Nothing failed and every target is 44px or more. In two-column mode the columns are 172px wide, with 15px text and heavy hyphenation. The commentator names scroll away, so lower down you cannot tell which column is which. When phil-1 ends in the left column, the right column is still running, and the reverse later leaves half the screen empty. The phone map shows only ranges ("a1–4", "a2–3"), and its column names scroll off when you are partway down it.

**Desktop task.** "Show the whole passage" (1, a text link 20px tall), untick Themistius (1), the Next arrow in the header (1, 40×38), Back (1): 4 clicks.

**Five defects**
1. phil-1 has three paragraphs in each language in the data. C prints all the Greek as one block and all the English as another (the Philoponus reading column). A and B keep the paragraphs.
2. The page opens on the line, not the passage (the bar above the reading area). Simplicius's column says "1 note on 402a1" while the table above it shows three notes. Readers will take this for the whole passage.
3. "AI TRANSLATION" is in red capitals on every note. The brief asks for this label to be quiet, and red is meant for small text that matters.
4. At 1024×800 the sticky synopsis takes 385 of 800px, about 48% of the screen, while you read. With four commentators at 1024, the column heads are cut to "THEMIS…" and "SIMPLICI…" (synopsis heads).
5. Phone two-column mode (reading area): narrow columns, no sticky names, and large empty areas where one column ends.

**Data mismatches**
- The paragraph breaks in phil-1 are lost (see defect 1).
- Everything else matches. Each line that a commentator does not touch says "no note". Notes carried in from the previous passage are marked "↑ 402a1–4", notes running into the next passage are marked "402a4–7 ↓", and Themistius's paragraph shows "Continues to 402a22". Each of Themistius's parts has its own incipit, and lines with no part say "Runs on; no part marked". Lemma-only notes say "Lemma only. The note runs 18 lines in the edition; its text is not yet in the reader." C is the only page that lists Philoponus's quotations (De an. 402a10, Phd. 75d, Phys. 184a10, Meta. 980a21), and it keeps "Simplicius (?)" everywhere on screen.

**Strongest features**
- The desktop synopsis. Each note spans its lines with its range, its citation and the start of its lemma. It stays fixed while you read, so who is silent where is visible line by line.
- Tapping a line or a note narrows the reading area to the notes that touch it. The URL keeps the focus and the columns.
- It is the only page that puts two commentators side by side on a 390px phone.

**Single change.** Open on the whole passage instead of the entry line, and keep each note's paragraphs.

## 3. Ranking

1. **B, 71.** B is the only page where arriving from D already shows the comparison the reader wants, and its census is the clearest view of how the commentators divide the lines. It reads well on desktop and on the phone, and its main faults (the missing AI label on the phone, no "Show less") are small to fix.
2. **C, 66.** C has the best desktop comparison and the most honest treatment of silences and carried-over notes. It loses points for opening on one line, for flattening Philoponus's paragraphs, and for a phone side-by-side mode that is too narrow to read in comfort.
3. **A, 61.** A's "Who comments" table and its line-aligned rows are good ideas. On desktop, though, the lanes are too narrow and full of holes to read in, and commentators are controlled from three places.

## 4. What each page should take from another

- **B from C:** a "no note" mark on each silent line in the census, and ↑ and ↓ marks for notes that come in from the previous passage or run into the next one. This fixes B's "No note on 402a7–10". B could also take C's quotations line and keep its passage band fixed at 1024.
- **B from A:** the "Who comments on 402a1" list, including hidden commentators, as a one-line summary above the census. A's per-note "AI translation" label, set small and grey.
- **C from B:** opening on the whole passage with the entry note marked rather than filtered. The phone stream grouped by Aristotle line, in place of 172px columns. The per-commentator Open and Close.
- **C from A and B:** grey sentence-case "AI translation", in place of red capitals.
- **A from B:** full-length notes in columns at full width; drop the clamp and the row alignment on desktop. A single place to choose commentators.
- **A from C:** lemma incipits in the phone map, so that two notes both cited as "25" can be told apart.
- **All three:** the back button always returns to the note you came from (`#phil-1`), even after you have moved on to 402a4–7. It could offer the note at the top of the current passage instead.
