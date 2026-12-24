# Putting the repairs and the new Bekker numbers on main

Rehearsed 2026-12-24 on `claude/bekker-rehearsal`, from main at d0f86473. That branch is a trial: do not merge it. Make a fresh branch from main and follow the steps.
The tools in this folder do the work; copy them from the rehearsal branch first (step 0). Times are for a machine with 4 cores and 15 GB.

**Result (second run, with the final audits).** Four repairs and the numbers of 49 translations, Freese and Rackham among them. 29,998 numbers, every one on its
proposed word: none missing, doubled or out of order. 19,055 move and 160 are new. The full build has 7,561 pages and 0 broken links; all suites, the leak check and the other data gates pass.

On Plants is only a fair guess: Forster's English often leaves this Greek. Its 266 numbers are the least sure.

## Before starting

- John's answers: the VI.2 change (step 7), and the rulings on R3-R6 (step 5). Neither blocks the rest.
- `DIOGENES_DATA` set to the folder with the two pinned inputs (`RESTORE.md`, "From source"), Node 22, `uv sync` in `pipeline/`, `npm ci` in `app/` and `shared/`.
- `mkdir -p /private/tmp` on Linux, or three tests in `shared` fail there. They fail on main too.
- One full build at a time. Three at once ran out of memory, and two at once fail the timing tests in `shared`.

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

**2. English faults.** `git merge --no-ff origin/claude/english-text-faults` (fb075cc3, 590 mends). No conflict. Then
`uv run --project pipeline python docs/english-sweep/text-faults/level.py --check` must say "in place" for every file that exists. The Problems have none.
Some numbers move here that nobody proposed; see "If the repairs go live first".

**3. Rhetoric II and III.** `git merge --no-ff origin/claude/rhetoric-book-starts` (85eb26f3). Conflict in `pipeline/data/level/Rhet/book-02.json` and `book-03.json`. Take that branch's two files, then move Roberts's words once:

```
git checkout --theirs pipeline/data/level/Rhet/book-02.json pipeline/data/level/Rhet/book-03.json
uv run --project pipeline python docs/english-sweep/text-faults/level.py
git add pipeline/data/level/Rhet && git commit
```

Never take the other side: its places are counted from the old book starts.

**4. Moved lines.** `git merge --no-ff origin/claude/ross-moved-lines` (e4124e05). Two conflicts:
- the imports of `preflight.py`: keep both lines (`refs` with `runs_back`, and `sigma`);
- `pipeline/data/level/Pol/book-05.json`: as in step 3, take that branch's file (`--theirs`), then run `level.py` once. It moves 507 of Ellis's words and 319 of Jowett's.

Then, after the checks of this step, carry the level columns along. This branch opens Rackham's Ethics V and VIII some 26 words earlier, but leaves 265 of his level-column words where they were:

```
uv run --project pipeline python docs/bekker-rehearsal/level_check.py build/dist ../dist-main --write       # commit the two files; "0 that stood right before do not now"
```

Gloss maps need nothing in any step. The build makes the indexes itself. The word-hover files are not moved by steps 2 and 3; the site does not read them.

**5. The numbers.** Step 2 must be in: the Problems' file quotes the mended English and stops a build on the old text. The whole-phrase mend the Problems need is in step 4 now (c4cba3a2); nothing to add.

```
# files.yaml: set `commits` to the heads John approves
uv run --project pipeline python docs/bekker-rehearsal/apply.py --check            # 20 s; must end with no FAULT
uv run --project pipeline python docs/bekker-rehearsal/apply.py                    # or with --rulings FILE, below
docs/bekker-rehearsal/try-text.sh                                                  # 1 min; stops on what the build would stop on
```

`apply.py` writes `sources/*/anchors.yaml` and the manifests (`anchors`, `anchor_cuts: true`, `moved_lines`). It sets again the phrases that quote mended words (77 at these commits), on the same word, and stops if it can't tell the place.
Commit. If a branch moves later, change its commit in `files.yaml` and run it again: it always starts from the audits' files.

**6. The tests and the level columns.** 16 tests quote the old places, and `KNOWN_BACK` in `preflight.py` excuses 18 columns that are now in order. Take them from the rehearsal branch, and commit:

```
git checkout origin/claude/bekker-rehearsal -- pipeline/aristotle_pipeline/preflight.py pipeline/tests/test_chapter_side_breaks.py pipeline/tests/test_overlay_anchor_cuts.py \
  pipeline/tests/test_moved_lines.py pipeline/tests/test_mm_stock_clean.py pipeline/tests/test_rhet_book_starts.py pipeline/tests/test_lin_joachim_clean.py \
  pipeline/tests/test_plant_forster_clean.py pipeline/tests/test_rhetal_forster_clean.py pipeline/tests/test_spir_dobson_clean.py shared/__tests__/s1-round3-real.test.ts
```

Build, then `level_check.py build/dist ../dist-4 --write` (`dist-4` is step 4's), and commit. Where a column now breaks elsewhere, 318 words of the level columns slip in Ethics III and VI, GC II and Metaphysics V.
A ruling moves breaks too, so run it again after one. Rebuild, then the checks, and these three:

```
uv run --project pipeline python docs/bekker-rehearsal/landed.py ../dist-main build/dist --out docs/bekker-rehearsal/unproposed.tsv     # 30 s; "0 faults"
python3 -m http.server 4401 -d app/dist &   NODE_PATH=$(npm root -g) node docs/bekker-rehearsal/pages.mjs http://127.0.0.1:4401 /tmp/pages --shots                             # 1 min; needs Playwright; "0 with faults"
node scripts/make-bundle.mjs --out=/tmp/bundle.tar.gz                                                                                   # 1 min; the leak check and the four other data gates
```

**7. Optional: Ethics VI.2 opens at 1139a17.** Only if John says yes. One commit:

```
git checkout origin/claude/bekker-audit-ethics -- docs/english-sweep/en-vi2-start
git apply docs/bekker-rehearsal/vi2.patch             # not proposal.patch, which no longer applies after step 4
uv run --project pipeline python docs/bekker-rehearsal/apply.py --vi2 --only ross,ostwald,en-peters,en-rackham
npm run build:public; uv run --project pipeline python docs/bekker-rehearsal/level_check.py build/dist ../dist-6 --write; npm run build:public
```

`level_check.py` takes the place of the proposal's own `shift-level.py`, which counts from main's text. Add `--rulings FILE` to the `apply.py` line if step 5 had it. All 1,327 numbers then land in each of the four. Without this step the numbers at 1139a1-15 disappear in Ross, Ostwald and Peters (twelve), and are estimates in Rackham; today all stand in the wrong place.

**8. Pull request, review, deploy**, on John's word, by `docs/cloudflare.md`. About 3,050 data files change, so the upload is three batches of Cloudflare's limit, some 15 minutes. In that time readers of the old app get new data.

## John's rulings on R3-R6

The audits kept two words on 1,592 numbers: the rule's and the readers' (`both-words.tsv`; 899 have the readers' in the file, 688 the rule's). Write his answers in a file and pass it to `apply.py --rulings`:

```
default: audit                       # audit = as the audits' files have it; rule; readers
rules:   { R3: rule, R5: readers }
works:   { Phys: { R3: readers }, pol-ellis: { R4: rule } }                  # a work or one translation
numbers: { "Meta 1015b1": readers, "pol-jowett 1260a15": { at: "the words he tapped" } }
```

The narrower ruling wins. His own taps are never moved. A word that would cross a neighbour's number is not taken, and is listed as KEPT.
Tested both ways (`test/`): everything to the rule's word switches 905 and keeps 3 (Politics 1315a1, Prior Analytics 47a1, Posterior 79a1); everything to the readers' switches 693 and keeps none. Every audited work was built both ways, and all 29,996 numbers of that build landed both times.
Five recorded numbers don't say which word is the rule's (marked `?`): Physics 196b30, Parts of Animals 679a35, Meteorology 389a10, Freese 1356a35 and 1419b30. No ruling moves them; name them under `numbers`.

## If the repairs go live first

`worse.py ../dist-main ../dist-<step> ../dist-6` lists every number more than two words further from its settled place than today.

| Live after | Worse than today | Better | Worst places |
|---|---|---|---|
| Step 2 alone | 13 | 20 | Posterior 83b5 (2 to 37 words off); 11 of Peters's estimates in Ethics V and IX (up to 27 more); Parts of Animals 683b1 (by 2) |
| Steps 1-4 | 77 | 171 | the 13; Jowett's Politics 1311b40, 1313a40, 1313b40, 1340b40 (up to 58 words off); 41 of Ellis's estimates in V, VI and VIII; 17 of Roberts's in Rhetoric II; De caelo 313a16 lost, 313b1 (24 off) |

So step 2 can go live by itself at little cost. Step 4 should not go live without step 5.
Metaphysics 1012a35 and Topics 154a1 were thought to get worse; they get better (136 to 13 and 27 to 1 words off). GC 316b1 stays 35 off.

## What changes that nobody proposed

`unproposed.tsv` has all 51, against main, with step 7 in. Without it 12 more are gone (first row):

| | Numbers | Why |
|---|---|---|
| Gone | Ethics 1139a1, 5, 10, 15 in Ross, Ostwald and Peters | wait for step 7 (in Rackham they stay, as estimates) |
| Gone | Ellis 1311b10, 15, 20, 1335b25; Rhetoric 1377b15, 1403b5 (both translations) | no English, or no Greek line |
| Gone | GA 752a9; HA 595b4, 596b19; Problems 880b14, 889b9, 931a34, 953a9; Marvellous Things 832b29, 832b31 | a chapter's opening mark that shares its word with the next number |
| New | Rackham, 7 book openings; Freese 1377b16, 1403b6; one in On the Universe | book and chapter openings, from step 4 |
| Moved | Butcher's Poetics, 6, and the rest | estimates, which follow the text and their neighbours |

## Pages, weight, speed

- 16 places, all views, 390 and 1280 px, 108 page views: no number printed over another in the whole book, no sideways scroll, no errors. Main has faults on 49 of 100 of the same, nearly all overprinted numbers.
- Weight is the same: book pages about 33.2 MB gzipped, the data 466.5 MB.
- Not slower: at four times slowdown Ethics VI is ready in 1,044 ms, against 1,224 on main in the same run (the difference is within what single runs vary by).

**Level columns** (`docs/level-columns/tools/trace.mjs`, five books, main against the new numbers, its code unchanged):

| | Desktop, today | new | Phone, today | new |
|---|---|---|---|---|
| Pairs it gives up on (over a line off), of about 920 | 38 | 7 | 108 | 66 |
| Politics I; Ethics I; Metaphysics VII; Physics VI; Categories | 9; 1; 10; 3; 15 | 3; 0; 0; 1; 3 | 21; 9; 25; 15; 38 | 19; 7; 8; 7; 25 |
| Mean distance from level, in lines, by book | 0.28-0.52 | 0.21-0.40 | 0.31-0.97 | 0.18-0.49 |
| Greek waits or catches up, px in all | 28,100 | 28,200 | 74,400 | 72,300 |
| Turns back the other way | 4 | 2 | 63 | 43 |

## Undo

- Before the merge to main: `git revert -m 1 <merge commit>` for steps 1-4, last one first; `git revert <commit>` for 5-7. Reverting 5 needs 6 and 7 reverted too.
- After the merge: `git revert -m 1` of the pull request's merge.
- Live: check out the newest `deploy/` tag from before, build it in full, and deploy it. The data is overwritten in place, so this takes as long as going forward.

## Still open

- **The audits' files lack** `cut` on Soph. Ref. 164b20, Physics 242a35 and 242b35, and Politics 1315a2; `files.yaml` adds them, with the Physics' ten missing numbers. It leaves out History of Animals 511b2.
- **Harmless:** some 140 phrases run past their chapter's end, mostly in the Problems; `apply.py` cuts them.
- **Seen on main too, not touched:** 1,297 level-column words of the Isagoge do not stand where their file says.
