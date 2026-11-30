# Critique 11: r6/D (book view) and r6/B (compare view)

Tested with Playwright on iPhone 13, iPhone SE and Pixel 7 (touch, `tap()`), then 1440×900, 1280×800 and 1024×768. Screenshots are in `r7/t11/` (prefixes J1–J5 phone journeys, DK desktop, FOUR four columns, FL font loading, KB keyboard). Test scripts are `r7/*.js`; `r7/h.js` holds the helpers (tap counter, target-size check, small-type check). NOTES.md and earlier critiques were not read.

## 1. Scores

### D, one commentary as a book (r6/D/index.html)

| Criterion | Score |
|---|---|
| Reading | 8 |
| Comparison | 8 |
| Functionality | 8 |
| UI craft | 8 |
| Phone (×2) | 9 → 18 |
| Scale and honesty | 8 |
| Buildability | 8 |
| Restraint | 8 |
| **Total** | **74 / 90** |

### B, several commentaries on a passage (r6/B/index.html)

| Criterion | Score |
|---|---|
| Reading | 7 |
| Comparison | 8 |
| Functionality | 7 |
| UI craft | 7 |
| Phone (×2) | 7 → 14 |
| Scale and honesty | 8 |
| Buildability | 7 |
| Restraint | 7 |
| **Total** | **65 / 90** |

### Journey counts (iPhone 13; SE and Pixel 7 in brackets where they differ)

| Step | Taps | Scrolls |
|---|---|---|
| Read Philoponus 402a1, Greek and English, to the end | 0 | 4 (SE 6, Pixel 3) |
| Contents to 402a6 | 2 | 0 |
| Lens on all three words (open, switch twice, close) | 4 | 2 to reach the word buttons, 1 inside the lens per word |
| The 402a10 quotation (back to 402a1 by contents, tag, close) | 4 | 1 |
| Switch commentator | 2 | 0 |
| Compare | 1 | 0 |
| Read Philoponus 22,17 against Simplicius 6,35 in full | 2 | about 6; the notes start 1,111px apart and never share a screen |
| Who comments on 402a2 | 1 | 1 to reach the ruler, 1 more to get past Simplicius's note to the status lines |
| Who is silent on 402a5 | 2 | 1 |
| Step through all four passages | 3 | 3 (the passage arrows are at the top and do not stick) |
| Add Aquinas | 3 | 1 inside Settings |
| Find Alexander | 1 | 1 |
| Back to D | 1 | 1 (to the top) |

All of this works. The Themistius part 2 journey lands correctly at every step: D opens on 402a4–7, "part 2 of 3"; Compare opens passage 2 with "you came from this note"; Back returns to `them-1-p2`. No sideways scroll at 320, 375, 390 or 412. No script errors.

## 2. What each criterion needs for a 10

Each item says where to look and how to check it.

### D: Reading (8), 4 items

1. **The sticky strip leaves at least two thirds of the screen for the note.** On desktop, the header and Aristotle strip together cover no more than 35% of the window at 1440×900 and 1024×768, in every state: plain, lens open, quoted line shown, two more lines shown. Check: scroll to y=600 and divide `#peek.getBoundingClientRect().bottom` by `innerHeight`. Today it is 33% plain at 1440, 48% plain at 1024, and 54–57% with the quoted line (`r7/stk.js`). One sturdy way: once the reader scrolls into the note, the strip folds to its one-line bar, as the phone already does.
2. **The note columns are wide enough at 1024.** At 1024 with the contents list showing, the Greek column holds at least 45 characters a line. Today it is 320px, about 38 characters (`r7/t11/DK1024-D-01-D-open.jpg`). Either fold the contents list behind its button below about 1100px, or stack Greek over English there.
3. **The quoted-line view marks only the quoted words.** In the desktop "Quoted" panel and the phone sheet for 402a10, the run πάντῃ δὲ πάντως … περὶ αὐτῆς is marked, and ἐκείνην καὶ τοῖς ζῴοις ὑπάρχειν. reads as plain context. In the English, "owing to the presence within it of soul." is plain too. Check: open phil-1 and tap the 402a10 tag. Today the whole line is black, as if all of it were quoted (`J1c-iPhone13-01-quote-sheet.jpg`).
4. **No reading or label text on the phone is smaller than 12.5px.** The 11.5px quotation tags (`.rt`), the 11.5px "Quotes" and "Reports" labels, the 11px "Editor's summary" (`.ra`) and the 11.5px line tags on the word buttons all come up to size. Check: walk the text nodes at 390px wide (the `fonts()` helper in `r7/h.js`).

### D: Comparison (8), 3 items

1. **Each "Also on" row shows what the other note is on.** Each row gives the first four to six words of the lemma, or "paraphrase" or "lemma only", on the citation's line. Check: on phil-1, the Simplicius row reads "6,18 · τῶν καλῶν καὶ τιμίων …".
2. **The commentator's own overlapping notes are listed.** "Also on" includes the current commentator's other notes that overlap these lines, so nesting shows. Check: on phil-1 (402a1), "Philoponus 22,17 · 402a1–4" appears. Today it is left out.
3. **A lens row with nothing to show says so without contradicting itself.** When a commentator has no passage on the word, the row reads, for example, "Not in the excerpt held of his note on 402a1–4 (22,17)", and the "Open" link is labelled as opening that note. Check: lens on ἱστορία, Philoponus row. Today it shows "22,17 · Open" beside "No passage on this word in the text held here."

### D: Functionality (8), 8 items

1. **Choosing from the "Aristotle above" menu by keyboard keeps focus and position.** After the choice, focus returns to `#arBtn` and the page does not move. Check: Tab to the button, press Enter, then Space on an option. Today focus drops to `body` and `scrollY` jumps by 39px (`r7/kb3.js`).
2. **Arrow keys work in the menus, or the menus are plain buttons.** Either the menus behave as menus (`role="menu"` on `#pop`, with Arrow Up and Down moving between options), or the `menuitemradio` roles go and plain buttons with `aria-pressed` take their place. The brief tips toward the plain buttons. Check: ArrowDown moves focus.
3. **Opening the lens by keyboard moves focus into it.** On desktop, Enter on a word button puts focus in the lens (the pressed word or Close), and Escape returns it to that word button. Today focus stays put, and the lens sits at the end of the page's order.
4. **Phone sheets keep focus inside while open.** The contents, commentator, Text and quoted-line sheets and the phone lens all hold focus. Check: open Contents, press Tab 14 times, and the active element stays inside `#sheet`. Today it leaves after the last entry (`kb2.js`).
5. **Escape closes the quoted-line panel on desktop.**
6. **Language settings made in B come back to D.** Either the Back link carries `cm` and `ar`, or both pages read one stored preference. Check: in B choose Notes "English", go Back, and D shows English only.
7. **A "Skip to the note" link comes first in the tab order.** It is visible on focus and moves focus to the note's heading, past the contents list. With a full book there will be hundreds of lemmata to tab past.
8. **Screen readers get headings.** The Aristotle strip, "Also on", the lens and the contents each have a real heading (h2), not a styled `p` or `span`. Check: the heading list shows h1 plus at least these four. Today it shows only h1.

### D: UI craft (8), 6 items

1. **"Also on" rows are laid out the same way.** At 390px, the Themistius row is two lines while the others are one (`J1-iPhone13-03-d-also.jpg`). Fix the order of name, citation and range so every row wraps the same way.
2. **The contents sheet has one heading.** Today it has two: "PHILOPONUS: CONTENTS" and then "DE ANIMA I · LEMMATA".
3. **"Editor's summary" is stated once in the lens.** Today it appears in red capitals before every entry. Red is for small text that matters, so the label goes into the one-line explanation at the top.
4. **The header follows the site pattern.** The work name appears in uppercase Sofia Sans 650, as the brief describes the site header, with the commentator chooser beside it. Today the commentator's name is the uppercase title and the work is small red text. Tension: the owner chose D as drawn, so this is the owner's call. The brief's "Look" section tips toward the work name.
5. **Outlined controls are visible against the paper.** The borders of unpressed segmented buttons and outlined buttons (`#d9d8d2`, 1.38:1) reach 3:1. `#8f8e88` gives 3.17:1.
6. **Text-button underlines are visible.** The underline on text buttons such as "2 lines before and after" (`#bcbab3`, 1.87:1) reaches 3:1.

### D: Phone (9), 3 items

1. **Type sizes.** D Reading item 4 holds at 320, 375, 390 and 412.
2. **Sheets.** D Functionality item 4 holds on the phone.
3. **The word buttons keep their line tag.** Under "Compare them on one word", each button shows its line tag (a1, a2, a4) at 12px or more, and the tag still shows at 320px wide. Today it is hidden below 360px.

### D: Scale and honesty (8), 3 items

1. **The lens does not say a commentator avoids a word he uses in another form.** "He does not use the word X" appears only when no form of the word is there. Check: lens ἀκρίβεια, Aquinas row. His excerpt says *certior*, and the row says "He does not use the word certitudo here."
2. **These lines speak of the excerpt, not the commentary.** They say "in this excerpt", not "here". Only excerpts are held.
3. **A fifth commentator fits.** Add one more live commentator to a copy of the data. The commentator sheet, "Also on" and the lens still fit at 390 and 1440 with no clipped names or broken rows.

### D: Buildability (8), 3 items

1. **"From Plutarch" comes from the data.** It is a field (for example `reports[].via`), not `reportAt()`'s regex over the AI English, `/as ([A-Z][a-z]+) says/`. Check: change the English wording, and the attribution neither changes nor disappears.
2. **Greek quotation marking uses data or goes.** It uses quote spans held in the data, or it is dropped and only the tags kept. Today `markGreek()` finds quotations by fuzzy word-run matching against Aristotle's lines. Tension: dropping it costs a little in Reading. The brief's "prefer the plain, sturdy solution" tips toward dropping it unless the data carries spans.
3. **D and B share one module.** Bekker parsing, units, citations and ranges live in one place, used by both pages. Check: `rng('402a20','402b3')` gives the same result in both. Today the two `rng()` functions differ.

### D: Restraint (8), 3 items

1. **Drop the instruction sentence.** "Red tags give the source of a quotation; dotted text is the quotation. A tag on a line of De anima shows that line." goes. The tags carry their meaning in their accessible names.
2. **Shorten the word-button preamble.** "Compare them on one word. The lens holds 3 words from 402a1–4; this is the one in the lines above." becomes the label "Lens" and the buttons.
3. **Shorten the lens head.** "what each commentator says on one word" and "Ordered by date. Aquinas reads … Each summary is the editor's …" become one short line.

### B: Reading (7), 4 items

1. **The sticky area is small while reading notes.** On desktop, header, passage and column head together cover no more than 30% of the window. Today they cover 32% at 1440×900 and 43% at 1024×768 (`r7/stk.js`). For example, once the reader scrolls into the notes, the passage folds to the current line or note range, with one tap to open it.
2. **Columns hold at least 40 characters a line.** No more than 3 columns side by side at 1440 and 2 at 1024. Today 4 columns at 1440 are 304px, about 35 characters. Tension: this limits how many commentators show side by side. The brief asks to read "two or three notes against each other", so it tips toward fewer, wider columns.
3. **Words outside the sentence are readable.** In the passage panel, they reach 4.5:1. Today `.gl .x` is `#8f8e88` on `#f4f4f1`, 2.98:1. `--faint` gives 4.85:1.
4. **Note meta takes at most two lines on the phone.** Today Themistius part 2 has four grey lines of meta and then "Paraphrase, no lemma." before any text (`J5-iPhone13-09-B-them-note.jpg`).

### B: Comparison (8), 4 items

1. **Two notes fit on one phone screen.** On a 390×664 screen, with two commentators chosen, the openings of two notes on the same line (lemma and first lines) are both visible without scrolling. Today Simplicius 6,18 alone fills about 700px under 402a1. For example, on the phone the short form shows the original *or* the English, three lines, with "Read in full" one tap away. Tension: a shorter preview costs some Reading. The brief's phone rule ("comparing two commentators possible on a 390px screen") and Phone counting double tip toward this.
2. **Picking a line on the phone answers "who comments on it" first.** Tapping a line in the ruler (a2) shows the same list desktop gives: each chosen commentator with his note, "still on …" or "none". It sits directly under the line bar, before any note text. Check: tap a2 on iPhone 13, and all three names are within 300px below the bar. Today the statuses come after Simplicius's whole note.
3. **Arrow-only bars say what they are.** One-column bars that show only "↓" or "↑" also show a range or citation. Check: passage 1 on the phone, Simplicius row, column a4. Today it shows only "↓".
4. **Desktop "Who comments on 402a2" names what each note is on.** Each entry gives the first words of the lemma as well as the citation.

### B: Functionality (7), 9 items

1. **No tap targets overlap.** Today the two "21,8" buttons in the line under the chart overlap by 43×22px at 390, and on Pixel 7 a tap on the first lands on the second (`r7/ov.js`). Check: `r7/ov.js` returns `[]`.
2. **A fourth open commentator is not lost at 1024.** With four open, every open column starts at the same height, or the page says which commentator is shown below. Today Aquinas wraps to y≈3,969 under a 3,136px Philoponus column with no sign of it above (`r7/four2.js`).
3. **The Back link and "Open in the book view" carry the reader's languages.** They pass `cm` and `ar` (see D Functionality item 6).
4. **Arrow keys change passage only when no control is focused.** ArrowLeft and ArrowRight move between passages only when focus is on the page body. Check: focus Notes "Both", press ArrowRight, and the passage does not change.
5. **"Long notes" works the same on both layouts.** Either it is on the desktop toolbar or it is not on the phone. Today it is phone only.
6. **`open=` is honest.** It either does something on the phone or is not written to the URL there.
7. **One control per job.** Remove the duplicates: the commentator-name button and Open/Close toggle the same column, and line selection exists both as passage lines and as ruler buttons. Check: tab stops from the top to the first note's text number 20 or fewer. Today there are 34.
8. **The two "21,8" buttons have different accessible names**, for example "Philoponus 21,8, report of Alexander" and "Philoponus 21,8, report of the Attic exegetes".
9. **The page has a heading outline.** One h1 (the work and passage) and an h2 for each commentator column and for the chart. Today there is no h1 and only one h2.

### B: UI craft (7), 8 items

1. **Lemma-only bars have a paper background,** so the chart's column rules do not run through their labels. Check: passage 4, Philoponus "402a11–12 29" on iPhone SE (`J3-iPhoneSE-09-p4-chart.jpg`).
2. **Chart names never clip, even before the fonts load.** With fonts.gstatic.com blocked, the phone chart shows "PHILOPONU" and "THEMISTIU" (`FL-phone-B-nofonts.jpg`). Check: block the fonts, and every `.who .nm` has `scrollWidth ≤ clientWidth`.
3. **The line under the chart is a short list,** one entry per line ("Aquinas, not shown …", "Alexander …"), not a run-on paragraph.
4. **No stray space before the full stop** after "21,8" in Settings ("on 402a1: 21,8 .").
5. **Disabled controls are visible.** Disabled ↑/↓ (`#c4c3bd`, 1.70:1) and "Previous" (`#b3b2ac`, 2.05:1) reach 3:1, or are hidden.
6. **Outlined controls are visible against the paper.** Same as D UI item 5 (borders `#d9d8d2`).
7. **The current-note rule sits in the gutter.** On the phone, the left rule marking the current note is about 2px from the screen edge. Move it inside the 16px gutter.
8. **The key's last entry is not a tautology.** Today it reads "none listed: no note listed". Use "none: no note held on this line".

### B: Phone (7), 5 items

1. **The next passage is one tap from anywhere.** From the middle of a passage, the next passage is reachable in one tap without scrolling. Today the ‹ › arrows sit at the top and do not stick, and the "a4–7 ›" end button appears only on the last line's bar.
2. **The page is shorter.** At 390, passage 1 with three commentators in "First lines" is at most 3,500px tall. Today it is 5,177px, and 7,320px with Aquinas.
3. **No phone text is smaller than 12.5px.** Today the chart names (12px), chart citations (12px) and key (12.5px) need checking at 320 too.
4. **The phone Back button names its target**, for example "‹ Simplicius 6,18", as desktop does, falling back to "‹ Back" only below 340px.
5. **The chart is one tap away after jumping to a note.** After a tap on a chart bar takes the reader to a note, one tap brings them back to the chart. Check: tap the a2–3 bar, then reach the chart in one tap.

The phone also needs Comparison items 1 and 2 and Functionality item 1. They are scored there.

### B: Scale and honesty (8), 4 items

1. **Unchecked citations are marked everywhere.** Wherever an unchecked citation (`1,—2,—`) appears, it carries the same "line numbers to be checked" note: bar labels, phone status lines ("402a4–7, pp. 7–8 begins here") and the who-list. Today only the meta lines say it.
2. **Reported readers are shown where they belong.** They appear under the chart on the passage where they are reported, and in Settings. Today Alexander and the Attic exegetes are repeated under passages 2, 3 and 4 too. Tension: the brief wants reported readers findable. Settings plus the passage where they are reported covers that.
3. **"This reader's division" is reworded,** for example to "the editors' division". The word "reader" also means the person reading.
4. **A fifth commentator fits.** With one more live commentator injected into a copy of the data, the chart, Settings and columns work at 390, 1024 and 1440, with no clipped names and no lost columns.

### B: Buildability (7), 3 items

1. **"From Plutarch" comes from the data.** The constant `VIA = {'phil-1:alexander':'Plutarch'}` is replaced by a data field.
2. **B shares one module with D.** Same as D Buildability item 3.
3. **Dead state and CSS go:** `open` on the phone (or see Functionality item 6), the `.pbar` print rule with no matching element, and anything else unused. Check: every state key has a visible effect on both layouts.

### B: Restraint (7), 3 items

1. **One control per job.** Same as Functionality item 7.
2. **Explanations are said once.** The paraphrase disclaimer appears once, in the chart key, not also in every Themistius meta line plus "Paraphrase, no lemma." The meta reads "excerpt, 44 lines in print", not "excerpt; the full note runs 44 lines in print". The key fits one line.
3. **Reported readers are not repeated on every passage.** Same as Scale and honesty item 2.

## 3. Defects, with steps to reproduce

### D

1. **Keyboard focus is lost after a menu choice.** At 1440, Tab to "Aristotle above", press Enter, then Space. Focus goes to `body` and the page scrolls 39px.
2. **The menu has menu roles but no menu keys.** The options have `role="menuitemradio"`, but `#pop` has no `role="menu"`, and ArrowDown does not move focus.
3. **The lens does not take focus on desktop.** Focus a word button under "Also on" and press Enter. The lens opens, but focus stays on the button, and the lens is last in the tab order.
4. **Phone sheets let focus escape.** On iPhone 13, open Contents and press Tab 11 times. Focus leaves the `aria-modal` sheet for `body` and then the header buttons behind the scrim.
5. **Escape does not hide the quoted line on desktop.** Open phil-1, click the 402a10 tag, press Escape. The quoted line stays.
6. **The quoted line is shown as if all of it were quoted.** Open phil-1, tap 402a10. The non-quoted "ἐκείνην καὶ τοῖς ζῴοις ὑπάρχειν." and "owing to the presence within it of soul." look the same as the quoted words.
7. **The lens says Aquinas does not use a word he uses.** Lens on ἀκρίβεια, Aquinas row: "He does not use the word certitudo here", above "quae est certior".
8. **A lens row contradicts itself.** Lens on ἱστορία, Philoponus row: "22,17 · Open" beside "No passage on this word in the text held here."
9. **The sticky strip is too tall.** At 1024×768 it covers 48% of the window plain and 57% with the quoted line. At 1440×900 with lens and quoted line, 54%.
10. **Note columns are narrow at 1024.** The Greek column is 320px, about 38 characters a line.
11. **Languages do not come back from B.** Open B from D, set Notes to English, press Back. D shows Both (the Back href has no `cm`).
12. **Phone type under 12px.** `.rt` 11.5px, "Quotes"/"Reports" labels 11.5px, "Editor's summary" 11px, word-button tags 11.5px (hidden at 320px).
13. **The contents sheet has two headings.**
14. **"From Plutarch" depends on the translation's wording.** It is read by regex from the AI English (`reportAt`).
15. **One heading on the whole page.** The heading list is h1 only.
16. **Weak control edges.** Underline affordance is 1.87:1. Unpressed control borders are 1.38:1.

### B

1. **Two buttons overlap.** On iPhone 13, B from simp-1, look at the line under the chart. The two "21,8" buttons' hit areas overlap by 43×22px. On Pixel 7 a tap on the first is taken by the second. Both have the accessible name "21,8".
2. **A fourth column disappears at 1024.** At 1024×768, open `#p=1&c=themistius,philoponus,simplicius,aquinas&open=themistius,philoponus,simplicius,aquinas&from=phil-1`. Aquinas's column starts at y≈3,969, under Philoponus.
3. **Column rules cross lemma-only labels.** Passage 4 on iPhone SE: the a12 column rule crosses Philoponus's "402a11–12 29" bar.
4. **Names clip before fonts load.** Block fonts.gstatic.com and load B on iPhone 13. The names read "PHILOPONU" and "THEMISTIU", and "Who comments on" wraps to three lines.
5. **Out-of-sentence words fail contrast.** Words outside the sentence in the passage panel are 2.98:1.
6. **Disabled controls are faint.** The disabled ↑ in Settings is 1.70:1. The disabled Previous is 2.05:1.
7. **The "to be checked" note is dropped.** On the phone the status line reads "402a4–7, pp. 7–8 begins here", and the bar label reads "pp. 1–2 (Heinze)", both without "line numbers to be checked". The meta lines include it.
8. **"From Plutarch" is a constant in the code.** `VIA` is hard-coded.
9. **Reported readers repeat.** Alexander and the Attic exegetes ("on 402a1") are listed under the chart on passages 2, 3 and 4.
10. **The phone ruler only scrolls.** Tapping a2 scrolls to the a2 group. The other commentators' statuses come after Simplicius 6,35's text, about 700px down.
11. **Two notes never share a phone screen.** On the phone, expand Philoponus 22,17 and Simplicius 6,35. The first is 937px tall, and the second starts 1,111px below the first.
12. **The phone page is very long.** 5,177px for passage 1 with three commentators, 7,320px with Aquinas.
13. **The passage arrows do not stick on the phone.** From mid-page, the reader must scroll to the top or to the last line's bar to change passage.
14. **The phone Back button is bare "‹ Back".**
15. **Arrow keys act while a control is focused.** Focus a segmented button and press ArrowRight. The passage changes.
16. **Heading outline and tab stops.** No h1, one h2. 34 tab stops before the first note's text. Line selection and column toggles each appear twice.
17. **A stray space in Settings.** "on 402a1: 21,8 ." has a space before the full stop.
18. **The two layouts disagree.** Desktop has no "Long notes" control. `open=` is written to the URL on the phone but does nothing there.
19. **Some arrow bars have no label.** On the phone, single-column ↑/↓ bars show only an arrow (Simplicius, passage 1, a4).
20. **Themistius meta is too long.** Phone meta for Themistius parts runs four lines, then "Paraphrase, no lemma." again.
21. **"This reader's division" is ambiguous.**
22. **The key repeats itself.** "none listed: no note listed".

### Both pages

1. **Fonts load with `display=swap` and no fallback metrics.** While Literata and Sofia Sans load, the pages show Georgia and system-ui, and line breaks shift when the fonts arrive. B re-measures its chart labels after `document.fonts.ready`. D measures nothing, so it is safe. A local fallback face with `size-adjust` would keep the shift small at little cost.

### Contrast ratios computed (on paper `#fbfbf9` unless stated)

| Pair | Ratio |
|---|---|
| mid `#5d5c57` | 6.47 |
| mid on band | 6.08 |
| mid on chip | 5.77 |
| faint `#6c6b66` | 5.15 |
| faint on band | 4.85 |
| red | 6.32 |
| red on tag pink | 5.58 |
| red on highlight | 5.06 |
| `#8f8e88` on band | **2.98** |
| `#b3b2ac` | **2.05** |
| `#c4c3bd` | **1.70** |
| underline `#bcbab3` | **1.87** |
| borders `#d9d8d2` | **1.38** |
