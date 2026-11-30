# Critique 14: r7/D (book view) and r7/B (compare view)

## Method

I prepared De anima 402a1–4 for a seminar, mostly on the phone. Playwright with `devices['iPhone 13']`, `['iPhone SE']` and `['Pixel 7']`, `locator.tap()`, Chromium (WebKit is not installed here, so the iPhone profiles ran in Chromium). Then 1440×900 and 1024×768 with the mouse, and 1440 with the keyboard only.

- 193 screenshots are in `r7/t14/`. I looked at the ones that carry each step: arrival, reading in full, chart, line picks, lens, quoted line, sheets, settings, later passages, reload, desktop columns and keyboard focus. Scripts and the acceptance log are in `r7/t14s/`.
- `node accept2.js r7`: ALL 107 PASSED, exit 0, accept.js (X-1) included (`r7/t14s/accept2.log`).
- No page has sideways scroll or a script error at any size.

### The seminar work

**Themistius on 402a1–4** (D `#by=themistius&note=them-1-p1`, B from D's Compare): every cognition is fine and honourable. One surpasses another by the exactness of its demonstrations or by the worth of its objects. Geometry has more exactness and astronomy more wonder, because astronomy's demonstrations are "softer" and it makes do with approximation. Only the science of soul wins on both counts: on exactness because the other sciences get their exactness from soul, and on wonder because soul runs through nearly all beings, from the vegetative up to intellect.

**Philoponus and Simplicius set against him** (B, phone, passage 1, line a2 picked, three notes read in full):
- Philoponus 22,17 (402a1–4) gives the same two causes, subject and exactness. His examples are different: astronomy over medicine by subject, and geometry over mechanics "on both counts".
- Simplicius 6,35 (402a2–3) has geometry more exact than astronomy, because the heavens are far off, and astronomy above optics because its objects are better.
- Only Themistius grounds the soul's double primacy in the claim that the other sciences take their exactness from soul.
- Simplicius 7,15 (402a3–4) grounds it instead in the soul's kinship with itself: the known lies nearest the knower.

**The three words in D's lens:**

| Commentator | εἴδησις | ἀκρίβεια | ἱστορία |
|---|---|---|---|
| Themistius | all cognition and science | geometry more exact, astronomy more wonderful | does not use the word; says "the science of the soul" |
| Philoponus | three senses; here, cognition of any kind | exactness of the cognition | not in the excerpt held of 22,17 (the lens says so, without contradiction) |
| Simplicius | scientific cognition only, opposed to opinion, perception and imagination | geometry more exact than astronomy | stands for ἐπιστήμη |
| Aquinas | *notitia* as *scientia speculativa* | *certitudo*: the more certain science is nobler | *historia*: a summary account short of a full inquiry |

**Aquinas** (D `aq-1`): the lemma *Bonorum et honorabilium notitiam opinantes …* is labelled "Moerbeke's Latin of 402a1–4". The strip shows Ross's Greek of 402a1–4 above it. The tie is to the range, which is all the data holds.

**Alexander:**
- D's commentator list says "Commentary lost. Reported by Philoponus 21,8, who cites Plutarch; opens the report". It lands on the paragraph ὁ μὲν οὖν Ἀλέξανδρος, ὥς φησιν ὁ Πλούταρχος, with a red notice above it.
- B lists him under the chart on passage 1 and in Settings, in the same words.

**Long notes:**
- Read in Greek and English on all three phones: them-1-p1, phil-1, phil-2, simp-1, simp-2, simp-3 and aq-1.
- Paragraph breaks keep each Greek block short.
- The quoted line 402a10–11 opens in a sheet with only the quoted words dotted.

**Copy reference** (B, phone), as copied:
- "Themistius, In De an. pp. 1–2, line numbers to be checked (CAG V.3, ed. Heinze 1899), paraphrase of De anima 402a1–22, part on 402a1–4"
- "Philoponus, In De an. 22,17 (CAG XV, ed. Hayduck 1897), on De anima 402a1–4"
- "Simplicius (?), In De an. 6,35 (CAG XI, ed. Hayduck 1882), on De anima 402a2–3"

All three are correct and keep their cautions.

**Reload:**
- B: after reading three notes in full and scrolling into simp-2, a reload and a fresh tab on the same URL both return to simp-2 with the three notes still open (on iPhone 13, SE and Pixel 7).
- D: a reload restores the scroll inside phil-1. A fresh tab on the same URL opens phil-1 at its top.
- B's Back carries Notes "English" to D, which then shows only English.

## 1. JUDGE items

| Item | Verdict | Evidence |
|---|---|---|
| D-R5 | Pass | Greek 17.5px and English 17px in Literata, on the phone and at 1440. On screen the lowercase of both looks the same size (`D1-iPhone13-01`, `K1440-D-01`). Latin in aq-1 also matches. |
| D-B3 | Pass | `markOrig`, `markEnglish` and `quotedHTML` mark only exact substrings held in `quotes[].orig`, `.en` and `.aristotle`. `markGreek` and fuzzy word-run matching are gone. The quoted line dots πάντῃ δὲ πάντως ἐστὶ τῶν / χαλεπωτάτων … αὐτῆς and leaves ἐκείνην καὶ τοῖς ζῴοις ὑπάρχειν plain. |
| D-B4 | Pass | See the note below the table. |
| B-R6 | Pass | Greek 16.5px against English 16px at 1440, and 17px against 16.5px on the phone. They read as one size in the columns and on the phone (`K1440-B-01`, `B2-iPhone13-03`). |
| B-U2 | Pass | At 1440, with 402a4 picked and "Read it here" used on Themistius 402a4–7: the Philoponus column ends after 22,17 and its head leaves with it (`K1440-B-07`, `-08`). The Themistius and Simplicius heads stay only over their own columns, down to each end mark (`-09`). |
| B-B3 | Pass | Each key was set in the hash and checked on both layouts (`t14s/bb3.js`). `p`, `l`, `c`, `order`, `ar`, `cm`, `len`, `exp`, `from`, `cur`, `at`/`off` all change the page on both. `open` exists only on the wider layout and is not written on the phone (B-F4). |
| B-B4 | Pass | `renderReading` builds its rows from `Math.max(u.f, p.f)`, the starting line clamped to the passage. `alignRows` only equalises the heights of cells in the same row. No end lines and no word data are used. |

**D-B4 in detail.** `lemmaCheck` reads the note's own lines plus one line either side. It walks each lemma segment along those words with no alignment data. The extra line departs from the rubric's "own range only", but it is needed. With the note's own range only, the same code marks μᾶλλον in simp-2 as a variant (`t14s/lc.js`), because the lemma begins at the end of a1 while the data gives 402a2–3. That would fail D-H6. All other marks are the same either way, and both real variants are caught:
- phil-9 omits καί between ζητήματος and πολλοῖς.
- phil-10 has τοῦ τί ἐστι for τὸ τί ἐστι.

## 2. AUTO items met in letter only

- **D-P5 (accept.js, 44px targets).** accept.js passes, but in the lens on ἱστορία the Philoponus row's "Open that note" link is 85×16px on every phone. The "Open" links beside it are 44px tall. The state that accept.js examines does not include this row. See defect D1.

No other AUTO item struck me as met only in letter.

## 3. New defects

**D1. A 16px link in the phone lens.** (D, Phone)
1. iPhone 13 (also SE and Pixel 7), `r7/D/index.html#by=philoponus&note=phil-1`.
2. Tap ἱστορία a4 and scroll the lens to the Philoponus row.
3. "Not in the excerpt held of his note on 402a1–4 (22,17)." is followed by "Open that note", which is 85×16px. A tap 14px below its centre lands on the row, not the link.

Shot: `D4-iPhone13-01-open-that-note.jpg`.

**D2 / B1. Bekker column letters set as capitals.** (D and B, UI craft)

The uppercase label style turns the column letter into a capital:
- D: "ALSO ON 402A1–4" under every note.
- D phone quote sheet: "QUOTED: DE AN. 402A10–11".
- B: "HOW EACH DIVIDES 402A1–4" (also 402A4–7, 402A10–13).

To reproduce, open phil-1 in D or passage 1 in B at any size. Bekker's a and b are always lowercase, as D-R7 already asks elsewhere. Shots: `D1-iPhone13-03`, `D3-iPhone13-03`, `B1-iPhone13-03`.

**B2. With Notes in English, "First lines" shows one line and some specks.** (B, Phone)
1. iPhone 13, SE or Pixel 7, `r7/B/index.html#by=simplicius&note=simp-2&cm=en` ("First lines" is the phone default). You can also choose Settings, then Notes, then English.
2. Every shortened note shows one line of English, cut by the "Read in full" button: "Every science is fine and honoural…" on iPhone 13, "Every science is fine and" on SE.
3. The second line shows only as stray dots of glyph tops.

The cause: the shortened box is a fixed 57.6px, and the "AI translation" label sits inside it. Only 36px of the English shows on SE and Pixel 7. With Notes "Both" the same box holds one Greek line and one faded line, as intended. Shots: `FADE-simp2-en.png`, `FADE-SE-simp2-en.png`, `B3-iPhone13-05-aq-note-en.jpg`.

**B3. Keyboard focus is dropped after the main actions.** (B, Functionality)
1. At 1440, Tab to the line 402a3 in the passage and press Enter.
2. The page scrolls to "Who comments on 402a3", but focus goes to `body`.
3. The next Tab jumps to "Next passage" and scrolls the page back to the top. The list just opened cannot be reached without tabbing through the toolbar and chart again.

The same happens after "Next passage" by Enter (focus to `body`, next Tab "Previous passage") and after Escape in Settings: focus does not return to "Commentators", and the next Tab goes to "Previous passage". Script: `t14s/kb2.js`.

**Noted, no points.** Each is a matter of taste, is minor, or comes from the data.
- D: after choosing a note from the contents or from Next by keyboard, focus goes to `body`. Space still scrolls the note, and the next Tab stays near the link used.
- D keeps no position inside a note in its URL. A reload restores it, but a fresh tab opens at the note's top, while B returns to the exact place.
- Red dotted underline means "lens word" in the strip and "quoted words" in the note. The quote sheet explains its own use.
- B at 1440 has two Close controls per open commentator (chart row and column head). Once the chart has scrolled away, the column head's Close is the only one in reach.
- Data, not page: the lens excerpt for Philoponus on ἀκρίβεια joins "or because the cognition is more exact" to "so astronomy is finer than medicine". In 22,17 that example illustrates the other cause, the better subject. The gloss "on both counts" reads as if it applied to both examples. The editor should look at it.

## 4. Scores

A point is withheld only where a RUBRIC item fails in spirit or a defect above reproduces. Phone counts double, so one point withheld there costs 2 of 90.

### D, one commentary as a book

| Criterion | Score | Withheld | Cite |
|---|---|---|---|
| Reading | 10 | 0 | |
| Comparison | 10 | 0 | |
| Functionality | 10 | 0 | |
| UI craft | 9 | 1 | D2 (402A1–4, DE AN. 402A10–11) |
| Phone (×2) | 9 → 18 | 1 (2 of 90) | D1; D-P5 met in letter only |
| Scale and honesty | 10 | 0 | |
| Buildability | 10 | 0 | |
| Restraint | 10 | 0 | |
| **Total** | **87 / 90** | | |

### B, commentaries compared

| Criterion | Score | Withheld | Cite |
|---|---|---|---|
| Reading | 10 | 0 | |
| Comparison | 10 | 0 | |
| Functionality | 9 | 1 | B3 (focus dropped after line pick, Next, Escape) |
| UI craft | 9 | 1 | B1 (402A1–4 in the chart heading) |
| Phone (×2) | 9 → 18 | 1 (2 of 90) | B2 (English first lines show one cut line) |
| Scale and honesty | 10 | 0 | |
| Buildability | 10 | 0 | |
| Restraint | 10 | 0 | |
| **Total** | **86 / 90** | | |

### What reaches 90

- D: make "Open that note" a 44px target, or drop it and use the row's "Open" as the other rows do. Keep Bekker letters lowercase inside uppercase labels, for example by wrapping the number in a span with `text-transform:none`.
- B: the same Bekker fix in "How each divides". Let the shortened box grow by the label's height, or put the label outside it. After a line pick, Next passage and Escape in Settings, move focus to the list, the passage heading or the Commentators button.
