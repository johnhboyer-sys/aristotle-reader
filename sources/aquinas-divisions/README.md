# Aquinas's division of the text: provisional drafts for the other eleven commentaries (2026-12-05)

The De anima's division is in `../aquinas-da/division/berquist/` and has been ruled on by the owner. These are first drafts of the same for Int, APo, Phys, Cael, GC, Mete, Sens, Mem, Meta, EN and Pol, Aquinas's own text only (the continuators' parts are not divided). Drafted by Opus 5.5 agents, one per work or run of books, from the Latin alone; a sample read by Grok (below).

- `prep.py` → `in/` (not tracked): each work's paragraphs keyed `lib.lectio.n` (Mete `lib.cap.n`; Sens, Mem `tr.l.n`; `pr.N` a prooemium) from `../aquinas-latin/<Work>.json` (Corpus Thomisticum, corrections applied), and a cut of the sentences where a division is likely.
- `BRIEF.md`: the brief every agent had: the owner's rules from the De anima (a part only where Aquinas says what Aristotle does; counted series listed; Berquist's heading style; objections as objections; "Solution to"; the possessive; _simpliciter_), the two levels (`broad` for Berquist's outline across lectures, the rest inside the lectio), and the output shape.
- `check.py`: `python3 -I check.py <Work> <out.json> --books b,b --context ID,ID` (each part's `la` and `ibi` found word for word in its paragraph, order, nesting, every lectio under the broad outline; fails on an empty list).
- `out/<Work>[-N].json` and the script beside each that wrote it: the drafts. Works drafted in several files hang their top parts on nodes of the first file (named in each brief, e.g. `E1:2.2.2.1`).
- `anchor.py`: adds `from`, a Bekker reference, by finding each part's `ibi` cue in Moerbeke's Latin (`../moerbeke/<Work>.json`) and taking that block's reference (the block's start, so approximate); a part without a found cue takes its first child's or its parent's (`from_how`). The Posterior Analytics cues are often not found: Aquinas quotes a Latin version other than the one aquinas.cc prints.
- `grok/`: a second reading by Grok of 275 sampled parts (README there): 86% passed; 34 headings changed, through `grok/fixes.json`.
- `assemble.py` → `<Work>.json`, one tree per work: the files joined, root heading, the fixes, Bekker references, then `check.py` on the whole. `page.py` + `page-template.html` → `page/` (not tracked), the review page https://claude.ai/artifact/5KLBDqELVpNqF6ex3VAZy9.

- `review/`: Fable's review of every part, 432 findings for the owner to rule on (README there).
- `fixes/`: how the owner's rulings reach the outlines. The drafts in `out/` are never changed; `assemble.py` applies the rulings after joining, and writes nothing if any is refused.
  - `applied.json`: the rulings taken, each with who ruled, when, and where. Empty means the drafts as they are. Only the owner's rulings go in.
  - `findings.json`: the 432 findings, each read against its Latin, with a verdict (`right`, `doubtful`, `wrong`, or settled by a `question`), the reason, and the exact steps.
  - `questions.json`: the exact steps of each answer to the five general questions. `questions-shown.json`: their Latin, the names of the choices, and the recommendations.
  - `structure.py`: the steps (set, add, move, drop) and what it refuses. `test_structure.py` tests it, and tries every answer with every finding.
  - `headings/`: new headings for the kind John rejects, drafts only (`headings/BRIEF.md`). `merge.py` joins the two readings and later decisions (`mine.json`) into `headings.json` (set B, passed over); `ready.py` makes them applicable (`ready.json`); `page.py` builds the page John rules on.
    - **John's ruling on their manner, 2026-12-23** (typed in the coordinating session, checked in its transcript): "C seems best". He had been shown Physics V.1 (lectio 5.2) with three sets: A the headings as they stand, B the new drafts in `headings.json`, and C a shorter set. His choice of manner is these three of C: "How change is divided", "The three kinds of change", and "Which kinds of change are motion". He has approved the manner, and no other wording. `headings/short/` redoes all 1,128 so (`BRIEF.md` there), none applied; `headings.json` keeps B.
    - `headings/short/`: `out-*` the drafts, `check-*` the second reading, `mine.json` later decisions, `merge.py` → `headings.json` (old, B, and the short one; `ready.py` and `page.py` read this), `outside/` a check by Grok or Codex to be run on John's computer (`run.sh`), `others.txt` headings outside the 1,128 with the same fault, `sample.json` twenty taken at random.
  - `question_pages.py` + `question-template.html` → `page/q1/` … `page/q5/` (not tracked): one page for each question. The outlines on them are read from the tree each answer produces. The links are in `HANDOFF-DIVISIONS.md`.
  - `review_page.py` + `review-template.html` → `page/review/` (not tracked), the page of 375 finding cards https://claude.ai/artifact/XCPQpnreyv1RqKtjhrRfTL.
  - `take.py`: turns what those pages saved into entries of `applied.json`.
- `rulings.html`: the first questions page, kept for its outlines. It no longer saves; a page for each question took its place. Two of its drawings (questions 3 and 4) do not match what the answers do.

Not yet read by the owner.

## Whose lecture, and whose division

John's rule (question 2, 2026-12-23): a part Aquinas announces is shown as his, plain, even where he never reached it. The mark goes on the lectures another author wrote, and on the divisions that author makes.

- `lectures.json` (made by `lectures.py`): every lecture of each work with its `authors`. Meteora II, 10 has two. The De caelo continuation goes by Aristotle's chapters (`3.ch4`).
- Each part in `<Work>.json` has `by`, whose division it is. All are `Thomas Aquinas` now; no division by another hand is in these files.
- A part he announced and did not reach has `unreached: true` and no `first`. `lecture` is the key in `lectures.json` of the lecture where another author takes it up (`4` means Book IV as a whole), or null if nobody did.
