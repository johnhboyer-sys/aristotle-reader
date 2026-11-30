# Critique 7: round 4, B4 (compare) and D4 (book), with B3 for reference

Tested in Playwright (Chromium) with `devices['iPhone 13']` (390×664), `devices['iPhone SE']` (320×568) and `devices['Pixel 7']` (412×839), taps by `locator.tap()`, then at 1440×900 and 1024×768 with clicks. Every step is in `r4/t7/` (`<device>-phil-NN-*.jpg`, `<device>-them-NN-*.jpg`, `w1440-*`, `w1024-*`, logs in `log-*.txt`). `shoot.js` output is in `r4/B/c7/` and `r4/D/c7/`: no script errors and no sideways page scroll at 1440, 1024 or 390. A "flick" is one scroll of 80% of the screen. Scores were set before I read NOTES.md or critique-6.

Text check: every excerpt (Greek, Latin, English) of all 17 notes and the three Themistius parts appears in full in both D4 and B4, with the right lemma, print-line count, "lemma only" label, "line numbers to be checked" and AI or draft translation label. Nothing invented was found.

## 1. Scores

| Page | Reading | Comparison | Functionality | UI craft | Phone ×2 | Scale and honesty | Buildability | Restraint | Total /90 |
|---|---|---|---|---|---|---|---|---|---|
| B3 | 7 | 8 | 7 | 7 | 14 | 8 | 7 | 7 | **65** |
| B4 | 7 | 8 | 8 | 6 | 12 | 8 | 7 | 7 | **63** |
| D4 | 8 | 7 | 7 | 7 | 14 | 9 | 7 | 8 | **67** |

## 2. Did B4 improve on B3?

No. It traded one set of problems for another and comes out slightly lower.

Gains:
- Phone notes are read at full width. B3's two 172px columns (about 22 characters a line, half the screen blank when one column ends) are gone.
- Each Aristotle line has a pinned bar with ‹ › line steps, and under it every other commentator gets a status line ("Philoponus no note listed", "Themistius still on 402a1–4"). "Who comments on 402a2" and "who is silent on 402a5" are each answered with one tap.
- The round trip to D works from the header back link and from "Open in the book view", and the back link keeps naming the note the reader came from. B3 linked to `ref/d-solo.html`.
- Alexander and the Attic exegetes are listed under the chart on every passage, and the link lands on the Reports block of Philoponus 21,8 instead of the top of the note.

Losses:
- On the phone the header and the passage bar no longer stick. Going back to D, opening Settings or changing passage means scrolling to the top of a page that is 8,275px long on 402a1–4 (B3: 6,780px). On iPhone 13 that is up to 15 flicks; on Android there is no status-bar shortcut.
- B3's "Two side by side" mode is gone, so two commentators can no longer be held in view at once on the phone. The reader alternates between them line by line.
- The desktop chart now cuts the Bekker range and citation in short bars ("402… 21…", "402… 6,…"; at 1024 "4… 6.."). B3 showed "402a1 21,8" in the same bar at 1440. NOTES.md says no bar labels are clipped, which is true on the phone only.

## 3. Journey results

The journey: D on Philoponus 402a1, read Greek and English to the end; contents to 402a6; lens on εἴδησις; switch to Simplicius; Compare; read Philoponus and Simplicius on 402a1–4 in full; who comments on 402a2; who is silent on 402a5; step to 402a4–7; add Aquinas; find Alexander; back to D. Then the same from Themistius.

| Device | Start | Taps | Reading flicks | Flicks back to the top | Result |
|---|---|---|---|---|---|
| iPhone 13 | Philoponus | 16 | 19 | 40 (or 4 status-bar taps) | All steps work; lands on Simplicius 402a4–7 as left |
| iPhone 13 | Themistius | 15 | 17 | 40 | Switch to Simplicius lands on 402a3–4, so Compare opens 402a1–4 (wrong place) |
| iPhone SE | Philoponus | 16 | 25 | 54 | Works; B header overflows 6px, Settings clipped at the right edge |
| iPhone SE | Themistius | 15 | 23 | 54 | Same wrong place as above |
| Pixel 7 | Philoponus | 16 | 14 | 30 (no shortcut) | Works |
| Pixel 7 | Themistius | 15 | 12 | 30 | Same wrong place as above |
| 1440 | Philoponus | 15 | 7 | – | Works; one extra click to open the Philoponus column, which arrives closed |
| 1440 | Themistius | 14 | 7 | – | Wrong place as above |
| 1024 | Philoponus | 15 | 10 | – | Works; chart labels cut |
| 1024 | Themistius | 14 | 9 | – | Wrong place as above |

The lens on εἴδησις from 402a6 takes 3 taps on the phone (open the strip, tap ἱστορίαν, tap the εἴδησις tab), because εἴδησις is not in the strip there. The first of those targets is 26px tall.

## 4. Must fix before launch

1. **Switching commentator in D loses the place on a shared boundary line.** On D `#by=themistius&note=them-1-p2` (402a4–7), tap the name, then the list says "Simplicius opens at 402a3–4" and "Aquinas opens at 402a1–4", though simp-4 and aq-2 cover 402a4–7 exactly. Choosing Simplicius opens simp-3, and Compare then opens passage 402a1–4. The switch should prefer the note that covers the most of the current range, and on a tie the one that starts at or after its first line.
2. **Themistius parts do not round-trip.** On D `#by=themistius&note=them-1-p2`, tap Compare, then "Back to Themistius pp. 1–2 (Heinze)": D opens them-1-p1 (402a1–4). Every "Open in the book view" for a Themistius part does the same (`note=them-1`). Pass the part id.
3. **Desktop chart cuts the locator, not the lemma.** In "How each divides" at 1440 the Philoponus 21,8 and Simplicius 6,18 bars read "402… 21…" and "402… 6,…"; at 1024 "4… 6.." and "402a… ↓ pp. 1–2 (H…". Reproduce with `r4/B/index.html#by=philoponus&note=phil-1`. The range and citation must never be cut; drop the lemma first. The Philoponus 22,17 bar also shows a double ellipsis, "ἑτέρας … …".
4. **Phone compare: no way back or to Settings without scrolling to the top.** On iPhone 13, B on 402a1–4 is 8,275px. After reading, the back link, Settings and the passage steps are up to 15 flicks away (20 on SE). The Settings panel fills the screen with no heading or close at its top; Done is only reached by scrolling the panel (814px in a 664px screen). Keep a slim header pinned, or put back and Settings in the pinned line bar.
5. **D phone: the open Aristotle strip stays pinned and takes two-thirds of the screen.** Tap the strip bar, then scroll the note: header 56px plus strip 394px stay on screen, leaving 214px of text on iPhone 13. After "2 lines before and after" the strip's English is cut off inside a nested scroll (345px box, 930px content). The strip should close when the reader scrolls the note, or stop being pinned while open.
6. **Phone targets under 44px.** In D's strip the lens words ἱστορίαν 66×26, εἴδησιν 57×26, ἀκρίβειαν 76×26; the red reference tag "402a10" in Philoponus 21,8 is 47×18. In B, "Show" (Aquinas) is 41px wide.
7. **Names and headers clipped on phones.** D's header shows "THEMISTI…" on iPhone 13 (the name needs 90px and gets 84px). At 320px B's header is 326px wide and the Settings button is cut at the right edge.

### Minor polish

- Citation forms differ between the two pages: D says "Simplicius (?) 7–8" and "Themistius 1–2"; B says "pp. 7–8" and "pp. 1–2 (Heinze)"; the back link says "7,15" in one case and "pp. 7–8" in another. Pick one form.
- The chart key is three lines of shorthand on the phone ("↑ ↓ outline note begun in the passage before, or read with the next · none: …"). It needs fewer words.
- "Philoponus still on 402a1–4, 22,17, begun in passage 1": "passage 1" is the page's own numbering. Use the Bekker lines.
- The first line bar reads "‹ a1–4" and the others read "‹".
- In D's contents (desktop and phone sheet) the lemmata of 402a9–10 and 402a10–11 start about 20px to the right of the rest.
- D's "Compare them on one word" buttons put the word at the top of the 44px box, and the first button sits beside the label while the other two wrap.
- In the lens, a double rule shows under the word tabs when scrolled, the Alexander entry is spaced differently from the others, and "Reads it as" heads what the data calls an editor's one-line gloss.
- D's text sheet orders commentary as Greek, Both, English, and Aristotle as Greek + English, Greek, English.
- In D's strip the English starts mid-sentence ("accounts we should naturally be led …").
- In B's Settings the Aquinas order arrows sit lower than the others.
- At 1440 with three columns open, a short column (Aquinas) ends early and leaves the right third of the screen blank while the others are read.
- "Also on" in D labels Themistius part 2 as "Themistius 1–2", without the part.
