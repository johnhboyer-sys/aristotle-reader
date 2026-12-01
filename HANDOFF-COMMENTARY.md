# Handoff — commentary layer (design, texts and translations)

Track: the commentary layer's design and its sources (plan in `docs/commentary-layer-plan.md`, data model in `docs/commentary-layer-decisions.md`). Last session 2026-11-30 to 12-01.

## State

- **Mockups**: `docs/mockups/2026-11-30-commentary-compare/` (its README says what is where). Two views on De anima 402a1–403a2 with Themistius, Philoponus, Simplicius and Aquinas: the book view (D), one commentary read as a book, and the comparison view (B). Rounds 0–10 were scored by Claude critics against a brief and a written rubric; round 10 reached 87–88 of 90 on both. `r11/` is current and unscored: it follows the owner's comments since.
- **Published for review** (private): https://claude.ai/artifact/83BZEsmwNjTWv5uDPYdMg3, version 20. The owner comments in the threads at https://claude.ai/code/artifact/38fdf6a3-89ca-427d-9c2f-b9a143cde4f8. `python3 bundle.py r11` in the mockup folder builds what is published; publish `publish/index.html` with `compare.html`, `commentary.js` and `lens.js` to that URL. A new session must watch the artifact (ArtifactComments, action watch) to be woken by John's comments; replies go in the threads.
- The earlier Aquinas-only mockup (round 2, `docs/aquinas-commentary/mockup/`) is superseded by the book view; its data (`aquinas-data.js`: paragraphs, Moerbeke, divisio, lemma targets) feeds the new one.

## Order of work (John, 2026-11-30)

1. Whole commentaries, each readable on its own as a book (D). Current.
2. Comparison: several commentators on one passage (B).
3. Commentary beside the Greek in the main reader view, last. A quiet link from the reader page (perhaps a margin mark by lines that have commentary) is undecided.

Navigation must be intuitive and must not overload the page. Every commentary is to be navigable by Bekker line and by modern chapter.

Idea to weigh for steps 2 and 3 (passed on by John, 2026-12-01, from a friend's post): dynamic marginalia, with commentaries in parallel columns beside the text that the reader opens only when wanted and can resize. Open only on request, it keeps the default page light.

## Decided, and why

1. **Uniformity.** Aquinas uses D's design: same page, header, strip and controls, with only the contents and units fitted to how he wrote.
2. **Aquinas is read lecture by lecture**, his numbered paragraphs in order, never cut at lemmata (John: he reads "as a continuous comment on the passage the lecture addresses"). His division of the text is the map, named in plain English headings, not Latin words pulled from his text (John, 2026-12-01). The three parts of his preface (dignity, order, difficulty) stand out.
3. **Two ways to show Aristotle in a lecture**: the whole passage first, set out in his division, or the section in view following the reader. Both are kept; whole passage is the default.
4. **Lens**, rebuilt at John's request: any word of Aristotle opens the commentators' own sentences using it in any form, the word marked. No summary of ours. Dictionary forms come from the site's analyses and lemma map.
5. **Aristotle's English switches by translator's name, as in search** (Smith · Wallace, under the English so the first lines stay level). Wallace's sentences are placed by hand at the Greek: the site's own five-line estimate misplaced four.
6. **Less text.** No footnote-style lists (Quotes, Reports removed: "we embrace digital presentation"). Each fact is said once. The "Other commentary on …" list is collapsible, closed inside a lecture.
7. **Sources and rights** (from the 2026-11-05 session, unchanged): Aquinas's Latin from Corpus Thomisticum; no English of Moerbeke; Foster–Humphries (De anima) cleared 2026-11-05; Rowan (Metaphysics) free to host, unchecked against the 1961 print; later Aquinas translations not authorized; isidore.co may supply text of a cleared translation only. Greek commentators: the labelled AI translation.

## Waiting on John

- **B, the comparison view**: he called the three-column reading "distracting"; the division chart is gone (2026-12-01, it failed on phones). Proposed: one commentator at a time, full width, in D's layout, with three plain lines (each commentator and the ranges he divides the passage into) serving as the switch. No answer yet; B waits on D in any case.

## Next

1. D: mark the lens word inside a note opened from the lens.
2. D: in "The text this lecture treats", Smith's English is held line by line, so a line shared by two sections shows in both ("Its usefulness" opens with the end of 402a4's sentence). Use the Wallace rule: a section holds what begins in it.
3. D: Aquinas's division was checked against n. 2, 9 and 10 on 2026-12-01 (log in `data/CHANGES.md`); after John's corrections, the preface's three parts are the three things every preface does: making the hearer well disposed (dignity, usefulness), teachable (the order), attentive (the difficulty). Open question for John: n. 9 points the second difficulty at «primum autem fortassis» (402a23), but n. 10 already expounds 402a19–22 as that difficulty; the part now starts at 402a19. Get the division right before anything else: John checks it closely.
4. D: on phones, Aquinas's whole passage gives up to 45 lines of Greek before any English (checks D-R6, D-P3); give each section's English after its Greek.
5. Rewrite the acceptance checks written for the old lens and the comparison chart (list in `r11/D/NOTES.md`); the D-F1 check needs its start point moved.
6. Add Foster–Humphries beside the drafted English of Aquinas, switched by name as Smith · Wallace are, for Foster–Humphries; it is cleared. The mockup still says "draft translation", and a thread reply of 2026-11-30 wrongly said the copyright question was open; corrected in that thread.
7. Then B, on John's answer (and the resizable-marginalia idea above). B on phones still shows a "Quotes:" line under each note, removed from D; ask. Then the Codex review he deferred ("we do codex after"): `CODEX-PROMPT.md` in the mockup folder, still written for round 9.
8. Carried over: confirm Foster–Humphries' Latin base (lead: Pirotta's Marietti, 1925); check Rowan against print, starting with 749–750.

## Gotchas

- The site's R2 data refuses Python urllib (403); use curl.
- Greek in the site data uses U+0387 (ano teleia), not U+00B7, as its raised stop.
- In the mockup, `/* core */ … /* /core */` must stay byte-identical in D and B (`rN/core.txt`). Names the page uses outside the core must be in the destructuring after it.
- A check that cannot find what it tests reports "examined nothing"; after a redesign, read those as unfit checks, not passes or real failures.
- The owner's artifact comments arrive in this session as wakes; reply in the thread, not the session.
