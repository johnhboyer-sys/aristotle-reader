# Critique 19: r10/D (book view) and r10/B (compare view)

## Method

I worked through De anima 402a1–4 as a scholar would, phone first, in Chromium through Playwright: `devices['iPhone 13']`, `['iPhone SE']`, `['Pixel 7']`, with `locator.tap()`. Then I worked at 1440×900 and 1024×768, with one full journey by keyboard only (D and B, 1440 and 1024).

- 262 screenshots and crops are in `r10/t19/`. I looked at every one, most through the contact sheets in `r10/t19/sheets/`. Scripts are in `r10/t19/s/`.
- `node accept2.js r10`: ALL 146 PASSED, exit 0 (`r10/t19/accept2.log`). X-1 (accept.js) passes.
- The data changed while I worked. At 18:51 the orchestrator edited `data/commentary.json` (phil-1's report of Alexander restored, aq-1 "in hoc tractatu", OCR fixes; `data/CHANGES.md`). Shots taken before then show the old phil-1 report. I reran `accept2.js r10` on the new data (`r10/t19/accept2-newdata.log`); see the end of this file.
- No page scrolled sideways or threw a script error on any device.
- Accessibility trees (`locator.ariaSnapshot()`) are saved as `r10/t19/ax-*.yml`: D's note, quote sheet and panel, lens on all three words, contents, commentator and Text sheets; B's chart (phone and 1440), a phone note and Settings.

### Journeys

**D on each phone** (`s/dphone.js`). phil-1 from the top; strip opened, "2 lines before and after", closed; the 402a10 tag and its sheet, closed by a tap above it; the foot of the note (Quotes, Reports, Next, Also on); the lens on εἴδησις, ἀκρίβεια and ἱστορία, each scrolled to its end; Open from a lens row; contents sheet; commentator sheet to Aquinas; Text sheet to English and back; `#by=alexander`, them-1-p2, phil-8, simp-3.

**D to B and back on each phone** (`s/bphone.js`). Compare tapped from phil-1 (iPhone 13), simp-3 (SE), them-1-p1 (Pixel 7) and phil-8 (iPhone 13), each from y=900. In B: the chart, line a2, the 6,35 bar, the to-chart bar, Settings, Notes set to English, Next passage to passage 4, Back. D came back in English only, at y=900 every time.

**Desktop** (`s/desk.js`, `s/bu2.js`, `s/aq.js`). D: phil-1 plain, at y=600, the quoted line at y=300, 600, 900, 1400 and closed by Escape, the lens from the strip word ἀκρίβειαν, the tag pressed while the lens is open (the lens gives way to the panel), them-1-p1, aq-1, phil-8, simp-3, `#by=alexander`. B: arrivals from phil-1, simp-3, phil-8, them-1-p2, aq-1; the 6,35 bar with Simplicius not side by side (1024); four open and the Aquinas bar; Settings; the B-U2 steps.

**Keyboard** (`s/kb.js`, `s/kbB.js`, `s/kbB2.js`). D: Skip to the note; Also on links; the commentator menu to Simplicius; Next; Compare. B: Tab order from the top (first bar after 10 Tabs, first note after 18), arrow keys between bars, Enter on a bar, Read in full and Show less, Settings with ↓ and Escape, a "Still on" link, Next passage, Back.

### Reading the notes

On 402a1–4 the three ancient commentators set ἀκρίβεια in different places, and both pages let me see it quickly. Themistius puts it in the demonstrations (τῇ τῶν ἀποδείξεων ἀκριβείᾳ). Philoponus 22,17 puts it in the cognition (τῷ τὴν γνῶσιν ἀκριβεστέραν). Simplicius 6,35 puts it in the science and its distance from its object (διὰ τὴν πόρρω αὐτῶν ἀπόστασιν). Aquinas n. 4–5 sets *certitudo* against the worth of the object. On the phone, line a2 in B gives this as one list under the sticky bars; the lens on ἀκρίβεια gives it in D. Every lens excerpt I read is in its note.

## 1. JUDGE items

| Item | Verdict | Evidence |
|---|---|---|
| D-R5 | Pass | Greek and English read as one size on all three phones and at 1440 and 1024 (`D-i13-01-top`, `D-px7-01-top`, `W-w1440-01-D-phil1`); Aquinas's Latin matches (`D-i13-20-aquinas`). |
| D-B3 | Pass | `markOrig`, `markEnglish` (via `markSpan`) and `quotedHTML` mark only exact substrings held in `quotes[].orig`, `.en`, `.aristotle[].gr/.en` and `.variants`, found with `indexOf`. There is no word-run matching against Aristotle's lines. |
| D-B4 | Pass | `lemmaCheck` (shared core, line 116 of `core.txt`) walks the lemma along the note's lines plus one line either side, from the data alone, with no alignment. The extra line is there for simp-2, whose lemma begins with μᾶλλον at the end of a1. This is wider than "own range only" in the letter, for a reason the data forces; I take no point. |
| B-R6 | Pass | Greek and English read as one size in B's columns at 1440 and 1024 and in the phone notes (`B-i13-phil-1-04-bar-simp2`, `W-w1440-14-B-from-phil-1`). |
| B-U2 | Pass | 1440 and 1024 by keyboard: 9 Tabs to line 402a4, Enter, "Read it here" on Themistius 402a4–7, Enter, then scroll in 450px steps. Each head stays over its column down to that column's end mark; the end marks sit level and the heads leave together (`BU2-w1440-*`, `BU2-w1024-*`). |
| B-B3 | Pass | Every key `save()` writes (`p, l, c, order, open, ar, cm, len, exp, from, cur, at, off`, and r10's `side`) changes the page at 1440. `side` brings a commentator in as a column (`W-w1024-20-B-click-635`). On the phone it is not written, like `open` (B-F4). |
| B-B4 | Pass | `renderReading` keys its rows on `Math.max(u.f, p.f)`, the start line only; `alignRows` evens heights within a row. |

## 2. Items checked by eye

### Added or tightened in r10

| Item | Verdict | What I saw |
|---|---|---|
| D-F1 / D-F15 | Pass | Commentator menu by keyboard, Simplicius, Enter: focus on simp-1's h1, top 353px (1440 and 1024). |
| D-F16 | Pass | iPhone 13, lens Open: focus on the opened note's h1, top 169px. |
| D-F17 | **Letter only** | It returns to the same pixel offset. When the reader changes the notes' language in B, which D-F6 requires D to keep, that offset is a different place in the note (D-new-2). |
| D-U12 | Pass | The comma sits against the tag's pink box (0px), on its line, on SE, Pixel 7 and 1440 (`crop-tag-i13.png`, `s/meas1.js`). |
| D-U13 | Pass | At 1440 and 1024 the quoted line opens in the lens's side panel; the text moves aside and Quotes, Reports and Next stay clear at y=300 to 1400. |
| D-H5 | Pass | Reports line: "Alexander of Aphrodisias (commentary lost), as Plutarch reports him". Also on, the commentator sheet, the notice and B all read "reported by Philoponus 21,8, who cites Plutarch". |
| D-H11 | Pass | No English is dotted in the quoted-line sheet or panel. |
| B-F15 | Pass | 1024, 6,35 bar: Simplicius replaces Themistius as a column and the note is under the bars. 1440, four open, the Aquinas bar: Aquinas comes in and Simplicius goes to the notice. |
| B-F16 | Pass | Bar click and Enter from the top: note top at 195px, bars end at 187px. Line 402a4 by Enter: the "Who comments on" heading at 182px. |
| B-F17 | Pass | Read in full by Enter: focus on the note, top 244px. Show less: focus back on Read in full, on screen. |
| B-F18 | Pass | From simp-3, "Still on 402a1–4, pp. 1–2, lines unchecked" and "22,17" are buttons; Enter brings them-1-p1 in under the bars with focus on it. |
| B-U15 | Pass | SE Settings: Aristotle, Notes and Long notes fit their frames (`B-se-simp-3-06-settings`). |
| B-P10 | Pass | On every phone the header sits directly on the passage band at arrival (`crop-arrive-top.png`). |
| B-X3 | Pass at 1440 | Passage 1: "↓ read with the next passage · underlined …"; passage 4: dashed, ↑, underlined, not held. Each mark is shown. On SE see "Noted". |

### 30 other items looked at, met

- **D:** D-R1, D-R2, D-R3, D-R4, D-R6, D-C1, D-C2, D-C3, D-C4 (them-1-p1 → simp-1 via the menu), D-F5, D-F7, D-F12, D-U2, D-U8, D-U9, D-U11, D-P1, D-P2, D-H1, D-H4, D-H6 (simp-3, phil-8), D-H8, D-X2, D-X3.
- **B:** B-R2, B-R4, B-C2, B-C3, B-C4, B-C5, B-F7, B-F13 (Escape in Settings back to "Commentators: 3 of 4"), B-U1, B-U11, B-H1, B-H3, B-H6 (current phil-8 bar keeps pale dashes), B-H7, B-H9, B-P1, B-P4, B-P5.

### Met only in letter

- **D-F17**: see D-new-2.
- **B-F9** (arrival lands on the note you came from): met on a first visit only. See B-new-1.
- **D-H10, for a screen reader**: see "Noted" (quote view).

## 3. New defects

### D

**D-new-1. Following a reported reader from "Also on" leaves focus off screen.** (Functionality)
1. 1440 or 1024, `r10/D/index.html#by=philoponus&note=phil-2`. Tab to the Alexander row in Also on (12 Tabs after Skip), Enter.
2. The page shows phil-1 at Alexander's report (y=668), but focus is on phil-1's h1, 315px above the window (345px at 1024). The next Tab goes to the 402a10 tag at the top.
3. Same with the Attic exegetes row (`para=3`), and on iPhone 13 (`#by=alexander`: focus on the h1 825px up).

A screen reader starts reading at the note's heading, not at the report the reader asked for. D-F13 and D-F16 treat focus left off screen as a failure; this is the same fault on another route. Put focus on the report paragraph or on the notice above it. (`s/kb.js`, `K-w1440-02-alexander`, `-03-alexander-tab`)

**D-new-2. After a language change in B, Back lands in the wrong place.** (Functionality; D-F17 met in letter only)
1. iPhone 13, phil-1, scroll to Alexander's report (y=1500). Compare. In B, Settings, Notes "English". Back.
2. D shows English only, as D-F6 requires, and scrolls to y=1500. With the Greek gone, y=1500 is now the Also on list ("Themistius 402a1–4 …"), past the end of the note.
3. The same on SE and Pixel 7 (Reports line, Also on) and at 1440 (y=900 "ἡ δὲ εἴδησις λέγεται τριχῶς" comes back as the Reports line; y=1500 is clamped to 942).

D stores a pixel offset (`placeKey`, `sessionStorage`), which holds only while the layout is unchanged. Storing the paragraph in view and its offset (the way B keeps `at` and `off`) would keep the place across a language change. (`s/place.js`, `PLACE-*`)

**D-new-3. The red rule of a reported passage touches the Greek.** (UI craft)
1. Any device, `#by=alexander` (or the Attic exegetes row).
2. The red mark beside Philoponus's report is a 3px box-shadow (`.row.at`, `-14px 0 0 -11px`) whose right edge sits exactly on the text's left edge (0px gap). The breathings of ὁ, Ἀττικοὶ, ἐξηγήσαντο and ὑπολαμβάνομεν touch it on the phone and at 1440 (`crop-alex-i13.png`, `W1440-D-alexander.jpg`).

The grey rule beside the English stands 12px off its text. The red one needs the same space. (`s/meas3.js`)

### B

**B-new-1. After one Compare, a later Compare can open without the note you came from.** (Functionality; B-F9 met in letter only)
1. 1440, fresh browser. D phil-1, Compare, Back. In D choose Aquinas (aq-1), Compare.
2. B opens at the top of passage 1. Columns: Philoponus, Themistius, Simplicius. The notice reads "Also open, not shown side by side: Aquinas." aq-1, the note the reader came from, is not on the page. Back reads "Back to Aquinas n. 3–6".
3. At 1024 after the same first visit, every Simplicius note (simp-1 to simp-4) and both Aquinas notes do the same: 6 of 19 arrivals. At 1440, 2 of 19 (aq-1, aq-2). After a first visit from simp-2 instead, aq-1 and aq-2 fail at 1440. Phones are unaffected (0 of 19).

Cause: `load()` moves the came-from commentator to the front of the order only when no order is stored (`if (!storedOrder && !h.get('order'))`). Once a visit has stored an order, the came-from column is dropped whenever he comes after the column limit. The r10 `side` rule already protects the came-from column; the arrival needs the same: show `fu.by` as a column whatever the stored order. accept2's B-F9 opens each arrival in a fresh browser, so it never meets a stored order. (`s/aq2.js`, `s/arrmatrix.js`, `AQ2-w1440-after-phil1-visit.jpg`)

**B-new-2. The chart clips the descenders of every lemma at desktop widths.** (UI craft)
1. 1440 or 1024, any passage. Look at a bar with a lemma: "6,35 μᾶλλον δ’ ἑτέραν ἑτέρας ἢ …", or the current Aquinas bar "Bonorum et honorabilium notitiam opinantes …".
2. The lemma span `.lm` (and `.bl`) has `overflow:hidden` with `line-height:13px` at 13px type. The tails of μ, ρ and β are cut flat, and the p of *opinantes* loses most of its stem. With `overflow:visible` the full letters show and still fit inside the 28px bar (`crop-g-cmp.png`: top clipped, bottom unclipped; `crop-aqbar3x.png` against `crop-aqbar3x-visible.png`).

In Greek a cut ρ reads close to ο. The clipping is on the line box, not the bar; a taller line box (or `overflow:clip` on the bar only, with an ellipsis set by width) would keep the letters whole. (`s/barvis.js`, `s/barvis2.js`)

### Noted, no points

- **D quote view for a screen reader.** The quoted-line sheet and panel prefix each dotted span with "quoted:" but give no end, unlike the note text, which says "(end of quotation)". The tree reads "quoted: πάντῃ δὲ πάντως ἐστὶ τῶν a11χαλεπωτάτων quoted: λαβεῖν …", so ἐστὶ τῶν χαλεπωτάτων sounds quoted, the reading D-H10 rules out. `quotedHTML`'s `mark` could add the same "(end of quotation)" `markSpan` uses (`ax-D-i13-quote.yml`).
- **B on SE, passage 3.** Bar labels drop ↓ ("a10–13", "a10–11") where iPhone 13 shows "a10–13 ↓"; ↑ is kept and the key still names ↓. Passage 2 drops Philoponus's "26" from "a7–8 ↓". The ranges still show, so B-C3 holds (`s/sedown.js`).
- **B at 1024, arrival from them-1-p2.** The Philoponus column beside Themistius shows only its head on the first screen; Simplicius, who also comments on 402a4–7, is in the notice. Row alignment explains it (Conflicts), and B-C6 is scored at 1440.
- **Phone B arrival** opens the came-from note in First lines, two lines of Greek and "Read in full". The note is there and marked; a reader coming from the whole note might expect it open.

## 4. Scores

A point is withheld only for a RUBRIC item that fails in letter or spirit, or for a reproducible defect above. Phone counts double.

### D, one commentary as a book

| Criterion | Score | Withheld | Cite |
|---|---|---|---|
| Reading | 10 | 0 | |
| Comparison | 10 | 0 | |
| Functionality | 8 | 2 | D-new-1 (focus off screen after a reported-reader link; D-F13/D-F16 in spirit); D-new-2 (place lost after a language change in B; D-F17 in letter only) |
| UI craft | 9 | 1 | D-new-3 (red rule touches the Greek) |
| Phone (×2) | 10 → 20 | 0 | |
| Scale and honesty | 10 | 0 | |
| Buildability | 10 | 0 | |
| Restraint | 10 | 0 | |
| **Total** | **87 / 90** | | |

### B, commentaries compared

| Criterion | Score | Withheld | Cite |
|---|---|---|---|
| Reading | 10 | 0 | |
| Comparison | 10 | 0 | |
| Functionality | 9 | 1 | B-new-1 (came-from note missing after an earlier visit; B-F9 in letter only) |
| UI craft | 9 | 1 | B-new-2 (lemma descenders clipped in chart bars) |
| Phone (×2) | 10 → 20 | 0 | |
| Scale and honesty | 10 | 0 | |
| Buildability | 10 | 0 | |
| Restraint | 10 | 0 | |
| **Total** | **88 / 90** | | |

### What each page needs for 90

D:
- After a link to a reported reader (`#by=alexander`, `para=`), put focus on the report or its notice, on screen.
- Keep the place in the note as a paragraph and offset, not as a pixel offset, so Back after a language change lands on the same paragraph.
- Give the red report rule the same gap from its text as the grey rule beside the English.

B:
- On arrival from D, always show the came-from commentator as a column, whatever order is stored.
- Stop clipping chart lemmas on the line box: let descenders show inside the bar.

Suggested checks for the rubric: B-F9 run after one earlier Compare in the same browser (1440 and 1024); D-F17 run with Notes changed to English in B before Back; D's focus after each Also on link.

## accept2 on the edited data

`node accept2.js r10` after the 18:51 data edit: ALL 146 PASSED, exit 0 (`r10/t19/accept2-newdata.log`). The six defects above are untouched by the edit: they are in the page code, not the data.
