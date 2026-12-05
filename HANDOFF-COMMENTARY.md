# Handoff — commentary layer (design, texts and translations)

Track: the commentary layer's design and its sources (plan in `docs/commentary-layer-plan.md`, data model in `docs/commentary-layer-decisions.md`). Branch `claude/charming-pasteur-j0kmh9` (worktree `.claude/worktrees/commentary`); commit and push there only. Last session 2026-12-02 to 12-05.

## Where it stands

- **Mock-ups only.** Nothing of the commentary layer is in `app/`. John: finish the mock-ups, then build in a fresh session (memory: commentary-one-at-a-time).
- **The book view (D)** is `docs/mockups/2026-11-30-commentary-compare/r11/D/` (README in the mockup folder; design log in `r11/D/NOTES.md`; data log in `data/CHANGES.md`). Published privately at https://claude.ai/artifact/83BZEsmwNjTWv5uDPYdMg3, version 44. Build: `python3 bundle.py r11` in the mockup folder, then publish `publish/index.html` with `compare.html`, `commentary.js` and `lens.js` to that URL (root = the mockup folder). John's threads are on the same artifact, reachable as https://claude.ai/code/artifact/38fdf6a3-89ca-427d-9c2f-b9a143cde4f8; watch it (ArtifactComments, action watch) and reply in the threads.
- **Checks**: `node accept2.js r11 [regex]` in the mockup folder (Playwright; `npx playwright install chromium` if the browser cache was cleared). Every D check passes. B's fail, by design: B waits.
- **Texts held for De anima 402a1–403a2**: Themistius (paraphrase, CAG V.3 1,11–5,30, 21 parts), Philoponus (CAG XV 21,8–44,17, 27 notes), Simplicius (CAG XI 6,18–15,23, 22 notes), Sophonias (CAG XXIII.1 3,11–7,14, 19 parts; new 2026-12-03), all whole, Greek from the TLG through the Diogenes export (`tools/tlg_notes.py`; raw TLG stays out of the repo), English an AI draft by Opus agents, read against the Greek by Grok, each finding checked against the Greek and logged. These are every De anima commentary the TLG holds. Aquinas: lectio 1 in the reader, Latin (CT) beside Foster–Humphries.
- **Aquinas whole**: `sources/aquinas-da/` holds the Corpus Thomisticum Latin and Isidore's Foster–Humphries for all 874 of Pirotta's paragraphs, joined in `aquinas-de-anima.json` (README there: how they were matched; Kenny's numbering slips; CT's text is Marietti, ed. Pirotta, Turin 1959).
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

  The other four are on a tap page, https://claude.ai/artifact/PpSYNspJGmfi7j5ZECW8Z7 (`rulings.py`). Each form is drawn on the real outline, and his taps save to its db as `rulings/q1`–`q4`; read them with `db_get`, and take no ruling from chat. The questions, with the suggestion marked on the page:
  1. Other series Aquinas counts (divisions, conclusions, impediments, signs, questions, middle terms, doubts; 18 items in Books II and III) listed like the arguments. He counts each himself ("duas dubitationes", n. 720; "signum huius est duplex", n. 478; "tres divisiones", n. 214). Suggested: A, list them.
  2. Depth: A every level indented; B every level, the indent stopping at the sixth; C the broad outline stopping at the sixth level, the rest only inside the lectures. Shown on the chain down to voice, 13 levels. Suggested: B.
  3. The intellective part: A under n. 309, the third of four treatises (as now); B under n. 565, the third part of the section that opens Book III. Suggested: A.
  4. The count in every heading over a numbered list ("Ten objections to Empedocles …"). Suggested: B, the count. Only the three shown have their count wording drafted.

  After his rulings: apply them, run a cross-family (Grok) read of every heading against its Latin, then the reader.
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
