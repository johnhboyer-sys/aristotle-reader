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
- Translation switch (Smith · Wallace) added to the strip and the whole passage; data in data/CHANGES.md.

## 2026-12-01, lens rebuilt and Aquinas contents (owner's go-ahead)

- The lens was rebuilt at the owner's request (thread dff726e8): opened from any word of Aristotle, any word, the commentators' own sentences, no editor's summary. Checks written for the old lens find no opener (`lens-open` word buttons, the three words, "Editor's summary") and now fail without examining anything: D-R1 (lens state), D-C3, D-F3, D-F4 (lens), D-F8 (lens h2: present as #lensH once open), D-F9 (hash: now `lens=402a1.5`, reopens on reload), D-U3, D-U6, D-P1, D-H1, D-H2, D-H3 (lens), D-X2, D-X3, D-P5 (lens states), D-F13, D-U11, D-F14, D-F16. The new opener is any `.wd` button in the strip or the passage (`[data-lens="402a1.5"]`); the panel is `#lens`, rows `[data-test="lens-row"]`, links `a[data-lensgo]`. They need rewriting for the new lens.
- D-U2 counts the chapter heading (h3) in the phone contents sheet as a second heading. Kept as a heading on purpose: chapters are what a reader navigates by (owner's plan, 2026-11-30).
- D-P5's contents failure (Go to line box 36px tall on phones) is fixed: 44px.
- 2026-12-01: B's chart ("How each divides") removed at the owner's word ("ditch it altogether"; it did not work on phones). The Commentators list now opens and closes columns too, since the chart rows did that on desktop. Every B check of the chart, its bars, key and foot (B-C3, B-F5, B-F6, B-F11, B-F15, B-F16, B-H1, B-U3, B-U5, B-U6, B-U14, B-P3, B-P5, B-F-order) is now unfit.
