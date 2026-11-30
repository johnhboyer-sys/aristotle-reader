# Critique 4: rounds 1 and 2 on one scale

Tested in Playwright as an iPhone 13 (390×664, touch, `locator.tap()`), then at 1440×900 and 1024×768. Step shots are in `rN/X/t4/`, still shots in `rN/X/c4-*.jpg`. No page has sideways scroll or script errors. Everything shown was checked against `data/commentary.json`.

## 1. Scores

Each criterion is out of 10. Phone is doubled (out of 20). The total is out of 90.

| Page | Reading | Comparison | Functionality | UI craft | Phone ×2 | Scale and honesty | Buildability | Restraint | Total |
|---|---|---|---|---|---|---|---|---|---|
| A1 | 6 | 7 | 7 | 6 | 10 | 7 | 8 | 7 | **58** |
| A2 | 7 | 7 | 8 | 7 | 14 | 8 | 8 | 8 | **67** |
| B1 | 7 | 6 | 6 | 7 | 12 | 7 | 8 | 7 | **60** |
| B2 | 8 | 8 | 9 | 7 | 16 | 8 | 7 | 6 | **69** |
| C1 | 6 | 7 | 6 | 6 | 12 | 7 | 7 | 7 | **58** |
| C2 | 8 | 8 | 8 | 7 | 14 | 7 | 8 | 8 | **68** |

## 2. Round 2 against round 1

**A, lanes: improved (+9).** On the phone the clipped chip strip and the truncated passage select are gone. There is now a "Who comments on 402aN" list under the Greek, and it includes hidden commentators and Alexander. The phone map no longer squashes lines that have no label: at 402a4–7 in A1, lines 5–7 collapsed into a few pixels. Passage buttons now name the neighbouring range. One thing is the same as before: you still cannot read two commentators side by side on the phone.

**B, folds: improved (+9).** Fold bars now carry the citation as well as the range. The line ruler a1–a4 picks out one line's notes, and the census at 402a5 says "Philoponus: no note", where B1 showed only empty cells. Notes carried in from the passage before are shown ("↑ a1–4 22,17"). A single note can now be closed with "Show less", which B1 lacked. B2 adds a side-by-side view on the phone, and Aquinas is off by default. Against that, the page has more controls, and the code grew from 47 KB to 61 KB.

**C, synopsis: improved (+10).** Notes on the phone are cut to five lines, with "Show the whole excerpt" and "Show less". C1 printed every excerpt in full, which made a 6,250px page. The yellow block fills are gone, and the page opens on the whole passage, not on 402a1 alone. On desktop, Greek and English sit side by side in each column. One thing got worse: with four commentators the phone table is too narrow (see below).

## 3. Round 2 pages

### A2, lanes

**Tasks (phone)**
- (a) 4 taps: Options, untick Philoponus, Done, tap the Themistius label. Themistius pp. 1–2 then reads above Simplicius 6,18, one after the other, not side by side. With Philoponus left on, his two notes sit between them.
- (b) 2 taps: a4–7 ›, then line 5. The list shows "Philoponus: No note listed", and the map shows a gap in the Philoponus lane at row 5. Alexander shows "Reported on 402a1 in Philoponus 21,8".
- (c) 2 taps: map label 22,17 opens the note in full, Greek then English, then "Show less". The page keeps its scroll position after closing, so you land in Simplicius 6,18.
- (d) 5 taps: Options, untick Themistius, ↑ ↑ on Simplicius, Done. The setting survives a reload because it is kept in the hash. It does not survive a fresh visit from D, because nothing is stored.
- (e) 1 tap on "Aquinas (hidden) n. 3–6" adds his lane and opens the note: "The lemma is Moerbeke's Latin of 402a1–4", with "Draft translation" on the English. Alexander is a row in Who comments.
- Desktop: (a) needs 0 taps; three lanes open in full at 1440 and at 1024. (c) needs 1 tap on the 22,17 label. There is no close on desktop, because notes start in full.

**Five main defects**
1. Phone, notes stream: there is no two-commentator view. To compare Themistius with Simplicius you scroll past Philoponus or hide him.
2. Phone, card foot: "Show less" leaves you in the next note instead of on the one you closed.
3. Desktop, reading lanes: Aristotle's text and the map scroll away. Nothing stays in view, and when one lane runs out it leaves a blank column.
4. Small targets: Alexander's "21,8" in Who comments is 26×44. The ‹ › buttons in the desktop lane heads are 32×32 and pale grey.
5. 1024, map and Aristotle head: map labels are cut short ("part on 402…", "next passa…"), and Previous and Next float right above the Greek/Both/English control.

**Data mismatches:** none found. "pp. 1–2" with "line numbers to be checked", 44 and 46 print lines, "Simplicius (?)", lemma-only notes and "Still running / No note listed" all match the data.

**Strengths**
- The "Who comments on 402aN" list, with a citation for each note you can tap.
- Map labels sit on the line each note begins on, with ↑ and ↓ for notes that run in or on.
- A bottom bar with named ranges ("‹ a1–4 · Passage 2 of 4 · a7–10 ›").

**Most valuable change:** a two-commentator view on the phone, like B2's and C2's.

### B2, folds

**Tasks (phone)**
- (a) Side by side, then the two pickers: 3 actions, about 5 taps with the native selects. Themistius and Simplicius then read in two columns of about 175px, set level under each Aristotle line.
- (b) 2 taps: a4–7 ›, then a5 on the ruler. "Notes on 402a5" lists "Themistius 1–2 (Heinze) on 402a4–7 (part 2); Philoponus: no note; Simplicius (?) 7–8; Aquinas (not shown) n. 7–8 Show".
- (c) 3 taps: bar a1–4 22,17, "Show the whole excerpt", "Show less". Closing returns you to the top of the card. Opening jumps you to the middle of the note.
- (d) 5 taps. The setting survives a reload, and a later visit, because it is kept in the hash and in localStorage.
- (e) Tapping "Show" beside "Not shown: Aquinas" shows his fold. Bar a1–4 n. 3–6 opens the note: "Moerbeke's Latin of 402a1–4", with "Draft translation". "Alexander of Aphrodisias · lost · reported · In Philoponus 21,8" opens 21,8 with a Reports section.
- Desktop: Aristotle stays in view at the top, with columns for the open commentators. (c) needs 1 tap on the bar. Notes start in full.

**Five main defects**
1. Top of the phone page: there are too many controls (By line / Side by side / By commentator, First lines / In full, Open all / Close all, a fold toggle for each commentator, the ruler). The first note is about 1,200px down.
2. Phone side by side: the 175px columns wrap the Greek after three or four words, and each pairing needs two native selects.
3. Desktop columns: when a commentator's notes run out, his column is left blank (at 1440, the Themistius column is empty beside Philoponus 22,17). Notes are not level across columns.
4. Small and decorative elements: "Show" (Aquinas) is 33px wide, "Open all" and "Close all" are 48–50px text links, and Aquinas's fold head carries a boxed "LATIN" badge.
5. Fold list: the Attic exegetes get a row of their own, the same as Alexander, though they appear only inside Philoponus 21,8.

**Data mismatches:** the 402a5 census drops "line numbers to be checked" from Themistius's 1–2 (Heinze). The cards keep it. Nothing else.

**Strengths**
- Side by side on the phone, with the pickers fixed at the top and rows level by line.
- The phone keeps the current Aristotle line fixed above each group of notes.
- The settings persist, and "Show less" returns you to the note.

**Most valuable change:** cut the control set (drop "By commentator", drop Open all / Close all, move Length into Options) so the first note is on the first or second screen.

### C2, synopsis

**Tasks (phone)**
- (a) Two side by side, then two selects: 3 actions. Rows are level by line, and an empty side says "Still on 402a1–22".
- (b) 2 taps: a4–7 ›, then the 402a5 line. "Notes on 402a5: Themistius 402a1–22; Philoponus no note; Simplicius (?) 402a4–7; Aquinas 402a4–7 (hidden) Show."
- (c) 3 taps: block 22,17, "Show the whole excerpt", "Show less". Closing returns you to the card.
- (d) 4 taps: Options, untick Themistius, "Move Simplicius earlier", Done. The setting survives a reload because it is kept in the query string. It is not stored for a fresh visit.
- (e) 1 tap on "Show" in the census adds an Aquinas column. His block "a1–4 n. 3–6" opens "Bonorum et honorabilium notitiam opinantes … / Moerbeke's Latin of 402a1–4". Alexander is in the census and in Options as "reported in Philoponus 21,8".
- Desktop: (a) needs 0 taps. At 1440 the table stays fixed and the columns open in full. (c) needs 1 tap on the block, which narrows the notes to its lines. There is no close on desktop.

**Five main defects**
1. Phone table with four commentators: blocks are 31px wide, and labels break ("21, / 8", "7,1 / 5", "Themistiu / s"). The targets are under 44px.
2. 1024×768: the table does not stay fixed, and the reading columns have no heads once you scroll, so you cannot tell whose column you are reading.
3. Phone page order: Aristotle, Smith, the table, the key and the census come before the first note, which is about 1,300px down.
4. Passages 2–4: the carried-in half-line ("ἱστορίαν … τιθείημεν." at 402a4) is not greyed, so the start of the passage is not marked. A2 and B2 grey it.
5. Desktop at 1440: the fixed table takes about 40% of the height while you read. "Back to Philoponus 21,8" stays on the note you came from after you open 22,17.

**Data mismatches:** the census gives Themistius as "402a1–22" where the data's part for a5 is 402a4–7. The "English: AI translation" label sits above the Greek instead of the English.

**Strengths**
- The table shows at a glance how each commentator divides the lines, which the brief asks for.
- The whole-passage census, including hidden and lost readers.
- On desktop, Greek and English sit side by side within each column.

**Most valuable change:** on the phone, stop the table at three columns, either with a fourth column moved below or by asking the reader to choose three. Fix the 1024 column heads.

## 4. Ranking of round 2

1. **B2 (69)**
2. **C2 (68)**
3. **A2 (67)**

B2 is the only page that does every task on the phone with any number of commentators. It also keeps your place: the Aristotle line stays in view, settings persist, and "Show less" returns you to the note. Its weakness is the number of controls, which is easy to cut. C2 shows how the commentators divide the lines better than B2 does, and it is the quietest page, but its phone table breaks at four columns. A2 has the best per-line census but no way to set two commentators side by side on the phone.

## 5. Plain features for the final design

- One passage at a time, by Aristotle's sentences, with a bottom bar on the phone: "‹ a1–4 · Passage 2 of 4 · a7–10 ›" (A2, B2, C2).
- Aristotle's Greek at the top, with the lines of the neighbouring sentences greyed (A2, B2). The current line stays in view above the notes on the phone (B2), and the whole passage stays in view on desktop (B2, C2 at 1440).
- One plain chart of the divisions: a row per Bekker line, a column per commentator, and a labelled block per note giving its range and citation. Notes that run in or on are marked ↑ and ↓, lemma-only notes have a dashed edge, and there are no colour fills (C2, A2's map). On the phone, at most three columns.
- Tap a line to get a census of that line: each commentator's notes, "No note" in words, hidden commentators with "Show", and reported readers (A2 "Who comments", B2 and C2 "Notes on 402a5").
- Notes grouped under the line they begin on, cut to a few lines, with "Show the whole excerpt" and "Show less", and closing returns you to the note (B2, C2).
- Two commentators side by side on the phone, chosen with two pickers fixed at the top and set level by line, with "Still on 402a1–22" where one side has nothing new (C2, B2).
- On desktop, a column per commentator with a fixed head, notes in full, and Greek beside English when the column is wide enough (C2, B2).
- One Options panel: a checkbox for each commentator, ↑ ↓ to reorder, language for Aristotle and for the notes. The settings persist in the URL and in local storage (B2).
- Honest labels: "Simplicius (?)", "line numbers to be checked", "the full note runs 46 lines in print", "Only the lemma is in this reader so far", "AI translation", and "Draft translation" for Aquinas, set at the English (A2, B2).
- Aquinas off by default and shown with one tap. His Latin lemma carries "Moerbeke's Latin of 402a1–4" and is placed on Bekker lines like any other note (all three).
- Alexander in the census as "lost, reported in Philoponus 21,8", opening that note's Reports line. He gets no column or fold of his own (A2, C2).
- "Back to Philoponus 21,8" in the header, following the note last opened (A2, B2).
- Every target at least 44×44. No badges, no view modes beyond "By line" and "Two side by side", no Open all / Close all.
