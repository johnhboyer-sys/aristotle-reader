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
