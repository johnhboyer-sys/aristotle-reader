# Critique 20: r10/D (book view) and r10/B (compare view)

## Method

I prepared De anima 402a1–4 for a seminar, mostly on the phone: Playwright, Chromium, `devices['iPhone 13']`, `['iPhone SE']`, `['Pixel 7']`, `locator.tap()`. Then I worked at 1440×900 and 1024×768 by keyboard only.

- Screenshots are in `r10/t20/`, contact sheets in `r10/t20/sheets/`, scripts in `r10/t20/s/`. I looked at every shot, most through the sheets.
- `node accept2.js r10`: ALL 146 PASSED, exit 0 (`r10/t20/accept2.log`). X-1 (accept.js) passes.
- No page scrolled sideways or threw a script error on any device.
- I checked aq-1's Latin against Corpus Thomisticum (`corpusthomisticum.org/can1.html`, Sent. De an. I l. 1 n. 3–6), segment by segment. Five of six segments match. The last does not (H1 below). I could not reach the CAG Greek, so the Greek is checked against itself: notes, lemmata, lens and quotations.

### The seminar work

**Themistius on 402a1–4** (D, `#by=themistius&note=them-1-p1`, iPhone 13, `D1-*`). Every science is fine and honourable. One surpasses another by the exactness of its demonstrations (τῇ τῶν ἀποδείξεων ἀκριβείᾳ) or by the worth of its objects. Geometry has more exactness, astronomy more wonder. The science of soul wins on both counts. The head says "No lemma: Themistius paraphrases. Part 1 of 3 … the division into parts is the editors', not his."

**Against Philoponus and Simplicius** (Compare from D, iPhone 13; line a2 picked; three notes read in full; `B1-*`).
- Philoponus 22,17 puts ἀκρίβεια in the cognition (τῷ τὴν γνῶσιν ἀκριβεστέραν). Astronomy beats medicine on both counts.
- Simplicius 6,35 puts it in the science: geometry is more exact than astronomy, whose objects are far off.
- Simplicius 7,15 reads ἱστορία as ἐπιστήμη.
- The a2 list names Themistius part 1, Philoponus 22,17 and Simplicius 6,35 with their lemmata, and Aquinas as not shown. Philoponus 21,8 (402a1 only) is rightly absent.

**The three words: every lens row checked against its note and the Greek** (`D2-iPhone13-*`).

| | εἴδησις | ἀκρίβεια | ἱστορία |
|---|---|---|---|
| Themistius | excerpt in them-1; "does not use the word … in this excerpt" true (γνῶσιν) | both excerpt pieces in them-1; ἀκριβείᾳ and ἀκριβές marked | excerpt in them-1; "does not use the word" true |
| Philoponus | phil-1; "you are reading this" | phil-2 22,17; "geometry over mechanics" is in the note, past the excerpt | "Not in the excerpt held of his note on 402a1–4 (22,17)"; link "Open that note", 100×44 |
| Simplicius | simp-1 6,18 | simp-2 6,35 | simp-3 7,15 |
| Aquinas | *notitiam*, n. 3–6, matches CT | *certior*, both sentences match CT n. 4–5 | *historiam*, matches CT n. 6 |
| Alexander | reported by Philoponus 21,8, who cites Plutarch | | |

Every excerpt is an exact substring of its note. Each gloss is borne out by the note. Open from a lens row lands on the note's h1.

**Aquinas tied to Aristotle's lines** (`D5-px7-*`). aq-1 is labelled "Moerbeke's Latin of 402a1–4"; the strip shows Ross 402a1–4. The lens names Moerbeke's word for each Greek one. The commentator list opens phil-1 from aq-1, as D-C4 asks.

**Alexander and his source.** The Reports line reads "Alexander of Aphrodisias (commentary lost), as Plutarch reports him". "Also on", the commentator sheet, the notice and all of B read "reported by Philoponus 21,8, who cites Plutarch". From the menu and from `#by=alexander` the notice is the same, and both land on ὁ μὲν οὖν Ἀλέξανδρος, ὥς φησιν ὁ Πλούταρχος.

**The 402a10 quotation** (`D3-*`, three phones; `K1440-D-04`, `K1024-D-04`). "Philoponus writes πάντῃ δὲ πάντως χαλεπώτατόν ἐστι λαβεῖν τινα πίστιν περὶ αὐτῆς", with χαλεπώτατόν ἐστι underlined. Only πάντῃ δὲ πάντως and λαβεῖν τινα πίστιν περὶ αὐτῆς are dotted in Aristotle's lines. Smith's English is not dotted. Escape or Close returns focus to the tag.

**Long notes.** phil-1, phil-2, them-1-p1 and aq-1 read in both languages on all three phones and at both desktop widths. Paragraphs alternate Greek or Latin and English, and no block runs long.

**Copy reference** (B, iPhone 13):
- Themistius, In De an. pp. 1–2, line numbers to be checked (CAG V.3, ed. Heinze 1899), paraphrase of De anima 402a1–22, part on 402a1–4
- Philoponus, In De an. 21,8 (CAG XV, ed. Hayduck 1897), on De anima 402a1
- Philoponus, In De an. 22,17 (CAG XV, ed. Hayduck 1897), on De anima 402a1–4
- Simplicius (?), In De an. 6,18 / 6,35 / 7,15 (CAG XI, ed. Hayduck 1882), on De anima 402a1 / 402a2–3 / 402a3–4

**Reload and place.**
- B, iPhone 13, six notes open, simp-2 in view at y=4623: after reload, y=4631 with the same notes open.
- D, phil-2 at y=1200: a reload returns to y=1200. With the lens open, a reload reopens it.
- D→B (Notes set to English)→Back: D shows English only. The place comes back clamped to the shorter English page.

**All four passages** (B, three phones, `B3-*`). I stepped through with the header's next-passage button. Each step focuses the new h1. The charts are clean on SE.

**Every control.**
- D: contents, commentator and Text sheets; the strip and "2 lines before and after"; the 402a10 tag; the lens from strip words and from word buttons; Open in each lens row; Compare; Previous and Next.
- B: Back; header and line-bar passage steps; line picks; bars; Read in full and Show less; Book view; Copy reference; Settings (Aristotle, Notes, Long notes, checkboxes, ↑ ↓, Oldest first); Show Aquinas; Read it here; Go to; Close on columns.

**Keyboard, 1440 and 1024** (`s/k1.js`–`k6.js`, `s/kb1.js`).
- D: the first Tab is "Skip to the note". The lens and quote both take focus and give it back on Escape. Choosing a commentator from the header menu by keyboard focuses the new h1. The language buttons keep focus.
- B: 9 Tabs to line 402a4. Enter focuses "Who comments on 402a4"; Read it here focuses the note.

## 1. JUDGE items

| Item | Verdict | Evidence |
|---|---|---|
| D-R5 | Pass | Greek 17.5px and English 17px Literata read as one size on all phones and at both desktop widths. Latin in aq-1 reads the same (`D1-i13-01`, `D5-px7-01`, `K1440-D-01`). |
| D-B3 | Pass | `markOrig`, `markEnglish` and `quotedHTML` mark only exact substrings from `quotes[].orig`, `.en`, `.aristotle[].gr` and `.variants`. There is no word-run matching. |
| D-B4 | Pass | `lemmaCheck` (shared core) walks the lemma over the note's own lines plus one line either side, for a word split at a line end (μᾶλλον in simp-2), with no alignment data. Output checked: phil-6 ἔπειτα; phil-8 χαλεπώτατόν ἐστι; phil-9 ζητήματος, πολλοῖς (καί left out); phil-10 δὴ, τοῦ; simp-3 περὶ ψυχῆς. phil-1 and simp-2 are unmarked. |
| B-R6 | Pass | Greek 17px and English 16.5px read as one size in the phone notes and the desktop columns (`B1-i13-05-*`, `K1440-B-01`). |
| B-U2 | Pass | At 1440, Enter on line 402a4, Read it here on Themistius 402a4–7, then scroll. The heads stay over their columns until the end marks, which sit level at the page foot (`K1440-B-04-scroll0`–`3`). |
| B-B3 | Pass | At 1440 each of `p, l, c, order, open, ar, cm, len, exp, from, cur, side, at` changes the page. On iPhone 13 all do except `open` and `side`, which the phone never writes (`s/bb3.js`). |
| B-B4 | Pass | `renderReading` keys rows on `Math.max(u.f, p.f)`, the start line only. `alignRows` only evens heights within a row. |

## 2. AUTO items met in letter only

- **B-H1.** The chart rows and key on passages 3 and 4 say "not held here" for Simplicius. The passage links at the foot of the page say "Simplicius (?) none" for the same lines (B1).
- **B-F13.** At 1440, Enter on a passage line keeps focus. On the phone the line row is the control that picks a line (B-F6). A tap or Enter on it redraws the page and drops focus to the body (B2).

## 3. New defects

**D1. The first Bekker number in the strip is cut off when the lens or the quoted line is open.** (D, UI craft)
1. 1024×768 (anything from 1024 to 1279 wide), `r10/D/index.html#by=philoponus&note=phil-1&lens=ἀκρίβεια`. Clicking the 402a10 tag does the same.
2. The strip's first line number reads "02a1": its text starts at x = −3px, so the "4" is off the window. a2–a4 sit 17px from the edge. At 1280 and above they sit 40px in.

It happens on every note. The side panel sets `--ml:40px` for this width range, and the strip's number column hangs 16px past it. Shots: `K1024-D-13-lens-strip-edge.jpg`, `sheets/zoom-1024-lens-strip.jpg`. Measured in `s/k5.js` and `s/k6.js`. This was already present in r9.

**H1. The Latin of aq-1 drops two words that the English translates.** (D and B, Scale and honesty; one data fix)
1. D `#by=aquinas&note=aq-1`, last paragraph. In B, choose Show Aquinas, then Read in full.
2. The Latin ends "… quae pertinent ad ipsam animam." The English says "He says 'history' because **in this treatise** he treats the soul in a kind of summary …".
3. Corpus Thomisticum reads "… quae pertinent ad ipsam animam, **in hoc tractatu**."

The page shows a cut-free Latin sentence that is in fact cut, and an English phrase with nothing under it. Elsewhere the data marks every cut with "…". Restore ", in hoc tractatu" in `aq-1.orig`. That is the source's own text and needs no new wording. The lens's English for ἱστορία rightly leaves the phrase out. Check: `s/d5.js`, `s/b4.js`; shot `B4-i13-aq1-end`.

**B1. The passage links at the foot of B say "none" where the chart says "not held".** (B, Scale and honesty)
1. Any device, B on passage 3 (`#p=3&c=themistius,philoponus,simplicius`), or passage 2 or 4. Look at the Previous/Next passage boxes at the foot.
2. "Next passage, 402a10–13 › … Themistius 1 · Philoponus 3 · Simplicius (?) none". On passage 4 the Previous box reads "… Simplicius (?) none" for 402a7–10.

The chart above says "not held here" for both passages, and the key says "Simplicius (?): notes held on 402a1–7 only". The data holds nothing for him past 402a7, so "none" claims he wrote no note there. This is the error B-H1 fixed in the chart. `countLine` should say "not held" when `HELD` does not cover the passage. Shots: `B3-*-p3-c-mid`, `B3-*-p4-d-end`; `s/bb3.js` prints the text at 1440 and on iPhone 13.

**B2. On the phone, picking a line drops focus to the page body.** (B, Functionality)
1. iPhone 13, `#p=1&c=themistius,philoponus,simplicius&from=phil-1`. Focus or tap "a2" in the chart's line row and press Enter.
2. The page jumps to the 402a2 group, and `document.activeElement` is BODY, 1,753px above.

"402a3: back to the chart" also leaves focus on itself, 2,000px below the chart it scrolled to. A thumb user does not notice either. A VoiceOver user is sent to the top of the page each time. Put focus on the who-list for the picked line, as the 1440 layout does with its h2, and on the chart heading after "back to the chart". Script: `s/b4.js`.

**Noted, no points.**
- D: "Meta. 980a21 falls in a part of the note not given here." The given text names the Metaphysics but not the line, so this is true only in a narrow sense.
- D: a full space shows between the 402a10 tag and the comma after it (glyph side bearing). It is within D-U12's tolerance and no longer breaks the line.
- Lens English is not always the note's English word for word: a comma added for Simplicius on εἴδησις, single quotes in place of double for ἱστορία. The Greek and Latin excerpts are exact.
- B passage 2: the Philoponus row says "no note" on 402a5. Between 22,17 (46 lines) and 25 lies page 24, which may hold a note on 402a4–5 that the data lacks. I cannot check this without CAG XV. If one exists, the data should carry it as lemma-only.

## 4. Scores

A point is withheld only for a RUBRIC item that fails in spirit or for a reproducible defect above. Phone counts double.

### D, one commentary as a book

| Criterion | Score | Withheld | Cite |
|---|---|---|---|
| Reading | 10 | 0 | |
| Comparison | 10 | 0 | |
| Functionality | 10 | 0 | |
| UI craft | 9 | 1 | D1 (strip's 402a1 cut off at 1024 with the lens or quoted line open) |
| Phone (×2) | 10 → 20 | 0 | |
| Scale and honesty | 9 | 1 | H1 (aq-1 Latin drops *in hoc tractatu*, which the English translates) |
| Buildability | 10 | 0 | |
| Restraint | 10 | 0 | |
| **Total** | **88 / 90** | | |

### B, commentaries compared

| Criterion | Score | Withheld | Cite |
|---|---|---|---|
| Reading | 10 | 0 | |
| Comparison | 10 | 0 | |
| Functionality | 9 | 1 | B2 (phone line pick drops focus to body; B-F13 in letter only) |
| UI craft | 10 | 0 | |
| Phone (×2) | 10 → 20 | 0 | |
| Scale and honesty | 8 | 2 | B1 ("Simplicius (?) none" in the passage links; B-H1 in letter only); H1 (aq-1 Latin, as in D) |
| Buildability | 10 | 0 | |
| Restraint | 10 | 0 | |
| **Total** | **87 / 90** | | |

### What each page needs for 90

- Data: restore ", in hoc tractatu" at the end of `aq-1.orig` (fixes H1 on both pages).
- D: keep the strip's line numbers inside the window while the side panel is open at 1024–1279.
- B: `countLine` says "not held" for a commentator whose held lines miss the passage.
- B: after a phone line pick, focus the who-list (or its line bar). After "back to the chart", focus the chart heading.
