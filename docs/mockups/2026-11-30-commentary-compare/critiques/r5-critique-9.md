# Critique 9: comparison view B (r3, r4, r5) and book view D (r4, r5)

Tested with Playwright on iPhone 13 (390 x 664) and iPhone SE (320 x 568) by tap, then at 1440 and 1024. Screenshots are in `r5/t9/` (`d13-*`, `dse-*` for D on phone; `b13-*`, `bse-*` for B on phone; `t13-*` for the Themistius run; `r4d-*`, `r4b*`, `r3b*` for the older rounds; `dk1440-*`, `dk1024-*` for desktop). Scores were set before reading NOTES.md or any earlier critique.

## 1. Scores

| | Reading | Comparison | Functionality | UI craft | Phone (x2) | Scale and honesty | Buildability | Restraint | Total /90 |
|---|---|---|---|---|---|---|---|---|---|
| B3 | 7 | 8 | 6 | 6 | 5 (10) | 8 | 7 | 7 | **59** |
| B4 | 7 | 8 | 6 | 6 | 6 (12) | 8 | 8 | 8 | **63** |
| B5 | 8 | 8 | 8 | 8 | 8 (16) | 9 | 8 | 8 | **73** |
| D4 | 9 | 7 | 6 | 7 | 6 (12) | 8 | 8 | 8 | **65** |
| D5 | 9 | 8 | 9 | 8 | 9 (18) | 9 | 8 | 8 | **77** |

## 2. Did round 5 improve on round 4?

### D: yes, clearly (65 to 77)

- The 402a10 quotation now works. In r4 the tag was 47 x 18 and tapping it opened the strip on 402a1–4, so the quoted line never appeared. In r5 the tag is 47 x 46 and opens a sheet with 402a10 in black, 402a11 in grey, and the English below.
- Lens words in the Aristotle strip are 44px tall (26px in r4). Tapping one opens the lens.
- Switching commentator keeps the place by lines. From Themistius on 402a4–7, Simplicius now opens simp-4 (402a4–7); r4 opened simp-3 (402a3–4). The menu says where each one will open ("his note on 402a1", "his part on 402a1–4").
- Themistius is shown as three parts of one paragraph, each labelled "part 2 of 3 of his paragraph on 402a1–22", with "No lemma: Themistius paraphrases rather than quoting the text."
- "Also on 402a6" gives each other commentator's span and status ("402a4–7 · Latin, lemma only"), and on lines where a commentator has nothing it says "no note held on these lines".
- Honest detail: "Meta. 980a21 falls in a part of the note not given here." The lens says "He does not use the word εἴδησις here; he paraphrases" for Themistius, and labels every gloss "Editor's summary". Alexander sits under "Reported by others: lost · reported by Philoponus 21,8".
- Phone journey counts (iPhone 13): read phil-1 to the end in 3 screen scrolls (4 on SE); Contents to 402a6 in 2 taps; lens from the strip in 2 taps; Alexander in the lens after 2 scrolls inside the sheet; quote in 1 tap; switch to Simplicius in 2 taps; Compare in 1 tap. Sticky chrome is 105px.

### B: yes (63 to 73)

- The header now stays on screen. In r4 on phone, Back and Settings scrolled away with the page, and the page was 8,058px long. In r5 they stay at the top (102px of sticky chrome), and the page is 5,095px because long notes open on four lines with "Read in full".
- When B opens from D, it carries D's language choice (`ar=both`, `cm=en`), so Aristotle's English shows under the Greek when the reader had it in D.
- On desktop the bar labels are no longer clipped. In r4 they read "402... 21..." in the 402a1 column.
- "Show" buttons are now 44px wide (41px in r4). The back link is shortened to "‹ Back" on phone, and its accessible name gives the full target.
- Every note carries its id. Arriving from D marks "you came from this note", and that note starts 917px down on iPhone 13 and 1,009px down on SE.
- Silence is shown plainly. On 402a5 the line section reads "Philoponus no note listed", and the chart cell says "none". Notes that run in or on are marked ↑ or ↓ with a key, and lemma-only notes are dashed.
- Phone journey counts: who comments on 402a2 takes 1 tap on the "a2" chip. Reading Philoponus and Simplicius on 402a1–4 in full takes 5 "Read in full" taps, or 2 in Settings, and the page grows to 7,836px. Stepping to 402a4–7 takes 1 tap, then 1 tap on "a5". Adding Aquinas takes 3 taps (Settings, tick, Close). Alexander appears under the chart, at the foot of Settings, and in each Philoponus 21,8 note. Back takes 1 tap and lands on simp-1 in D.
- r3 is the only round with two notes side by side on a phone. At 390px it gives two columns about 165px wide, which fall out of step (one runs on beside white space), and its sticky chrome takes about a third of the screen. Round 4 and 5 replace this with a line-by-line stream under a chart. That is the better phone design, but it means two notes are read one after the other, not side by side.

## 3. Launch-blocking defects

None found. Every control in the journey worked on iPhone 13, iPhone SE, 1440 and 1024, with no sideways scroll and no script errors. `node accept.js r5` passes all checks. Every note, span, citation and status shown matches `data/commentary.json`.

One defect comes close and should be fixed before launch.

**B, phone: scrolling inside Settings also scrolls the page behind it, so the reader loses their place.**
1. Open `r5/B/index.html#by=philoponus&note=phil-1` on iPhone 13.
2. Scroll down about 1,500px into the notes.
3. Tap Settings. The panel is taller than the screen (817px of content in 664px).
4. Scroll down to the Alexander line at the bottom of the panel, then keep scrolling a little.
5. Tap Close. The page is now at about 2,100px, a screen further on than before.

The D sheets set `overscroll-behavior: contain` and keep their place. The B Settings panel does not. In my run on SE, the reader went from Themistius part 2 to Philoponus 402a6–7.

## 4. Minor polish

- B phone: "Copy reference" copies the right text ("Simplicius (?), In De an. 6,18 (CAG XI, ed. Hayduck 1882), on Aristotle, De anima 402a1") but shows no sign that it did.
- B phone: the in-stream "Next passage" button at line a4 lands on the a4 line section of passage 2, below that passage's Aristotle text and chart. The header › and the "Next passage" button at the foot both land at the top. Make all three land at the top.
- B desktop: tapping "Open" on a commentator row while the "Who comments on 402a2" table is in view jumps the page back to the top.
- B: when a note is expanded, the 402a10 reference in its English is plain "(402a10)". The working link is only in the "Quotes:" line. D makes it a tag in the text.
- D: on 402a6 the lens offers only ἱστορία. To reach εἴδησις the reader has to go back to a note on 402a1–4. This is consistent with the data, but a one-line note under "Compare them on one word" would say why.
- D: a direct link `#by=alexander` opens Philoponus 21,8 without saying why. The commentator menu does explain it ("Commentary lost. Reported by Philoponus at 402a1; opens that note").
- D: "Also on 402a4–7" lists "Philoponus 25" twice, for 402a6 and 402a6–7. The data gives both the same citation, and the span beside each tells them apart, so this is acceptable.
- The back link from B carries only `by` and `note`, so changes made in B (language, commentators) do not go back to D.
- B desktop Settings: the checkboxes are 18px and the order arrows are 34 x 32. This is acceptable with a mouse. The phone versions are 44px.
- At 320px, B drops the "ARISTOTLE" label above the passage. The passage reference still shows, so this is acceptable.
