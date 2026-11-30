# Critique 13: r7/D (book view) and r7/B (compare view)

## Method

Both pages were used phone first with Playwright `devices['iPhone 13']`, `['iPhone SE']` and `['Pixel 7']` and `locator.tap()`, then at 1440×900 and 1024×768 with the keyboard. WebKit is not installed here, so the iPhone profiles ran in Chromium. Every screenshot was looked at. Shots are in `r7/t13/`; scripts are in `r7/t13s/`. Neither page scrolls sideways or throws a script error at any size. accept.js and accept2.js were not rerun; AUTO items were checked by looking.

## Scores

### D, one commentary as a book

| Criterion | Score |
|---|---|
| Reading | 10 |
| Comparison | 10 |
| Functionality | 10 |
| UI craft | 9 |
| Phone (×2) | 10 → 20 |
| Scale and honesty | 10 |
| Buildability | 10 |
| Restraint | 9 |
| **Total** | **88 / 90** |

### B, commentaries compared

| Criterion | Score |
|---|---|
| Reading | 10 |
| Comparison | 9 |
| Functionality | 9 |
| UI craft | 8 |
| Phone (×2) | 9 → 18 |
| Scale and honesty | 9 |
| Buildability | 10 |
| Restraint | 10 |
| **Total** | **83 / 90** |

## Points withheld, with the cite for each

| Page | Criterion | Points | Cite |
|---|---|---|---|
| D | UI craft | 1 | New defect D1: the red dotted underline means two things on one screen. |
| D | Restraint | 1 | D-X3 met in letter only (see the letter-only list). |
| B | Comparison | 1 | New defect B5: from D, 13 of 19 notes open one column only. |
| B | Functionality | 1 | New defect B3: Escape closes Settings and drops focus to `body`. Also B-F5 met in letter only: the chart bars cannot be used from the keyboard. |
| B | UI craft | 1 | New defect B1: the current bar of a lemma-only note is paper on paper. B-R3 and B-C3 are met in letter only. |
| B | UI craft | 1 | New defect B2: "Read in full" covers part of the last visible line of text. |
| B | Phone | 1 (×2) | New defect B4: on all three phones, the first Bekker number of passage 4 runs into the Greek. |
| B | Scale and honesty | 1 | B-H7 met in letter only (new defect B6): the variant mark has no meaning on touch, and D uses the same mark for quotations. |

## JUDGE verdicts

- **D-R5: pass.** In Literata, Greek round letters (ο ω α ν) and Latin round letters (o n) are the same height at the same size (531/1000 em). At the sizes used (Greek 17.5px, English 17px) the Greek is 3% taller, and on screen the two look the same size (`D-i13-01-open.jpg`, `D-d1440-01-them-p1.jpg`).
- **D-B3: pass.** `markOrig`, `markEnglish` and `quotedHTML` mark only exact substrings held in the data (`quotes[].orig`, `.en`, `.aristotle[].gr/.en`), using `indexOf`. `markGreek` is gone, and no word runs are matched against Aristotle's lines. The `(402a10)` to tag step in the English only turns a bracketed reference into a tag; it does not mark quoted words.
- **D-B4: pass in spirit, fails in letter.** `lemmaCheck` in the shared core compares the lemma with the lines of the note's range plus one line on each side, not the range alone. The extra line is needed because simp-2 is listed as 402a2–3 while its lemma starts with μᾶλλον at the end of 402a1. Without it, D-H6 would mark μᾶλλον on simp-2. The check uses only Bekker ranges and no word alignment. No point withheld.
- **B-R6: pass.** B sets Greek at 16.5px and English at 16px on desktop, and 17px and 16.5px on the phone, the same 3% ratio as D. On screen they look the same size (`B-i13-11-after-more.jpg`, `BU2-d1440-05-scroll300.jpg`).
- **B-U2: pass.** At 1440 with Themistius, Philoponus and Simplicius open, I picked 402a4, used "Read it here" on Themistius 402a4–7 and scrolled. Each sticky head sits on its column until the column's bottom reaches the head's bottom, then leaves with it (measured: Philoponus head bottom = column bottom, then off screen). No head or rule stays under the band. At 1024 the head is seen only while it slides out (`BU2-d1440-05`, `BU2-d1024-05`).
- **B-B3: pass.** The hash holds `p l c order ar cm len exp from cur at off`, plus `open` on the wider layout only. Each has a visible effect on both layouts. `len=short` with `exp` was checked on desktop: First lines, fades and "Read in full" work, and `exp=` is written (`Blen-01-short-desk.jpg`). On the phone, `order` sets the chart rows and breaks ties in each line group. `open` is not written on the phone.
- **B-B4: pass.** `renderReading` keys rows on `Math.max(u.f, p.f)`, the note's first Bekker line clamped to the passage. `alignRows` only gives cells with the same key the same height.

## AUTO items checked by looking (30)

These meet the item's intent unless they appear in the letter-only list below.

D: R3 (only the quoted words are dotted, in the phone sheet and the 1024 popover); R4 (tags, labels and word-button tags read comfortably on SE); R6 (no Greek block runs long at 390 or 320); R7 (the Bekker number in "On 402a1–4" is set in Sofia Sans); C1 (one row per commentator and reader, each with range, citation and lemma words); C2 (Philoponus 22,17 is listed as "this commentary"); F6 (English chosen in B reaches D through "Book view" on iPhone 13 and SE: D showed 0 Greek and 1 English paragraph); F7 (the first Tab goes to the skip link); F12 (the head shows CAG XV and Hayduck 1897; Themistius shows CAG V.3 and "line numbers to be checked"); U2 (the contents sheet has one heading); U3 ("editor's summary" appears once); H4 (Themistius: "the division into parts is the editors', not his"); H5 ("reported by Philoponus 21,8, who cites Plutarch"); H6 and H7 (phil-8: χαλεπώτατόν and ἐστι underlined; the strip highlights lemma words only); H9 ("lines unchecked" in Also on and the lens); P2 (the next note comes before Also on); X2 (the "Lens" label; "on one word" once).

B: R4 (meta fits in two lines); R5 (a fade, no clamp ellipsis); R7 (shortened text sits flush with its lemma); C1 (phil-1 and the start of simp-1 fit on one iPhone 13 screen); C2 (tapping a2 lists every commentator before any note text); C3 (no bare arrows); F9 (from simp-2, the note starts 114px down on iPhone 13); H1 (passage 4 says "not held here", and the key gives each commentator's held range); H3 (readers listed on passage 1 only); H4 ("the division into parts is ours"); H6 (dashed bars, including the run-in "↑ a9–10"); H8 (Settings reads "who cites Plutarch"); P1 (a next-passage control stays in the header); P4 ("‹ Philoponus 21,8" on iPhone 13, "‹ Back" on SE); U1 (end marks); U5 (the list under the chart); U9 (the current note's rule is about 8px from the edge); X2 (the key holds symbols only).

## Met in letter only

1. **D-X3.** The hook `.lens-top` holds "Lens · each commentator on one word". The sentence C11 asked to fold away, "Oldest first. The line under each name is the editor's summary. Aquinas reads Moerbeke's Latin word, notitia." (107 characters), is still in the lens head. It now sits just below the hook, above the first rule (`D-se-09-lens.jpg`, `D-d1440-09-lens-akribeia.jpg`). On screen the head is about 140 characters.
2. **B-R3** (all text 4.5:1). This passes for the states tested. The current bar of a lemma-only note sets its range in `#fbfbf9` on `#fbfbf9` (1:1) and its citation in `#d9d8d2` on paper (about 1.3:1). See B1.
3. **B-C3** (every bar label shows a range). The range is in the DOM but cannot be seen on that same bar. See B1.
4. **B-H7** (variants marked). The words are marked with a red dotted underline. Their meaning is only in a `title` tooltip, which a phone cannot show, and the key does not explain it. D marks variants with a solid underline and the caption "Underlined: the lemma differs here from the text in the strip", and D's dotted red means "the words the note quotes". See B6.
5. **B-F5** (at most 20 Tabs to the first note). This is met by giving every chart bar `tabindex="-1"`. No key reaches or works a bar, so a keyboard user cannot jump from the chart to a note or mark it current.
6. **B-U6** (spacing after inline buttons). The gap after "21,8" is normal. The gap before it is about twice a space (5.5px against 2.8px at 1440; 4.7px against 2.9px on iPhone 13), caused by the button's padded hit area: "Philoponus  21,8". This is small, and no point is withheld.

## New defects

### D

**D1. One mark with two meanings on one screen.** In the strip, εἴδησιν, ἀκρίβειαν and ἱστορίαν have a red dotted underline because they are buttons that open the lens (`button.lw`). Nothing visible labels them. In the note, the same red dotted underline marks quoted words, and the quoted-line panel says "dotted: the words the note quotes".
Steps: 1024×768, `D/index.html#by=philoponus&note=phil-1`, click the 402a10 tag. The panel's caption "dotted: the words the note quotes" shows under a strip whose dotted words the note does not quote (`D-d1024-08-quote.jpg`). The same happens on every phone in `D-se-07-strip-more.jpg` against `D-i13-07-quote.jpg`.

Minor, no point withheld: on 390 and 320 the three lens buttons wrap two and one, and the third stretches the full width (`D-se-08-lensbtns.jpg`).

### B

**B1. The current bar of a lemma-only note cannot be read.** For `.bar.cur.lo`, the fill is the paper colour, the range is the paper colour, and the citation and lemma are `#d9d8d2`. What shows is a pale "28" in a dashed box, with no range.
Steps: `B/index.html#by=philoponus&note=phil-8&cm=both&ar=both` at 1440 or on iPhone 13. Look at the chart's Philoponus row, bar 402a10–11 (`misc-d1440-p4-01-p4.jpg`, `curlo-i13-bar.png`). This happens on every arrival from a lemma-only note: phil-5 to phil-10 and aq-2.

**B2. "Read in full" covers part of the last visible line.** The button is placed over the fade, but its top edge cuts through glyphs that are still in full ink.
Steps: iPhone 13, `#by=philoponus&note=phil-1&cm=both&ar=both`. Every shortened note's first line loses the lower half of its last words under the button, for example "τῆς περὶ ψυχῆς" (`B-i13-01-arrive.jpg`). Measured on all three phones: the line box runs 12px below the button's top. At 1440 with First lines, the button's top border runs just under "ἡ περὶ τὰ" in simp-2 and reads as an underline (`Blen-crop.png`).

**B3. Escape closes Settings and loses focus.** Close returns focus to "Commentators: 3 of 4". Escape calls `setPanel(false)` and focuses nothing.
Steps: 1440, focus "Commentators", press Enter (focus moves to Close), press Escape. `document.activeElement` is `BODY`. The same happens on iPhone 13 with `#optBtn`.

**B4. On phones, the passage's first Bekker number runs into the Greek.** The number box is narrower than "402a10".
Steps: `#p=4`. On iPhone 13 and Pixel 7, "402a10" overlaps ἐκείνην by 2.3px. On iPhone SE it overlaps by 6.3px and reads "402a10ἐκείνην" (`B-se-17-p4.jpg`, `B-i13-17-p4.jpg`). On SE, 402a4 and 402a7 touch their first word (gaps of −0.1px and 0.1px).

**B5. From D, most notes open one column.** The partner rule opens a second commentator only if he has a note that starts on the same line and has a lemma in the same language. Arriving from phil-3 to phil-10, simp-2, simp-3, simp-4, aq-1 or aq-2 (13 of 19 notes and parts) opens one column. At 1440, the first screen shows that commentator alone under the strip, and no other commentator is named in view.
Steps: 1440, `B/index.html#by=simplicius&note=simp-3&cm=both&ar=both` (`B-d1440-01-arrive-simp3.jpg`). Philoponus 22,17 (402a1–4) covers the same lines but is not opened.

**B6. The variant mark is unexplained on touch and contradicts D.** See letter-only item 4.
Steps: iPhone 13, passage 1. The simp-3 lemma shows "περὶ ψυχῆς" with a red dotted underline and no explanation anywhere on screen (`B-i13-06-y2400.jpg`). Compare D on the same note (`trip-i13-03-D-back-en.jpg`).

Minor, no point withheld: at 1440 with Long notes set to First lines, Philoponus 21,8 shows a faded "AI translation" label with no English under it before "Read in full" (`Blen-01-short-desk.jpg`).

## Not found

The following were looked for and not found: sideways scroll, script errors, controls that do nothing, broken round trips between D and B (languages, back link, "Book view"), a wrong note after changing commentator (simp-2 to Philoponus opened phil-2), or text not in the data. Target sizes were not measured again.
