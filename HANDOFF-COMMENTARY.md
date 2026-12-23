# Handoff — commentary layer (design, texts and translations)

Track: the commentary layer's design and its sources (plan in `docs/commentary-layer-plan.md`, data model in `docs/commentary-layer-decisions.md`). Branch `claude/charming-pasteur-j0kmh9` (worktree `.claude/worktrees/commentary`); commit and push there only. Last session 2026-12-02 to 12-05 (ended 12-05 evening; John continues in a fresh session).

## Where it stands

- **Mock-ups only.** Nothing of the commentary layer is in `app/`. John: finish the mock-ups, then build in a fresh session (memory: commentary-one-at-a-time).
- **The book view (D)** is `docs/mockups/2026-11-30-commentary-compare/r11/D/` (README in the mockup folder; design log in `r11/D/NOTES.md`; data log in `data/CHANGES.md`). Published privately at https://claude.ai/artifact/83BZEsmwNjTWv5uDPYdMg3, version 48 (version id 1796485390-b5d2). Build: `python3 bundle.py r11` in the mockup folder, then `publish_files` (patch mode, after `list_files`) of whichever of `publish/`'s six files changed: index.html, compare.html, commentary.js, lens.js, commentary-2-16.js, lectures.js. Compare `shasum -a 256 publish/*` with `list_files` to see which. John's threads are on the same artifact, reachable as https://claude.ai/code/artifact/38fdf6a3-89ca-427d-9c2f-b9a143cde4f8; watch it (ArtifactComments, action watch) and reply in the threads.
- **Checks**: `node accept2.js r11 [regex]` in the mockup folder (Playwright; `npx playwright install chromium` if the browser cache was cleared). B's fail, by design: B waits. **Not run since the 12-05 changes** (the lecture rail in D, lect. 16, the phone path marks); John stopped the run at wrap-up. Run the D checks first thing; some may need updating for the new contents list. Screenshots at 1440 and 390 showed no console errors after each change.
- **Texts held for De anima 402a1–403a2**: Themistius (paraphrase, CAG V.3 1,11–5,30, 21 parts), Philoponus (CAG XV 21,8–44,17, 27 notes), Simplicius (CAG XI 6,18–15,23, 22 notes), Sophonias (CAG XXIII.1 3,11–7,14, 19 parts; new 2026-12-03), all whole, Greek from the TLG through the Diogenes export (`tools/tlg_notes.py`; raw TLG stays out of the repo), English an AI draft by Opus agents, read against the Greek by Grok, each finding checked against the Greek and logged. These are every De anima commentary the TLG holds. Aquinas: lectio 1 in the reader, Latin (CT) beside Foster–Humphries.
- **Aquinas whole**: `sources/aquinas-da/` holds the Corpus Thomisticum Latin and Isidore's Foster–Humphries for all 874 of Pirotta's paragraphs, joined in `aquinas-de-anima.json` (README there: how they were matched; Kenny's numbering slips; CT's text is Marietti, ed. Pirotta, Turin 1959).
- **Sources for the other works (2026-12-05, prep, not built; committed and pushed on this branch)**: `sources/greek-commentaries/` holds line-level Greek of all 76 commentaries on Aristotle in our TLG (the whole CAG and some later scholia, 5.1M words), with a catalogue and `derive.py`; `sources/aquinas-latin/` holds Corpus Thomisticum's Latin of Aquinas's eleven other Aristotle commentaries (8,635 paragraphs). READMEs in each give provenance, checks, and what was left out. Also (same evening) `sources/moerbeke/`: the Latin Aristotle printed with all twelve commentaries, and `sources/aquinas-latin/continuations/`: Cajetan, Peter of Auvergne and the anonymous continuators' Latin, both from aquinas.cc (John: "go with aquinas.cc"). The raw aquinas.cc copy, Isidore's pages and all the in-copyright English are in `~/Developer/aquinas-private/` (outside git; the repo is public), with the diff of aquinas.cc against Isidore and CT: `docs/aquinas-commentary/aquinas-cc-diff-2026-12-05.md`. The TLG copy that downloads is in `~/Documents/CLAUDE CODE ARISTOTLE PROJECT/TLG Files/TLG` (`brctl download` first); the OneDrive one did not. **Corrections from the diffs (same night):** 57 slips in CT's Latin (`sources/aquinas-latin/corrections.json`, applied by both builds) and 209 slips in Isidore's Rowan (`sources/aquinas-meta-rowan/corrections.json`, checked by `sources/corrections.py`: 149 from the aquinas.cc diff, 60 from the 1961 print, Books I–V, on 12-06); each must find its text exactly once. The seven places the readers disputed were settled from the print on archive.org (Leonine EN vol. 47 and Pol vol. 48 are open; Rowan 1961 Books I–V is open, and Rowan's English witnesses the Marietti Meta). Books I–V of Isidore's Rowan are now checked against the 1961 print's OCR; held for John: a repeated passage (III §§420–421), missing paragraphs (§274's division, §§749–750), and 19 places where Isidore was revised from the 1961 print (by Kenny, or from the 1995 Dumb Ox reissue: it bears on the rights ruling, which covers 1961). Books VI–XII (borrow-only vol. II) and a word-list sweep remain. The 14 other Meta Latin fixes: Rowan supports 12, 2 undecidable, none against. Details in the diff report's last section. aquinas.cc's English follows CT's slips, so it is no independent witness for the Latin. The working scripts (hunks, candidates, verdicts, Grok reads) are in `~/Developer/aquinas-private/`.
- **Aquinas on the Metaphysics, placed (2026-12-23, branch `claude/aquinas-metaphysics-placement`, not merged)**: `sources/aquinas-meta/` (README there) holds all 2,670 paragraphs, Latin beside Rowan, and all 150 lectures placed against the Greek and Ross, as was done for the De anima. `tools/check.py` passes (21 checks, a planted fault for each). The placement does not depend on the draft division; `placement/division-starts.json` ties the two. Waiting: the ruling on prefatory remarks, which most of the 80 doubtful starts hang on; the answers on the divisions (`placement/DIVISION.md` lists what looks wrong in the draft); one rule for digressions, since the De anima files never go back and these do; and which of the faults in Rowan (`rowan/REPORT.md`) to correct. Not done: a check against the printed page of 1961. The archive.org text used here **and on 12-06 for Books I–V** is a transcription, not the print's OCR. Only Claude has read any of it.
- **Provisional divisions of the other eleven commentaries (2026-12-06, John: "generate provisional draft divisio for all the aquinas commentaries")**: `sources/aquinas-divisions/` (README there). Fourteen Opus agents on the De anima rules (`BRIEF.md`), one per work or run of books, from CT's Latin; joined by Aquinas's own words; 9,977 nodes; `check.py` passes on every work; Bekker references from the cues in Moerbeke's Latin (approximate). Grok read 275 sampled parts: 86% passed, 34 headings changed (`grok/`). Review page: https://claude.ai/artifact/5KLBDqELVpNqF6ex3VAZy9 (`page.py`). Not read by John. Since then: Fable's review of every part (432 findings) and four general questions put to John. **The state and next steps of this work are in `HANDOFF-DIVISIONS.md`.**
- **Aquinas's division of the whole work**: `sources/aquinas-da/division/` (README there). Built by three Opus agents (one a book), joined by Aquinas's own words (n. 31, 309, 350), read part by part by Grok, findings applied or declined in `FIXES.md`. That first build is superseded by the Berquist redraw in `division/berquist/` (see Waiting).

## Rulings this session (each logged in NOTES.md or CHANGES.md)

- Quotations: option G. A quiet hairline under quoted words in both columns; a quotation of a line inside the note's own stretch gets the short tag (b10, not 402b10); tag close to its words, tap area kept at 44px.
- Aquinas, "Whole passage first": the passage head stays pinned under the top bar, its switch at the right, reading "Aristotle · De an. 402a1–403a2"; "n. 7" beside its heading.
- Credits: Latin "Marietti, ed. Pirotta (1959)" ("Give the edition", not Corpus Thomisticum; "Latin:" not "Latin from"); translators with their year of first publication: Smith (1931), Wallace (1882), Foster–Humphries (1951).
- iPhone SE: kept in the layout checks, but "we don't make sitewide changes for a small percentage of phones" (D-P3 judged at iPhone 13).
- Aquinas's Latin column head names the source only ("it's obvious it's latin").
- The comparison view (B) can wait.
- The paraphrasers (Themistius, Sophonias) have parts of ours, tied to the lines they paraphrase; a part keeps its true range even where they take Aristotle out of order.
- Only references that are named or quoted, with the passage found, are marked; De anima quotations from beyond the note's own lemma are marked.

## Done 12-05, late (from John's threads and chat; D is at version 48)

- The "Lect. N" label in D's contents is 17px (was 13), on desktop and in the phone sheet.
- **Phone only (≤900px):** every division heading in the text carries its whole path in small grey type ("3. a. i. The way of defining it"), with the same marks as the contents (1. a. i. (1) (a) (i) 1) a) i)), and no indent. The Bekker range goes on its own line under the heading; for a leaf, the n. link stays beside the heading and the red range goes underneath. Both "Whole passage first" and "Section in view". The deepest path in lect. 16 ("1. a. i. (1) (a) (ii) 2) a)") fits on a 390px line. Desktop is unchanged. I offered the paths on desktop too; no answer yet. John's idea, so a hypothesis: ask how it reads on his phone.
- This may settle **depth ruling 2** (below): paths in place of the indent. Put it to him that way.
- The AI translation note now reads: "A draft, translated from the Greek by Claude Opus 5.5 and checked against the Greek by Grok. The published translations are under copyright." (CHANGES.md and commit messages: the Opus agents ran in Opus 5.5 sessions; all four commentators were read by Grok. The Grok version is not recorded.)

## Waiting on John

- **The division (the next thing).** On 2026-12-04 John gave the model: Berquist's division of Aquinas on the Posterior Analytics (Dumb Ox). With it came the rules:
  - a part exists only where Aquinas says what Aristotle does ("circa hoc n facit", "primo … secundo …");
  - both levels: the broad outline, and every subdivision in each lectio;
  - numbered arguments are listed under their part ("First argument (n. 75)");
  - objections are headed as objections;
  - "Solution to", never "Solution of";
  - _simpliciter_ in italics where the Latin has it, never "simply";
  - Aquinas's own terms, said plainly ("the principle of local motion", not "mover in place");
  - lectio ranges written "Book I, lect. 3–14" (I.2 and III.13 are kept for Aristotle's chapters).

  All three books are redrawn in `sources/aquinas-da/division/berquist/` (README there; 657 nodes, 567 parts and 89 numbered items; `fix1.py`–`fix3.py` hold his heading rulings; the checks pass). The page is https://claude.ai/artifact/8M9p8EUfBsUcfR5i6SEePe (version 12, built by `page.py`). Book I has been read and commented on by John ("much better now"); II and III are drafts.

  Five questions were put to him on 2026-12-04. The fifth is ruled: asked in the division page's thread d6f8f333 whether the possessive should apply everywhere, he wrote "yes" (the automatic reply misread it; corrected in the thread on 12-05). Applied by `fix4.py`: 14 headings, "Democritus's opinion", "Refutation of Plato's opinion …"; the division page is now version 13.

  The other four went on a tap page, https://claude.ai/artifact/PpSYNspJGmfi7j5ZECW8Z7 (`rulings.py`; taps in its db, `rulings/q1`–`q4`, read with `db_get`). John ruled three on 2026-12-05:
  1. **A**: every series Aquinas counts is listed like the arguments. Books II and III already did. Book I had left out n. 10's three ("reducuntur ad tria"), and `fix6.py` adds them, headed "First, about the soul's substance", and so on.
  3. **A**: the intellective part stays where n. 309 puts it (as now).
  4. **A**: headings as now. The count is not added to every heading over a list.
  2. **Open**: the depth (A every level indented; B the indent stopping at the sixth level; C the outline stopping at the sixth level). He asked whether it is only for phones: no. The column is page-width, so desktop suffers too, and C is also about how much the outline says. I offered to draw phone B with desktop A.

  Heading changes from his comments on the tap page: "Objections to Empedocles's opinion that the soul is composed of all the elements" (n. 179–180) and "Arguments against the soul as “self-moving number”" (`fix5.py`). The division page is now at version 16.

  After his rulings: apply them, run a cross-family (Grok) read of every heading against its Latin, then the reader.
- **Three things, kept apart (John, 2026-12-05).** (1) Finding and choosing a lecture, with Aristotle's chapters named for each. (2) The division inside the lecture being read, at a fixed width that still shows its levels. (3) The full division of the whole work. In his words, the division "nicely and accurately" is the feature that makes this reader stand out.
  - (1) and (2): https://claude.ai/artifact/DKgiRuFxMQDRYEFkhjTktZ (`docs/mockups/2026-12-05-lectio-rail/`, README there). It is live across all 56 lectures, with settings A–D for the division at a fixed width. Waiting on his reading.
  - John found the rail page confusing because it was not the agreed book view (D). So on 2026-12-05 the rail went into D itself (version 48; the rail page stays as a sketch). D's contents now list all 56 lectures with their chapters. The open lecture's division sits under it, with the Levels setting (A–D) beside it. Book II, lect. 16 is built in D in full: n. 439–450, Smith's lines 419b4–33 placed line by line, and the division from Berquist (`tools/lecture_2_16.py`, which also writes `data/lectures.js`). The address picks the lecture (`note=aq2-16-…`), and a link to the other lecture reloads the page. Lect. 16 has no Greek commentators, no Wallace, and no Moerbeke, so Compare is hidden there. Waiting on his reading.
  - (3): the Finder, version 9. On a phone it is now a drill-down, one part a screen, with the path folded; desktop is unchanged.
- **Navigating the commentaries by Aristotle's book and chapter (John, 2026-12-05; a separate issue, not yet drawn).** For every commentator: he thinks "what does Themistius or Aquinas say on De anima III.5", not in Bekker numbers. So the notes should be grouped by book and chapter. For the Greek commentators it is simple, since each note has a lemma inside one chapter. For Aquinas it is trickier: a lecture may cover part of a chapter, two chapters, or parts of two. The rail page already names each lecture's chapters ("De an. I.4–5"). A chapter-first index (III.5 → the lectures and paragraphs that treat it) is the next thing to draw.
- **Sidebar and whole-division views (designs, not built).** John wants the whole division viewable on its own, "like Finder on desktop", with drill-down on a phone. The sidebar is to show every division in the lecture and the divisions around it, indented relative to the lectures before and after. The mock-ups were redrawn on 2026-12-04 from the Berquist division, with the numbered arguments. Their sources are in `docs/mockups/2026-12-04-division-views/` (README there).
  - https://claude.ai/artifact/9esG5TdGEPhffmFkpy3vGj is the outline with a side panel, version 8. The Columns view John called "unwieldy" was taken out.
  - https://claude.ai/artifact/MhHTXqeTKDL1iUtdTotu4s holds the lecture-centred sidebar pictures for Book I lect. 1 and 6 and Book II lect. 16, version 5.

  Book II lect. 16 shows why the depth question matters: inside the lecture it runs 9 levels, and the chain above it is 11 parts long. Still open: how far the neighbours reach, capping the indent inside a deep lecture, and shortening the chain above.
- **John's threads on the division pages.** The division page has 7 and the Finder has 6. All are answered and applied, and all are left open for him to resolve. The sidebar page has none.
- Threads still open on the main artifact: bc1f633d (settled by G; resolve when John says), 9322ac92 (settled by the pinned head), e96cecae (done), 00a926ef and 7e2efd77 (B).
- Print checks when he has the books: Foster–Humphries n. 5 "about things"; Isidore's slips in lectio 1 (n. 4, 7, 11–15); Simplicius CAG XI p. 14, πρὸς πρὸς ὀρεκτόν; Rowan against the 1961 print (other track).
- Whether to delete the unused Aquinas draft English in the data (my suggestion: delete).

## Next, after the division

1. Build the division rules' results into the reader: the lecture-centred sidebar and the whole-division view, on John's ruling of the pictures.
2. B, the comparison view, brought up to D (one commentator at a time in D's layout was proposed; John has called the three columns "distracting").
3. HANDOFF for the build session (app/).

## Gotchas

- The site's R2 data refuses Python urllib (403); use curl.
- Greek in the site data uses U+0387 (ano teleia), not U+00B7, as its raised stop. The site's lineation of De anima uses a few labels twice (416b25, 417a30, 428b20, 430b20, 434a30); keep every line.
- In the mockup, `/* core */ … /* /core */` must stay byte-identical in D and B. markSpan, markOrig, tagFor, citeOf, quotesOf and glueLast are outside it.
- A check that cannot find what it tests reports "examined nothing"; D-H8, D-H9 and B-H2 were retired for that reason (no excerpts, no unchecked citations left).
- A gate that checks against the builder's own rule cannot catch a wrong rule: Grok confirmed every counted argument was "announced", because the brief said announced meant a part. Put the rule itself to John first.
- Unquoted shell heredocs run backticks as commands: a brief containing `orig` lost words that way once. Quote the heredoc ('EOF').
- Under heavy load, full suite runs crawl and pages time out (load ~10); rerun a timed-out check alone before reading it as a failure.
- The owner's artifact comments arrive as wakes; the automatic reply sometimes misreads (it said the reader's code was not in the session, and that CT was the Leonine): correct it in the thread.
