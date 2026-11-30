# Critique 16: r8/D (book view) and r8/B (compare view)

## Method

I prepared De anima 402a1–4 for a seminar, mostly on the phone. I used Playwright with `devices['iPhone 13']`, `['iPhone SE']` and `['Pixel 7']` and `locator.tap()`, in Chromium. Then I worked at 1440×900 and 1024×768 with the keyboard only.

- There are 102 screenshots in `r8/t16/` and I looked at each one. The scripts are in `r8/t16/s/`.
- `node accept2.js r8`: ALL 121 PASSED, exit 0, and X-1 (accept.js) passes. The log is `r8/t16/accept2.log`.
- No page scrolls sideways and none throws a script error at any size.

### The seminar work

**Themistius on 402a1–4.** D `#by=themistius&note=them-1-p1` on the phone, read through in Greek and English (`D1-i13-01` to `-07`).
- All cognition and science is fine and honourable.
- One kind surpasses another by the exactness *of its demonstrations* (τῇ τῶν ἀποδείξεων ἀκριβείᾳ) or by the worth of its objects.
- Geometry has more exactness and astronomy more wonder, because astronomy's demonstrations are "softer".
- The science of soul wins on both counts. It wins on exactness because the other sciences get their exactness from soul, and on wonder because soul runs through nearly all beings.

**Philoponus and Simplicius set against him.** I used B from D's Compare, on the phone, with line a2 picked and four notes read in full (`B1-*`, `B2-*`).
- Philoponus 22,17 has two causes: the better subject, or the cognition being more exact (τῷ τὴν γνῶσιν ἀκριβεστέραν). His examples are astronomy over medicine and geometry over mechanics.
- Simplicius 6,35 has geometry more exact than astronomy, because the heavens are far off, and astronomy above optics by its objects.
- Simplicius 7,15 grounds the soul's exactness in its kinship with itself.
- Themistius is the only one who places ἀκρίβεια in demonstrations, and the only one who says the other sciences take their exactness from soul.

**The three words, with the lens checked against the notes.** For each row I asked whether the excerpt says what the line above it says, and whether the excerpt is in the note it links to.

| | εἴδησις | ἀκρίβεια | ἱστορία |
|---|---|---|---|
| Themistius | "all cognition and science": matches; the excerpt is in them-1 | "geometry more exact, astronomy more wonderful": matches. The summary leaves out his own point, exactness *of demonstrations* (editorial, not scored) | "says 'the science of the soul'": matches |
| Philoponus | "three senses; here, cognition of any kind": matches phil-1 | matches phil-2. "so does geometry over mechanics" is in the note, not in the excerpt | "Not in the excerpt held of his note on 402a1–4": true |
| Simplicius | "scientific cognition only": matches simp-1 | matches. "the heavens being far off" is in the note, but the excerpt's "…" cuts it out | "stands for science": matches simp-3 |
| Aquinas | "speculative science": matches aq-1 | **The excerpt *sic scientia illa est nobilior, quae est certior* is not in aq-1, or in any held note. Nothing held says "the object counts for more".** See D1. | matches aq-1 |
| Alexander | "the phrase is elliptical": matches phil-1 and the report | | |

I checked this by script too: of the 13 lens excerpts, only Aquinas on ἀκρίβεια is found in no held note. I could not reach Corpus Thomisticum to check the Latin against the source.

**Aquinas's Latin tied to Aristotle's lines.** aq-1's lemma *Bonorum et honorabilium notitiam opinantes …* is labelled "Moerbeke's Latin of 402a1–4". Above it, the strip shows Ross's Greek of 402a1–4. In the lens, each Aquinas row names Moerbeke's word (*notitia*, *certitudo*, *historia*). The tie is to the range, which is all the data holds.

**Alexander and his source.** From phil-1, the commentator sheet reads "Commentary lost. Reported by Philoponus 21,8, who cites Plutarch; opens the report". It lands on ὁ μὲν οὖν Ἀλέξανδρος, ὥς φησιν ὁ Πλούταρχος with a red notice (`D3-i13-04`, `-05`). B gives the same words under the chart and in Settings (`B3-iPhone13-03`).

**Copy reference** (B, phone), as copied:
- "Themistius, In De an. pp. 1–2, line numbers to be checked (CAG V.3, ed. Heinze 1899), paraphrase of De anima 402a1–22, part on 402a1–4"
- "Philoponus, In De an. 22,17 (CAG XV, ed. Hayduck 1897), on De anima 402a1–4"
- "Simplicius (?), In De an. 6,35 (CAG XI, ed. Hayduck 1882), on De anima 402a2–3"

**Reload.**
- B: with four notes open in full and simp-2 in view, a reload returned the same hash, the same notes open and the same scroll position.
- D: a reload of simp-2 at y=500 came back at y=500.

**Stepping through.**
- D: Next ran through all ten Philoponus notes, phil-1 to phil-10.
- B: passages 1 to 4 on all three phones (`B3-*-p2` to `-p4`).

**Every control.** I used each of these at least once:
- D: contents, commentator and Text sheets; the strip and "2 lines before and after"; the 402a10 tag; the lens from the strip and from the word buttons; Open in the lens; Compare.
- B: Back; next and previous passage; line picks; bars; Read in full and Show less; Book view; Copy reference; Settings (Aristotle, Notes, Long notes, checkboxes, ↑ ↓, Oldest first); Show Aquinas; Read it here; Close on columns.

I set each hash key of B on both layouts (`s/bb3.js`).

**Keyboard, 1440 and 1024** (`s/k2.js`).
- In D the first Tab is "Skip to the note", and Enter moves focus to the h1.
- Enter on a word button puts focus on the lens heading. Escape closes the lens and returns focus to the word.
- Enter on Next opens simp-2 with focus on its h1.
- Compare opens B. In B, 10 Tabs reach the single chart bar stop, and the tab order wraps after the last control.

## 1. JUDGE items

| Item | Verdict | Evidence |
|---|---|---|
| D-R5 | Pass | On the phone, at 1440 and at 1024, the lowercase of the Greek and the English read as one size (`D1-i13-01`, `K1024-D-04`). The Latin in aq-1 matches too (`D3-i13-15-aq1-s2`). |
| D-B3 | Pass | `markOrig`, `markEnglish` and `quotedHTML` mark only exact substrings held in `quotes[].orig`, `.en` and `.aristotle`. There is no word-run matching. The sentence-greying in `stripMarks` is not quotation marking. |
| D-B4 | Pass | `lemmaCheck` (in the shared core) walks the lemma along the note's own lines, plus one line either side, with no alignment data. The extra line is needed because simp-2's lemma begins with μᾶλλον at the end of a1, while the data gives 402a2–3. All six cases in D-H6 come out right. |
| B-R6 | Pass | In the columns at 1024 and on the phone, the Greek and the English read as one size (`K1024-B-10`, `B2-i13-02-*`). |
| B-U2 | Pass | At 1440, with 402a4 picked and "Read it here" used on Themistius 402a4–7, the Philoponus column ends and its head leaves with it. The Themistius and Simplicius heads stay over their own columns down to each end mark (`K1440-B-04`, `-05-scroll1` to `6`). Measured: each head's bottom stays above its column's bottom. |
| B-B3 | Pass | Each of `p, l, c, order, open, ar, cm, len, exp, from, cur, at` changes the page at 1440. On iPhone 13 every key changes the page except `open`, which the phone does not write (B-F4). |
| B-B4 | Pass | `renderReading` keys its rows on `Math.max(u.f, p.f)`, the start line only. `alignRows` evens out the heights of cells in the same row. |

## 2. AUTO items met in letter only

- **B-U3.** The lemma-only bars on SE, passage 4, are opaque, as the item asks. In the same chart, Simplicius's "not held here" label runs across the first column rule, and the rule cuts through "here". The spirit of the item, that no rule crosses a label, fails (B1 below).
- **D-C3.** The rule that a lens row must not contradict itself is kept where a commentator has no passage on the word. The Aquinas row on ἀκρίβεια has a passage, but that passage is not in the note it opens, and the row does not say so (D1).

## 3. New defects

**D1. A lens row quotes text that its note does not hold.** (D, Comparison)
1. Any phone or 1440: open `r8/D/index.html#by=themistius&note=them-1-p1` and open the lens on ἀκρίβεια.
2. The Aquinas row reads "n. 3–6 · on Moerbeke's *certitudo* · Open". The summary is "certainty is the manner; the object counts for more", over *sic scientia illa est nobilior, quae est certior*.
3. Tap Open. aq-1 contains no *certior* and no form of *certitudo*. Nothing held says that the object counts for more than certainty.

`lensSource` fails to find the excerpt in aq-1 and falls back to placeOf without saying so. The Philoponus row on ἱστορία already says "Not in the excerpt held of his note". The Aquinas row needs the same plain notice, for example "from a part of n. 3–6 not given here". The second half of the summary also needs either text that supports it or to be cut. Shots: `D2-i13-lens-ἀκρίβεια-2.jpg`.

**D2. The quoted-line sheet hides Philoponus's variant.** (D, Scale and honesty)
1. Any phone: open `#by=philoponus&note=phil-1` and tap the 402a10 tag.
2. Under "Dotted: the words the note quotes", the sheet dots πάντῃ δὲ πάντως ἐστὶ τῶν / χαλεπωτάτων λαβεῖν τινα πίστιν περὶ αὐτῆς.
3. Philoponus's own words, dotted in the note just above, are πάντῃ δὲ πάντως χαλεπώτατόν ἐστι λαβεῖν τινα πίστιν περὶ αὐτῆς.

So the sheet says he quotes ἐστὶ τῶν χαλεπωτάτων, which he does not. D marks this same variant, χαλεπώτατόν ἐστι, in phil-8's lemma ("Underlined: the lemma differs here from the text in the strip"), but not where the note quotes the line. The sheet should underline the differing words with the variant mark, as the lemma check already does. Shots: `D3-i13-02-phil1-tag.jpg`, `D3-i13-03-quote-sheet.jpg`.

**B1. A column rule cuts through "not held here" on the SE.** (B, UI craft)
1. iPhone SE, `#by=philoponus&note=phil-1`, then Next passage three times to passage 4, then scroll to the chart.
2. In the Simplicius row, "not held here" spans more than the first column. The rule between a10 and a11 is drawn through the "e" of "here".

It fits on iPhone 13 and Pixel 7. Shots: `B3-iPhoneSE-p4-b.jpg`, enlarged in `B3-crop-SE-notheld.png`.

**B2. The chart says Themistius has "no note" on 402a10, where his part 3 begins.** (B, Scale and honesty)
1. Any width: open `#p=3&c=themistius,philoponus,simplicius`.
2. In the Themistius row, the a10 column reads "no note".
3. The data says otherwise. His paragraph runs 402a1–22, and part 3 is 402a10–13. Pick 402a10 on the same passage and the who-list names "part 3 on 402a10–13, read with the next passage".

The cause is in `renderCensus`, which drops units that start on the passage's last line (`rel === 'down'`) before it looks for silent lines. The chart therefore shows a silence that the data and the page's own who-list contradict. It is the one place where "who is silent" is wrong. The a10 cell should carry the ↓ bar, or at least "¶ runs on". Shots: `K1440-B-01-p3.jpg`, `B3-iPhoneSE-p3-b.jpg`.

**Noted, no points.** Each is taste, minor, or editorial.
- In the phone lens, "Open" wraps onto its own line when the cite is long, which leaves a 50–60px gap above the summary (Aquinas, Alexander, Themistius on SE). `D2-i13-lens-εἴδησις-2`, `M-iPhoneSE-03`.
- Some lens summaries choose an example over the reading. Themistius's ἀκρίβεια line leaves out "of demonstrations", which is what sets him apart from Philoponus (exactness of the cognition) and Simplicius (of the science).
- At 1440, "Read it here" leaves a column mostly blank above the note it brings in. The rubric accepted this under Conflicts, and end marks close each column.

## 4. Scores

A point is withheld only for a RUBRIC item that fails in spirit or a reproducible defect above. Phone counts double.

### D, one commentary as a book

| Criterion | Score | Withheld | Cite |
|---|---|---|---|
| Reading | 10 | 0 | |
| Comparison | 9 | 1 | D1 (Aquinas lens row on ἀκρίβεια; D-C3 in letter only) |
| Functionality | 10 | 0 | |
| UI craft | 10 | 0 | |
| Phone (×2) | 10 → 20 | 0 | |
| Scale and honesty | 9 | 1 | D2 (quote sheet hides χαλεπώτατόν ἐστι) |
| Buildability | 10 | 0 | |
| Restraint | 10 | 0 | |
| **Total** | **88 / 90** | | |

### B, commentaries compared

| Criterion | Score | Withheld | Cite |
|---|---|---|---|
| Reading | 10 | 0 | |
| Comparison | 10 | 0 | |
| Functionality | 10 | 0 | |
| UI craft | 9 | 1 | B1 (rule through "not held here", SE; B-U3 in letter only) |
| Phone (×2) | 10 → 20 | 0 | |
| Scale and honesty | 9 | 1 | B2 ("no note" for Themistius at 402a10, passage 3) |
| Buildability | 10 | 0 | |
| Restraint | 10 | 0 | |
| **Total** | **88 / 90** | | |

### What reaches 90

- D: when a lens excerpt is not found in the note, say so in the row, as the Philoponus row on ἱστορία does. Then either give the Aquinas row a summary the held text supports, or hold the passage that supports it. In the quoted-line sheet, run the lemma check's variant mark over the quoted span, so that ἐστὶ τῶν χαλεπωτάτων shows as differing from Philoponus's χαλεπώτατόν ἐστι.
- B: keep "not held here" inside one column, or give the label an opaque fill that the rules do not cross. In the chart, count a line as silent only if no unit touches it, including units drawn with the next passage, or draw those as ↓ bars.
