# HANDOFF — word-by-word hover alignment

Track: Greek ↔ English word hover for the reader and search pages, and the word-level alignment it needs. The work lives in `docs/mockups/2026-11-18-word-hover/`. **Read `PROCESS.md` there first.** It explains the method, John's rulings, and how the review page works.

## State (2026-11-30)

- The gold has two chapters:
  - **NE I.2 (Rackham)**: done, John's whole chapter.
  - **NE I.3 (Ostwald)**: in progress on the review page https://claude.ai/artifact/B9zXqmvkpRQF6QAnEBMSKE. At the last snapshot (16:22 CST), he had saved 229 token corrections, 9 unit docs (4 joins: περὶ πᾶν at a1, a3.4–6, a3.11+a4.0, and a4.2+a4.3), and 7 Supplied marks. His corrections reached 1095a11, and the chapter ends at a13. Ask him whether he's finished before scoring.
- **Prompt v4 is the best aligner prompt.** On I.2 it gets 117–123 of 159 units exact. The main error left is too many Loose links.
- **The review page is settled.** John likes it. Don't redesign it. Add only what he asks for. Version 3 added a Supplied brush and Join/Split.
- **Analytics baseline (2026-11-30, complete):** the Prior and Posterior Analytics are aligned in every public translation (APr: Jenkinson, Owen; APo: Mure, Bouchier, Owen; 156 columns, chunk ids `APr1-24a` etc.) by both models. With the Organon run, `organon/out/` holds 1,034 validated files: four works, every translation, Opus and Sonnet.
  - Each file's `via` field says how it was made. Subagents did the Categories, De Interpretatione and part of the Prior Analytics. The Batch API did most of the rest (`organon/run_batch.py`, $83 or so of API credit, effort `medium`).
  - **The batch Sonnet files are weaker.** `medium` is Opus 5.5's default but a step below Sonnet 5.5's (`high`). The 209 batch-made Sonnet files (170 APo, 39 APr) agree with Opus on 53–61% of tokens, against 67–77% for subagent-made Sonnet, and link fewer units. 16 batch Sonnet requests also stopped partway and were redone by subagents. Batch Opus matches subagent Opus. To even out the Sonnet set, redo the 209 files whose `via` starts with `batch` and whose model is sonnet, with subagents or with the batch at effort `high`.
  - `organon/WORKER.md` is the brief for a subagent worker.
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
