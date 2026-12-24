# Putting the repairs and the new Bekker numbers on main

Rehearsed 2026-12-24 on `claude/bekker-rehearsal`, from main at d0f86473. That branch is a trial: do not merge it. Make a fresh branch from main and follow the steps.
The tools in this folder do the work; copy them from the rehearsal branch first (step 0). Times are for a machine with 4 cores and 15 GB.

**Result.** Four repairs and 27,635 anchor entries in 47 translations went in. Every number stands on its proposed word: none missing, doubled or out of order. 17,016 numbers move and 152 are new.
The full build has 7,561 pages and 0 broken links, and all suites pass, with step 7 and without it. The steps below, run again from a fresh main, gave the rehearsal branch file for file. The Ethics' twelve numbers at 1139a1-15 need the VI.2 change, which is a commit of its own.

## Before starting

- John's answers: the VI.2 change (step 7), and the rulings on R3-R6 (step 5). Neither blocks the rest.
- `DIOGENES_DATA` set to the folder with the two pinned inputs (`RESTORE.md`, "From source"), Node 22, `uv sync` in `pipeline/`, `npm ci` in `app/` and `shared/`.
- `mkdir -p /private/tmp` on Linux, or three tests in `shared` fail there. They fail on main too.
- One full build at a time. Three at once ran out of memory.

**After every step** ("the checks"), about 10 minutes, and keep a copy of `build/dist` under the step's name:

```
npm run build:public                                    # 7.5 min; "broken: 0"
(cd pipeline && uv run --with pytest pytest -q)         # 1 min
npm run test:scripts; (cd app && npm test); (cd shared && npm test && npm run check)     # 1.5 min
cp -a build/dist ../dist-<step>
uv run --project pipeline python docs/bekker-rehearsal/landed.py ../dist-<step before> ../dist-<this step> --compare
```

The last line lists every English number that moved between two builds.

## The steps

**0. The tools.** `git checkout origin/claude/bekker-rehearsal -- docs/bekker-rehearsal`, commit. Build main once and keep its `build/dist` as `../dist-main`.

**1. Sigmas.** `git merge --no-ff origin/claude/greek-final-sigma` (24b3f294). No conflict. No English number moves.

**2. English faults.** `git merge --no-ff origin/claude/english-text-faults` (bf33947c). No conflict from main. Then
`uv run --project pipeline python docs/english-sweep/text-faults/level.py --check` must say "in place" for every file that exists. The Problems have none.
61 numbers moved at caf3901a without anyone proposing it: column starts and estimates, 29 of them Peters's. Step 5 replaces most.

**3. Rhetoric II and III.** `git merge --no-ff origin/claude/rhetoric-book-starts` (31b690f1). Conflict in `pipeline/data/level/Rhet/book-02.json` and `book-03.json`. Take that branch's two files, then move Roberts's words once:

```
git checkout --theirs pipeline/data/level/Rhet/book-02.json pipeline/data/level/Rhet/book-03.json
uv run --project pipeline python docs/english-sweep/text-faults/level.py
git add pipeline/data/level/Rhet && git commit
```

Never take the other side: its places are counted from the old book starts.

**4. Moved lines.** `git merge --no-ff origin/claude/ross-moved-lines` (a9541525). Conflict in the imports of `preflight.py`: keep both lines (`refs` with `runs_back`, and `sigma`). 15 numbers change, all in the moves it declares.

Gloss maps need nothing in any step. The build makes the indexes itself. The word-hover files are not moved by steps 2 and 3; the site does not read them.

**5. The numbers.** Two small code changes first, as one commit: `git checkout origin/claude/bekker-rehearsal -- pipeline/aristotle_pipeline/stage1_archive.py pipeline/tests/test_anchor_shared_column.py`.
Without them nine numbers of the Problems are lost, because a phrase's first four words match in the book before. Check with `git diff --cached` that only `_resolve_anchors` and `_find_phrase` change.

```
# files.yaml: set `commits` to the heads John approves
uv run --project pipeline python docs/bekker-rehearsal/apply.py --check            # 20 s; must end with no FAULT
uv run --project pipeline python docs/bekker-rehearsal/apply.py                    # or with --rulings FILE, below
docs/bekker-rehearsal/try-text.sh                                                  # 1 min; stops on what the build would stop on
```

`apply.py` writes `sources/*/anchors.yaml` and the manifests (`anchors`, `anchor_cuts: true`, `moved_lines`). It sets again the phrases that quote mended words (57 at these commits), on the same word, and stops if it can't tell the place.
Commit. If a branch moves later, change its commit in `files.yaml` and run it again: it always starts from the audits' files.

**6. The tests.** 15 tests quote the old places, and `KNOWN_BACK` in `preflight.py` excuses 18 columns that are now in order. Take them from the rehearsal branch, and commit:

```
git checkout origin/claude/bekker-rehearsal -- pipeline/aristotle_pipeline/preflight.py pipeline/tests/test_chapter_side_breaks.py pipeline/tests/test_overlay_anchor_cuts.py \
  pipeline/tests/test_moved_lines.py pipeline/tests/test_mm_stock_clean.py pipeline/tests/test_rhet_book_starts.py pipeline/tests/test_lin_joachim_clean.py \
  pipeline/tests/test_plant_forster_clean.py pipeline/tests/test_rhetal_forster_clean.py pipeline/tests/test_spir_dobson_clean.py
```

Now the checks, and these three:

```
uv run --project pipeline python docs/bekker-rehearsal/landed.py ../dist-main build/dist --out docs/bekker-rehearsal/unproposed.tsv     # 30 s; "0 faults"
python3 -m http.server 4401 -d app/dist &   NODE_PATH=$(npm root -g) node docs/bekker-rehearsal/pages.mjs http://127.0.0.1:4401 /tmp/pages --shots                             # 1 min; needs Playwright; "0 with faults"
node scripts/make-bundle.mjs --out=/tmp/bundle.tar.gz                                                                                   # 1 min; the leak check and the four other data gates
```

**7. Optional: Ethics VI.2 opens at 1139a17.** Only if John says yes. One commit:

```
git checkout origin/claude/bekker-audit-ethics -- docs/english-sweep/en-vi2-start
git apply docs/english-sweep/en-vi2-start/proposal.patch
uv run --project pipeline python docs/english-sweep/en-vi2-start/shift-level.py       # once
uv run --project pipeline python docs/bekker-rehearsal/apply.py --vi2 --only ross,ostwald,en-peters
```

Add `--rulings FILE` to the last line if step 5 had it. All 1,327 numbers then land in each of the three. Without this step the twelve numbers at 1139a1-15 (four in each translation) disappear from the site; today they stand there in the wrong place.

**8. Pull request, review, deploy**, on John's word, by `docs/cloudflare.md`. About 1,740 data files change, so the upload is two batches of Cloudflare's limit, some 10 minutes. In that time readers of the old app get new data.

## John's rulings on R3-R6

The audits kept two words on 1,470 numbers: the rule's and the readers' (`both-words.tsv`; 818 have the readers' in the file, 647 the rule's). Write his answers in a file and pass it to `apply.py --rulings`:

```
default: audit                       # audit = as the audits' files have it; rule; readers
rules:   { R3: rule, R5: readers }
works:   { Phys: { R3: readers }, pol-ellis: { R4: rule } }                  # a work or one translation
numbers: { "Meta 1015b1": readers, "pol-jowett 1260a15": { at: "the words he tapped" } }
```

The narrower ruling wins. His own taps are never moved. A word that would cross a neighbour's number is not taken, and is listed as KEPT.
Tested both ways (`test/`): everything to the rule's word switches 820 and keeps 3 (Politics 1315a1, Prior Analytics 47a1, Posterior 79a1); everything to the readers' switches 650 and keeps none.
Every audited work was then built both ways. All numbers landed under the readers' word, and all but one under the rule's: Posterior 78b40, thrown off by 79a1 inside an "e.g.". The script now keeps 79a1 where it is.
Two recorded numbers don't say which word is the rule's (marked `?`, with Physics 196b30: Parts of Animals 679a35, Meteorology 389a10). No ruling moves them; name them under `numbers`.

## What changes that nobody proposed

`unproposed.tsv` has all 71, against main, before step 7 (59 after it):

| | Numbers | Why |
|---|---|---|
| Gone | Ethics 1139a1, 5, 10, 15 in three translations | wait for step 7 |
| Gone | Ellis 1311b10, 15, 20, 1335b25; Rhetoric 1377b15, 1403b5 (both translations) | no English, or no Greek line |
| Gone | GA 752a9; HA 595b4, 596b19; Problems 880b14, 889b9, 931a34, 953a9; Marvellous Things 832b29, 832b31 | a chapter's opening mark that shares its word with the next number |
| Moved or new | Freese's Rhetoric, 19 | step 3 |
| Moved | Butcher's Poetics, 6, and 17 others | estimates, which follow the text and their neighbours |

## Pages, weight, speed

- 15 places, all views, 390 and 1280 px, 100 page views: no number printed over another in the whole book, no sideways scroll, no errors. Main has faults on 49 of the same 100, nearly all of them overprinted numbers.
- Weight is the same: book pages 33.17 MB gzipped against 33.24 MB, the data 466.5 MB in both.
- The numbers cost no time. **Step 3 does**: its script for old Rhetoric links loads on every book page and makes the page ready 170 ms later on a processor slowed four times (1,087 to 1,257 ms, Ethics VI; first paint is the same).
  Better mended on that branch before step 3: in `app/src/components/ReaderShell.astro`, load `fetchColumns` and `movedTo` with `import()` inside the `if`, so only a link to a missing line pays for it. Not done here.

## Undo

- Before the merge to main: `git revert -m 1 <merge commit>` for steps 1-4, last one first; `git revert <commit>` for 5-7. Reverting 5 needs 6 and 7 reverted too.
- After the merge: `git revert -m 1` of the pull request's merge.
- Live: check out the newest `deploy/` tag from before, build it in full, and deploy it. The data is overwritten in place, so this takes the same 20 minutes as going forward.

## Still open

- **Problems 915b30 and 915b35 have no place.** The audit had no English for them; step 2 restored the lost sentence. The site estimates both until a reader places them.
- **Marks the audits' files lack**, added in `files.yaml`: `cut` on Meteorology 338b20, Problems 861a1, Marvellous Things 833a1 and Soph. Ref. 164b20. Without them the number is lost or the build stops.
- **Harmless:** 141 phrases run past their chapter's end, mostly in the Problems; `apply.py` cuts them.
- **Freese waits** (`wait: true` in `files.yaml`): his text comes from the Perseus file, and no code reads anchors for that yet. **Rackham's Ethics** is being audited and is not here.
