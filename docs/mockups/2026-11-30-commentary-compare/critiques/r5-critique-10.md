# Critique 10: B3, B4, B5, D4 and D5

Tested in Playwright (Chromium) with `devices['iPhone 13']` (390×664), `devices['iPhone SE']` (Playwright's SE profile is the 320×568 first generation) and `devices['Pixel 7']` (412×839), using `locator.tap()`, and at 1440×900 and 1024×768. Every step was screenshotted into `r5/t10/` and looked at. Texts were checked against `data/commentary.json`. I formed this view before reading NOTES.md or earlier critiques. `node accept.js r5` reports ALL PASSED; nothing below depends on it.

Files in `r5/t10/`: `D5-*` and `B5-*` are the iPhone 13 working session on the r5 pair; `R5-se-*` and `R5-px7-*` repeat it on the SE and Pixel 7; `R5-1440-*` and `R5-1024-*` are desktop; `R4-*` and `R3-*` are the older pages.

## 1. Scores

Each criterion is 1–10. Phone counts double. Totals are out of 90.

| | Reading | Comparison | Functionality | UI craft | Phone (×2) | Scale and honesty | Buildability | Restraint | Total |
|---|---|---|---|---|---|---|---|---|---|
| B3 | 7 | 8 | 5 | 6 | 6 (12) | 7 | 7 | 7 | **59** |
| B4 | 7 | 6 | 6 | 5 | 5 (10) | 8 | 7 | 7 | **56** |
| B5 | 8 | 7 | 8 | 7 | 8 (16) | 8 | 7 | 8 | **69** |
| D4 | 9 | 6 | 7 | 6 | 7 (14) | 7 | 6 | 8 | **63** |
| D5 | 9 | 7 | 8 | 8 | 8 (16) | 8 | 6 | 8 | **70** |

Why the scores differ:

- B3 is the only compare page with a real side-by-side pair on the phone (two selects, two columns of about 22 Greek characters a line). It ignores the note it is opened with: `#by=themistius&note=them-1` opens on Philoponus, and Back goes to `ref/d-solo.html`, not to D. On the phone the sticky header, selects, line bar and passage bar take about 250px of 844.
- B4 scrolls sideways on iPhone 13 (400px) and SE (363px) when opened from Themistius, because the back label "‹ Themistius pp. 1–2 (Heinze)" pushes Settings off the screen. At 1440 the chart labels clip ("402... 21...", "6,...") and one lemma ends in a double ellipsis. Long notes open in full on the phone, so the page runs to about 8,300px.
- B5 fixes all three. It has no sideways scroll on any device or note I tried, and every phone control is at least 44px. Long notes are clamped with "Read in full", so the page is about 5,100px on arrival. The chart is the clearest view in any round of who comments where. It loses a point on comparison because the phone has no way to set two notes side by side. Comparing Themistius with Simplicius means reading one, then scrolling past both Philoponus notes to reach the other, unless you first untick Philoponus in Settings.
- D4 reads well. On the phone the header truncates to "THEMISTI… 402a1–4", and the quotation tags are 47×18px.
- D5 keeps D4's reading and fixes the header and the tags (now 47×46px, opening a sheet with the quoted line). The lens now says "He does not use the word εἴδησις here; he paraphrases" and labels each gloss as the editor's summary. That is the single most useful thing in either page for task (b). Buildability stays at 6 because the dotted quotations and lens words depend on fuzzy Greek token matching, which is more than Bekker ranges.

## What the working session found

### (a) Themistius on 402a1–4, then Simplicius and Philoponus against him

D5, iPhone 13: Contents and the commentator sheet both work. "Themistius · his part on 402a1–4" opens `them-1-p1`. The strip opens to the four lines with the sentence's own English, and the note reads cleanly in one column: Greek at 17.5px, then English set off by a grey rule (`D5-i13-a03`, `a04-*`). Scrolling past the open strip folds it back to its bar with the text moving about 17px, so the reader keeps their place.

Compare goes to B5 with `note=them-1-p1&cm=both&ar=both`. Themistius is first in the 402a1 group and marked "you came from this note". The first screen is all Aristotle, and his note starts 917px down. "Read in full" opens him with the start kept in view. Simplicius 6,18 is 2,000px further on, after both Philoponus notes. Simplicius 6,35 and 7,15 come under the 402a2 and 402a3 line bars. Tapping a chart bar ("a2–3 6,35") jumps to and opens that note (`B5-i13-d01`). The pinned line bar with ‹ › steppers works.

At 1440 and 1024, B5 sets the three commentators in columns (416px and 285px wide) under a sticky Aristotle passage. That is the comfortable way to do (a). At 1024 the Greek runs about 35 characters a line, which is tight but readable.

B4 and D4 do the same job, with the defects above. B3 lets you pick Themistius | Simplicius as a pair on the phone (`R3-i13-B04`). The columns are narrow, but it is the only page where the two sit together.

### (b) How the three read εἴδησις at 402a1, and what misleads

From the pages, checked against the data:

- Themistius does not use εἴδησις. He paraphrases it as πᾶσαν γνῶσιν καὶ ἐπιστήμην: all cognition and science is fine and honourable.
- Philoponus (21,8) says εἴδησις is used in three ways: as ἐπιστήμη (Phaedo 75d), as the rough, coarser cognition (Physics 184a10), and in the common sense of all γνῶσις. He takes it here in the common sense.
- Simplicius (6,18) takes it narrowly: not just any cognition but ἐπιστημονική. Opinion, imagination and perception fall short.
- Aquinas glosses Moerbeke's *notitiam* as *scientiam speculativam*, which is close to Simplicius.

D5's lens shows all of this on one screen and is honest about Themistius. In B5 you have to open three notes and find the passages yourself. Philoponus's discussion is in his third paragraph, behind "Read in full".

What misleads, mildly:

1. Alexander. Philoponus has Alexander's reading from Plutarch (ὁ μὲν οὖν Ἀλέξανδρος, ὥς φησιν ὁ Πλούταρχος). D5's sheet says "Reported by Philoponus at 402a1", and the lens says "reported by Philoponus 21,8". Neither mentions the go-between. B5's "reported in Philoponus 21,8" is accurate.
2. Alexander's reading is about syntax (supply καλήν τε καὶ τιμίαν εἶναι), not about the sense of εἴδησις. It sits in the εἴδησις lens under "what each commentator says on one word". The gloss itself says "the phrase is elliptical", so a careful reader is not misled.
3. Themistius's "parts" (a1–4, a4–7, a10–13) are the editor's matching of a lemma-less paraphrase. B5's chart puts them under "How each divides 402a1–4" in the same form as Philoponus's lemmata. The note header does say "part 1 of 3 … of a paragraph on 402a1–22", and the gaps say "¶ runs on, no part matched", but the chart itself suggests he divides the text.

### (c) Aquinas's Latin lemma and Alexander

Aquinas's lemma "*Bonorum et honorabilium notitiam opinantes …*" is in italic red with "Moerbeke's Latin of 402a1–4" under it, in both pages. It is tied to Aristotle only by the range: the B chart bar spans a1–4, and the D strip shows Aristotle's Greek of a1–4. That is honest, since the data has no Moerbeke text. D's lens adds "Aquinas reads Moerbeke's Latin word, *notitia*" and highlights *notitiam*. The two pages label his English differently: D says "English: AI translation", B says "Draft translation".

Alexander is never given a column or a bar. B5 has one line under the chart, "Alexander of Aphrodisias (commentary lost) … reported on 402a1 in Philoponus 21,8", whose link opens Philoponus and centres the Reports box. D5 has him at the foot of the commentator sheet ("Commentary lost. Reported by Philoponus at 402a1; opens that note"), in "Also on", and in the lens under "Reported by others". D's links open phil-1 at the top, and the report is about two screens down.

### (d) A long note with Greek and English together

Philoponus 21,8 (three paragraphs, 44 lines in print):

- D5 phone: Greek and English alternate paragraph by paragraph, Greek 17.5/29.75px, English 17/28px with a grey left rule. That is about 36–42 characters a line. This is the best phone setting of a long note in any round (`D5-i13-g13`).
- B5 phone: the same alternation without the rule, with the label "AI translation" once (`B5-i13-c06-*`). Clamped text is indented about 4px more than opened text.
- D5 at 1440: two columns of 500px, which is comfortable. At 1024 each is 320px, which is narrow for Greek (about 30 characters). With the lens open at 1440 the columns drop to about 290px, and the sticky strip plus quoted line take 335px of 900 (`R5-1440-Dc03`).
- B5 at 1440: one note per 416px column, Greek 16px, English 15.5px.

### (e) Controls, once each (r5)

All of these worked. B: Back, Settings, Close, the Aristotle, Notes and Long notes segments, every commentator checkbox, ↑ ↓ reorder, Oldest first, the top passage steppers, the bottom next-passage card, the "Who comments on" ruler, chart bars, line steppers, Read in full, Show less, Show (Aquinas), the reported-in link, the quote link, Copy reference, and Open in the book view. At 1440 also: column Open/Close, picking a line, Show the whole passage, and Commentators. D: Contents, commentator sheet, Compare, Aa (commentary and Aristotle language), the strip bar, 2 lines before and after, lens words in the strip and under "Also on", lens word switch, lens Open and Close, quote tag and sheet, Also-on links, Previous and Next. At 1440 also: the language segment, the Aristotle popover, and the quoted line in the strip with Hide.

Controls that surprise or do not fully earn their place:

- B quote link "De an. 402a10" jumps to passage 4. The hash is replaced, not pushed, so neither Back nor the browser returns you to Philoponus on passage 1. You have to step back three passages.
- "Oldest first" in B Settings is a reset of the order. On this data it does little that the arrows do not.
- The Alexander and Attic exegetes line repeats under the chart on every passage, though both are reported only at 402a1.
- The B legend ("dashed lemma only · ↑ ↓ runs in …") is needed, but the "¶ runs on" bar also uses a dashed border, so it reads like "lemma only".

Tap targets (phone, measured): every r5 control is at least 44×44. The B Settings checkboxes are 18px, but their labels are 260×44. B's left line stepper sits at x=0, in the iOS edge-swipe zone. Older pages fail: D4 quote tags 47×18, B4 "Show" 41×44, B3 "Show" 41×42 and "Philoponus 21,8" 104×42.

Sideways scroll: none in B5 or D5 on any device or note I tried. B4 scrolls sideways on iPhone 13 and SE when opened from Themistius.

Clipping and overflow: at 320px the B5 Settings "Notes" segment is 15px wider than its box, so "English" crowds the edge. The chart's "PHILOPONUS" label overflows its cell by 3px. Neither shows at 375px or wider.

Blank stretches: B5 at 1440 leaves a long empty column under Themistius once his single note ends. This is natural, but noticeable.

## 2. Round 5 against round 4

**B5 against B4: better, clearly.** The header now reads "‹ Back", which ends the sideways scroll. Chart labels drop the citation, then the page, rather than clip. The double ellipsis is gone. Long notes are clamped on the phone, so arrival is about 5,100px instead of 8,300px. The note you came from leads its group. The phone still cannot pair two commentators side by side, which B3 could. The quote link still loses your place.

**D5 against D4: better.** The header shows the full name. Quote tags are 46px tall and open a sheet with the quoted line and the next in grey. The lens marks its glosses as the editor's and says when a commentator does not use the word. There is one Compare control instead of two. The strip folds back on scroll without moving the text. What remains is small: the Alexander path, the Aquinas label, and the narrow columns at 1024 and with the lens open.

## 3. Launch-blocking defects

None found in B5 or D5. Every control I used worked, nothing scrolled sideways, no script errors appeared, and no text was hidden or clipped at 375px or wider. The nearest candidates are in section 4.

For the record, B4 (not a launch candidate) has a blocking defect, fixed in B5: open `r4/D/index.html` on iPhone 13, choose Themistius, tap Compare. The page is 400px wide on a 390px screen and Settings is half off the screen.

## 4. Minor polish

1. B quote link: push a history entry, or offer "Back to 402a1–4", so the reader can return after checking 402a10.
2. D's Alexander links (sheet and Also on) should scroll to the Reports box, as B's does.
3. Name Plutarch in the Alexander report ("reported by Philoponus, from Plutarch"), or say "reported in", as B does.
4. Use one label for Aquinas's English in both pages ("Draft translation" or "English: AI translation", not both).
5. Label Themistius's parts as the editor's matching in the chart, for example "part 1 (editor's match)".
6. Give the "¶ runs on" bar a different border from lemma-only bars.
7. Show the Alexander and Attic exegetes line only on passages where they are reported.
8. Put a no-break space before the closing "…" of Aquinas's lemma. On the phone it wraps onto a line of its own.
9. Clamped and opened note text should share one left edge in B.
10. At 320px, shorten the Notes segment ("Greek/Latin, Both, English") or let it wrap.
11. Move B's left line stepper a few pixels in from the screen edge.
12. At 1024 (touch tablets), B's segment buttons (36px), ruler (24px) and steppers (34px) fall under 44px.
13. Copy reference gives "(Heinze) (CAG V.3, ed. Heinze 1899)" and drops "line numbers to be checked".
14. Back from B returns to the top of the note in D and forgets which notes were open. Passing `cm` back to D would also keep the language choice.
15. In D at 1440 with the lens open, hide the contents column, as D already does below 1240px, so the note keeps readable columns.
