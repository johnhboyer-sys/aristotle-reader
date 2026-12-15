# Handoff: where English Bekker numbers sit, 2026-12-15

**Goal:** every English Bekker tick on the site sits where a reader citing that line would want it ("They matter for
citation", John, 12-07). This is a data fix across the corpus. The sister track (the scrolling line lock) is in
`HANDOFF-LEVEL-COLUMNS.md` in this folder.

## Where it stands

- **The rules are settled.** John adopted all six by tap on 12-15. They are stated in
  `docs/level-columns/bekker-tick-rules.md`, with the evidence and where every ruling is stored. Read that file first.
  In short:
  - R1: the tick goes at the line start.
  - R2: no spillover skip.
  - R3: on a column's first line, use the sentence fraction.
  - R4: when the opening words are moved later, use the fraction.
  - R5: a short sentence ending pulled back into the previous line's English moves the tick to the next clause (1–2
    words) or to the fraction (3–4 words).
  - R6: when the clause opens with this line's words, the tick goes to the clause start.
- **Score:** on 132 of John's taps (round 3's 68 Opus-linked cards, plus a pilot of 64 ticks in ten fresh chapters),
  R1–R6 land within 2 words on 106. The site's current ticks manage 37. On the fresh pilot alone, R1–R4 managed 51 of
  64.
- **Committed** on `claude/level-space` (not pushed): `701aecde7a` (rules, rulings, tests, code), `138fd721f9` (R5
  adopted). The previous version of this handoff, in `138fd721f9`, holds the card-by-card discussion of every line
  John explained. Read it there when a rule's reason is in doubt.
- **Nothing is applied yet.** No source, manifest, or pipeline file has changed.

## Next steps

1. **Apply R1–R6** to every tick in the ten Opus-linked translations:
   - Cat and Int Edghill
   - APr Jenkinson and APo Mure
   - Top and SE Owen
   - NE Peters, Ross, and Ostwald
   - Poetics Butcher

   The placement code is the test code:
   - `rules-pilot/test5d.py` `place(c, "trail", 8, 4)` is the full rule set. It runs on the cases from
     `audit/linestart2/collect.py` + `collect2.py`, with the context captured by `audit/rules3/rules3.py`.
   - Turn it into one generator that writes each translation's ticks. Don't copy the test harness.

   **Where each translation's ticks live is not yet checked:**
   - Cat, Int, APr, and APo have `sources/<x>/anchors.yaml` (a phrase per Bekker line).
   - Top-owen, SE-owen, en-peters, and poet-butcher have only `book-NN.html`.
   - Ross and Ostwald are in `sources/ross` and `sources/ostwald`.
   - Earlier proposals, now superseded by the rules: `audit/linestart/proposed-anchors-*.yaml` and
     `audit/links-other/anchors-*.yaml`.
   - Keep John's own Taylor hand placements wherever the rules lose to them.
   - Lines with no word links keep their current tick.
2. **Spot-check before building:** per translation, a ruling page with a sample of the ticks that move (Right / Wrong +
   tap, as in `rules-pilot/`). Don't show all of them: there are thousands.
3. **Branch `claude/column-cuts`** (worktree `.claude/worktrees/column-cuts`, local, not pushed):
   - Keep `d444e96b2e` (`_extrapolated_starts`: each column is cut where its own ticks put line 1).
   - `32271c7835` (bulk Cat anchors) is superseded. Redo the Cat anchors by the rules.
4. **Build per work:** `cd pipeline && uv run python -m aristotle_pipeline all --work Cat --public` (public variant
   for Cat, EE, Int, Meta, and Pol). The full rebuild and the link gate go to CI. Never run heavy builds in parallel on
   the Mac.
5. **PR, then one Codex review at the PR** (Claude writes, Codex reviews). Deploy only on John's yes. Run the leak
   check: never quote Ackrill, Tredennick, Irwin, or gated Rackham prose, including on ruling pages.

## Open

- **Ethics:** 16 of the 28 remaining misses are in Peters, Ross, and Ostwald, where the translators rearrange freely.
  No rule tried fixes them.
- **The other works now have Opus (some Fable) word links** (John, 12-15: a cloud session did "fable and opus for all
  the works"). Branch `origin/claude/fable-hover-pilot`, `docs/mockups/2026-11-18-word-hover/production/fable/out/`
  (`<stem>-opus.json`, `<stem>-pK-fable.json`). John, 12-15: the run went through the whole corpus. The local copy of that branch stops at 12-13 (3,674 of 4,577,
Problemata not yet done), so fetch the branch first and count the outputs. Two slots per work (`english`, `ross`). **Rackham:** the repo reckons his Loeb volumes US-copyright for 95 years from publication (`manifests/Pol.yaml`, `EE.yaml`, `docs/ath-pol-plan.md`; the URAA question there is unsettled). NE (1926) is served on the live site; the Politics (1932) is gated until 2028, and EE and AthPol (1935) until 2031. Keep the gated ones off ruling pages and out of site data. The NE Rackham is fine to use: John, 12-15, "if live serves it, i ruled it okay" (HANDOFF-WORDHOVER still calls it gated; that line is stale). Cuts and prompts are gitignored; rebuild them with that folder's
  `prep.py`. Its handoff, `HANDOFF-WORDHOVER.md` on that branch, has the details.
  - So the rules can now reach these works. That needs:
    1. A case loader for those outputs, like `collect2.py` for Ostwald.
    2. A pilot in fresh chapters (natural philosophy, Metaphysics, Politics/Jowett, Rhetoric) before applying, since
       the rules were set on logic, ethics, and poetics.
  - These are single-model links (Opus, or Fable for Phys, Cael, GC, Mete, and part of DA). The rules were tested on
    Opus-alone links (Top, SE, NE Peters and Ross, Poetics) and on Opus∩Codex links (Organon, Ostwald).
  - Haiku pilots, kept for the record (`docs/level-columns/haiku-pilot/`): on 18 round-3 check cards the live ticks
    were right 11 times; on 30 Physics disagreements, tick 8, window 15, neither 7.
- **R5's limits** (8 words, four words) were fitted to the same 132 ticks. The spot-checks in step 2 will show
  whether they hold.
- **Tried and dropped:**
  - Narrowing R3 to flagged lines: neutral overall.
  - A postpositive (γάρ) fix to R1: no change within 2 words.
  - The unbroken-run rule: hurts as many ticks as it helps.
  - The spillover-skip refinement: lost 13 of 14.
- **Columns:** one Cat column is still flagged after the column-cut fix. Int column starts are not measured.

## Data and tools

- **Word links:** the word-hover worktree `.claude/worktrees/word-hover-i3`
  (`production/organon/merged/<col>-<trans>.json` and the topse, ethics, and poetics `out/` folders); cuts in
  `~/Developer/word-hover-cuts/`. The scripts do not run from this repo alone.
- **Note on `ls.py`:** it calls `os.chdir` into `audit/` on import, so use absolute paths after importing it.
- **Tick inventory:** `audit/inventory-and-column-starts.md` has 62 work × translation rows, with how each
  translation's ticks were placed.
- **Pipeline points:** `stage1_ross.py:build_chunks` and `_snap`; `stage1_archive.py` (`anchor_cuts`,
  `_column_starts`, `_extrapolated_starts`); `stage1_english.py:add_bekker_gutter`.
- **Ruling pages** (all private to John; each page's db keeps every tap, including taps on cards taken off the page):
  - Round 3: `JzhkzJXSwSL8WUpZumETPr` (db `round3`).
  - Rules 1–4: `WKJaZdRLk6gNMHPtrB2ax1` (db `rules`).
  - Pilot: `Q1vCbodfwM2SVGFDKSAZqE` (db `rulespilot`; it now shows only Cat-14b10).
  - Rules 5–6: `Aafq7KGdxtZHFLeZC4F5Pc` (db `rules2`).
  - Haiku pilots: `AZpk1kNAXp19JWRKKVrXfA` and `3q4eLxAJ84nz8TVcFKGeGd`.
- **Uncommitted in `docs/level-columns/`:** generated audit output (`audit/out`, `links-other/out`) and older drafts
  (`briefs/`, `carets-shots/`, `eval-page/`, `marker-page/`, `taylor-page-2/`, and taylor-page-3's `index.v1–v3`).

## Rules that bind this track

- No commit, push, or deploy without John's explicit yes.
- Rulings come from his taps in an artifact, with no typing and no window switching. Chat is discussion. When he
  explains a card in chat, log it, and let the tap rule.
- Greek claims need a source (site analyses, LSJ), not memory.
- Pass `model:` on every agent and put the model in its label. Opus runs at effort high.
