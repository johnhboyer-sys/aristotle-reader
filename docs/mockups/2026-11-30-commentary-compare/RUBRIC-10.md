# What earns a 10: D and B

Merged from `r7/critique-11.md` (C11) and `r7/critique-12.md` (C12). Each item names what to check, where, and how. AUTO items are checked by `node accept2.js rN` under the same id. JUDGE items need a person. `accept.js` must still pass (D-P5, B-P7).

Pages are opened as `rN/D/index.html#by=<commentator>&note=<note id>` and `rN/B/index.html#…`. Devices: iPhone 13 (390×664), iPhone SE (320×568), Pixel 7 (412×839), 1440×900, 1024×768. "Phone" means all three phones unless an item names one.

Data edits allowed by this rubric: `reports[].via` (D-B1, B-B1), quoted spans for De anima self-quotations (D-R3, D-B3), and paragraph breaks placed at the same point in `orig` and `en` (D-R6). No new text.

## D, one commentary as a book

### Reading

- **D-R1** AUTO. At 1440×900 and 1024×768, scrolled to y=600 in phil-1, the header and Aristotle strip together cover at most 30% of the window height. This holds in four states: plain, quoted line shown (402a10 tag), lens open, two more lines shown. (C11 Reading 1, C12 Reading 2)
- **D-R2** AUTO. At 1024 and 1440, in phil-1 with both languages, the Greek column holds at least 45 characters a line. (C11 Reading 2)
- **D-R3** AUTO. In phil-1, the 402a10 tag opens the quoted line (desktop panel and phone sheet). The quoted words πάντῃ δὲ πάντως … are marked. "ἐκείνην καὶ τοῖς ζῴοις ὑπάρχειν." and "owing to the presence within it of soul." are not. (C11 Reading 3)
- **D-R4** AUTO. On every phone, in phil-1 with and without the lens open, no text is smaller than 12.5px: quotation tags, the Quotes and Reports labels, "Editor's summary", word-button tags. (C11 Reading 4, C12 UI 1)
- **D-R5** JUDGE. In a note with both languages, the Greek and English look the same size. Measured x-heights of Literata already agree within 6% at the present sizes (Greek 17.5px, English 17px), so this is an optical check on the screen, not a font-size rule. (C12 Reading 1)
- **D-R6** AUTO. At 390, with both languages, no Greek or Latin block runs more than 13 lines before its English, in any note with text. Long notes get paragraph breaks in the data at the same place in `orig` and `en`. (C12 Reading 3)
- **D-R7** AUTO. In them-1-p1 the heading "On 402a1–4" sets its Bekker number in Sofia Sans, as Bekker numbers are set elsewhere. (C12 Reading 4)

### Comparison

- **D-C1** AUTO. "Also on" has one row per commentator and one per reported reader. In each row every note gives its citation, its range, and the first words of its lemma, or "paraphrase", or "lemma only". On phil-1 the Simplicius row reads "6,18 · 402a1 · τῶν καλῶν καὶ τιμίων …". (C11 Comparison 1, C12 Comparison 2)
- **D-C2** AUTO. "Also on" lists the current commentator's own notes that overlap these lines. On phil-1, Philoponus 22,17 (402a1–4) is listed. (C11 Comparison 2)
- **D-C3** AUTO. A lens row with no passage on the word says so without contradiction. Lens on ἱστορία, Philoponus row: "Not in the excerpt held of his note on 402a1–4 (22,17)". Any link in that row says it opens that note. (C11 Comparison 3)
- **D-C4** AUTO. Changing commentator opens the new commentator's note that covers the current note's first line, the one that starts latest (ties: first in his book); if none covers it, his first note after it. Cases: them-1-p1 → Simplicius opens simp-1; simp-3 → Philoponus opens phil-2; them-1-p2 → Simplicius opens simp-4; aq-1 → Philoponus opens phil-1. (C12 Comparison 1; agrees with accept.js check 6)
- **D-C5** AUTO, added r9. A lens row never quotes text that the note it opens does not hold. Every lens excerpt (split at "…") occurs in the held text of that commentator's notes (check DATA-lens). Where an excerpt lies outside the note the row opens, the row says so, as the Philoponus row on ἱστορία does. Passes on r8 after the coordinator's data fix to aq-1. (C16 D1; D-C3 met in letter only)

### Functionality

- **D-F1** AUTO. At 1440, choosing an "Aristotle above" option by keyboard leaves focus on that control (the menu button or the option) and does not move the page. The choice takes effect. (C11 Functionality 1) Tightened r10: see D-F15 for the commentator menu, the other header menu.
- **D-F2** AUTO. No element carries a `menuitem` role unless it sits in `role="menu"` and ArrowDown moves focus. Plain buttons with `aria-pressed` are preferred. (C11 Functionality 2)
- **D-F3** AUTO. At 1440, Enter on a word button puts focus inside the lens; Escape closes the lens and returns focus to that word button. (C11 Functionality 3)
- **D-F4** AUTO. On iPhone 13 the contents, commentator, Text and lens sheets each keep focus inside for 14 Tabs. (C11 Functionality 4, Phone 2)
- **D-F5** AUTO. At 1440, Escape hides the quoted line. (C11 Functionality 5)
- **D-F6** AUTO. Languages chosen in B reach D. In B choose Notes "English", then follow Back, and separately "Open in the book view": D shows the English only. At 1440 and on iPhone 13. This is also B's requirement. (C11 Functionality 6, B Functionality 3)
- **D-F7** AUTO. At 1440 the first Tab lands on a visible "Skip to the note" link. Enter moves focus to the note. (C11 Functionality 7)
- **D-F8** AUTO. At 1440 the page has one h1, and an h2 in each of the strip, "Also on", the contents and the lens. (C11 Functionality 8)
- **D-F9** AUTO. Opening the lens on εἴδησις writes `lens=` to the hash; a reload reopens the lens on that word. (C12 Functionality 2)
- **D-F10** AUTO. In them-1-p1, "δοκεῖ δὲ καὶ" at 402a4 is grey in the strip, and stays grey after "2 lines before and after". (C12 Functionality 3)
- **D-F11** AUTO. Choosing Alexander from the commentator list (from phil-2) shows the same notice as opening `#by=alexander`. (C12 Functionality 4)
- **D-F12** AUTO. The note head prints the full reference, edition included: phil-1 shows "21,8" and "CAG XV"; them-1-p1 shows "CAG V.3" and "line numbers to be checked". (C12 Functionality 1, reduced; see Dropped)
- **D-F13** AUTO, added r9. At 1440 and 1024, opening the lens from a word in the Aristotle strip and closing it with Escape or Close returns focus to that strip word, on screen. Returning it to the word button at the foot of the note, off screen, fails. (C15 D-new-1; D-F3 met only from the word button)
- **D-F14** AUTO, added r9. At 1440, the links in one lens set have distinct accessible names ("Open Philoponus 22,17", not four links called "Open"), on each of the three words. (C15 noted)
- **D-F15** AUTO, added r10. At 1440 and 1024, choosing a commentator from the header menu by keyboard (focus the name, Enter, Tab to Simplicius, Enter) puts focus on the new note's heading, as Next and the contents do. Focus on the body fails. (C18 D2; D-F1 met in letter only)
- **D-F16** AUTO, added r10. On iPhone 13, tapping "Open" in a lens row leaves focus on something on screen in the opened note (its heading), not on the body. (C17 noted)
- **D-F17** AUTO, added r10. On iPhone 13, from phil-1 scrolled to y=1500, Compare then B's Back returns D within 150px of y=1500. (C17 noted)

### UI craft

- **D-U1** AUTO. At 390 and 320, every "Also on" row puts its first range at the same height in the row (within 3px), on phil-1 and them-1-p1. (C11 UI 1, C12 UI 2)
- **D-U2** AUTO. On iPhone 13 the contents sheet has one heading. (C11 UI 2)
- **D-U3** AUTO. In the lens, "Editor's summary" (or any "editor" wording) appears at most once. (C11 UI 3)
- **D-U4** AUTO. Every outlined control (border on four sides, no fill) has a border of at least 3:1 against the paper, at 1440 and on iPhone 13. This includes unpressed segmented buttons, word buttons, next/previous boxes and the phone Compare button. (C11 UI 5, C12 UI 3)
- **D-U5** AUTO. Every underline on a text button reaches 3:1 ("2 lines before and after"). (C11 UI 6)
- **D-U6** AUTO. On iPhone SE the lens's fixed top (title, words, note) is at most 25% of the screen height. (C12 UI 4)
- **D-U7** AUTO. All text reaches 4.5:1 against its background (3:1 when large), at 1440 and on iPhone 13. (C11 contrast table)
- **D-U8** AUTO, added r8. Bekker numbers keep a lowercase column letter everywhere, also inside uppercase labels: no visible text reads "402A1". Check phil-1 at 1440 and on iPhone 13, with the quoted-line sheet and the lens open ("ALSO ON 402A1–4", "QUOTED: DE AN. 402A10–11" fail). (C14 D2)
- **D-U9** AUTO, added r8. The red dotted underline means one thing: the words a note quotes. No control and no word in the strip outside the quoted line wears the same underline (style and colour). Check phil-1 at 1440 and 1024 after the 402a10 tag: the lens words εἴδησιν, ἀκρίβειαν, ἱστορίαν in the strip must look different from the quoted words. (C13 D1, C14 noted)
- **D-U10** AUTO, added r9. At 1440 and 1024, after the 402a10 tag in phil-1 and a scroll of 300, 600 or 900px, the quoted-line panel neither covers any header control (a click at each control's centre reaches it) nor rises above the header's bottom edge. (C15 D-new-2)
- **D-U11** AUTO, added r9. In the lens, no link wraps alone onto its own line: each link shares a line with other text of its row head, on each of the three words at 390, 375 and 1024 (them-1-p1). (C15 noted, C16 noted)
- **D-U12** AUTO, added r10. A reference tag keeps the punctuation after it on the same line and against its box (gap no wider than the text's own spaces plus 2.5px). phil-1, English only and both, on iPhone SE, Pixel 7 and 1440. ", he seems to turn them away" starting a line on SE fails. (C18 D4)
- **D-U13** AUTO, added r10. At 1440 and 1024, while the quoted line is open, it never lies over the note's Quotes, Reports or Next line at any scroll position where they are on screen. (C17 noted)

### Phone

- **D-P1** AUTO. On iPhone SE each word button shows its line tag (a1, a2, a4) at 12.5px or more. (C11 Phone 3)
- **D-P2** AUTO. On iPhone 13 the link to the commentator's next note comes before "Also on" and within 300px of the end of the note's text. (C12 Phone 3)
- **D-P3** AUTO. D-R6 holds at 320: no Greek or Latin block over 13 lines on iPhone SE. (C12 Phone 2)
- **D-P4** AUTO. D-R4 (type), D-F4 (sheets), D-U1 (Also on rows) and D-R3 (quoted line) hold on the phones named in their checks. (C11 Phone 1–2, C12 Phone 1)
- **D-P5** AUTO, tightened r8. `node accept.js rN` passes (X-1), and on every phone every control inside every sheet and panel state is at least 44×44, wherever it sits in the sheet: the lens on each of the three words (all rows, scrolled or not), the quoted-line sheet, contents, commentators and Text. The 85×16 "Open that note" in the lens on ἱστορία fails. (C14 D1, D-P5 met in letter only)

### Scale and honesty

- **D-H1** AUTO. Lens on ἀκρίβεια, Aquinas row: no "does not use the word" (his excerpt has *certior*). (C11 Honesty 1)
- **D-H2** AUTO. Every "does not use the word" line in the lens speaks of the excerpt ("in this excerpt"), not "here". (C11 Honesty 2)
- **D-H3** AUTO. With a fifth live commentator in a copy of the data, at 390 and 1440: no sideways scroll, no script error, he is in the commentator list (no clipped entry), in "Also on" on phil-1, and in the lens on εἴδησις, which does not overflow. (C11 Honesty 3)
- **D-H4** AUTO. Themistius's part notes say the division into parts is the editors', not his, and never "this reader's" (them-1-p2 head). (C12 Honesty 1, C11 B Honesty 3)
- **D-H5** AUTO. On phil-2 the Alexander row in "Also on" reads "reported by Philoponus 21,8, who cites Plutarch": the citation follows Philoponus, never Plutarch. (C12 Honesty 2) Tightened r10: wherever a reported reader's source is named, on either page (the note's Reports line, notices, "Also on", the commentator sheet, B's Settings and chart), the reporter cites it: "reported by Philoponus 21,8, who cites Plutarch" or "as Plutarch reports". "Alexander of Aphrodisias (commentary lost), citing Plutarch" fails, since it makes Alexander cite a writer two centuries later. Checked on D phil-1 (1440, iPhone 13), D #by=alexander and B Settings. (C18 D3)
- **D-H6** AUTO. Lemma words that differ from the text shown are marked in the lemma: phil-6 (ἔπειτα for εἶθ’), phil-10 (δὴ for δὲ), simp-3 (περὶ ψυχῆς for περὶ τῆς ψυχῆς), phil-8 (χαλεπώτατόν ἐστι for ἐστὶ τῶν χαλεπωτάτων). Elision alone is not marked: phil-1 and simp-2 have no marks. (C12 Honesty 3)
- **D-H7** AUTO. The strip highlights only words that appear in the lemma (phil-8, phil-1). (C12 Honesty 3)
- **D-H8** AUTO. "… marks a cut" appears only on notes whose text shown contains "…" (simp-1 has none). (C12 Honesty 4)
- **D-H9** AUTO. Every unchecked citation shown (pp. 1–2, pp. 7–8) carries "line numbers to be checked" or a mark explained as such, including "Also on" rows. (C11 B Honesty 1, applied to D)
- **D-H10** AUTO, added r9. The quoted-line view for phil-1's 402a10 marks only words Philoponus writes in his quotation (πάντῃ δὲ πάντως χαλεπώτατόν ἐστι λαβεῖν τινα πίστιν περὶ αὐτῆς) and shows his χαλεπώτατόν ἐστι, as text or as words marked with the variant mark. Marking τῶν χαλεπωτάτων, Aristotle's order, as his fails. At 1440 and on iPhone 13. (C16 D2)
- **D-H11** AUTO, added r10. In the 402a10 quoted-line view the English marks only words Philoponus takes over, or none. "is one of the most difficult things in the world", Smith's English for ἐστὶ τῶν χαλεπωτάτων, is never marked. At 1440 and on iPhone 13. (C18 D1; D-H10 met in letter only)

### Buildability

- **D-B1** AUTO. A reported reading's source comes from `reports[].via` in the data, not from the English. With a copy of the data where `via` is "Testvia" and the English says "as Testsource says", D shows Testvia only. (C11 Buildability 1, C12 Buildability 1)
- **D-B2** AUTO. D and B carry one shared core (Bekker parsing, units, citations, ranges, reports) as a block between `/* core */` and `/* /core */`, byte-identical in both files. Neither page defines `rng` outside it. (C11 Buildability 3, C12 Buildability 2; see Conflicts for why not a separate file)
- **D-B3** JUDGE. Quotations in the Greek are marked from quoted spans held in the data, or not marked at all. No fuzzy word-run matching against Aristotle's lines (`markGreek` today). (C11 Buildability 2)
- **D-B4** JUDGE. The lemma check in D-H6 compares the lemma's words with the lines of the note's own range only. No word alignment. (C12 Buildability 3)

### Restraint

- **D-X1** AUTO. The sentence "Red tags give the source of a quotation; dotted text is the quotation…" is gone. (C11 Restraint 1, C12 Restraint 1)
- **D-X2** AUTO. The word buttons carry a label of at most 30 characters ("Lens"), and with the lens open "on one word" appears at most once on the page. (C11 Restraint 2, C12 Restraint 2)
- **D-X3** AUTO, tightened r8. Everything in the lens except the commentator rows, the word buttons and Close is at most 80 characters, wherever it sits (inside the `lens-top` hook or below it). The sentence "Oldest first. The line under each name is the editor's summary. Aquinas reads Moerbeke's Latin word, …" fails. Checked on εἴδησις at 1440 and on iPhone SE. (C11 Restraint 3; C13 letter-only 1)

## B, commentaries compared

### Reading

- **B-R1** AUTO. At 1440×900 and 1024×768, scrolled 400px into the notes, all sticky chrome (header, passage band, column heads) covers at most 25% of the window. (C11 Reading 1, C12 Reading 2)
- **B-R2** AUTO. With four commentators open: at most 3 columns side by side at 1440 and 2 at 1024; no column wraps under another; every open commentator not shown side by side is named in a notice; note text holds at least 40 characters a line. (C11 Reading 2, C11 Functionality 2, C12 Comparison 2)
- **B-R3** AUTO, tightened r8. All text reaches 4.5:1 (3:1 when large), at 1440 and on iPhone 13. The words outside the sentence in the passage panel are the known failure (2.98:1). (C11 Reading 3) This also holds on arrival from a lemma-only note (`#by=philoponus&note=phil-8`), where the current bar is drawn: its range and citation now read 1:1 and 1.38:1. (C13 letter-only 2)
- **B-R4** AUTO. On iPhone 13 every note's meta takes at most two lines (Themistius part 2). (C11 Reading 4)
- **B-R5** AUTO. On iPhone 13 a shortened note does not end in a "…" made by line clamping. It ends in a fade or an interface mark. Also scored under Scale and honesty. (C12 Reading 1)
- **B-R6** JUDGE. Greek and English look the same size, as D-R5. (C12 Reading 3)
- **B-R7** AUTO. On iPhone 13 shortened text starts within 1px of its lemma's left edge (simp-2). (C12 Reading 4)

### Comparison

- **B-C1** AUTO. On iPhone 13 with Philoponus and Simplicius chosen: phil-1 and the lemma and first line of simp-1 fit on one screen together; Philoponus 22,17 and Simplicius 6,35 start less than one screen apart. (C11 Comparison 1, C12 Comparison 3)
- **B-C2** AUTO. On iPhone 13, tapping 402a2 in the line row shows a list naming every chosen commentator (Themistius, Philoponus, Simplicius) with his note or status, within 300px under the sticky bars and before any note text. (C11 Comparison 2)
- **B-C3** AUTO, tightened r8. On iPhone 13, every chart bar label on passages 1–4 shows a range or citation, never a bare ↑ or ↓. (C11 Comparison 3, C12 UI 5) The range is visible, not only present in the page: some digit in each label reaches 3:1 against the bar. Also checked on arrival from phil-8 and aq-2 at 1440 and on iPhone 13, where the current bar is lemma-only. (C13 letter-only 3)
- **B-C4** AUTO. At 1440, "Who comments on 402a2" gives the first words of the lemma for each note (Philoponus, Simplicius). (C11 Comparison 4)
- **B-C5** AUTO. At 1440 with Philoponus and Simplicius open: phil-1 and simp-1 (both on 402a1) start at the same height (within 2px); simp-2 (402a2) starts below the end of all notes that start on 402a1. (C12 Comparison 1)
- **B-C6** AUTO, added r8; tightened r9. Arriving from D at 1440, the page opens at least two columns on the first screen whenever another chosen commentator has a note overlapping the came-from note's lines. Every note is checked; today 12 of the 18 that have such a neighbour open one column (simp-3 opens Simplicius alone, though Philoponus 22,17 covers 402a1–4). (C13 B5) Tightened r9: a column counts only if it shows on the first screen its head and some note, end mark or status below the sticky bars. A column whose content lies 3,000px up in an earlier row does not count. Today phil-2, phil-4, phil-7, phil-10 and simp-3 fail. (C15 letter-only)

### Functionality

- **B-F1** AUTO. On every phone, on passages 1–4 and in Settings: no two controls' hit areas overlap, and a tap on the centre of each control reaches that control. (C11 Functionality 1, C12 Functionality 5)
- **B-F2** AUTO. At 1440, with Notes "Both" focused, ArrowRight does not change the passage. (C11 Functionality 4)
- **B-F3** AUTO. The Long notes control exists on both layouts or on neither. (C11 Functionality 5)
- **B-F4** AUTO. On the phone, `open=` either changes the page or is not written to the URL. (C11 Functionality 6)
- **B-F5** AUTO, tightened r8. At 1440, at most 20 Tabs from the top reach the first note, and the chart bars stay usable by keyboard: within 40 Tabs focus reaches a bar, an arrow key moves focus to another bar, and Enter on it puts focus in that bar's note. Taking the bars out of the tab order (`tabindex="-1"`) fails. One tab stop for the chart with arrow keys inside it meets both halves. (C11 Functionality 7; C13 letter-only 5)
- **B-F6** AUTO. One control per job. At 1440 the line row above the chart holds no controls (Aristotle's lines pick a line) and each chart row has one open/close toggle. On the phone the line row picks a line and the passage lines are not buttons. (C11 Functionality 7, C12 Restraint 1)
- **B-F7** AUTO. Every control whose text is only numbers ("21,8") has a distinct accessible name that says whose it is ("Philoponus 21,8, report of Alexander"), at 1440 and on iPhone 13. (C11 Functionality 8)
- **B-F8** AUTO. At 1440 there is one h1 naming the work and passage, an h2 in each column and at least one more for the chart. (C11 Functionality 9)
- **B-F9** AUTO. Arriving from D (`#by=…&note=…&cm=both&ar=both`), the note you came from starts within 0–160px under the sticky bars on first paint. Every note on iPhone 13 and 1440; five notes on SE, Pixel 7 and 1024. (C12 Functionality 1, C12 Phone 4)
- **B-F10** AUTO. On iPhone 13, after "Read in full" and a scroll into that note, a reload keeps the note open and the same note in view. (C12 Functionality 2)
- **B-F11** AUTO. At 1440, with 402a10 picked and the pointer resting on the 402a11–12 bar, only 402a10 is highlighted. (C12 Functionality 3)
- **B-F12** AUTO. Copy reference keeps every caution once. them-1-p1 copies "Themistius, In De an. pp. 1–2, line numbers to be checked (CAG V.3, ed. Heinze 1899), paraphrase of De anima 402a1–22, part on 402a1–4": "to be checked", "402a1–22", "part", and "Heinze" once. simp-4 keeps "to be checked". Also scored under Scale and honesty. (C12 Functionality 4)
- **B-F13** AUTO, added r8. Focus never falls to the page body after an action. Escape in Settings returns focus to the control that opened it (1440 and iPhone 13); Enter on a passage line (402a3) leaves focus on the line or in the list it opens; Enter on Next passage leaves focus on a control or the new passage's heading. (C13 B3, C14 B3)
- **B-F14** AUTO, added r9. "Read in full" and "Show less" keep focus on the note: after Enter on either, focus is on the toggled control or inside that note, never on the body. The preview text is readable to a screen reader (not hidden inside a button named by `aria-label`). "Read in full" carries `aria-expanded="false"` and "Show less" `aria-expanded="true"`. phil-1 at 1440 and on iPhone 13, First lines. (C15 B-new-1; B-F13 met in letter only)
- **B-F15** AUTO, added r10. A bar for a commentator who is open but not shown side by side does something visible. By mouse and by Enter it brings his note into view (as a column or otherwise), and by keyboard it puts focus in the note. Checked at 1024 on the default arrival from phil-1 (Simplicius) and at 1440 with four open (Aquinas). Marking the bar current and stopping fails. (C17 B-new-1)
- **B-F16** AUTO, added r10. Jumps made from the top of the page land below every sticky bar, at 1440 and 1024 (`#p=1&c=…&open=…`). After a click or Enter on the simp-2 bar, the note's citation line and the end of its lemma are on screen below the sticky bars. After a click on line 402a2 or Enter on 402a3, the "Who comments on" heading and its first row are on screen below them. (C17 B-new-2; B-F5 and B-F13 met in letter only)
- **B-F17** AUTO, added r10. After "Read in full" by keyboard, focus is on something on screen within 300px of the note's top: the toggle's place or the note itself. "Show less" at the note's foot, off screen, fails. phil-1 at 1440 and on iPhone 13. (C17 B-new-3; B-F14 met in letter only)
- **B-F18** AUTO, added r10. A "Still on …" status in a column or line group is a link to the note it names. Arrival from simp-3 at 1440 and on iPhone 13. (C17, B-C6 in spirit)

Also scored here: D-F6 (languages reach D).

### UI craft

- **B-U1** AUTO. At 1440 every column ends with an end mark ("No more notes from Themistius on these lines"). (C12 UI 1)
- **B-U2** JUDGE. At 1440, pick 402a4, use "Read it here" on Themistius 402a4–7, and scroll: no column head or its rule is left hanging under the passage band once its column has ended. (C12 UI 2)
- **B-U3** AUTO. On iPhone SE, passage 4, every lemma-only bar has an opaque fill, so the chart's column rules do not cross its label. (C11 UI 1)
- **B-U4** AUTO. On iPhone 13 with the web fonts blocked, no chart name clips and the page does not scroll sideways. (C11 UI 2, C11 Both 1)
- **B-U5** AUTO. The entries under the chart are a list, one entry a line, at 1440 and on iPhone 13. (C11 UI 3)
- **B-U6** AUTO. Punctuation after an inline button sits at normal spacing (no gap wider than the text's own spaces plus 2.5px): "21,8." in Settings, "21,8 · Attic" under the chart. (C11 UI 4, C12 UI 3)
- **B-U7** AUTO. Disabled controls shown (Previous on passage 1, ↑ and ↓ in Settings) reach 3:1, or are hidden. (C11 UI 5)
- **B-U8** AUTO. Outlined controls have borders of at least 3:1, as D-U4. (C11 UI 6)
- **B-U9** AUTO. On iPhone 13 the current note's left edge (its rule) sits 6–16px from the screen edge. (C11 UI 7)
- **B-U10** AUTO. Underlines on text buttons reach 3:1, as D-U5. (C11 UI 6, contrast table)
- **B-U11** AUTO, added r8. Bekker numbers keep a lowercase column letter, also inside uppercase labels: "HOW EACH DIVIDES 402A1–4" fails. Passages 1–4 at 1440 and on iPhone 13, and Settings. (C14 B1)
- **B-U12** AUTO, added r8. On arrival from each lemma-only note (phil-5 to phil-10, aq-2), at 1440 and on iPhone 13, the current bar shows its range, and all its text reaches 4.5:1 against the bar. (C13 B1)
- **B-U13** AUTO, added r8; check repaired r9 (it now measures against the label inside the button, so a preview held in the button is examined). "Read in full" does not cut through a line of text: no glyph that the button overlaps sideways straddles the button's top edge. On every phone, and at 1440 with First lines, for phil-1's passage. (C13 B2)
- **B-U14** AUTO, added r9. In the chart no rule or bar border runs through a glyph of text that sits on no opaque fill of its own, on passages 1–4 on every phone. On iPhone SE, passage 4, the a10–a11 rule through "not held here" fails. (C16 B1; B-U3 met in letter only)
- **B-U15** AUTO, added r10. On iPhone SE every segmented control in Settings fits inside its frame: no button ends past the group's edge ("English" runs 14px past it today). (C17 B-new-5)

### Phone

- **B-P1** AUTO. On iPhone 13, from 55% down the page, a next-passage control at least 44×44 is on screen, and one tap moves to the next passage. (C11 Phone 1)
- **B-P2** AUTO. On iPhone 13, passage 1 with three commentators and long notes shortened is at most 3,500px tall. (C11 Phone 2)
- **B-P3** AUTO. On every phone no text is under 12.5px, and none in the chart under 13px (passage 1, passage 3, Settings). (C11 Phone 3, C12 UI 4)
- **B-P4** AUTO. On iPhone 13 and Pixel 7, Back names its target ("‹ Philoponus 21,8"). "‹ Back" alone is allowed only below 340px. (C11 Phone 4, C12 Functionality 6)
- **B-P5** AUTO. On iPhone 13, after a tap on the simp-2 bar takes you to the note, a control on screen brings back the chart in one tap. (C11 Phone 5)
- **B-P6** AUTO. B-F1 and B-F9 hold on every phone; B-C1, B-C2 and B-F10 hold on iPhone 13. At 320 the last three are looked at by a person. (C12 Phone 1–3)
- **B-P7** AUTO. `node accept.js rN` passes. (X-1)
- **B-P8** AUTO, added r8. With Notes in English and long notes shortened, each shortened note shows at least two whole lines of English inside its box on every phone (simp-2 and phil-1 arrivals); no note is reduced to one cut line and stray specks. (C14 B2)
- **B-P9** AUTO, added r8. On every phone, on passages 1–4, each passage line's Bekker number ends at least 2px before its first Greek letter ("402a10" overlaps ἐκείνην on passage 4 today; on SE the first numbers of 402a1, 402a4 and 402a7 touch their words). (C13 B4)
- **B-P10** AUTO, added r10. On every phone, on arrival from D for every note, no text shows in any gap between the sticky header and the passage band. Today a 12px strip shows half-letters of the chart key in 47 of 57 arrivals. (C17 B-new-4)

### Scale and honesty

- **B-H1** AUTO. On passage 4 the chart rows of Simplicius and Aquinas say "not held here", not "none" or "none listed"; the key gives each commentator's held range ("Simplicius: notes held on 402a1–7 only"). The key's last entry is no longer "none listed: no note listed". (C12 Honesty 1, C11 UI 8)
- **B-H2** AUTO. Every unchecked citation shown (pp. 1–2, pp. 7–8: bar labels, status lines, the who-list, Back) carries "line numbers to be checked" or a mark explained as such, at 1440 and on iPhone 13. (C11 Honesty 1, C12 Honesty 2)
- **B-H3** AUTO. Reported readers are listed under the chart on passage 1 only, where they are reported, and in Settings. (C11 Honesty 2, C11 Restraint 3, C12 Restraint 2)
- **B-H4** AUTO. Themistius's parts are called the editors' division (or "the division into parts is ours"), never "this reader's division". (C11 Honesty 3)
- **B-H5** AUTO. With a fifth live commentator in a copy of the data, at 390, 1024 and 1440, all five chosen and open: no sideways scroll, no script error, a chart row for him, no clipped chart name, no wrapped column, and he is in Settings. (C11 Honesty 4)
- **B-H6** AUTO, tightened r9. Every bar of a lemma-only note is dashed, also when it runs in from another passage (passage 3: aq-2, phil-8). (C12 Honesty 3) Tightened r9: on arrival from each lemma-only note (phil-5 to phil-10, aq-2; 1440 and iPhone 13) the current bar still shows a dashed edge at 3:1 or more against its own fill; ink dashes on an ink fill fail. (C15 letter-only)
- **B-H7** AUTO, tightened r8. Lemma variants are marked as in D-H6, on the same six notes. The mark looks like D's variant mark (same line, style and colour), never like D's quotation mark, and its meaning is stated in visible text on the page (a key or caption such as "Underlined: the lemma differs here from the text"), not only in a `title`. Checked on simp-3 at 1440 and on iPhone 13. (C12 Honesty 4; C13 letter-only 4, B6)
- **B-H8** AUTO. Wherever Alexander and Plutarch are named together (chart, Settings), the entry reads "reported by Philoponus 21,8 … who cites Plutarch". (C12 Honesty 5)
- **B-H9** AUTO, added r9. On passage 3 (402a7–10), Themistius's chart row calls no line silent ("no note", "none", "not held"): part 2 runs to 402a7, his paragraph runs on, and part 3 starts at 402a10. Units that start on the passage's last line count as touching it (`renderCensus`). At 1440 and on iPhone 13. (C16 B2)

Also scored here: B-R5, B-F12.

### Buildability

- **B-B1** AUTO. The `VIA` constant goes; the source comes from `reports[].via`. Checked as D-B1, on B with Settings open. (C11 Buildability 1, C12 Buildability 1)
- **B-B2** AUTO. No dead CSS: every class named in the stylesheet is used by the page (today `.pbar`, `.c3`, `.c4`, `.k-x` are not). (C11 Buildability 3)
- **B-B3** JUDGE. Every state key has a visible effect on both layouts (`open` on the phone is checked by B-F4). (C11 Buildability 3)
- **B-B4** JUDGE. Row alignment (B-C5) uses only each note's starting Bekker line. (C12 Buildability 2)

Also scored here: D-B2 (shared core).

### Restraint

- **B-X1** AUTO. Explanations are said once. At 1440 on them-1-p1: "division" appears at most once on the page; the notes repeat neither "no lemma" nor the division notice; no meta says "the full note runs"; the key is one block of one line. (C11 Restraint 2)
- **B-X2** AUTO. The key holds the symbols only; "pick a line to see who comments on it" is gone. (C12 Restraint 3)
- **B-X3** AUTO, added r10. The chart key names only marks that the chart or notes show on that passage: dashed (a dashed bar), ↑ and ↓ (a bar so labelled), underlined (a lemma variant on the page), ¶, not held. Passages 1–4 at 1440. (C18 noted)

Also scored here: B-F6 (one control per job), B-H3 (reported readers once).

## Conflicts and how they were decided

- **Sticky limits.** C11 asks 35% for D and 30% for B; C12 asks 30% and 25%. The stricter figures are taken (D-R1, B-R1): the brief keeps Aristotle primary, and a folded strip that opens in one tap keeps him there.
- **Phone type.** C12 allows 12px; C11 asks 12.5px. 12.5px is taken, and 13px in the B chart, where C12 asks it (D-R4, B-P3).
- **Columns.** C11 limits columns to 3 at 1440 and 2 at 1024; C12 accepts four side by side or a notice. The brief asks to read "two or three notes against each other", so the limit holds and the notice names the rest (B-R2).
- **Row alignment against blank space.** C12 wants notes on the same line level across columns (Comparison) and no blank area over one screen (UI craft). Alignment makes such gaps. Comparison wins; each column ends with an end mark so a gap reads as an end (B-C5, B-U1). The one-screen limit is dropped.
- **"Also on".** C12 wants one row per commentator; C11 wants each entry to say what the note is on. Both are kept (D-C1).
- **Arrival from D.** accept.js asks for the note within two screens; C12 asks for its head under the sticky bars, with a one-line pointer as a phone alternative. Landing on the note keeps the reader's place, which the brief requires, so the strict form is taken (B-F9).
- **Line picking.** Both critics want one control. On desktop Aristotle's lines pick a line; on the phone the 44px row does, since wrapped Greek lines are a poor target (B-F6).
- **Quotation marking.** C11 asks to drop fuzzy Greek marking unless the data has spans; C11 also wants the quoted-line view to mark the quoted words. Both need spans in the data, so the data carries them (D-R3, D-B3).
- **Shared code.** Both critics ask for one shared module file. The brief requires one self-contained HTML file per version. The shared code is therefore one block, byte-identical in both files (D-B2).
- **Red-tag sentence.** C11 drops it; C12 shows it once a visit. Dropping is plainer and needs no stored state (D-X1).
- **Menus.** C11 allows real menus or plain buttons. Both pass D-F2; plain buttons are preferred by the brief.
- **Next note against "Also on".** C12 moves the next-note link above "Also on". The brief reads D as a book, so it is kept (D-P2).

## Dropped

- **C11 D UI 4, work name as the header title.** The owner chose D as drawn (`ref/d-solo.html`: the commentator's name is the title, the work beside it). The owner's choice is more specific than the brief's general header rule.
- **C12 D Comparison 3, Aquinas's Latin words linked to the lens.** It needs word alignment between Latin and Greek, which the brief rules out, and it would be a second control for a job the word buttons already do on Aquinas's page.
- **C12 D Functionality 1, a Copy reference button in D.** D-F12 asks instead that the note head print the full reference, which a reader can select and copy. A button adds a control the brief does not ask for.
- **C12 D Reading 1, Greek set about 1px larger than English.** Measured x-heights already match within 6%, and 1px more would widen the gap. The aim is kept as a judgment (D-R5, B-R6).
- **C11 Both 1, local fallback fonts with `size-adjust`.** This is a means. The outcome, nothing clipping before the fonts load, is kept (B-U4).
- **C12 B UI 1, no blank area over one screen beside a long column.** It contradicts row alignment (see Conflicts).
- **C12 B Reading 1, "Read in full (14 lines)".** The line count is an example, not a need; the fade marks the cut (B-R5).
- **C12 B Comparison 2, all four columns side by side at 1024.** At 1024 four columns hold about 33 characters a line, which fails B-R2.
- **C11 B Functionality 2, "or the page says which commentator is shown below".** A column wrapped under another is not allowed (B-R2).

## Defects

Each defect is tagged with the item it breaks. Steps are the critics'.

### D

1. **Focus lost after a menu choice.** At 1440, Tab to "Aristotle above", press Enter, then Space. Focus goes to `body` and the page scrolls. (C11 D1) → D-F1
2. **Menu roles without menu keys.** Options have `role="menuitemradio"`, `#pop` has no `role="menu"`, ArrowDown does nothing. (C11 D2) → D-F2
3. **The lens does not take focus.** Focus a word button under "Also on", press Enter: the lens opens, focus stays on the button. (C11 D3) → D-F3
4. **Phone sheets let focus escape.** iPhone 13, open Contents, press Tab 11 times: focus leaves the sheet. (C11 D4) → D-F4
5. **Escape does not hide the quoted line.** phil-1 at 1440, click the 402a10 tag, press Escape. (C11 D5) → D-F5
6. **The whole quoted line looks quoted.** phil-1, tap 402a10: "ἐκείνην καὶ τοῖς ζῴοις ὑπάρχειν." looks like the quoted words. (C11 D6) → D-R3
7. **Aquinas is said not to use a word he uses.** Lens on ἀκρίβεια, Aquinas row: "He does not use the word certitudo here" above *certior*. (C11 D7) → D-H1
8. **A lens row contradicts itself.** Lens on ἱστορία, Philoponus row: "22,17 · Open" beside "No passage on this word in the text held here." (C11 D8) → D-C3
9. **The strip covers half the screen.** 1024×768, them-1-p1 or phil-1, scroll 600px: the strip ends at 367px (48%); 57% with the quoted line. (C11 D9, C12 D8) → D-R1
10. **Narrow columns at 1024.** The Greek column is about 320px, under 40 characters a line. (C11 D10) → D-R2
11. **Languages do not come back from B.** Open B from D, set Notes to English, press Back: D shows both. (C11 D11) → D-F6
12. **Phone type under 12.5px.** Quotation tags, Quotes and Reports labels and word-button tags 11.5px; "Editor's summary" 11px; tags hidden at 320. (C11 D12, C12 D9) → D-R4, D-P1
13. **Two headings in the contents sheet.** "PHILOPONUS: CONTENTS" and "DE ANIMA I · LEMMATA". (C11 D13) → D-U2
14. **"From Plutarch" is read from the translation.** `reportAt()` runs a regex on the AI English. (C11 D14) → D-B1
15. **One heading on the whole page.** (C11 D15) → D-F8
16. **Weak control edges.** Unpressed borders 1.38:1, text-button underlines about 1.8:1. (C11 D16) → D-U4, D-U5
17. **Greying lost when lines are added.** them-1-p1, open the strip, tap "2 lines before and after": "δοκεῖ δὲ καὶ" turns black. (C12 D1) → D-F10
18. **Changing commentator skips a note.** them-1-p1 at 1440, commentator menu, Simplicius: opens 6,35 on 402a2–3, skipping 6,18 on 402a1. (C12 D2) → D-C4
19. **The lost-commentary notice depends on the route.** Choosing Alexander from the menu and opening `#by=alexander` give different notices. (C12 D3) → D-F11
20. **A citation that reads as Plutarch's.** phil-2, "Also on": "lost; reported by Philoponus, from Plutarch 21,8". (C12 D4) → D-H5
21. **"… marks a cut" with no cut.** simp-1. (C12 D5) → D-H8
22. **No way to cite.** No note shows its full reference. (C12 D6) → D-F12
23. **The lens closes on reload.** (C12 D7) → D-F9
24. **Themistius's parts not marked as the editors' division.** them-1-p2. (C12 D10) → D-H4
25. **"Also on" rows wrap differently.** phil-1 at 390: the Themistius row puts its range on a second line, the others inline. (C11 UI 1, C12 UI 2) → D-U1

### B

1. **Two buttons overlap.** iPhone 13 or Pixel 7, under the chart: the two "21,8" buttons overlap (43×22px); on Pixel 7 a tap on the first lands on the second. Both are named "21,8". (C11 B1, C12 B6) → B-F1, B-F7
2. **A fourth column wraps at 1024.** `#p=1&c=themistius,philoponus,simplicius,aquinas&open=themistius,philoponus,simplicius,aquinas&from=phil-1`: Aquinas starts far down under another column. (C11 B2, C12 B4) → B-R2
3. **Column rules cross lemma-only labels.** iPhone SE, passage 4, Philoponus "402a11–12 29". (C11 B3) → B-U3
4. **Names clip before the fonts load.** Block fonts.gstatic.com: "PHILOPONU", "THEMISTIU". (C11 B4, C11 Both 1) → B-U4
5. **Words outside the sentence fail contrast.** 2.98:1 in the passage panel. (C11 B5) → B-R3
6. **Faint disabled controls.** Disabled ↑ 1.70:1, Previous 2.05:1. (C11 B6) → B-U7
7. **"To be checked" dropped.** Phone status "402a4–7, pp. 7–8 begins here", bar "pp. 1–2 (Heinze)". (C11 B7) → B-H2
8. **"From Plutarch" is a constant.** `VIA` in the code. (C11 B8) → B-B1
9. **Reported readers repeat** on passages 2, 3 and 4. (C11 B9) → B-H3
10. **The phone line row only scrolls.** Tap a2: the statuses come after Simplicius 6,35's text, about 700px down. (C11 B10) → B-C2
11. **Two notes never share a phone screen.** Philoponus 22,17 and Simplicius 6,35 start more than 1,000px apart. (C11 B11) → B-C1
12. **The phone page is long.** 5,177px for passage 1 with three commentators. (C11 B12) → B-P2
13. **The passage arrows do not stick on the phone.** (C11 B13) → B-P1
14. **Bare "‹ Back" on the phone.** (C11 B14, C12 Functionality 6) → B-P4
15. **Arrow keys act while a control has focus.** Focus a segmented button, press ArrowRight: the passage changes. (C11 B15) → B-F2
16. **No h1, one h2, 34 Tabs to the first note, two controls for each job.** (C11 B16) → B-F8, B-F5, B-F6
17. **Stray gap before punctuation.** Settings "21,8 ."; chart footer "21,8 · Attic". (C11 B17, C12 B11) → B-U6
18. **The two layouts disagree.** "Long notes" is phone only; `open=` is written on the phone but does nothing. (C11 B18) → B-F3, B-F4
19. **Bare arrow bars.** iPhone 13, passage 1, Simplicius at a4 shows only "↓". (C11 B19, C12 UI 5) → B-C3
20. **Long Themistius meta.** Four lines, then "Paraphrase, no lemma." (C11 B20) → B-R4, B-X1
21. **"This reader's division" is ambiguous.** (C11 B21) → B-H4
22. **The key repeats itself.** "none listed: no note listed". (C11 B22) → B-H1
23. **Arrival far from the note.** iPhone 13, `#by=simplicius&note=simp-3&cm=both&ar=both`: the note starts 4,205px down; 1,406px at 1440. (C12 B1) → B-F9
24. **A reload loses the place.** iPhone 13, phil-1, "Read in full" on Philoponus 21,8, scroll to its Reports, reload: the note is shortened and another note is in view. (C12 B2) → B-F10
25. **The copied reference drops the check flag.** Themistius part on 402a1–4: "pp. 1–2 (Heinze) (CAG V.3, ed. Heinze 1899), on Aristotle, De anima 402a1–4". (C12 B3) → B-F12
26. **Hover beats the picked line.** At 1440 with 402a10 picked, the pointer on a chart bar highlights 402a11–12. (C12 B5) → B-F11
27. **"None listed" past the held data.** Passage 4: Simplicius and Aquinas "none listed" on every line. (C12 B7) → B-H1
28. **The clamp's ellipsis looks like an editorial cut.** iPhone 13, them-1-p1 ends "τῇ τιμιότητι τῶ…". (C12 B8) → B-R5
29. **Shortened text shifted right** about 3–4px from its lemma (simp-2). (C12 B9) → B-R7
30. **Blank area and a loose rule.** At 1440 pick 402a4, "Read it here" on Themistius 402a4–7: two thirds of the screen blank, a head rule under the band. (C12 B10) → B-C5, B-U1, B-U2
31. **A lemma-only bar drawn solid.** iPhone 13, passage 3, Aquinas n. 7–8. (C12 B12) → B-H6
32. **12px text in the phone chart.** Citations and names. (C12 B13) → B-P3

### Found on r7 (added r8)

D
1. **"Open that note" is 85×16.** iPhone 13, SE or Pixel 7, phil-1, tap ἱστορία a4, scroll the lens to the Philoponus row. (C14 D1) → D-P5
2. **Bekker letters in capitals.** phil-1 at any size: "ALSO ON 402A1–4"; phone quote sheet "QUOTED: DE AN. 402A10–11". (C14 D2) → D-U8
3. **The red dotted underline means two things.** 1024, phil-1, click the 402a10 tag: the caption "dotted: the words the note quotes" sits under strip words dotted because they open the lens. (C13 D1) → D-U9
4. **The lens head keeps its long sentence below the measured hook.** Open the lens: "Oldest first. The line under each name is the editor's summary. Aquinas reads …" (C13 letter-only 1) → D-X3

B
5. **Bekker letters in capitals.** "HOW EACH DIVIDES 402A1–4" on every passage. (C14 B1) → B-U11
6. **The current bar of a lemma-only note cannot be read.** `#by=philoponus&note=phil-8&cm=both&ar=both` at 1440 or iPhone 13: range in paper on paper, citation 1.38:1. Same from phil-5 to phil-10 and aq-2. (C13 B1, letter-only 2–3) → B-U12, B-R3, B-C3
7. **"Read in full" cuts the last visible line.** iPhone 13, phil-1: the button's top runs through "τῆς περὶ ψυχῆς"; at 1440 with First lines it reads as an underline in simp-2. (C13 B2) → B-U13
8. **English "First lines" shows one cut line and specks.** Any phone, `#by=simplicius&note=simp-2&cm=en`. (C14 B2) → B-P8
9. **"402a10" runs into the Greek.** Phones, `#p=4`: overlaps ἐκείνην by 2.3px (6.3px on SE). (C13 B4) → B-P9
10. **Focus falls to the body.** 1440: Escape in Settings; Enter on line 402a3; Enter on Next passage. Also Escape in Settings on iPhone 13. (C13 B3, C14 B3) → B-F13
11. **One column from most notes.** 1440, `#by=simplicius&note=simp-3&cm=both&ar=both`: Simplicius alone, though Philoponus 22,17 covers the lines. (C13 B5) → B-C6
12. **The variant mark is unexplained and is D's quotation mark.** iPhone 13, passage 1, simp-3's lemma: red dotted "περὶ ψυχῆς", meaning only in a `title`. (C13 B6, letter-only 4) → B-H7
13. **The bars are out of the tab order.** Every bar has `tabindex="-1"`; no key reaches one. (C13 letter-only 5) → B-F5

### Found on r8 (added r9)

1. **The lens returns focus off screen.** 1440, phil-1, Tab to ἀκρίβειαν in the strip, Enter, then Escape: focus lands on the word button at the foot of the note. (C15 D-new-1) → D-F13
2. **The quoted-line panel slides over the header.** 1440 or 1024, phil-1, click the 402a10 tag, scroll 600px: the panel covers "Greek" and the language buttons. (C15 D-new-2) → D-U10
3. **The quote sheet gives Aristotle's order as Philoponus's.** Any phone, phil-1, tap 402a10: ἐστὶ τῶν χαλεπωτάτων is dotted as his; he writes χαλεπώτατόν ἐστι. (C16 D2) → D-H10
4. **"Open" alone on a line; four links called "Open".** Phone or 1024, lens on any word: the Aquinas or Alexander "Open" wraps alone; at 1440 the links share one name. (C15, C16 noted) → D-U11, D-F14
5. **A lens row quoting text its note did not hold.** Lens on ἀκρίβεια, Aquinas row. Fixed in the data (data/CHANGES.md). (C16 D1) → D-C5
6. **Comparison columns empty on the first screen.** 1440, `#by=simplicius&note=simp-3&cm=both&ar=both`: the other columns open, but their notes sit about 3,000px up. Also phil-2, phil-4, phil-7, phil-10. (C15) → B-C6
7. **The current lemma-only bar loses its dashes.** phil-5 to phil-10, aq-2: ink dashes on an ink fill. (C15) → B-H6
8. **"Read in full" and "Show less" drop focus; the preview is silent.** 1440, `#by=philoponus&note=phil-1&len=short`, Tab to the preview, Enter: focus on the body; the button's `aria-label` hides the Greek; `aria-expanded` never turns true. (C15 B-new-1) → B-F14
9. **A rule through "not held here".** iPhone SE, passage 4, Simplicius row. (C16 B1) → B-U14
10. **Themistius "no note" on 402a10.** `#p=3&c=themistius,philoponus,simplicius`: the a10 cell reads "no note", though part 3 starts there. (C16 B2) → B-H9

### Found on r9 (added r10)

1. **English marked as Philoponus's words.** phil-1, 402a10 tag: "about the soul is one of the most difficult things in the world." is dotted. (C18 D1) → D-H11
2. **"Alexander … citing Plutarch."** phil-1, the note's Reports line. (C18 D3) → D-H5
3. **Focus to the body after choosing a commentator by keyboard.** 1440 or 1024, header menu, Simplicius, Enter. (C18 D2) → D-F15
4. **The comma after the 402a10 tag starts a line.** iPhone SE or Pixel 7, `#by=philoponus&note=phil-1&cm=en`. (C18 D4) → D-U12
5. **Lens "Open" leaves focus on the body; Back from B loses D's place; the quoted-line panel lies over Quotes and Reports.** (C17 noted) → D-F16, D-F17, D-U13
6. **Dead bars for a commentator open but not side by side.** 1024, Compare from phil-1, click the 6,35 bar: it turns current, nothing else happens. (C17 B-new-1) → B-F15
7. **Jumps from the top land under the sticky bars.** 1440, fresh `#p=1…`, click the simp-2 bar: its citation and lemma are under the band; line 402a2 likewise. (C17 B-new-2) → B-F16
8. **"Read in full" sends focus off screen.** 1440, phil-1, First lines, Enter: focus on "Show less" 1,400px down. (C17 B-new-3) → B-F17
9. **A strip of chart key under the header.** Any phone, Compare from D: half-letters in a 12px gap. (C17 B-new-4) → B-P10
10. **Settings segments overflow on SE.** Notes "English" crosses its frame. (C17 B-new-5) → B-U15
11. **"Still on … 22,17" is plain text; the key names absent marks.** (C17, C18 noted) → B-F18, B-X3

## Baseline

`node accept2.js r6`, run on 2026-11-30: 105 checks, 102 FAIL, 3 PASS, exit 1. It took about six minutes, accept.js included. For this run each hook also matched r6's own selector (the `LEG` table in accept2.js), so each FAIL shows the defect itself, not a missing hook.

Three checks pass, and should:
- D-U7: r6 D's text contrast is fine (C11's table finds no failing D text).
- D-H3: D takes a fifth commentator. C11 asked for this test but reported no failure.
- X-1: accept.js passes on r6, as before.

Every other check fails on r6. That includes every item the critics say r6 fails, and every reproducible defect above. B-U2 (the loose rule) is JUDGE: a script could not tell it apart from a sticky head sliding out normally, so a person checks it.

- FAIL D-R1: 1440 plain: 295px of 900 (33%); 1440 quote: 428px of 900 (48%); 1440 lens: 313px of 900 (35%); 1440 more: 343px of 900 (38%); 1024 plain: 367px of 768 (48%); 1024 quot…
- FAIL D-R2: 1024: 34 characters (examined 2)
- FAIL D-R3: 1440: nothing marked as quoted; iPhone 13: nothing marked as quoted (examined 2)
- FAIL D-R4 [iPhone 13]: 149 text nodes; 11.5px span.rt "402a10"; 11.5px span.rt "Phd. 75d"; 11.5px span.rt "Phys. 184a10"; 11.5px span.lab "QUOTES"; 11.5px span.lab "REPORTS"; 12px span.lab "…
- FAIL D-R4 [iPhone SE]: 146 text nodes; 11.5px span.rt "402a10"; 11.5px span.rt "Phd. 75d"; 11.5px span.rt "Phys. 184a10"; 11.5px span.lab "QUOTES"; 11.5px span.lab "REPORTS"; 12px span.lab "…
- FAIL D-R4 [Pixel 7]: 149 text nodes; 11.5px span.rt "402a10"; 11.5px span.rt "Phd. 75d"; 11.5px span.rt "Phys. 184a10"; 11.5px span.lab "QUOTES"; 11.5px span.lab "REPORTS"; 12px span.lab "…
- FAIL D-R6 [iPhone 13]: 14 Greek/Latin blocks; them-1-p1 20 lines; phil-1 14 lines; simp-1 15 lines; aq-1 17 lines (examined 14)
- FAIL D-P3 [iPhone SE]: 14 Greek/Latin blocks; them-1-p1 26 lines; them-1-p2 14 lines; phil-1 18 lines; phil-2 15 lines; simp-1 18 lines; aq-1 21 lines (examined 14)
- FAIL D-R7: digits set in: Literata, Georgia, serif (examined 1)
- FAIL D-C1: 13 rows; them-1-p1: philoponus, simplicius, aquinas on more than one row (10 rows); them-1-p1: entry "Philoponus 21,8" does not say what the note is on; them-1-p1: ent…
- FAIL D-C2: 3 links; phil-2 not among them (examined 3)
- FAIL D-C3: row reads "PHILOPONUS 22,17 Open No passage on this word in the text held here." (examined 1)
- FAIL D-C4: them-1-p1→simplicius opened simp-2, want simp-1; aq-1→philoponus opened phil-2, want phil-1 (examined 4)
- FAIL D-F1: focus on BODY#; scroll moved -64px; choice applied (examined 1)
- FAIL D-F2: 2 menus opened; [data-test="ar-menu"]: 3 menuitem roles outside role=menu (examined 2)
- FAIL D-F3: focus in lens after Enter: false; lens closed by Escape: true; focus back on the word: true (examined 1)
- FAIL D-F4: contents: focus left the sheet on 4 of 14 Tabs; commentators: focus left the sheet on 9 of 14 Tabs; text: focus left the sheet on 8 of 14 Tabs; lens: focus left the sh…
- FAIL D-F5: quoted line still shown after Escape (examined 1)
- FAIL D-F6: 1440 Back: D shows 3 original and 3 English paragraphs; 1440 book link: D shows 3 original and 3 English paragraphs; iPhone 13 Back: D shows 3 original and 3 English p…
- FAIL D-F7: first Tab on "PHILOPONUS"; skip link not focused (examined 1)
- FAIL D-F8: h1 1; h2 in strip 0, Also on 0, contents 0, lens 0 (examined 5)
- FAIL D-F9: hash after opening: #by=philoponus&note=phil-1; after reload the lens is closed (examined 1)
- FAIL D-F10: δοκεῖ before: grey; after adding lines: black (examined 1)
- FAIL D-F11: #by=alexander: "Alexander of Aphrodisias's commentary is lost. This is the passage of " | from the list: "Philoponus reports Alexander of Aphrodisias (commentary lost;…
- FAIL D-F12: phil-1: head lacks CAG XV; them-1-p1: head lacks CAG V\.3 (examined 2)
- FAIL D-U1 [iPhone 13]: phil-1: range offsets 52, 21, 21px (examined 11)
- FAIL D-U1 [iPhone SE]: phil-1: range offsets 52, 21, 21px; them-1-p1: range offsets 20, 21, 21, 21, 21, 21, 21, 53px (examined 11)
- FAIL D-U2: headings: "PHILOPONUS: CONTENTS", "DE ANIMA I · LEMMATA" (examined 2)
- FAIL D-U3: "editor" 6 times (examined 1)
- FAIL D-U4: 11 outlined controls; "εἴδησις a1" rgb(217, 216, 210) 1.38:1; "ἀκρίβεια a2" rgb(217, 216, 210) 1.38:1; "ἱστορία a4" rgb(217, 216, 210) 1.38:1; "Next · 402a1–4 μᾶλ" rgb…
- FAIL B-U8: 36 outlined controls; "Previous passage" rgb(217, 216, 210) 1.30:1; "Next passage" rgb(217, 216, 210) 1.30:1; "Philoponus, In De " rgb(207, 205, 198) 1.54:1; "Themisti…
- FAIL D-U5: 14 underlined elements; "2 lines before and a" rgb(188, 186, 179) 1.76:1 (examined 14)
- FAIL B-U10: 40 underlined elements; "Oldest first" rgb(188, 186, 179) 1.87:1; "21,8" rgb(188, 186, 179) 1.87:1; "Show" rgb(188, 186, 179) 1.87:1; "Copy reference" rgb(188, 186, 17…
- FAIL D-U6 [iPhone SE]: 172px of 568 (examined 1)
- PASS D-U7: 116 text nodes; (examined 116)
- FAIL B-R3: 322 text nodes; 1440 "δοκεῖ δὲ καὶ" rgb(143, 142, 136) 2.98:1; iPhone 13 "δοκεῖ δὲ καὶ" rgb(143, 142, 136) 2.98:1 (examined 322)
- FAIL D-P1 [iPhone SE]: 3 word buttons; tag sizes 11.5px, 11.5px, 11.5px (examined 3)
- FAIL D-P2 [iPhone 13]: next-note link after "Also on", 645px below the end of the text (examined 1)
- FAIL D-H1: Aquinas row: "AQUINAS · LATIN n. 3–6 Open EDITOR'S SUMMARYcertainty is the manner; the object counts for" (examined 1)
- FAIL D-H2: 3 such rows; "THEMISTIUS pp. 1–2 (Heinze), part 1 Open EDITOR'S SUMMARYall"; "AQUINAS · LATIN n. 3–6 Open EDITOR'S SUMMARYcertainty is the"; "THEMISTIUS pp. 1–2 (Heinz…
- PASS D-H3:  (examined 14)
- FAIL D-H4: head reads "402a4–7 · In De an., pp. 1–2 (Heinze), line numbers to be checked · part 2 of 3 of his paragraph on 402a1–22 · AI translation On 402a4–7 No " (examined 1)
- FAIL D-H5: row reads "Alexander of Aphrodisias lost; reported by Philoponus, from Plutarch 21,8" (examined 1)
- FAIL D-H6: phil-6: 0 words marked; phil-10: 0 words marked; simp-3: 0 words marked; phil-8: 0 words marked (examined 6)
- FAIL D-H7: 16 highlighted words; phil-8: highlighted but not in the lemma: των χαλεπωτατων (examined 16)
- FAIL D-H8: 12 notes say it; no cut in them-1-p3, simp-1, simp-2 (examined 12)
- FAIL D-H9: 12 citations; unmarked: 1440 "Simplicius (?) pp. 7–8"; 1440 "Themistius pp. 1–2 (Heinze), part 1"; 1440 "Themistius pp. 1–2 (Heinze), part 2"; iPhone 13 "Simplicius (?…
- FAIL B-H2: 30 citations; unmarked: 1440 "Back to Themistius pp. 1–2 (Heinze), par"; 1440 "402a1–4 our part 1, pp. 1–2 (Heinze)"; 1440 "402a4–7 ↓ pp. 1–2 (Heinze)"; 1440 "402a4–7…
- FAIL D-B1: page names Testsource (examined 1)
- FAIL B-B1: page names Testsource, Plutarch (examined 1)
- FAIL D-B2: core block in D: false, in B: false (examined 2)
- FAIL D-X1: the sentence is there (examined 1)
- FAIL D-X2: label "Compare them on one word." (25 characters); "on one word" 2 times (examined 1)
- FAIL D-X3: 163 characters: "Lenswhat each commentator says on one wordOrdered by date. Aquinas reads Moerbeke's Latin " (examined 1)
- FAIL B-R1: 1440: 233px (26%), 1024: 275px (36%) (examined 2)
- FAIL B-R2: 1440: 4 columns side by side; 1440: 35, 34, 34, 34 characters a line; 1024: columns wrap onto 2 rows; 1024: 4 columns side by side; 1024: 34, 33, 33, 34 characters a l…
- FAIL B-R4 [iPhone 13]: 4 meta lines; 4 lines "402a4–7 · In De an. pp. 1–2 (H" (examined 4)
- FAIL B-R5 [iPhone 13]: 6 shortened notes; clamped with an ellipsis: them-1-p1: "Φησὶ δὲ ἀρχόμενος εὐθὺς "; them-1-p1: "At the very start he say"; phil-1: "Τὸ προοίμιον ἐγκώμιον ἔχ"; phil-1:…
- FAIL B-R7 [iPhone 13]: text starts 3.4px from the lemma (examined 1)
- FAIL B-C1 [iPhone 13]: phil-1 and the opening of simp-1 need 1281px; the screen has 562; Philoponus 22,17 and Simplicius 6,35 start 1840px apart (examined 2)
- FAIL B-C2 [iPhone 13]: list 537px under the bars, after note text; missing Simplicius (examined 1)
- FAIL B-C3 [iPhone 13]: 35 labels; p1 "↓"; p1 "↓"; p1 "↓"; p2 "↑"; p2 "↓" (+10 more) (examined 35)
- FAIL B-C4: "Philoponus22,17 on 402a1–4"; "Simplicius (?)6,35 on 402a2–3" (examined 2)
- FAIL B-C5: phil-1 and simp-1 tops 0px apart; simp-2 starts -1075px below the end of the 402a1 notes (examined 4)
- FAIL B-F1 [iPhone 13]: 200 controls; p=1: tap on "21,8" lands on "21,8"; p=1: "21,8" x "21,8" overlap 43x22; p=2: tap on "21,8" lands on "21,8"; p=2: "21,8" x "21,8" overlap 43x22 (examined…
- FAIL B-F1 [iPhone SE]: 202 controls; p=1: "21,8" x "21,8" overlap 43x18 (examined 202)
- FAIL B-F1 [Pixel 7]: 200 controls; p=1: tap on "21,8" lands on "21,8"; p=1: "21,8" x "21,8" overlap 28x22; p=2: tap on "21,8" lands on "21,8"; p=2: "21,8" x "21,8" overlap 28x22 (+4 more)…
- FAIL B-F2: passage "De an. 402a1–4 · passage 1 of 4" → "De an. 402a4–7 · passage 2 of 4" (examined 1)
- FAIL B-F3: desktop lacks it; phone has it (examined 2)
- FAIL B-F4: pages identical; open= kept in the URL (examined 2)
- FAIL B-F5: 36 Tabs to reach the first note (examined 36)
- FAIL B-F6: desktop ruler holds 4 controls; philoponus: 2 toggles; themistius: 2 toggles; simplicius: 2 toggles; phone: 4 passage lines are buttons as well as the line row (examin…
- FAIL B-F7 [1440]: 7 number-only controls; p=1: "21,8" has no name; p=3: "21,8" has no name; settings: "21,8" has no name (examined 7)
- FAIL B-F7 [iPhone 13]: 11 number-only controls; p=1: "21,8" has no name; p=3: "21,8" has no name; settings: "21,8" has no name (examined 11)
- FAIL B-F8: h1: none; h2 1; columns 2 (0 with an h2) (examined 1)
- FAIL B-F9: 53 arrivals; iPhone 13 them-1-p1: top at 1196px, bars end at 48px; iPhone 13 them-1-p2: top at 1103px, bars end at 48px; iPhone 13 them-1-p3: top at 1009px, bars end a…
- FAIL B-F10 [iPhone 13]: before reload: phil-1 in view, phil-1 open; after: phil-2 in view, phil-1 short (examined 1)
- FAIL B-F11: with 402a10 picked and the pointer on 402a11–12, highlighted: 402a11, 402a12 (examined 1)
- FAIL B-F12: them-1-p1: lacks the check flag ("Themistius, In De an. pp. 1–2 (Heinze) (CAG V.3, ed. Heinze 1899), on Aristotle, De anima 402a1–4"); them-1-p1: lacks his paragraph's…
- FAIL B-P4 [iPhone 13]: reads "‹ Back" (examined 1)
- FAIL B-P4 [Pixel 7]: reads "‹ Back" (examined 1)
- FAIL B-P1 [iPhone 13]: examined nothing; no next-passage control on screen mid-page
- FAIL B-P2 [iPhone 13]: 4959px (examined 1)
- FAIL B-P3 [iPhone 13]: 489 text nodes; 12px span.lab "ARISTOTLE"; 12px span.n "402a1"; 12px span.n "2"; 12px span.n "3"; 12px span.n "4"; 12px h2.lab "HOW EACH DIVIDES 4" (+20 more) (examine…
- FAIL B-P3 [iPhone SE]: 486 text nodes; 12px span.n "402a1"; 12px span.n "2"; 12px span.n "3"; 12px span.n "4"; 12px h2.lab "HOW EACH DIVIDES 4"; 12px span.nm "PHILOPONUS" (+19 more) (examine…
- FAIL B-P3 [Pixel 7]: 489 text nodes; 12px span.lab "ARISTOTLE"; 12px span.n "402a1"; 12px span.n "2"; 12px span.n "3"; 12px span.n "4"; 12px h2.lab "HOW EACH DIVIDES 4" (+20 more) (examine…
- FAIL B-P5 [iPhone 13]: no to-chart control on screen after the jump (examined 1)
- FAIL B-U1: 3 columns; without an end mark: Philoponus, Themistius, Simplicius (?) (examined 3)
- FAIL B-U3 [iPhone SE]: 4 lemma-only bars; transparent: phil-7, phil-9, phil-10 (examined 4)
- FAIL B-U4 [iPhone 13]: 3 names; clipped: PHILOPONUS, THEMISTIUS, SIMPLICIUS (?) (examined 3)
- FAIL B-U5: 1440: 0 list entries on 0 lines; iPhone 13: 0 list entries on 0 lines (examined 2)
- FAIL B-U6: 6 buttons followed by punctuation; iPhone 13 settings: "21,8." 8.9px extra (examined 6)
- FAIL B-U7: 6 disabled controls shown; 1440 "Move Philoponus up" 1.70:1; 1440 "Move Aquinas down" 1.70:1; 1440 "Previous passage" 2.05:1; iPhone 13 "Move Philoponus up" 1.70:1 (+2…
- FAIL B-U9 [iPhone 13]: current note's left edge at 2px (examined 1)
- FAIL B-H1: 1440 simplicius: "SIMPLICIUS (?) 6th c. · lemma commentary none list"; 1440 aquinas: "AQUINAS 1267–68 · Latin, on Moerbeke none listed n"; key does not give Simplicius…
- FAIL B-H3: passage 2: Alexander listed; passage 3: Alexander listed; passage 4: Alexander listed (examined 4)
- FAIL B-H4: says "this reader's division" (examined 1)
- FAIL B-H5: 1024: columns wrap onto 2 rows; 1440: columns wrap onto 2 rows (examined 3)
- FAIL B-H6: 10 lemma-only bars; not dashed: 1440 phil-8 solid; 1440 aq-2 solid; iPhone 13 phil-8 solid; iPhone 13 aq-2 solid (examined 10)
- FAIL B-H7: phil-6: 0 words marked; phil-10: 0 words marked; simp-3: 0 words marked; phil-8: 0 words marked (examined 6)
- FAIL B-H8: 7 entries; 1440 "Alexander of Aphrodisias, fl. c. 200. Commentary lost. Reported by Phi"; 1440 "Aquinas, not shown: n. 3–6 on 402a1–4 Show · Alexander of Aphrodisias "…
- FAIL B-B2: 119 classes; unused: c3, c4, k-x, pbar (examined 119)
- FAIL B-X1: "division" 2 times; the paraphrase notice is repeated in the notes; meta says "the full note runs"; key: 2 blocks, 1, 1 lines (examined 1)
- FAIL B-X2: the instruction is there (examined 1)
- PASS X-1:  (examined 1)

## Baseline r7

`node accept2.js r7`, run on 2026-11-30 after the r8 additions: 121 checks, 15 FAIL, 106 PASS, exit 1 (accept.js, X-1, passes).

The 106 checks that passed on r7 before the additions still pass. That includes the checks that touch phil-2 and the ἀκρίβεια lens entry after the data edit in data/CHANGES.md (D-C1, D-H1, D-H2, D-H8), so no expected text needed changing. B-F-order, added by the coordinator, is kept unchanged.

Every new or tightened check fails on r7, and nothing else does. Tightened items keep their old checks under the same id and add a stricter one (B-R3, B-C3, B-F5, B-H7); D-X3 and D-P5 were replaced or extended in place.

- FAIL D-X3: 1440: 159 characters: "Lenseach commentator on one wordOldest first. The line under each name is the editor's summary. Aquinas reads Moerbeke's"; iPhone SE: 159 characters: "Lenseach commentator on…
- FAIL D-U8: 85 Bekker numbers; in capitals: 1440 "ς τιθείημεν ALSO ON 402A1 The"; iPhone 13 "ς τιθείημεν ALSO ON 402A1 The"; iPhone 13 "α a4 QUOTED: DE AN. 402A10–11 " (examined 85)
- FAIL B-U11: 137 Bekker numbers; in capitals: 1440 ". HOW EACH DIVIDES 402A1–4 4"; iPhone 13 "αὶ HOW EACH DIVIDES 402A1–4 a"; 1440 ". HOW EACH DIVIDES 402A4–7 4"; iPhone 13 "ιν HOW EACH DIVIDES 402A4–7 a" (+4 m…
- FAIL D-U9: 1440: "εἴδησιν" (button) wears the quotation mark (dotted|rgb(180, 36, 25)); 1440: "ἀκρίβειαν" (button) wears the quotation mark (dotted|rgb(180, 36, 25)); 1440: "ἱστορίαν" (button) wears the quota…
- FAIL D-P5: 21 states, 147 controls; iPhone 13 lens ἱστορία: "Open that note" 85x16; iPhone SE lens ἱστορία: "Open that note" 85x16; Pixel 7 lens ἱστορία: "Open that note" 85x16 (examined 147)
- FAIL B-F5: no bar reached in 40 Tabs (examined 1)
- FAIL B-R3: 216 text nodes; 1440 "402" rgb(251, 251, 249) 1.00:1; 1440 "402a10–11" rgb(251, 251, 249) 1.00:1; 1440 "28" rgb(217, 216, 210) 1.38:1; 1440 "πάντῃ δὲ πάντως " rgb(217, 216, 210) 1.38:1; iPhone 13 "…
- FAIL B-C3: 28 labels; no readable range: 1440 phil-8: bar phil-8 "402a10–11 28"; 1440 aq-2: bar aq-2 "402a4–7 n. 7–8"; iPhone 13 phil-8: bar phil-8 "a10–11 28"; iPhone 13 aq-2: bar aq-2 "a4–7 n. 7–8" (examine…
- FAIL B-U12: 14 current bars; 1440 phil-5: faint: 402 a7–8 26 ἐπιζητοῦμεν δὲ θεωρῆσαι καὶ γνῶναι …; 1440 phil-6: faint: 402 a8 26; 1440 phil-7: faint: 402 a9–10 27 ὧν τὰ μὲν ἴδια πάθη …; 1440 phil-8: faint: 402…
- FAIL B-U13: 23 "Read in full" buttons; iPhone 13 phil-1: button top cuts "χει τῆς περὶ ψυχ"; iPhone 13 simp-1: button top cuts "τε ἅμα τῆς προκ"; iPhone 13 phil-2: button top cuts "οια ὧδε ἔχει. πᾶ"; iPhone 13…
- FAIL B-P8: 36 shortened notes; iPhone 13 simp-1: 1 whole English line; iPhone 13 phil-1: 1 whole English line; iPhone 13 them-1-p1: 1 whole English line; iPhone 13 phil-2: 1 whole English line (+14 more) (exa…
- FAIL B-P9: 48 lines; iPhone 13 p4 402a10: gap -2.3px; iPhone SE p1 402a1: gap 1.0px; iPhone SE p2 402a4: gap -0.1px; iPhone SE p3 402a7: gap 0.1px; iPhone SE p4 402a10: gap -6.3px (+1 more) (examined 48)
- FAIL B-F13: 1440 Escape in Settings: focus on BODY; iPhone 13 Escape in Settings: focus on BODY; 1440 Enter on line 402a3: focus on BODY; 1440 Enter on Next passage: focus on BODY (examined 4)
- FAIL B-C6: 18 arrivals; 12 open one column: phil-3: 1 column (philoponus), though Themistius, Simplicius (?) comment on these lines; phil-4: 1 column (philoponus), though Themistius, Simplicius (?) comment on…
- FAIL B-H7: 1440: B marks variants with underline|dotted|rgb(180, 36, 25), D with underline|solid|rgb(180, 36, 25); 1440: B's variant mark is D's quotation mark (underline|dotted|rgb(180, 36, 25)); 1440: no vi…

## Baseline r8

`node accept2.js r8`, run on 2026-11-30 after the r9 additions: 132 checks, 11 FAIL, 121 PASS, exit 1 (accept.js, X-1, passes; DATA-lens, the coordinator's check, passes after the aq-1 data fix).

Every new or tightened r9 check fails on r8. One older check also fails now: B-U13. After r8 put the preview text inside the "Read in full" button, the old B-U13 skipped all that text and passed without measuring anything (C15). It now measures against the "Read in full" label itself. On r8 the label's top edge cuts the last faded line at 1440 (simp-2 "ὡς ἀνάπαλ…", simp-3), which a screenshot confirms. D-C5 rests on DATA-lens and passes on r8, since the data was fixed before this run.

- FAIL B-U13: 182 text runs beside "Read in full" labels; 1440 simp-2: button top cuts "ὡς ἀνάπαλιν ἔχει"; 1440 simp-3: button top cuts "ς γινώσκομεν." (examined 182)
- FAIL D-F13: 1440 Escape after εἴδησιν: focus on button "εἴδησις a1"; 1440 Close after εἴδησιν: focus on button "εἴδησις a1"; 1024 Escape after εἴδησιν: focus on button "εἴδησις a1"; 1024 Close after εἴδησιν: f…
- FAIL D-U10: 1440 y=600: "Greek" covered by div; 1440 y=600: quoted line top at -4px, header ends at 60px; 1024 y=600: "Greek" covered by quoted-span; 1024 y=600: "Both" covered by quoted-span (+5 more) (examin…
- FAIL D-H10: 22 marked Greek words; 1440: marked as his but not his words: των χαλεπωτατων; 1440: his χαλεπώτατόν ἐστι is not shown or marked as a variant; iPhone 13: marked as his but not his words: των χαλεπω…
- FAIL D-U11: 30 links; iPhone 13 εἴδησις: alexander "Open" alone; iPhone 13 ἀκρίβεια: aquinas "Open" alone; iPhone 13 ἱστορία: aquinas "Open" alone; 375 εἴδησις: aquinas "Open" alone (+7 more) (examined 30)
- FAIL D-F14: 10 links; εἴδησις: "Open" ×4; ἀκρίβεια: "Open" ×3; ἱστορία: "Open" ×2 (examined 10)
- FAIL B-C6: 18 arrivals; phil-2: themistius nothing on the first screen; phil-2: simplicius nothing on the first screen; phil-4: themistius head off screen, nothing on the first screen; phil-4: simplicius head…
- FAIL B-H6: 14 current lemma-only bars; 1440 phil-5: dashed mark 1:1; 1440 phil-6: dashed mark 1:1; 1440 phil-7: dashed mark 1:1; 1440 phil-8: dashed mark 1:1 (+10 more) (examined 14)
- FAIL B-F14: 1440: the preview text is inside a button named by aria-label, so it is not read; 1440: after Read in full, focus on BODY; 1440: Show less has aria-expanded=null; 1440: after Show less, focus on BO…
- FAIL B-U14: 4182 glyphs; iPhone SE p4: rule through "not held here" (examined 4182)
- FAIL B-H9: 1440: row says "no note Close"; iPhone 13: row says "no note" (examined 2)

## Baseline r9

`node accept2.js r9`, run on 2026-11-30 after the r10 additions: 146 checks, 14 FAIL, 132 PASS, exit 1. accept.js (X-1) and DATA-lens pass.

The 14 failures are exactly the new and tightened r10 checks. All 132 checks that passed on r9 before still pass. One check was corrected while it was being written. D-H5 (r10) at first flagged the note's own English, "Alexander, as Plutarch says", which is the translation and correct. It now accepts "as Plutarch says" and "as Plutarch reports", and fails only "citing Plutarch" or "from Plutarch" after the reported reader.

- FAIL D-H11: 1440: English marked as his: "quoted: πάντῃ δὲ πάντως | quoted: λαβεῖν τινα πίστιν περὶ αὐτῆς | quoted: To attain any assured knowledge | quoted: abou"; iPhone 13: English marked as his: "quoted: π…
- FAIL D-H5: 11 blocks naming Plutarch; D 1440 note=phil-1: "REPORTSAlexander of Aphrodisias (commentary lost), citing Plutarch: takes the phrase as el"; D iPhone 13 note=phil-1: "REPORTSAlexander of Aphrodisia…
- FAIL D-F15: 1440: simp-1 opened, focus on BODY; 1024: simp-1 opened, focus on BODY (examined 2)
- FAIL D-U12: 9 tags followed by punctuation; iPhone SE cm=en: "402a10," punctuation starts the next line; Pixel 7 cm=en: "402a10," punctuation starts the next line (examined 9)
- FAIL D-F16: phil-1 opened; focus on BODY "Skip to the note PHI" (examined 1)
- FAIL D-F17: left D at y=1500, came back at y=0 (examined 1)
- FAIL D-U13: 82 views of the targets; 1440: Quotes under the quoted line at y=360; 1440: Quotes under the quoted line at y=420; 1440: Reports under the quoted line at y=420; 1024: Quotes under the quoted line a…
- FAIL B-P10: 57 arrivals; 47 show text in the gap: iPhone 13 them-1-p1: 12px gap shows "in a lemma: the lemma di"; iPhone 13 them-1-p2: 14px gap shows "in a lemma: the lemma di"; iPhone 13 them-1-p3: 14px gap s…
- FAIL B-F15: 1024 mouse: simp-1 (simplicius) not brought into view; 1024 keyboard: simp-1 (simplicius) not brought into view; 1440 mouse: aq-1 (aquinas) not brought into view; 1440 keyboard: aq-1 (aquinas) not…
- FAIL B-F16: 1440 bar click: citation at 116px, lemma ends 190px, bars end 187px; 1440 bar enter: citation at 116px, lemma ends 190px, bars end 187px; 1440 line 402a2 click: heading at 89px, first row at 0px, b…
- FAIL B-F17: 1440: focus on "Show less", 1421px below the note's top, off screen; iPhone 13: focus on "Show less", 1771px below the note's top, off screen (examined 2)
- FAIL B-U15: 3 groups; "English" ends 307.6px, frame 304.0px; "English" ends 318.3px, frame 304.0px (examined 3)
- FAIL B-F18: 4 statuses; 1440: "Still on 402a1–4, pp. 1–2, lines unchecked." is plain text; 1440: "Still on 402a1–4, pp. 1–2, lines unchecked." is plain text; 1440: "Still on 402a1–4, 22,17." is plain text (+1…
- FAIL B-X3: 12 key entries; p1: key names "dashed" but none is shown; p1: key names "up" but none is shown; p2: key names "underlined" but none is shown (examined 12)
