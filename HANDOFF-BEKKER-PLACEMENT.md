# Handoff: where English Bekker numbers sit, 2026-12-08

**Goal:** every English Bekker tick on the site sits where a reader citing that line would want it. John: "They matter
for citation" (ruled 12-07 06:42, issue 5 in `docs/level-columns/ISSUES-2026-12-07.md`). It is a data fix across the
corpus, not a Level-columns workaround. The sister track (the scrolling line lock) is in `HANDOFF-LEVEL-COLUMNS.md`
in this folder.

## Rules John has ruled

1. **The tick goes where the Greek line STARTS in the English** (12-07, "It is"). That holds even when most of the
   line's content falls in the next sentence. The old "bulk of the line" rule (2026-07-31) was "for rough
   interpolation": a guess made without word-level data. Memory: `bekker-tick-pegs-to-line-bulk`.
2. **Reordered clauses are flagged for John, not moved.**
3. **Spillover:** when a line opens with words that finish the previous line's clause, John skips them, and the tick
   goes where this line's own clause starts.
4. **Column starts:** the column's number goes on the column's first line, not at the next sentence break (issue 2).
5. **First line of every chapter shows its number** in Greek and English. That is display, and it is built in the
   level-space diff.
6. John, 12-08: Taylor (his own hand placements) "might not be best to base rules for all placement", and "logic works
   might differ from nat Phil and ethical etc". So the rules must be set from several translations and genres. That
   is what round 3 is for.

## Evidence so far

- **Round 1** (https://claude.ai/artifact/Aeem3w3ghHWBrSk2iDgZSU, collection `taylor`, `docs/level-columns/taylor-page/`):
  20 Taylor lines. John's own placement won 14, the bulk-link method 2, and Neither 4. This is what overturned the
  bulk rule.
- **Round 2** (https://claude.ai/artifact/T7s6Z4nLM26mUWXm85qPsy, collection `taylor2`, `taylor-page-2/`): the
  line-start method scored 19/20.
- **In-sample on the 40 Taylor cases:** 29 within 2 words (`audit/linestart/ls.py`), 30 with the spillover refinement
  (`audit/linestart2/ls2.py`). It agrees with all of John's Taylor hand ticks 69.6% of the time.
- **Controls against other translations:** SE/Pickard 86%, Fyfe 90%, Top/Pickard 74%.
- **Round 3, in progress** (https://claude.ai/artifact/JzhkzJXSwSL8WUpZumETPr, slug
  `91b9ded0-dbec-4506-afd1-47c4f8a9989d`, collection `round3`, folder `docs/level-columns/taylor-page-3/`):
  - 86 cases across many translations. Types: plain 14, spill 14, reorder 14, colstart 14, sparse 12, and check 18.
    Genres: logic 31, ethics 28 (18 of them NE Ross/Ostwald), natural philosophy 12, poetics 9, metaphysics 3, and
    politics 3.
  - The "check" cases show one marker, the current tick. They cover the gloss-aligned works (natural philosophy,
    Metaphysics, and Politics). **A there means the current tick is right.**
  - The other cases show two markers, A and B. `answer-key.json` says which letter is the method (`method`), what the
    other is (`other`, e.g. "current tick"), its flags, and the method's word (`refined_word`).
  - **As of 12-08 17:10, 36 are ruled and 50 are left.** John asked that ruled cards be recorded and taken off the
    page:
    - 34 are saved in `taylor-page-3/rulings-2026-12-08a.json` (joined with their answer-key entries) and were
      removed from the page.
    - 2 more (EN-1102b1, PA-643b30) came in after that. They are in `rulings-2026-12-08b.json` and still show on the
      page.
    - Backups of earlier page states: `index.v1–v4.html`.
  - A ruling is `{choice: A|B|both|neither, word, text, at}`. For `neither`, `word` is the index of the English word
    John tapped as the line start. It counts non-space words in the case's English segments, skipping markers. The
    db keeps every ruling, including those of removed cards.
  - Each card shows about 45 words of English before the line and 55 after, the Greek line with 3 lines on each side,
    and tap-to-look-up Greek (`lookup.py`, from site analyses and LSJ). `build.py` built the cases, and `ctx.py` added
    the Greek context.

## Next steps

1. **When John says round 3 is done,** read `round3` with `db_list` (load the tool by ToolSearch). Score each case
   against `answer-key.json`:
   - Did the method's letter win?
   - For Neither, how many words is his tapped word from the method's word and from the other's?
   - For check cases, is the current tick right?

   `taylor-page-3/score.py <snapshot.json>` does this: write the db_list output as `{id: {choice, word, text}}`
   (as in `db-snapshot.json`), and it checks each tapped word against the page and prints tables by type, genre,
   and translation, plus word distances for Neither cases. Interim run, 12-08 18:00 (36 ruled): spill 0/4 for the
   method (the unrefined line start won all four, against the spillover rule), plain 4/5, sparse 4/5, colstart 2/5,
   reorder 0/4 (3 Neither), check 9 right and 4 wrong (Cael +1, Phys +3, PA −3 words; Meta-1003a15 −27).

   Break the results down by type and by genre. Write the rules that emerge (spillover, reorder, column start, sparse
   links, genre differences, and whether the gloss-aligned natural philosophy ticks already follow his rule). **Show
   them to John on a ruling page with one tap per rule** before anything is applied. He rules by tap, not in chat.
2. **Apply the confirmed rules.** Regenerate line-start proposals for:
   - Cat and Int Edghill
   - APr Jenkinson and APo Mure
   - Top and SE Owen
   - NE Peters, Ross, and Ostwald
   - Poet Butcher

   Earlier proposals, which round 3 may change: `audit/linestart/proposed-anchors-*.yaml` (13 files) and
   `audit/links-other/anchors-*.yaml`. Keep John's Taylor hand placements wherever line start loses to them.
3. **Branch `claude/column-cuts`** (worktree `.claude/worktrees/column-cuts`, two local commits, not pushed):
   - `d444e96b2e` adds `_extrapolated_starts` in `pipeline/…/stage1_archive.py` and
     `tests/test_column_cut_extrapolation.py`. It cuts each column where its own ticks put line 1. Results: Cat flagged
     columns 5 → 1, Phys 38 → 9, PA 37 → 10. Keep it.
   - `32271c7835` replaced `sources/cat-edghill/anchors.yaml` with the BULK proposal and set `anchor_cuts: true` in
     `manifests/Cat.yaml` and `Cat-public.yaml`. **It is superseded:** redo the Cat anchors by the line-start rules.
4. Per-work build to check: `cd pipeline && uv run python -m aristotle_pipeline all --work Cat --public` (public
   variant for Cat, EE, Int, Meta, and Pol). The full rebuild and link gate go to CI. Never run heavy builds in
   parallel on the Mac.
5. PR, then **one Codex review at the PR** (the cross-family gate; Claude writes the code). Deploy only on John's yes.
   Run the leak check: never quote Ackrill, Tredennick, Irwin, or Rackham prose anywhere, including ruling pages.

## Data and tools

- **Corpus inventory of how every translation's ticks were placed:** `audit/inventory-and-column-starts.md`. There
  are 62 work × translation rows with ticks, grouped as gloss-aligned, Opus-pinned, hand-placed, source markers,
  printed margins, or interpolated. **Only some works have strong word data:**
  - Organon, Top/SE, EN Ross/Peters/Ostwald, and Poetics have Opus (or Opus+Codex) word alignment.
  - The rest have only Haiku word data.
  - The Haiku API run did NOT cover everything John thought it did (sore point, 12-07). State plainly which works
    have which data.
- **Word links:** the word-hover worktree `.claude/worktrees/word-hover-i3`,
  `production/organon/merged/<col>-<trans>.json`; cuts in `~/Developer/word-hover-cuts/`.
- **Method code:** `audit/linestart/ls.py` (line start), `audit/linestart2/ls2.py` (spillover), `gate.py` and
  `gate2.py` (Taylor gates), and `ls_other.py` (other translations). Write-up: `audit/linestart/linestart.md`.
- **Pipeline points:** `stage1_ross.py:build_chunks` and `_snap` (sentence-end snapping); `stage1_archive.py` (the
  English build: `anchor_cuts`, `_column_starts`, `_extrapolated_starts`); `stage1_english.py:add_bekker_gutter`.

## Open, not yet ruled

- One Cat column still flagged after the column-cut fix. Int column starts are not measured.
- Whether the gloss-aligned natural philosophy, Metaphysics, and Politics works need re-placing at all (round 3's
  check cases answer this).
- Greek claims on any page need a source (site analyses, LSJ), not memory.

## Rules that bind this track

- No commit, push, or deploy without John's explicit yes.
- Rulings come from his taps in an artifact, with no typing and no window switching.
- `/bonitz` stays 404.
- Pass `model:` on every agent and put the model in its label. Opus runs at effort high.
- Never send John's private details to outside services.

## Haiku-target pilot (12-10, John asked)

Can the Haiku hover links (the only word data for natural philosophy, Metaphysics, and Politics) at least find the
English for each Greek line, so John places the tick himself inside a narrow target? No model runs; the links are
already in `build/dist/<work>/level/`.

- Code: `docs/level-columns/haiku-pilot/`. `hk.py` reads the links; for each Greek line the window runs from the word
  after the previous line's last linked English word to the earliest English word of this line's first linked
  token. Only 22–29% of lines have their first Greek word linked, so most windows span the unlinked opening words.
  Window width: median 3–5 words, 90th percentile 7–13, across Phys, PA, Cael, GA, Meta, Mete, DA, and Pol.
- Page: https://claude.ai/artifact/AZpk1kNAXp19JWRKKVrXfA (slug `4d77786b-4c4f-43d2-a551-302d6024bb05`, collection
  `haikupilot`), 24 lines at live-tick lines: Phys 6, PA 4, Cael 4, GA 4, Mete 3, DA 3; round-3 lines excluded.
  Window shaded; John taps the word where the line starts. `build.py` makes it, `key.json` holds window and live tick
  per card, `score.py <snapshot>` scores the taps (inside the window, distance to its start, distance to live tick).
- Spot checks before John: GA-742a10 the window is the line start and the live tick a sentence late; Phys-249a1 the
  live tick is 37 words late; Mete-359a10 the window is wide (22 words) but holds the start.
- **Result, 12-11 (24/24 ruled, `db-snapshot-2026-12-11.json`):** John's tap inside the window 14, within 2 words of
  it 18; the live tick within 2 words of his tap 16. Where the live tick sits inside the window (14 lines) it was
  right 12 times; where it sits outside (10 lines) it was right 4 times and the window 5. Both missed GA-756b30 and
  Phys-220b20. Haiku alone is no better than the live ticks, but disagreement between the two marks the ticks to
  check. John: several taps went before the window because the English reorders the clause (taps before the
  window's start: Cael-277b5 −2, DA-419b35 −4, DA-420b25 −7, Phys-220b20 −8 words). n=24 is small.
- **Pilot 2, 12-11 (John: yes):** 30 Physics/Hardie lines where the live tick sits outside the Haiku window ±2 (17
  before it, 13 after); pilot-1 and round-3 lines excluded. https://claude.ai/artifact/3q4eLxAJ84nz8TVcFKGeGd (slug
  `16e83950-d3de-49bb-b668-9c5a0e9518b6`, collection `haikupilot2`). The live tick shows as a "tick" marker, the
  window shaded. `build2.py` → `p2/index.html`, `p2/key.json`; score with `score.py`'s logic against `p2/key.json`.
  Question: on disagreements, who is right (tick, window, neither), and how long a card takes (the `at` stamps).
- **John's method for reordered lines (chat, 12-11, on Phys-229b15; a candidate rule, not yet ruled by tap):** when the
  English reorders the line's words, place the tick at the same fraction of the English sentence as the line break
  falls in the Greek sentence. Phys-229b15: the break falls after 6 of 16 Greek words (τὰς δ' εἰς τὸ μεταξὺ κινήσεις |
  ὅσοις …), 37.5%; he tapped "motions", word 11 of the 30-word English sentence (10 before it, 33%). The fraction
  gives 11.25 words before, so within a word of his tap. It can be computed: test it on his other reorder taps
  (round 3 Neither on reorder cards; pilot 1 taps before the window) before it goes on the rules page.
  Phys-236a35 (12-11): line 35 starts a Greek sentence (34 ends μεταβέβληκεν.), and Hardie moves φανερὸν "It is
  evident" from line 36 to the front. John put the tick on "It", where the English sentence starts. That is the same
  rule at fraction 0: a line that starts a Greek sentence gets the start of the English sentence, whatever the
  order inside it.
  Phys-254a30 (12-11): line 30 opens τινὲς εἶναι δοκοῦσιν, which ends the sentence begun on 29, then starts a new one
  (ἀλλὰ … "But to investigate"). John ticked "thought" (δοκοῦσιν), the first English word of line 30's own words,
  and not the new sentence at "But". The live tick sat at "of a kind" (τινὲς), past "thought to be motions". That is a
  spillover line, and he did NOT skip the spillover, as on all 4 round-3 spill cards. Rule 3 looks wrong as written.
  Phys-263a20 (12-11): line 19 ends ἄπειρα, line 20 opens διεξελθεῖν; Hardie swaps them: "to traverse | an infinite
  number of distances". John ticked "an", not "traverse" (the earliest English word of line 20, which the plain
  line-start method picks). His reason: a simple swap, so the tick keeps the Greek break's place. That is the fraction
  rule at the scale of the swapped phrase: the break sits halfway through ἄπειρα διεξελθεῖν, and halfway through
  "traverse an infinite …" is "an". So under reordering, earliest-word line start and the fraction rule part ways, and
  John follows the fraction.
  Phys-256b5 (12-11): line 5 opens πᾶν, the last word of the previous clause; Hardie puts it far back, at the front of
  the sentence ("If everything that is in motion …"). John skipped it and ticked "either" (ἤτοι), where line 5's next
  clause starts. Against Phys-254a30, where he kept the spillover: there its English sat right before the new clause;
  here it sits a clause away. Candidate: the tick goes where the line's own unbroken run of English starts; a stray
  word moved far off doesn't pull it back. So rule 3 is narrowed, not dropped. Not ruled by tap yet.
- **Pilot 2 result, 12-11 (30/30, `p2/db-snapshot-2026-12-11.json`, `p2/score.py`):** on disagreements the live tick
  was right (±2 words) 8 times, the Haiku window 15, neither 7 (the live tick was off by 91 words in Phys-258a1 and
  by 23–31 in three more). 45 minutes for 30 cards, with four chat notes, so about 1.5 minutes a card. Physics has
  about 470 disagreements: about 12 hours of John's time. Estimate for Physics as a whole: keeping live ticks ≈64%
  right; live where the two agree and the window where they don't ≈72%. Haiku narrows the search but doesn't settle
  it. The better fix is probably Opus links for natural philosophy (the word-hover run, done on subscription via
  subagents, as for the Organon), then the line-start rules. John to decide.

## Candidate rules tested on round 3 (12-11, 41 of 86 ruled; 27 Opus-linked A/B cards usable)

`audit/rules3/rules3.py` (output `rules3/rows.json`) re-runs the round-3 cases, turns each ruling into a word position
(a Neither tap is anchored on the nearer marker: card text and the word list split a few words differently), and
scores four rules: plain line start (ls.py), spillover-refined (ls2.py), unbroken run (the line's longest run of
linked English, gap ≤3; keep plain if inside it), and sentence fraction (the line's place in its Greek sentence,
ends at . · ; :, laid on the span of English the sentence's tokens link to). Within 2 words of John:

| type | n | plain | refined | live | run | fraction |
|---|---|---|---|---|---|---|
| colstart | 6 | 3 | 4 | 1 | 4 | 6 |
| plain | 6 | 6 | 6 | 0 | 4 | 2 |
| reorder | 5 | 2 | 2 | 1 | 3 | 2 (4 within 3) |
| sparse | 5 | 4 | 4 | 0 | 4 | 4 |
| spill | 5 | 5 | 0 | 0 | 1 | 3 |
| all | 27 | 20 | 16 | 2 | 16 | 17 |

Reading so far: plain line start is the base; drop the spillover refinement; the unbroken-run rule hurts as many as it
helps (EN-1094b20 +13, EN-1179a1 +18), so not as a blanket rule; the fraction fixes plain's big misses on column
starts and reorders (APr-25a1 +54→0, Cat-2a30 +15→+1, EN-1102b1 −15→−2, EN-1104b20 +11→+3). Candidate: plain line
start, and the fraction on lines the method flags (reorder flags, column's first line): 23/27 within 2, 25/27 within
3, on this set. The set is biased (cards were chosen where methods differ). Rerun when round 3 is finished.
