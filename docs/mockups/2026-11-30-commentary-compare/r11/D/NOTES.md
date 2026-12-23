# D, round 11: Aquinas lecture by lecture (exploration)

`node accept.js r11` reports ALL PASSED. B and `core.txt` are unchanged. I added no tests.

Data, logged in data/CHANGES.md:
- Aristotle's lines now run to 403a2.
- `lectures.aquinas` holds the 14 lectiones, lectio 1's paragraphs n. 1–15, the divisio, Moerbeke's sentences and the lemma targets.
- Aquinas's units follow the divisio leaves, from aq-1 (n. 3–6) to aq-7 (n. 15). aq-2 now holds n. 7 in full, so any check that expects aq-2 to be lemma-only will fail.

Checked in screenshots at 1440 and on iPhone 13:
- Lectio 1 opens in both modes, "Whole passage first" and "Section in view".
- The contents list all 14 lectiones, with lectio 1's division as a collapsible outline.
- n. 6 shows its divisio path in the pinned bar and Bekker marks beside its lemmata.
- Compare from n. 9 opens B on aq-4.

Decisions I was unsure of:
- n. 10 goes with aq-4, because its lines fall in that leaf.
- On wide screens "Section in view" keeps the strip open while reading.
- "Also on" follows each unit's last paragraph.
- Moerbeke appears only on Aquinas's pages.

In B, aq-5 to aq-7 open passage 1, because B's passages end at 402a13. B also labels the full units "excerpt".

## 2026-11-30, after the owner's comments (exploration, not a scored round)

- D-F1 measures scroll from before it focuses the Aristotle switch. The owner asked for that switch to sit in the strip, not the header, so focusing it scrolls the page to the strip before any choice is made. Measured from after the focus, the choice keeps focus on the control and the page still (fixed in render(): focus is kept for any redrawn choice, wherever it sits, and its place on screen held). The check should take y0 after the focus.
- D-R6 and D-P3 fail on the whole passage at the head of Aquinas's lecture: on phones each divisio section's Greek (up to 13 lines, 34 wrapped on iPhone 13) comes before its English. Not fixed yet.
- B-F9, B-H1, B-C6 fail on Aquinas's new units (aq-3 to aq-7) in the comparison view; D-U13 on the quoted line over Next. From the r11 lecture build; not fixed yet.
- Translation switch (Smith · Wallace) added to the strip and the whole passage; data in data/CHANGES.md. Since 2026-12-01 it sits under every section of the whole passage (owner, thread 9322ac92).

## 2026-12-01, lens rebuilt and Aquinas contents (owner's go-ahead)

- The lens was rebuilt at the owner's request (thread dff726e8): opened from any word of Aristotle, any word, the commentators' own sentences, no editor's summary. Checks written for the old lens find no opener (`lens-open` word buttons, the three words, "Editor's summary") and now fail without examining anything: D-R1 (lens state), D-C3, D-F3, D-F4 (lens), D-F8 (lens h2: present as #lensH once open), D-F9 (hash: now `lens=402a1.5`, reopens on reload), D-U3, D-U6, D-P1, D-H1, D-H2, D-H3 (lens), D-X2, D-X3, D-P5 (lens states), D-F13, D-U11, D-F14, D-F16. The new opener is any `.wd` button in the strip or the passage (`[data-lens="402a1.5"]`); the panel is `#lens`, rows `[data-test="lens-row"]`, links `a[data-lensgo]`. They need rewriting for the new lens.
- D-U2 counts the chapter heading (h3) in the phone contents sheet as a second heading. Kept as a heading on purpose: chapters are what a reader navigates by (owner's plan, 2026-11-30).
- D-P5's contents failure (Go to line box 36px tall on phones) is fixed: 44px.
- 2026-12-01: B's chart ("How each divides") removed at the owner's word ("ditch it altogether"; it did not work on phones). The Commentators list now opens and closes columns too, since the chart rows did that on desktop. Every B check of the chart, its bars, key and foot (B-C3, B-F5, B-F6, B-F11, B-F15, B-F16, B-H1, B-U3, B-U5, B-U6, B-U14, B-P3, B-P5, B-F-order) is now unfit.

## 2026-12-01, second session

- "The text this lecture treats": a Bekker line shared by two parts of Aquinas's division is cut at the first Greek word of the later part (divisio `start`), and Smith's English at the words that render it (divisio `smith`); data in data/CHANGES.md. Wallace was already placed by sentence. Checked in screenshots at 1440 and on a phone, Smith and Wallace, no console errors.
- The Contents button stays in the header at every width (owner, thread 4a25bb72). On wide screens it shows and hides the rail (`aria-expanded`, `aria-controls="toc"`), and the choice is remembered; below 1100px it opens the sheet as before. The "Hide" link is gone; a ← at the top of the rail closes it (owner, same thread), focus going to the Contents button.
- `node accept2.js r11` after the first change (before the Contents change): 52 of 146 fail. None come from that change. Beyond the lists above:
  - B checks that test the removed chart or text that sat under it: B-C2, B-C3 (both), B-F8 (counts an h2 for the chart), B-H3 (reported readers under the chart), B-H4 (the editors'-division line), B-H5 (a fifth commentator's chart row), B-H6 (both), B-H7, B-H9, B-U4, B-U12, B-X1 (chart key), B-X3. All unfit now.
  - D-H4 expects Themistius's heading to say the division is the editors'; the owner had that said once, in the contents, instead (thread e07c6682). Unfit.
  - X-1: `accept.js` fails 8, all in B: no chart bar labels (2), no `data-open` on arrival (2, the chart rows carried it), and the sticky chrome on phones covers 151–158px against 130 (4). The book view passes all of accept.js.
- Lens: a note opened from the lens marks the word, as the lens marks it (Next 1). The Open links carry it as `w=<lemma id>`, so the mark holds on phones too, where the lens closes. In a Greek commentator every form of the word is marked (`mark.lx`, only in `note-orig`); in Aquinas, his quotations whose Moerbeke Latin renders the word (`.q.lx`, Latin and English columns). Any link without `w` clears it. Checked by following every Open link for εἴδησις, θαυμασιωτέρων and ψυχῆς at 1440 and on a phone.
- Phones (owner, 2026-12-01, chosen from the "Aquinas on a phone" options page): each Aquinas paragraph comes in the pieces its `cuts` make, Latin and English side by side by default, or one after the other, set in Aa ("Latin and English" / "Greek and English"; remembered as `pl`). The same setting puts every commentator's paragraphs side by side or one after the other, for one design. Side by side, the Bekker marks beside Aquinas's lemmata drop the page ("a1"), which the header gives. Wider screens are unchanged. D-R6 and D-P3 measure the Latin before its English stacked, so they are unfit for the side-by-side default; with "one after the other", no piece runs over 13 lines of Latin on an iPhone 13 (measured), but on an iPhone SE eight pieces run 14 to 16 lines; more cuts would fix that if it matters.
- "Whole passage first / Section in view" moved from the lecture heading to the header, beside the commentary language, shown only in a lecture (owner, thread d41ea67c); on phones it is in Aa. Checked at 1920, 1440, 1240, 1101, 1024 and 901: one line, no overlap. Any check that looked for it in the note heading now needs `#amSeg` or the Aa sheet.
- Fixed (owner's screenshot, 2026-12-01): the contents did not follow the reader in a lecture. The scroll tracker still looked for `.dva` links, renamed `.dvl` when the contents were rebuilt, so it matched nothing, and it marked the whole path where the rebuild marks only the part being read. Now it marks the part being read. Also: in "Section in view" the strip shows a section of the division as the whole passage does, cut at its first and last words (Greek and Smith), so it no longer opens with the end of the section before ("of numbers and surfaces.") or ends with the start of the next ("Further, if what exists"); with "2 lines before and after" it shows whole lines as before.
- The long strip (owner, same screenshot; ruled 2026-12-01, thread 300d69fa on https://claude.ai/artifact/96LXBNeqriBicp8fMMbiEJ, "folded with the expanded version taking up 319 px with just the paragraph's lines"): in "Section in view" the pinned strip is folded until the reader opens it, and stays open, as before, once opened. It shows the lines the paragraph in view expounds, not its whole section, cut at a section's first Greek word where the paragraph opens or closes one, and Smith's English from where the section's begins (its first paragraph) to where the next section's begins (its last). On wide screens the open strip is at most a third of the screen (`calc(33vh - 48px)` for the body, 298px at 900) and scrolls inside; phones keep the old height, since a third of a landscape phone is three lines. Paragraphs that share a line inside a section (n. 11–13 at 402b3 and b7) show the whole shared line, Greek and English, as the data has no word where Aquinas's paragraph turns. Checked for n. 2–15 at 1440: no console errors.

## 2026-12-02, the Dumb Ox print (owner's photos, his copy)

- Foster–Humphries (Yale 1951) translated Pirotta's Latin (Marietti, Turin 1925) with slight emendations, and translated the Latin Aristotle at the head of Pirotta's lectiones, so their "Text of Aristotle" is Moerbeke in English, not the Greek. The Dumb Ox reissue ("légèrement retouchée") restores divisiones textus that Foster and Humphries had shortened or left out, keys numbered blocks of Aristotle to the paragraphs, and has an appendix concording Pirotta and the Leonine (vol. 45, 1984, Gauthier).
- Lectio 1: Aristotle in seven blocks. Block 4, "To ascertain" to "numbers and surfaces", is keyed to §§ 9–10; block 5, "Perhaps the first thing needed", to §§ 11–13. The print's Bekker ranges are rough (402a10–25 for a10–22, 402a25–b9 for a23–b8). The "[5]" after the pointer in § 9 is a reference to block 5, not a footnote. Isidore's §§ 8–10 match the print except for the print's Latin glosses in parentheses and the block numbers.
- So the «ibi, primum autem fortassis» pointer is Pirotta's (and Corpus Thomisticum's), and Pirotta prints Moerbeke as Parma does («Si autem manifestum sit … adhuc multas»: "If, on the other hand, it is clear …, there are still many queries"). Only the Leonine-looking text at aquinas.cc lacks the pointer and ends the sentence at «methodus».
- The reissue's concordance of Pirotta and the Leonine (pp. 261–270): the Leonine counts lines within each chapter, so a Marietti paragraph maps to a line range, e.g. n. 9 = I.1, 142–161; n. 10 = I.1, 161–171; n. 11 = I.1, 172–194. All of it, n. 1–874, is in data/pirotta-leonine.tsv, checked for gaps and for line ranges that run on; the print's own slips are noted per row. The Leonine's Book II runs on to chapter 30, so Pirotta's Book III lect. 1–6 are Leonine II.25–30 and lect. 7–18 are Leonine III.1–12.
- The division at 402a19–23, ruled by the owner on 2026-12-02 after an explainer (https://claude.ai/artifact/HVFq3gJxifa77M8g43atMP): the second difficulty begins at 402a20 (ἔτι πολλὰς, n. 10), and its first part at 402a23 (n. 11). Data in data/CHANGES.md. Also fixed: in the Latin view a Moerbeke sentence beginning on a line shared by two sections showed in both (the first section ended with «Videtur autem», which opens the second); it now goes with the section that begins on that line, in the whole passage and in the strip.
- Foster–Humphries beside the draft (handoff Next 6): Aquinas's English switches by name, "Foster–Humphries · Draft", in the English column's heading on wide screens and in Aa ("English of Aquinas") on phones; remembered as `atr`. Foster–Humphries comes first, as the published translation; the draft stays, since it follows the Corpus Thomisticum Latin sentence by sentence where Foster and Humphries translate Pirotta and sometimes shorten. The lecture heading no longer says "Draft translation"; the contents say which English is showing. Phone pieces follow each translation's own cuts. Data and Isidore's slips in data/CHANGES.md. Checked at 1440 and on an iPhone 13: all fifteen paragraphs, both translations, no console errors.
- Owner, 2026-12-02: finish the book view for one work, De anima, perfecting one commentary at a time (Aquinas first). B and the other commentators wait.

## 2026-12-02, the checks rewritten (owner: "Rewrite the checks")

- `node accept2.js r11`: 6 of 128 fail; 27 retired. A retired check is printed with its reason and never counted as passed.
- The lens checks now open the lens from Aristotle's words in the strip (on phones, after opening the strip), and test what the owner asked of it: each entry a sentence of the commentator's own text held here, the word marked (D-U3, which also replaces DATA-lens, since no page reads `data.lens` now); a commentator who never uses the word gets one line naming the lines held (D-C3, D-H2); Aquinas's row gives the Latin he quotes (D-H1).
- Rewritten for later rulings: D-R6 (side by side, each paragraph's English level with its text, every commentator), D-P3 (one after the other, Aquinas's pieces at most 13 lines), D-H4 (the editors' division said once, in the contents), D-U2 (chapter headings inside the contents list are allowed), D-U13 (Next and "Also on", Quotes and Reports being gone). D-F1 measured the scroll before focusing the control, so focusing it, not choosing, moved the page. D-U11 ran at 1280 for "375", no device here; now iPhone SE.
- New for Aquinas, each first shown to fail on a broken copy of the page or data: DATA-div (the division tiles the lines, each part starts at a word of its line, each paragraph sits in its parts, and the 402a20/402a23 ruling holds), D-A1 (whole passage: every Greek word, Smith's English and each Moerbeke sentence once), D-A2 (strip folded on arrival, opening to the paragraph's lines in at most a third of the screen), D-A3 (no Greek or English twice in neighbouring strips where two parts share a line), D-A4 (Foster–Humphries first, Draft kept after reload), D-A5 (phone pieces follow the cuts of the English shown).
- Fixed in the page, found by the checks: on a phone a paragraph with a single piece (Foster–Humphries n. 5) lost the side-by-side layout; the lens listed a fixed three commentators, so a fifth had no row; its Open links shared names ("Open Philoponus on 402a1 at this place" five times), now "place 2 of 5"; after Open on a phone, focus sat on the note's heading off screen, now on the paragraph opened.
- Still failing, for the owner: D-P3, Foster–Humphries run n. 5 and n. 15 straight through where the draft cuts, so one after the other on an iPhone 13 their Latin runs 17 lines (an iPhone SE was over 13 in eight pieces before). D-X3, the lens's own words run to 99 characters against 80; "Any form of the word counts." is most of the excess.
- Retired with B's chart: 24 B checks, each with its reason. B's other failures stay live for B's turn: B-F9, B-C6, and X-1 (accept.js: B's sticky chrome on phones).
- Owner, 2026-12-02 ("Do your recs", on https://claude.ai/artifact/QQ7kA3A2j3nqu8oTY712cc): Foster and Humphries' English in n. 5 and n. 15 breaks at a semicolon where Aquinas's Latin turns (data/CHANGES.md), so no piece runs over 13 lines on an iPhone 13; and "Any form of the word counts." is cut from the lens, which brings its own words to 71 characters (D-X3 passes). D-P3 still fails on an iPhone SE: nine pieces run 14 to 16 lines in both translations. The ruling did not reach that.

## 2026-12-02, references to other works (owner's comment on Phys. 184a10)

He asked why the Physics tag was in the English only, and said these should open the quoted passage with its context in the sidebar. A reference to another work is now a tag in both columns. In the Greek it goes after the words that name the work (data `after`), because the excerpt cuts the quoted words. It opens the same panel or phone sheet as a De anima reference, with the work's Greek by line, the cited line's number in red, and the English, from `data.others` (see data/CHANGES.md). Check D-Q1 covers it and fails on a copy without the buttons or without the font fix.

The panel's Greek was set in the interface face, whose polytonic accents float on phones (the De anima panel too). It is now in the reading face. Ten De anima lines in aristotle.lines are not NFC; they were left alone.

## 2026-12-02, "Other commentary" lists other commentators only

The owner asked why the commentary on screen also appeared in its own "Other commentary" section. The row was the same commentator's overlapping notes, labelled "this commentary". He agreed to drop it: Previous and Next already reach those notes. `alsoHTML` now skips the open note's commentator, and D-C1 fails if that row comes back (proven on the old code: phil-1 and them-1-p1 both failed).

## 2026-12-02, the Greek column head gives the edition

Owner: 'Do we really need to say "GREEK" here? just give edition: CAG XV, ed. Hayduck (1897)'. With both columns showing, the Greek head is now the edition, year in brackets (`edShow`), and the English head is just "AI translation" (or "Draft translation"). The reference above the lemma drops the edition then, so it is printed once; with one column it stays in the reference. D-F12 was rewritten to check this, and failed on the old page. Aquinas's lecture heads are unchanged.

## 2026-12-02, "AI translation (Draft)", and no Draft for Aquinas

Owner: the label is "AI translation (Draft)", and a click on it explains that we use AI because the published translations are under copyright. "For aquinas, just the actual translation. No ai translation when there is human translation hosted."

- `trLabel`/`trBtn`: the label is a button; on a laptop it opens the small popover (`openPop`), on a phone a sheet ('ai'). It sits in the English column head, or in the reference line when the heads are hidden (one column, a phone, the lens open at mid width: the `.wcol` spans). The same `.wcol` rule now keeps the edition visible on a phone, which the Greek-head change had dropped there.
- Aquinas: `ATRS` holds Foster–Humphries only (it covers all 15 paragraphs); with one choice the head shows his name as text, and the Aa sheet no longer offers a choice. A saved `atr: 'draft'` falls back to Foster–Humphries. The draft English stayed in the data, and B showed it, until 2026-12-23, when it was taken out and B turned to Foster–Humphries (data/CHANGES.md).
- Checks: D-A4 rewritten (Foster–Humphries every paragraph, no choice, nothing named Draft or AI, also with the old choice saved), D-A5 reads Foster–Humphries only, new D-T1 (label and note, laptop and phone), D-F12 now also on iPhone 13. All failed on the old page first.

## 2026-12-02, no yellow in the strip; plain "Simplicius"

Owner: "drop the yellow. plain simplicius." The yellow marked the lemma's words in the Aristotle strip; it repeated the red lemma heading a few lines below and read as "these are the words he discusses". The strip now marks only black (the lines the note discusses) and grey (context). `stripMarks` returns `{out}` only; `.hl` is gone. D-H7 rewritten: no word in the strip has a background, laptop and phone, and failed on the old page first. The "(?)" after Simplicius is dropped in the data (see data/CHANGES.md).

## 2026-12-02, Philoponus whole on 402a1–403a2

27 notes from the TLG (data/CHANGES.md has the source, the ids, and the translation). What the page needed for it:
- Phone labels (owner, on the phone reference line: "too big a gap here... and label them on mobile as Greek: CAG XV, ed. Hayduck (1897); English: AI Translation (Draft). No need for the lang labels on desktop"): with both columns and the heads hidden, the `.wcol` line under the reference gives "Greek: …" and "English: …", one per line; the 44px label button takes `margin:-12px 0`, so the line keeps its height. D-F18, failing first on both phones.
- Contents: the first eight words of a lemma (Hayduck prints some of 25 words); the note head gives it whole.
- The lens's "Which word" choice (εἴδησις · εἴδομαι, first seen now that Philoponus's whole text has forms of both) moved below the fixed top, and its buttons are 44px on phones (D-U6, D-P5 failed on it).
- "Open" from the lens focuses and scrolls to the marked word, not its paragraph, which can now be taller than a phone screen (D-F16).
- Long English words break in a half-width column at 320px ("incommensurable", X-1).
- D-C3 and D-H2 had the old excerpts' gaps written in (Philoponus "does not use" ἱστορία, ἀκρίβεια); updated to the whole text. The lens data was rebuilt from the notes (tools/build_lens.py).

## 2026-12-02, Philoponus: quotations, references, reports

Marked through 403a2 (data/CHANGES.md lists each). One rule for all commentators: a quotation of De anima is dotted with its line tag after it; a reference to another work is a tag after the words that name it, or after the quotation where he names none, opening the passage beside the text. Words he quotes from his own lemma are not tagged, since the lemma stands just above. In 402b9 he walks through the next six lines, so that note carries six tags.

Fixed in D: where two quotations share a paragraph, each tag went after the first quotation's end. markSpan now returns where its own span ends. D-Q2 (new) checks every De anima quotation in the data: dotted in both columns, its tag directly after it, and the line opening with his words marked and any variant underlined. It failed on the old D and on a copy without dots and underlines, and passes now.

## 2026-12-03, Simplicius whole, with his quotations and references

Simplicius now has all 22 of his notes on 402a1–403a2 (CAG XI 6,18–15,23), Greek from the TLG, English an AI draft read against the Greek by Grok, all by the Philoponus route (data/CHANGES.md). No page code changed. His quotations of De anima beyond his lemma and the two works he names with a passage we can find (Parts of Animals, Timaeus) are marked by the same rule; D-Q1 and D-Q2, being data-driven, now examine 50 and 36 cases. D-C1 looked for the lemma "τῶν καλῶν" in lower case; Hayduck's lemma, now used, prints "Τῶν", so the check takes either. B-F12 now fails because simp-4 is no longer an excerpt with a check flag; it is B's, and waits with B.

## 2026-12-03, Themistius whole; Sophonias added

Every De anima commentary in the TLG is now held whole for 402a1–403a2: Themistius (21 parts) and Sophonias (new, fifth commentator, 19 parts) join Philoponus and Simplicius (data/CHANGES.md). The paraphrasers have no lemmata, so their parts are ours, cut where they move on to the next thing Aristotle says; a part keeps its true range even where he takes Aristotle out of order, so two of Themistius's and one of Sophonias's sit out of Bekker order.

Page (outside the core): a part of a paraphrase now has its own `cite` (Heinze's or Hayduck's page and line), read by `citeOf` in the note head, "Also on" and the lens; and its own `quotes`, read by `quotesOf` (Themistius's Plato, Sophonias's Physics). The contents line no longer says Themistius treats the passage "in one paragraph" (Heinze has six). A lens entry's "Open" link now keeps the word before it (`glueLast`): with the longer part citations it wrapped alone (D-U11 caught it at SE and 1024).

Checks: D-Q1 and D-Q2 read quotations from parts too (`quoteUnits`). D-F12 looks for Themistius's checked citation (1,11–24), not "to be checked". NOUSE takes a range across columns (402a1–403a2). Retired, having nothing left to examine: D-H8 (no excerpt has a cut), D-H9 and B-H2 (no unchecked citation).

## 2026-12-03, owner's rulings: SE and the Latin head

- iPhone SE: "Keep it in the checks but we don't make sitewide changes for a small percentage of phones." The SE stays in the layout checks; D-P3 (no Aquinas piece over 13 lines of Latin before its English) is judged at iPhone 13 only. Apple stopped selling the SE in 2025; 375-point screens are older phones.
- Aquinas's Latin column head reads "Corpus Thomisticum", no longer "Latin, Corpus Thomisticum" (thread e96cecae: "it's obvious it's latin"), as the Greek heads give the edition only. New check D-F19, which failed on the old head first.

## 2026-12-03, quotations: option G

Owner, on Philoponus at 402b9–16 ("a bit much"), after seven pictures (https://claude.ai/artifact/Lt8RnNG7ndsd9fJhhuuqm5): "G. let's do that." Not the dots (dots and italic and letter-spacing all looked at and turned down: "not e"; the italic Greek "aren't the most attractive").

- A quotation of Aristotle has a quiet underline in both columns: thin, solid, a pale tint of the text colour, set 5px below, where it was a red dotted line.
- A quotation of a line inside the note's own stretch (its first line up to the next note's) gets the short tag, b10 not 402b10 (`STRETCH`, `stretchOf`, set when the note is drawn and read by `tagFor`). Lines elsewhere in De anima and other works keep the full tag.
- The tag sits 3px from its words. It was a 44px-wide button with a short label centred in it, which left a gap; now the button is as wide as its label and an invisible `::before` reaches 10px either side, so the tap area stays 44px or more.
- D-Q2 rewritten to say all three (solid hairline, the short or full label as the stretch requires, the tag within 9px of its words and reached by a tap just left of its label); it failed on the old page first.

## 2026-12-03, owner's rulings: the passage head in a lecture, and the credits

- "Whole passage first" (https://claude.ai/artifact/7RUFvgsWHsWDqBgnwxV9fK): Greek · Latin · Both · English under every section was "too much"; the passage head stays pinned under the top bar while the passage scrolls instead, the switch at its right end (laptop; on a phone the switch is in the Aa sheet and the head does not pin). Its copy "The text this lecture treats · De an. 402a1–403a2, set out in Aquinas's division" is now "Aristotle · De an. 402a1–403a2" ("Good"). A section's "n. 7" sits by its heading, no longer pushed to the far end of the row. New check D-F20, failed on the old page first.
- Credits: the Latin column head and the contents give the edition, "Marietti, ed. Pirotta (1959)" (`AQ_ED`; data/CHANGES.md), with "Latin:" not "Latin from"; translators carry the year of first publication: Smith (1931), Wallace (1882), Foster–Humphries (1951). D-F19 rewritten to say so, failed on the old page first.

## 2026-12-05, owner's comments and chat on the lecture rail in D

- Contents: the "Lect. N" label at 17px (was 13px), desktop and phone sheet (thread a621a949: "needs to be bigger").
- Phone (≤900px): each division heading carries its whole path, `pathMark` (`.pm`, the rail's marks joined: "3. a. i."), in place of the indent; `.wsub` and `.wsec-h` lose their padding. The Bekker range goes under the heading (`.bk` as a block; in `.wsec-h` it is ordered last at full width). From John's chat: "having the level heading like I. A. i. 2. before description so we don't have to indent", then "put bekker under description". Desktop unchanged.
- The AI translation note (`AI_NOTE`) shortened and the model named (thread 62a71207: "Wordy and awkward. Mention model").

## 2026-12-22, checked, read through, and brought into line with the redesigned site

The checks first ran on the page as John left it on 12-05: all 71 D and data checks passed, so nothing added that day had broken an old check. They did not cover what was added; the ten new ones do.

**Faults fixed.**
- In a lecture the top bar, the page's title and Compare kept naming the lines the page opened at, however far the reader had scrolled. They now follow the paragraph in view (`headPlace`).
- "Go to line" in Aquinas knew only the lecture open. A line of the other lecture held now opens that lecture at the paragraph; a line of one not held is named with its lecture ("429a10 is in Book III, lect. 7, which is not in this mockup"). In lect. 16 the field suggested 402a10, a line it could not find; it now suggests one of its own.
- Phone sheets: the contents showed through a gap above and beside the sheet's fixed head.
- Lens open at 1024: the line number 402a1 was cut at the window's edge.
- Column heads: "AI translation (Draft)" sat lower than the edition beside it.
- A tag under the pointer fell to 4.44:1.
- "Whole passage first": the passage's fixed head was a pale box on the passage's ground.
- Lect. 16's heading gave the wrong last line (data/CHANGES.md).

**Brought into line with the site** (`shared/styles/b.css` on `main`; no ruling touched): its colours by day; its night mode, with the same button and the same saved choice (`ne-theme`; day unless chosen); Gentium Book Plus for the reading text, Greek, Latin and English, at the site's sizes (headings, contents and controls keep Literata and Sofia Sans); a thin line under the bar, the name at normal weight, the switches as plain words with a line under the chosen one, Compare without a box; menus with the site's shadow and its mark for the current item; "Go to line" as an underlined field; side panels 400px; focus rings in the text's colour; hyphens on phones only, by the site's limits.

The older set (`accept.js`) found one fault of the restyle: with the night button added, the phone's bar buttons had been narrowed to 42px. They are 44px again, and the bar fits down to 320px.

**Left as they are, and why.** See `docs/commentary-build-plan.md`, "Where D and the site still differ".

**Checks.** Stale, and corrected: D-Q1 wanted Literata for quoted Greek (the reading face has changed); D-F20 measured the passage switch to the head's outer edge (the head now runs the width of the page; it is measured to the text's edge, and more strictly). New: D-L1 (the 56 lectures), D-L2 (the open lecture's division, Levels A to D), D-L3 (the contents, bar and title follow the reader), D-L4 (path marks on phones, none on a laptop), D-L5 (lect. 16 against `sources/` and `corpus/greek/`), D-L6 (between lectures), D-N1 (night mode), D-N2 (contrast, day and night), D-N3 (the site's colours and faces), DATA-latin. Each was first seen to fail on a copy broken for it. D-L5 reads the repository's texts: run from a copy elsewhere, set `A2_REPO`.
