# HANDOFF — word-by-word hover alignment

Track: Greek ↔ English word hover for the reader and search pages, and the word-level alignment it needs. The work lives in `docs/mockups/2026-11-18-word-hover/`. **Read `PROCESS.md` there first.** It explains the method, John's rulings, and how the review page works.

## State (2026-11-30)

- The gold has two chapters:
  - **NE I.2 (Rackham)**: done, John's whole chapter.
  - **NE I.3 (Ostwald)**: in progress on the review page https://claude.ai/artifact/B9zXqmvkpRQF6QAnEBMSKE. At the last snapshot (16:22 CST), he had saved 229 token corrections, 9 unit docs (4 joins: περὶ πᾶν at a1, a3.4–6, a3.11+a4.0, and a4.2+a4.3), and 7 Supplied marks. His corrections reached 1095a11, and the chapter ends at a13. Ask him whether he's finished before scoring.
- **Prompt v4 is the best aligner prompt.** On I.2 it gets 117–123 of 159 units exact. The main error left is too many Loose links.
- **The review page is settled.** John likes it. Don't redesign it. Add only what he asks for. Version 3 added a Supplied brush and Join/Split.
- **Analytics baseline (2026-11-30, complete):** the Prior and Posterior Analytics are aligned in every public translation (APr: Jenkinson, Owen; APo: Mure, Bouchier, Owen; 156 columns, chunk ids `APr1-24a` etc.) by both models. With the Organon run, `organon/out/` holds 1,034 validated files: four works, every translation, Opus and Sonnet.
  - Each file's `via` field says how it was made. Every Sonnet file is now subagent-made. 335 Opus files came from the Batch API (`organon/run_batch.py`, $83 or so of API credit, effort `medium`); batch Opus matches subagent Opus.
  - **Batch Sonnet was weaker, and has been redone.** `medium` is Opus 5.5's default but a step below Sonnet 5.5's (`high`). The 209 batch-made Sonnet files (170 APo, 39 APr) were redone by Sonnet subagents on 2026-11-30. The old files are kept in `organon/out-batch-sonnet-medium/` for comparison; `organon/compare_redo.py` scores both against Opus. Exact agreement with Opus rose from 47% to 65% (APo Bouchier), 47% to 63% (Mure), 64% to 76% (APo Owen), 55% to 74% (Jenkinson) and 66% to 78% (APr Owen). The share of Greek tokens with no English fell back to Opus's level (Bouchier: 27% old, 15% redo, 16% Opus). `run_batch.py` now uses each model's own default effort.
  - Agreement over the whole Organon set is in `organon/agree.json`: APr Jenkinson 75%, APr Owen 78%; APo Mure 63%, Bouchier 65%, Owen 76%.
  - `organon/WORKER.md` is the brief for a subagent worker. Many workers wrote a small script that gives every Greek token they left out a unit with no English, so a forgotten token passes the validator. The empty-token shares above match Opus, so this did not happen much.
- **Nothing is deployed**, and no site code has changed. This is all a mock-up and benchmark folder.
- **Organon baseline (2026-11-30):** every Bekker column of the Categories and De Interpretatione is aligned, in Edghill, Taylor and Owen, by both Opus and Sonnet, with prompt v4. That makes 288 validated files in `docs/mockups/2026-11-18-word-hover/organon/out/`. PROCESS.md, "Organon baseline", has the method. No ruling of John's checks it yet.
  - Opus and Sonnet agree exactly (same unit, same Literal and Loose words) on 67% of Greek tokens in Cat Edghill, 77% in Taylor and 78% in Owen. In Int the figures are 63%, 76% and 78% (`organon/agree.json`). Edghill, the freest of the three, splits the models most.

## Next

1. **When John says I.3 is done:**
   - Snapshot `corrections` and `units` into `test-i3/john-db/` (ArtifactData `list` with `out_dir`).
   - Write an I.3 scorer modelled on `test-i3/score2.py`:
     - Merge joined units.
     - Count Supplied as Loose, and also report it on its own.
     - Treat τε … καί (b26.3 + b27.0) as one unit.
   - Score Opus, Codex, and Sonnet v4 against his reading.
   - Score the recall of his changes for list A (75 units), list B (92), and A ∪ B (125), from `triage_i3.py`. The answer decides how much of a new chapter he must check.
2. **Draft prompt v5** from his I.3 patterns, then test it on I.2 and I.3. Running it is a priced run, so it needs his yes.
   - Give Supplied its own label.
   - Add τε … καί and preposition + object as units.
   - Add rule 11: the meaning-bearing word stays Literal across a change of part of speech, and the frame around it is Loose or Supplied.
   - Check whether splitting out Supplied raises Loose precision.
3. **Open questions for John:**
   - Supplied adjectives ("all desire", "practical importance", "one ultimate").
   - Whether "political" in ταύτην → "the political science" is Supplied.
   - Whether an article with no noun of its own (τὰ τῶν ἄλλων, τὸ τῆς πόλεως) is a unit.
   - Coordinated words under one article (τῶν ἐπιστημῶν ἢ δυνάμεων).
4. **Organon baseline, next steps:**
   - Copy the cuts to `~/Developer/word-hover-cuts/organon/`. They were made in a cloud session and are not in git. To remake them, fetch `Cat/book-01.json` and `Int/book-01.json` from aristotle-data.johnhboyer.com into `cuts-src/`, run `cd organon && python3 -I prep.py ../cuts-src`, and check that `cuts/index.json` matches `organon/cut-index.json`. If a hash differs, the live text changed and the outputs no longer line up.
   - Build a review page for a column or two from `organon/out/` with the existing template, if John wants to look.
   - Ask John whether to fix Taylor's Cat 14a text, which has an Archytas note inline.
   - Slips the workers found in the Analytics English. John ruled on them on the review page https://claude.ai/artifact/9GutuG6Quja5p5WN98pTsG (rulings in its `rulings` collection), and each was checked against the page images (2026-11-30):
     - Fixed, as site errors: APr 65b Owen "commensurate" → "incommensurate" (the "incom-" was lost at a page break); APr 69a Jenkinson "Ac" → "AC". Both are in `sources/english-corrections.json`.
     - In the print itself, so the site follows it: Bouchier "he" for "be" (APo 80b), "all B be C" and "C be acknowledged to be A" (APo 87a); Owen "then" for "than" (APo 87a), "triangle" for τριάδι (APo 96b). John marked these "fix" before he knew they were printed, then deferred the question; it is listed under Open in `HANDOFF-ENGLISH.md`.
     - Edition differences, not slips: at APr 62b21 Bekker and Waitz print τὸ Γ τινὶ τῷ Β, which Owen and Jenkinson translate; the site's Greek (Ross, OCT 1964) has the manuscripts' παντὶ. At APr 69a28 Bekker and Waitz print τὴν ΑΓ ἐπιστήμην, which Owen translates; the site has ΑΒ. Jenkinson's "a new term" there is his own rendering; leave it.
5. **Later:**
   - The route to corpus scale: a priced LLM Batch (Opus ≈ $0.00024 a Greek word, ~$135 for primary translations only) or an embedding aligner.
   - Phone portrait.
   - Use on the search page.

## Decided, and why

- **Ostwald over Rackham for the gold.** John finds Rackham "too loose", and all three models agree Ostwald is more literal.
- **The literal crib (prompt v3) was dropped.** It didn't help. Models miss John's conventions, not the meaning of words.
- **John's review starts from Opus v4's reading.** He asked for that. He checks every word, so units he leaves alone count as accepted.
- **Supplied is scored as Loose** for any comparison with earlier rulings. Before 2026-11-19, he put supplied words under Loose.

## Failed or watch out

- **Don't republish a review page mid-review without a snapshot.** The database survives a republish, but a page bug could write bad rows.
- **Model runs cost money.** Each priced run needs John's yes. The env `ANTHROPIC_API_KEY` is invalid, so use `env -u ANTHROPIC_API_KEY`. Haiku hit max_tokens on v2 and is out of the benchmark.
- **The repo is public.** Built pages and plain copies of corpus text are gitignored. The chapter cuts can't safely be re-cut, so they live in `~/Developer/word-hover-cuts/`.
- **Greek stops are U+0387 and U+037E.** Escape them in any regex.
- **A token's `o` offset includes a leading bracket.** Find a word by text search from `o`.
- **Parallel subagents share one scratchpad.** In the Organon run, a placeholder folder name ("C-M") was taken literally, and workers overwrote each other's helper files. The validator caught every bad file, but give each worker a full, distinct folder path.
- **Greek lines can have sub-lines** (Cat 2b6, 2b6a, 2b6b). Put the sub-letter in any token id, or ids repeat.

## Where things are

- **On main**, since PR #220 (2026-11-19).
- **The chapter cuts every saved alignment counts against are off git**, in `~/Developer/word-hover-cuts/` (John's call: the repo is public). Copy them back before rebuilding or scoring (`PROCESS.md`, Rebuild). Never re-cut an existing chapter from the live site.
- **Pages, all private artifacts:**
  - I.3 review: https://claude.ai/artifact/B9zXqmvkpRQF6QAnEBMSKE
  - Ostwald I.2 review: https://claude.ai/artifact/Km7zXfNjveQRR5cmgQtbna
  - I.2 comparison: https://claude.ai/artifact/QaoGxFUD8f1wWC83vKyJWt
  - I.3 comparison: https://claude.ai/artifact/HTpRa9VWNBW1EhNJrrEXKe
  - I.2 Correct mode (Rackham): https://claude.ai/artifact/TD3Qdm1bUNWyFKgEQ8vZQX
  - I.1 mock-up: https://claude.ai/artifact/PJWvpwrUwkPu8NBQHM69Xm
