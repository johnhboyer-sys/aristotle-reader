# Critique 8: B3, B4 and D4

Tested in Playwright (Chromium) with `devices['iPhone 13']` and `devices['iPhone SE']`, using `locator.tap()`, and at 1440×900 and 1024×768. Screenshots are in `r4/t8/`. `node shoot.js` output is in `r4/B/c8-*` and `r4/D/c8-*`; B3 is in `r4/t8/r3B-c8-*`. shoot.js reports no sideways scroll and no script errors for any page, but it only opens the default note (phil-1), so it misses the overflow described below. Every text was checked against `data/commentary.json`. I formed this view before reading NOTES.md.

## 1. Scores

Each criterion is scored 1–10. Phone counts double. Totals are out of 90.

| | Reading | Comparison | Functionality | UI craft | Phone (×2) | Scale and honesty | Buildability | Restraint | Total |
|---|---|---|---|---|---|---|---|---|---|
| B3 | 7 | 8 | 7 | 7 | 5 (10) | 8 | 7 | 7 | **61** |
| B4 | 7 | 7 | 6 | 6 | 6 (12) | 8 | 7 | 7 | **60** |
| D4 | 9 | 6 | 7 | 7 | 7 (14) | 7 | 6 | 8 | **64** |

## 2. Did B4 improve on B3?

Not overall. It is better in some places and worse in others.

Better in B4:
- Phone reading is better. Notes are full width at about 19px. Each line has a pinned bar with ‹ › steppers. A status line says what each other commentator is doing on that line. Lemma-only and paraphrase cases are honest.
- On the SE, B3 scrolls sideways on every load (355px wide on a 320px screen). B4 does so only when the reader arrives from certain notes.
- Unchecked page numbers now read "pp. 1–2".

Worse in B4:
- Two commentators can no longer sit side by side on the phone. B3's pair view was cramped, but it was a real comparison. In B4, comparing Themistius with Simplicius on 402a1–4 means scrolling through about 7,000px of stacked notes.
- The longer back label ("‹ Themistius pp. 1–2 (Heinze)") now pushes the header past the screen edge on the iPhone 13. B3 did not do this.
- The "De an. 402a10" quote link works on the phone in B3 and is broken in B4.
- On desktop, the current note's bar label is now clipped to "402… 21…" at 1440, and to "4… 2…" at 1024.
- NOTES.md claims "the commentator you came from reads first", "every target at least 44px", "no overflow" and "no clipped bar labels". All four are false on the cases above.

Desktop is otherwise the same in both rounds.

## 3. Task results

**(a) Themistius in full, then against Simplicius and Philoponus.**
- In D on the phone it takes 2 taps: scroll to "Also on" and tap "Themistius 1–2". The paraphrase of 402a1–4 reads in full and comfortably, Greek block then English block. The "part 1 of 3 of his paragraph on 402a1–22" label is clear.
- Header Compare opens B on 402a1–4 with Themistius first in the chart and his bar filled black.
- On the phone, the reading list sorts notes by the line they end on. At 402a1 it gives Philoponus 21,8 (44 lines in print), then Simplicius 6,18, then Philoponus 22,17, then Themistius. Themistius is about 4,100px down; Simplicius 6,35 and 7,15 come after him, under a2 and a3.
- Tapping Themistius's bar does jump to his note. Comparing then means scrolling back and forth over 3–4 screens.
- At 1440 the same task is easy: three columns, sticky heads, notes side by side. At 1024 it works, but the columns are about 283px (about 33 Greek characters a line).

**(b) εἴδησις at 402a1.**
- The fastest route is D. Open the Aristotle strip (1 tap), then tap the dotted εἴδησιν (1 tap). The lens shows:
  - Themistius: "all cognition and science"
  - Philoponus: "three senses; here, cognition of any kind"
  - Simplicius: "scientific cognition only"
  - Aquinas: "speculative science"
  - Alexander, reported separately: the phrase is elliptical.
- That is 2 taps and 1–2 scrolls. The other route is the chip at the foot of the note: scroll about 2,200px, then tap.
- From the excerpts, Philoponus and Themistius take the word broadly and Simplicius narrows it to ἐπιστήμη. This matches `data/commentary.json`.
- Three things mislead:
  - The red "READS IT AS" heading presents an editor's one-line gloss (the data's `gloss`) as the commentator's own reading, with nothing marking it as an editorial summary.
  - Themistius never uses εἴδησις. He paraphrases with γνῶσιν καὶ ἐπιστήμην, and no word is highlighted in his excerpt, but the lens gives him a gloss on the word like the others.
  - Alexander's report concerns the syntax of the phrase, not the meaning of the word. The separate "Reported by others" heading softens this.
- B has no word view. In B the reader has to read the three notes in full.

**(c) Aquinas and Alexander.**
- Aquinas's Latin lemma ("Bonorum et honorabilium notitiam opinantes …") is tied to Aristotle by Bekker range only. The page says "Moerbeke's Latin of 402a1–4", the B bar spans a1–4, and the D strip shows the Greek of 402a1–4. The lens says "Aquinas reads Moerbeke's Latin word, notitia". This is honest and needs no word alignment.
- Moerbeke's Latin itself is not shown. That is correct, because it is not in the data.
- Latin is set exactly like the English. Only the order and the "Draft translation" label tell them apart.
- Alexander is never shown as a commentary column. B shows him:
  - under the chart: "Alexander of Aphrodisias (commentary lost) … reported on 402a1 in Philoponus 21,8"
  - in the 402a1 line status list
  - in Settings
  - in the "Reports" block of Philoponus 21,8
- D shows him in the commentator menu, under "Also on" and in the lens. This is good and honest.

**(d) Controls.**
- Working on the phone:
  - B: Settings (Aristotle, Notes and Long notes switches; commentator checkboxes; ↑ ↓ order; Oldest first; Done), chart bars, the a1–a4 "Who comments on" buttons, Greek line taps, passage ‹ ›, line steppers, "Show" for a hidden commentator, report links, Copy reference (it copies "Philoponus, In De an. 21,8 (CAG XV, ed. Hayduck 1897), on Aristotle, De anima 402a1"), Open in the book view, Back, and the bottom Next passage.
  - D: Contents, the commentator menu, Aa, the strip, "2 lines before and after", the lens chips, Next, Compare, and "Compare all notes on this passage".
- Do nothing or surprise:
  - The B quote link "De an. 402a10" on the phone. See must-fix 2.
  - The D in-text tag "402a10" on the phone. See must-fix 3.
  - The order setting in B on the phone: the list is sorted by end line, so order only breaks ties. Moving Themistius to the top does not put his note first.
  - "Who comments on" on the phone only scrolls to that line's group. The label promises a list.
  - B ignores `hashchange`: a new hash on an open page leaves the old state. This is minor.
- Not worth having: D offers two Compare controls on one screen (the header button and "Compare all notes on this passage"). Keep one.

**(e) A long note, Greek and English together (Philoponus 21,8).**
- Phone, D: Greek and English alternate paragraph by paragraph. The English is indented behind a grey rule. Both are about 19px, about 36–40 characters a line. This is comfortable.
- Phone, B: the same order, but the English has no indent and is labelled "AI translation" once. It is still clear.
- 1440, D: two paragraph-aligned columns, Greek 17.5px and English 17px, about 57 characters a line. This is excellent.
- 1440, B: columns of 414px at 16px, about 50 characters a line. This is good.
- 1024, B: columns of 283px, about 33 characters a line. The long note becomes very tall.

**Tap targets on the phone (target 44px).**
- D fails:
  - in-text tags `button.ref` "402a10": 47×18
  - strip words `button.lw`: about 57–76×26
  - quote "Hide": 26×44
- B fails: "Show": 41×44.
- Everything else measured is at least 44px.

## 4. Must-fix (launch-blocking)

1. **B: sideways scroll and unreachable Settings on the phone.**
   - Place: B header on the phone, when the back label is long.
   - Reproduce:
     - iPhone 13: `r4/B/index.html#by=themistius&note=them-1-p1` gives a page 400px wide, and the Settings button runs past the screen edge.
     - iPhone SE: the page is 363px wide and only "Se" of Settings shows.
     - Also on the SE: `note=simp-4` (326px wide) and `note=phil-10` (321px wide).
   - This happens on the first step of every Compare from Themistius.
   - Fix: shorten the back label on the phone (for example "‹ Back") or let it truncate.

2. **B: on the phone the quote link changes the passage without showing it.**
   - Place: B, phone, Philoponus 21,8, "Quotes: De an. 402a10".
   - Reproduce: open `#by=philoponus&note=phil-1` on an iPhone 13 and tap "De an. 402a10". The page jumps to the top but still shows 402a1–4. Then tap the passage "›": it lands on 402a10–13 (passage 4) and skips passages 2 and 3.
   - Cause: `setLine()` returns early on the phone and does not call `render()`.
   - B3 did not have this bug.

3. **D: on the phone the quoted line opens out of sight.**
   - Place: D, phone, a red "402a10" tag in Philoponus 21,8.
   - Reproduce: open `r4/D/index.html` on an iPhone 13 and tap the first "402a10". The strip opens on 402a1–4. The "Quoted · De an. 402a10" block is below the fold of the strip's own scroll area: the strip body is 345px tall with 705px of content, and the quoted block is at 629px. The tap looks as if it did nothing.
   - Fix: scroll the strip to the quoted block, or show the quote first.

4. **B: on the phone the note the reader came from is buried.**
   - Place: B, phone, arriving from D.
   - Reproduce: from D Themistius 402a1–4, tap Compare. The page opens at the top. "You came from this note" sits about 4,100px down, after two notes that are not his.
   - This breaks "keep the reader's place" and the "reads first" promise.
   - Fix: scroll to the came-from note on arrival, or sort the line group by the chosen order.

5. **D: the commentator menu says Themistius has nothing where his paragraph runs.**
   - Place: D commentator menu.
   - Reproduce: on Philoponus 402a8, open the menu. It reads "Themistius … nothing on 402a8; opens at 402a10–13". His paragraph covers 402a1–22. B says this honestly ("paragraph runs on; no part matched").
   - This claims more than the data holds. Use B's wording.

6. **Phone tap targets below 44px in D.**
   - In-text "402a10" tags: 18px tall.
   - Dotted strip words: 26px tall.
   - Quote "Hide": 26px wide.
   - B "Show": 41px wide.

## Minor polish

- B desktop chart: the narrow one-line bars clip their labels ("402… 21…" at 1440, "4… 2…" at 1024). Show the citation and drop the lemma before cutting the line number.
- D phone header: "THEMISTI…" is truncated on the iPhone 13, while the SE shows the full name and drops the range. Choose one rule.
- D word chips ("εἴδησις a1"): the text sits at the top of a 44px box. Centre it vertically.
- D lens: label the gloss as an editor's summary. For Themistius, say that he paraphrases and does not use the word.
- D "Also on 402a4–7" lists "Themistius 1–2" twice with the same label. Citation style differs between pages ("Simplicius 7–8" in D, "pp. 7–8" in B).
- D contents: the lemma column shifts right for longer ranges ("402a9–10", "402a10–11"). The boxed red "AI TRANSLATION" badge is louder than the brief's "quietly".
- D strip label gives the sentence range ("402a1–4") while its first words come from the note's own line (simp-2 shows δ’ ἑτέραν … under "402a1–4"). On Aquinas 402a4–7 the strip starts "ἱστορίαν εὐλόγως …", which belongs to the previous sentence.
- B: the quote jump goes to passage 3 (402a7–10). The quoted sentence opens passage 4 (402a10–13).
- B on the phone: the header does not stick, so Settings and Back need a scroll to the top of a page about 8,000px long. A small "Top" control on the pinned line bar would do.
- B, "First lines" mode on the phone: the clamped Greek is indented about 4px more than the lemma above it.
- B 1024: the sticky Aristotle band and header take about 275 of 768px.
