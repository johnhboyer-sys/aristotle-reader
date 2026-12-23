# Handoff: the commentary layer

*Rewritten 2026-12-22. The build session can start from this file and the plan it names.*

John wants to read a commentary on Aristotle as a book: one commentator, with Aristotle's lines in view. The order of work: finish the mock-ups, John rules on them, then a fresh session builds. Within the build: each commentary as a book first, then comparison, then commentary beside the Greek in the main reader.

## Where it stands

- **The book view, D, is finished as a mock-up**, and every design question on it is ruled but one, how the contents fold ("Waiting on John"). Nothing of it is in `app/`, `shared/` or `pipeline/` (one exception, below).
- **The build plan is `docs/commentary-build-plan.md`.** Before anyone builds, a model of another family has to review it (step 0): Grok, or Codex if Grok cannot be reached (John, 2026-12-23, "Grok or codex."). That has not been done. The cloud session can reach neither, so the owner runs it: the prompt to paste is `docs/commentary-plan-review/PROMPT.txt`. It names a fixed commit; if the plan changes before the review is run, change the commit in it.
- Branch `claude/determined-darwin-ldae53`, taken from `claude/charming-pasteur-j0kmh9` (150f1409). Not merged with `main`. No pull request.

| To look at | |
|---|---|
| D, as of today | https://claude.ai/artifact/8J6rg43dJ357NyPf8Vptha |
| All seven rulings on one page (older; each now has its own, below) | https://claude.ai/artifact/7c8ch1Hrht3xqw1h8ktZdm (source `r11/rulings/`) |
| D as John last commented on it (version 48) | https://claude.ai/artifact/83BZEsmwNjTWv5uDPYdMg3; threads at https://claude.ai/code/artifact/38fdf6a3-89ca-427d-9c2f-b9a143cde4f8. Do not publish over it unless he says so |

**Other sessions.** Two were at work on 2026-12-22. One prepares the texts, on `claude/nice-cerf-75dwsl`: a script for any lecture of Aquinas (`tools/aquinas_lecture.py`), its checks, and a placement file for each lecture in `sources/aquinas-da/placement/`. The other draws the views around D (by chapter, the whole division, comparison, depth, neighbouring lectures), on `claude/blissful-curie-p286lm`, in `docs/mockups/2026-12-22-commentary-views/`. They own `sources/`, new data files, `r11/B` and the new views folder. The plan marks what depends on each.

## Start the build

1. Read `docs/commentary-build-plan.md`. Ask John whether the outside review is done, and about the date of release (below).
2. Branch from `main`, and bring in this branch, then the two others as they finish.
3. Begin at step 1, the gate that keeps the feature off the public site. Steps 1 to 7 need neither of the other sessions.

The mock-up is in `docs/mockups/2026-11-30-commentary-compare/`: `r11/D/index.html` is the page, `r11/D/NOTES.md` its design log with the reason for each choice, `data/CHANGES.md` the log of every edit to the texts, `README.md` the rest.

**Checks.** `node accept2.js r11 '^D-|^DATA-'` in that folder. On 2026-12-22: 82 results, all passing. One process takes about ten minutes; the ids can be split over four copies of the folder, for about three (set `A2_REPO` to the repository when running from a copy). Run `node accept.js r11` as well, the older set (about ten minutes): it caught the phone's bar buttons at 42px, which the newer set had missed. On D it passes; its failures are all B's, the same eight as before 12-22, and B's checks in `accept2.js` fail too, by design.

## Waiting on John

Since 2026-12-23 each question has a page of its own (John: "For each, I need a single artifact"). A tap on mine is stored in that page's database at `answer/choice`. The numbers here are the rulings page's; the number of the single page is in brackets.

**Ruled**

- **1. The contents** (2026-12-23, "For 3, a"): all the parts of the open lecture. D's Levels buttons go.
- **Depth in the contents** (2026-12-23): every level indented. "indent works best for rail, not so well for the main reader. There, use formatting to help distinguish levels."
- **2. Levels in the text, on the laptop** (2026-12-23): by typeface, B on the views session's page: bold, then italic, then sans, three levels to each, all flush left, with only the heading's own mark before it and not the whole path. "I went with B but let's have it be elegant. The opening looked like a pileup." The phone keeps the whole path before each heading.
- **2b. Several headings that open on one line** (2026-12-23, "2b. A all the way"): one list, on laptop and phone; the outer headings in one small size, the last one large. Marks in the margin and ranges over the English on a laptop; path and range on a line above each heading on a phone. Drawing, sizes and test: plan §8.
- **6. The way in from the reader** (2026-12-23): the word "Commentary" by the chapter number, opening a drawer to pick a commentator (a small box under the link on a laptop), not one commentary directly. "Yeah but it might need to change once we add more commentators": the list must be able to grow, and he looks at it again then (plan §3).
- **5. The draft English of Aquinas, lect. 1** (2026-12-23, "8: delete"): it goes, and the build never takes it. Done: "For 8, switch in approved trans", so the comparison view, `r11/B`, and rounds 9 and 10 show Foster–Humphries, and the draft is out of the data (last commit with it: 85b4447114). The first mock-up, `docs/aquinas-commentary/mockup/`, had the last full copy; John, by voice, 2026-12-23: "Just delete it." It is out of all three files there and the two pages show the Latin alone (last commit with it: 0d2ccc5149). Question 8 is fully settled. Still to know: `main` has its copy until this branch is merged; the round 1 page of that mock-up is a private artifact of John's (https://claude.ai/artifact/Qp8KzxHwk3caURSD9RN9Bx) and still shows the draft; the question 8 page, its `build.py` and the rulings page quote one sentence of it, and `critiques/r10-critique-20.md` part of one. The English headings of the division and of the lectures in that mock-up are not the draft and stay. Two sentences elsewhere are out of date: the build plan's, that John has not been asked about the older mock-up (the plan is held as it is for the outside review), and the question 8 page's, that no page shows the draft.
- **What comes out first** (page 10, 2026-12-23): "Quietly roll out as we get them up. So aquinas will go first". Aquinas alone, then each Greek commentator when ready, with no notice on the site. What must be done before that is listed in plan §8.
- **3 (page 6). Red** (2026-12-23, "For 6: both black"): headings and lemmata black; red only for line numbers and the place in the contents.
- **4 (page 7). The lecture's heading** (2026-12-23, "For 7, make it like BOOK I"; "Lecture 1"): "LECTURE 1", large black capitals.
- **7 (page 9). Lect. 1's headings** (2026-12-23, tapped B): the later division, `division/berquist/`.
- **4b. The contents** (2026-12-23, tapped A): two tabs at the top, By lectures and By division, both by Aristotle's book and chapter; it opens on By lectures. As drawn: https://claude.ai/artifact/Si1DXnMGNZdfbqfCAkkoT5
- **The link while Aquinas is alone** (2026-12-23, "straight to aquinas until more are added"): straight to him; the drawer once there are two (plan §3).
- **Aristotle's English in the strip** (2026-12-23, "Smith"): Smith (1931).
- **Commentaries that another author finished** (question 15, 2026-12-23, by voice; not the De anima, which is Aquinas's throughout). **Not in the build plan yet**: it goes in after the outside review. In the contents:
  - The chief mark is on the commentary text: a lecture by the other author is marked as his. "the main highlight is going to be, is the commentary text by the other author or not".
  - His divisions may stand in the same list, marked as his: "the divisions made by that author can be in the rail, but highlighted as such."
  - A part that Aquinas announces but never reached is shown as Aquinas's, with no mark: "That's part of Aquinas' division, and we just show that as Aquinas' division."
  - Naming the author in the mark, where he is known, is the coordinating session's reading and not John's words. How the mark looks is not drawn.
  - The data it needs: who wrote each lecture, and who made each part. The first is there: the other authors' Latin is in files of its own, `sources/aquinas-latin/continuations/` (GC, Int, Cael, Mete, Pol), each paragraph with an `author`. The second is not: the divisions have no such field, and the other authors' divisions are not drafted. Where Aquinas stops: `sources/aquinas-latin/README.md`. In the Meteora one "from here on" is not enough: II, lect. 10 is begun by Aquinas and ended by the other author, who also wrote 11 and 12; 13 to 15 are Aquinas's; from 16 on it is the other author again. So the mark must also work inside a lecture. Peter of Auvergne on the De caelo is only in eight long blocks, one a chapter, with no lectures or paragraphs.

D itself still shows the state before these rulings; the build follows the plan, §8.

**Open**

- **The date of release**, to confirm with John before anything goes live. Smith's US copyright may run to the end of 2026; I advise 1 January 2027 or later. John was told and did not comment.

- **Folding the contents** (wanted, John, 2026-12-23, by voice; the starting state is open): "Maybe have certain ability to collapse and expand divisio headings", because in full "it can get a little too overwhelming". The page to answer: https://claude.ai/artifact/T5HHvd3pdegjzkvjzC6p7C (answer at `answer/choice`, A or B). It bears on ruling 1: every part stays in the list, and the question is only whether the deeper ones start closed. **It is not in the build plan yet**; the plan is frozen until the outside review is back, and then this goes into §8 and step 5.
  - The same in A and B: an arrow at the right of each part that has parts; one control under the lecture's title, "Show all 21 parts" / "Show fewer"; what the reader opens or closes wins, and is remembered. If the reader closes the branch they are in, the heading above it is marked as their place.
  - A, recommended: a list of more than ten parts starts with as many whole levels open as fit in ten, and the branch being read opens by itself. Tried on all 56 lectures: 26 start complete, 30 fold, and none starts with more than twelve lines. The other idea was to close only the parts under a counted argument. In the De anima that would close nothing, since no counted argument there has parts (the case came from Metaphysics IX, lect. 8).
  - B: every part open at the start.
  - Headings in the reading text do not fold.
  - Source: `r11/questions/fold/`; `fold.js` is the whole behaviour, `build.cjs` says how to draw the page again. On a phone it follows page 4b, which has the path before each heading and no indent.

Later: where readers report a mistake in an AI translation.

**To revisit after the build**

- **Seventeen passages of the De anima with no part of their own** (page 12, 2026-12-23, by voice, for now): they stay inside the part before them, with no new headings. "Let's go with A for now ... just put a note in the repo to revisit this later." To be asked again once the Aquinas pages are built and John has read through them. The list, and what to settle then: `sources/aquinas-da/division/berquist/REVISIT-seventeen-passages.md`, branch `claude/nice-cerf-75dwsl`, commit ec55cd7db9.

With the books in hand: Foster–Humphries n. 5, "about things"; the web copy's slips in lect. 1, n. 4, 7, 11–15; Simplicius CAG XI p. 14, πρὸς πρὸς ὀρεκτόν; Rowan against the 1961 print (other track).

His threads still open on the older artifact, for him to close: bc1f633d (settled by quotation option G), 9322ac92 (by the pinned head), e96cecae (done), 00a926ef and 7e2efd77 (about B).

## Rulings on D. Do not reopen

**Reading**
- One commentator at a time, Greek or Latin beside English. The three columns of the comparison were "distracting"; the comparison can wait.
- Quotations, option G: a quiet hairline under quoted words in both columns; the short tag (b10, not 402b10) for a line inside the note's own stretch; the tag close to its words, with a tap area of 44px.
- Mark only references that are named or quoted, with the passage found. De anima is marked when quoted from beyond the note's own lemma.
- No yellow in Aristotle's strip: black for the lines discussed, grey for those around them.
- The paraphrasers (Themistius, Sophonias) are divided into parts of ours, tied to the lines they paraphrase. A part keeps its true range even out of order.
- Aquinas is read whole, in his numbered paragraphs, and never cut at lemmata. "n. 7" stands beside its heading.
- "Whole passage first": the passage's head stays pinned under the bar with its switch at the right, and reads "Aristotle · De an. 402a1–403a2".

**Contents**
- Aquinas's contents list all 56 lectures with Aristotle's chapters, "Lect. N" at 17px; the open lecture's division sits under it. (Changed by 4b above.)
- On the phone (900px and under) each heading carries its whole path in small grey type, with no indent, and the Bekker range on its own line below. The marks: 1. a. i. (1) (a) (i) 1) a) i).
- Three things kept apart: finding a lecture; the division inside the lecture being read; the full division of the work. The division done "nicely and accurately" is what makes this reader stand out.
- Every commentary must be navigable by Aristotle's book and chapter: "what does Themistius or Aquinas say on De anima III.5", without Bekker numbers. (The views session.)

**Credits and wording**
- The Latin is credited "Marietti, ed. Pirotta (1959)", never Corpus Thomisticum; "Latin:", not "Latin from". The column head gives the source only.
- Translators carry the year of first publication: Smith (1931), Wallace (1882), Foster–Humphries (1951).
- Aquinas's English is Foster–Humphries alone. It is cleared: never registered in the US (`docs/translation-base-texts.md`). No other in-copyright English goes in the repository, which is public.
- The commentators' English is labelled "AI translation (Draft)". Its note: "A draft, translated from the Greek by Claude Opus 5.5 and checked against the Greek by Grok. The published translations are under copyright."
- Plain "Simplicius", no "(?)". "id est", never "idest".
- iPhone SE stays in the layout checks, but "we don't make sitewide changes for a small percentage of phones".

**The division** (from Berquist's of the Posterior Analytics, given by John on 2026-12-04)
- A part exists only where Aquinas says what Aristotle does ("circa hoc n facit", "primo … secundo …"). Both the broad outline and every subdivision in each lecture.
- Every series he counts is listed under its part, as arguments are ("First argument (n. 75)"). The count is not added to every heading.
- Objections are headed as objections. "Solution to", never "Solution of". The possessive: "Plato's opinion".
- _simpliciter_ in italics where the Latin has it, never "simply". Aquinas's own terms, said plainly.
- Lectures are written "Book I, lect. 3–14"; I.2 and III.13 are kept for Aristotle's chapters.
- The intellective part stays where n. 309 puts it.

## What was done on 2026-12-22

- **Checks first, on the page as John left it: all passed.** What he had added on 12-05 had no checks; ten new ones cover it, each seen to fail on a broken copy. Two old checks went stale when the page took the site's typeface and wider passage head, and were corrected.
- **Faults fixed**: in a lecture the bar, title and Compare did not follow the reader; Go to line knew only the open lecture; the phone's contents showed through beside its head; a clipped line number; lect. 16's heading gave b32 for b33; one contrast failure. Details in `NOTES.md`.
- **Matched to the redesigned site**: colours, night mode, typefaces, bar, menus, fields, panels. What still differs, and why, is section 7 of the plan.
- **For the texts session**, slips in the web copy of Foster–Humphries, lect. 16: n. 439 "withsound", "two ‘arts", "the, answer", "considermig"; n. 442 "ofsomething"; n. 443 "it-no air". D shows them as they are.

## The texts

- **Held in D for 402a1–403a2**: Themistius (CAG V.3 1,11–5,30, 21 parts), Philoponus (CAG XV 21,8–44,17, 27 notes), Simplicius (CAG XI 6,18–15,23, 22 notes), Sophonias (CAG XXIII.1 3,11–7,14, 19 parts). All whole. The Greek is from the TLG by way of the Diogenes export (`tools/tlg_notes.py`; the raw TLG stays out of the repository), the English by Opus agents, read against the Greek by Grok. These are every commentary on De anima the TLG holds.
- **Aquinas**: lectures I.1 (n. 1–15) and II.16 (n. 439–450). Lect. 16 has no Greek commentators, Wallace or Moerbeke, so Compare is hidden there.
- **Aquinas whole**: `sources/aquinas-da/`, 874 paragraphs, Latin and Foster–Humphries joined in `aquinas-de-anima.json`. The division of the whole work is `division/berquist/` (660 records, about 90 of them numbered items). Book I John has read ("much better now"); II and III are drafts. After the depth ruling: a read of every heading against its Latin by a model of another family. Pages: division https://claude.ai/artifact/8M9p8EUfBsUcfR5i6SEePe, Finder and sidebar pictures in `docs/mockups/2026-12-04-division-views/`, the lecture rail in `docs/mockups/2026-12-05-lectio-rail/`.
- **For other works**: `sources/greek-commentaries/` (76 commentaries, 5.1M words of Greek), `sources/aquinas-latin/` (Aquinas's eleven other Aristotle commentaries, with their continuators), `sources/moerbeke/`, `sources/aquinas-meta-rowan/`. READMEs in each. Corrections found by comparison are in each `corrections.json`: 57 to the Latin, 209 to Rowan. Held for John in Rowan: a repeated passage (III §§420–421), missing paragraphs (§274's division, §§749–750), and 19 places that follow a later revision than the 1961 print his rights ruling covers. Books VI–XII are unchecked against the print. Report: `docs/aquinas-commentary/aquinas-cc-diff-2026-12-05.md`.
- **The provisional divisions of the eleven other commentaries** are their own track: `HANDOFF-DIVISIONS.md`.
- Raw copies and all other in-copyright English are in `~/Developer/aquinas-private/` on John's laptop. The TLG that downloads is in `~/Documents/CLAUDE CODE ARISTOTLE PROJECT/TLG Files/TLG` (`brctl download` first).

**The one piece of code already in the pipeline**: `pipeline/aristotle_pipeline/commentary.py`, the gates of the older design, with 46 tests, called by nothing. The plan says what changes in it.

## Gotchas

- The site's data refuses Python's urllib (403). Use curl.
- The site's Greek has U+0387 for the raised stop, not U+00B7.
- Some De anima lines repeat. The site now letters them (416b25a–c, 417a30a, 428b20a, 430b20a–b, 434a30a), but 430b20 still occurs twice with no letter. Keep every line.
- D finds words by looking for them. A phrase that is not in the text marks nothing and says nothing.
- `Work.commentaries` in `shared/lib/works.ts` already means something else (Categories → Isagoge).
- The deploy's leak check stops on the name Rackham, and D quotes the Ethics in Rackham's version, which is public domain. See the plan, section 4.
- In the mock-up `/* core */ … /* /core */` must stay the same, byte for byte, in D and B.
- A check that cannot find what it tests must say "examined nothing" and fail. A check that repeats the builder's own rule cannot catch a wrong rule: Grok once confirmed every counted argument, because the brief had the rule wrong. Put the rule itself to John.
- Quote the heredoc ('EOF') when writing a brief that holds backticks.
- Under heavy load the checks time out. Run a failed one alone before believing it.
- Publishing D: `python3 bundle.py r11`, then the six files in `publish/`. John's comments on an artifact wake a session, and the automatic reply sometimes misreads them; correct it in the thread.
