You are an independent, adversarial reviewer of two web pages for a scholarly Greek reading site (Aristotle Reader). Another AI (Claude) designed and built them over nine rounds, judged each round by two Claude critics. You are a different model, brought in to find what they missed. You owe the design nothing.

Work only in this folder. Do not edit any page, test or data file. Write your report to `codex-review.md` in this folder and screenshots to `codex-shots/`.

## Read first

1. `BRIEF.md`: the product, the data, the look, the rules and the eight scoring criteria (Phone counts double; total out of 90). The owner's words: "Nothing gimmicky. Score on UI, functionality, etc." and "Make sure the final design works on phone".
2. `RUBRIC-10.md`: the written standard for a 10 on each criterion, built from earlier critiques.
3. The pages: `r9/D/index.html` (one commentary read as a book) and `r9/B/index.html` (several commentaries compared on a passage). They load `../../data/commentary.js`. `r9/B/URL.md` explains how they link. The data is `data/commentary.json`; `data/CHANGES.md` logs edits to it.

Do NOT read `critiques/` until you have set your own scores (step 5).

## Test the pages yourself

Playwright is set up in this folder (`require('playwright')`). Use `devices['iPhone 13']`, `devices['iPhone SE']` and `devices['Pixel 7']` for the phone, tap with `locator.tap()`, then 1440x900 and 1024x768, and one full pass by keyboard only. Read the accessibility tree with `locator.ariaSnapshot()`. Screenshot each step and look at the screenshots.

Do real scholarly work, mostly on the phone: read Themistius on De anima 402a1–4 and set Philoponus and Simplicius against him; work out each commentator's reading of εἴδησις, ἀκρίβεια and ἱστορία, and check every lens excerpt and one-line summary against the notes and the Greek; tie Aquinas's Latin to Aristotle's lines; find Alexander and the source of his reported reading; read long notes in Greek and English; follow the 402a10 quotation and check which words Philoponus actually writes; copy references; reload and find your place; step through all four passages; use every control once; go between the two pages and back.

Two automated tests exist: `node accept.js r9` and `node accept2.js r9` (132 checks). Both pass. Earlier rounds met some checks only in letter (text moved out of a measured box; page source reordered; chart bars removed from the keyboard order). Judge by what a person sees and does, not by the tests.

## Score

1. Score each page out of 90 on the eight criteria in BRIEF.md (Phone 1–10, doubled). Hold back a point only for a cited reason: a RUBRIC item that fails in letter or spirit, or a reproducible defect a scholar would notice. Taste alone costs nothing.
2. For each JUDGE item in RUBRIC-10.md, pass or fail with evidence.
3. List any item met only in letter.
4. List every defect with exact steps to reproduce (device or width, starting URL hash, taps).
5. Now read `critiques/r9-critique-17.md` and `critiques/r9-critique-18.md` (the latest Claude critics). Say which of their findings you confirm, which you dispute and why, and which of yours they missed.
6. Anything that misleads a reader about what the Greek or Latin says, or about how complete the evidence is.

Be exacting and concrete. Plain English, no padding.
