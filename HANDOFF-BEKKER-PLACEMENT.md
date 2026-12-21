# Handoff: where English Bekker numbers sit, 2026-12-18

**Goal:** every English Bekker tick on the site sits where a reader citing that line would want it ("They matter for
citation", John, 12-07). The sister track (the scrolling line lock) is in `HANDOFF-LEVEL-COLUMNS.md`.

## Where it stands

- **The rules are settled** (John's taps, 12-15): R1–R6 in `docs/level-columns/bekker-tick-rules.md`. Read that first.
  On 132 of John's taps they land within 2 words on 106; the site's current ticks manage 37. The handoff in
  `138fd721f9` holds the card-by-card discussion.
- **Applied, built, and verified for all ten translations; nothing committed.** The branch
  `claude/level-space` was pushed on 12-18 as a backup (`60012d2a57`). Everything below sits uncommitted in the
  worktree `.claude/worktrees/level-space`. Commit, PR, and deploy each wait for John's yes.

| Translation | Ticks live → new | Real (anchored) live → new | Lines lost |
|---|---|---|---|
| Cat Edghill | 236 → 236 | 236 → 235 | 0 |
| Int Edghill | 135 → 136 | 60 → 130 | 0 (3 columns out of order on live → 0) |
| APr Jenkinson | 864 → 868 | 859 → 830 | 0 (2 out of order → 0) |
| APo Mure | 523 → 524 | 520 → 520 | 99b9, an odd line the old file anchored; 99b10 still shows |
| Top Owen | 1020 → 1020 | 0 → 993 | 0 |
| SE Owen | 326 → 326 | 0 → 306 | 0 |
| Poet Butcher | 236 → 236 | 0 → 224 | 0 |
| NE Peters | 1327 → 1327 | 0 → 1226 | 0 |
| NE Ross | 1327 → 1327 | 1322 → 1322 (1,307 now from the rules) | 0 (1 stacked on live → 0) |
| NE Ostwald | 1327 → 1327 | 1297 → 1297 (113 Book I lines from the rules) | 0 |

  No stacked ticks anywhere. Column 1139a is out of line order in Ross and Ostwald, on live as well; not looked into. Top and SE Pickard (the other slot) also lost nothing; Top Pickard's 4 out-of-order
  columns on live are now 0. The SE warning "anchors: 1 unresolved: ['164b20']" is in `sr-pickard` and older than
  this work.

- **Spot-check page, waiting for John's taps:** `2NEMUEC6J1Qargo6JP3YNC` (slug `0b0ffca2-ddf1-426d-8aff-b6a2984e5eb9`,
  db `spotcheck`). 80 cards, 8 per translation (Ross and Ostwald added 12-18 with the first 64 ids unchanged), all ticks the rules move or add, none John has tapped before.
  Answer key: `docs/level-columns/apply/spotcheck/key.json`. Read taps with `db_list` on collection `spotcheck`.

## What changed (uncommitted)

- **Tools, `docs/level-columns/apply/`** (run from `pipeline/` with `uv run python -I -W ignore ...`):
  - `rules.py`: the adopted rules as a plain module (lifted from `rules-pilot/test5*.py`, which run reports on import).
    It reads the committed anchors through `git show HEAD:` so the ticks John's taps were scored against stay fixed.
    Self-test `python3 -I rules.py`: 106 of 132, and the overlay cases match the harness 990/302/1218/224 with 0
    differing. It fails if it scores none.
  - `gen.py [srcdir...]`: writes `out/<dir>.anchors.yaml` and `out/<dir>.json` (each row's status). It locates each
    tick in the prose, keeps the longest run that rises in line order, and picks the shortest phrase the pipeline's own
    pattern finds once. Within a column it ends the phrase before the next column's anchored line 1. Where that cut
    is only estimated, the phrase's first four words must not occur in the 6,000 characters before it, since the
    pipeline's prefix fallback could land there. Rows that fail stay on interpolation (primaries) or
    `keep_unanchored` (overlays).
  - `verify.py <Work> <srcdir> [slot]`: every entry is a real tick on its phrase in its column, and every column's
    ticks rise in line order. Exit 1 on any miss. All eight are clean.
  - `spotcheck.py`: builds the spot-check page from the taylor-page-3 template, then `lookup_spotcheck.py` embeds the
    tap-to-define data (rules-pilot/lookup.py on this page). Without that step most words show no entry.
  - A phrase starts where the word does: before an opening bracket or quote, and at "e.g." rather than "g.".
  - Ostwald: `gen.py` merges the rule phrases for Book I into `bekker_corrections.json`, copied exactly from the text
    (line breaks included), because `apply_corrections` matches with `str.find`.
- **Pipeline, `stage1_ross.py`:** `_apply_anchor_phrases` lays `english.secondary.anchors` over the gloss map as
  `certain` anchors and raises on a phrase not found exactly once (test `test_ross_anchor_phrases.py`).
- **Pipeline, `stage1_archive.py`:**
  - Cherry-picked `d444e96b2e` (`_extrapolated_starts`, column cuts from a column's own ticks) with its test.
    **It reaches every work whose manifest has `anchors:` (48 manifests), not just these eight; its corpus-wide
    effect is not measured yet.** The full rebuild in CI must be compared with live before merging.
    `32271c7835` (bulk Cat anchors) was dropped, as planned.
  - `build_overlay` honours `anchor_cuts` for overlays. New `keep_unanchored` flag: an overlay keeps its interpolated
    tick for a line no anchor names, where it stays in line order (test `test_overlay_anchor_cuts.py`).
  - The whole phrase is sought in every piece of a column before any prefix (new `_find_whole`). The old order let a
    four-word prefix in an earlier piece win: NE Peters 1145b35 landed between lines 10 and 15
    (test `test_anchor_full_phrase_first.py`).
  - All 19 test files that touch `stage1_archive` pass (3,348 tests).
- **Manifests:** `anchor_cuts: true` on the primaries of APo, APr, Cat, Cat-public, Int, and Int-public. Top, SE, and
  Poet (secondary) and EN (overlay `peters`) gain `anchors:`, `anchor_cuts: true`, and `keep_unanchored: true`.
- **EN manifest:** `english.secondary.anchors: "ross/anchors.yaml"`.
- **Sources:** `sources/ross/anchors.yaml` (new) and `sources/ostwald/bekker_corrections.json` (113 Book I entries
  replaced or added). New `anchors.yaml` for cat-edghill, int-edghill, apr-jenkinson, apo-mure (rewritten), and top-owen,
  se-owen, en-peters, poet-butcher (new). Each equals `gen.py`'s current output. verify.py passes on all ten (Ostwald 1094a5 shows as a miss only because a
  footnote mark sits inside its phrase in the built text).

Three departures from a plain reading of the rules, for John to know:
1. **Chapter-start snap:** a column's line 1 that falls within 3 words of a Greek chapter's start, with no sentence end
   between, moves to the chapter start, or the column cannot be cut there (APo 93a1, one each in Cat and Top).
2. **`cut: true`** is written for a column whose spine opens below line 1 (SE 164b20), so the cut still happens.
3. **`keep_unanchored`** keeps interpolated ticks on overlay lines with no usable phrase (Top 27, SE 19, Poet 12,
   Peters 109 lines outside the word-link cuts).

## Next steps

1. **John's taps on the spot-check page.** A wrong rate well above the pilot's (about 1 in 5) means stop and look.
2. **On John's yes:** commit, open the PR, let CI run the full rebuild and link gate, compare every work with live
   (the `_extrapolated_starts` reach), then one Codex review at the PR. Deploy only on his yes; run the leak check.
3. **Later, separate pass:** the other works now have Opus or Fable word links (`origin/claude/fable-hover-pilot`).
   They need a case loader and a pilot in fresh chapters (natural philosophy, Metaphysics, Politics/Jowett, Rhetoric)
   before the rules reach them. Keep gated Rackham (Pol to 2028, EE and AthPol to 2031) off ruling pages; NE Rackham
   is fine.

## Open

- **Spot-check done 12-21: all 80 ruled** (59 Right; `apply/spotcheck/taps.json`). Critique page created: https://claude.ai/artifact/3kdN69GmkbEH1jCnKUp127 (slug 1649ab56-cdf7-4bdf-890b-aced3cd63248, db `critique/`, builder `apply/critique.py`, key `apply/critique/key.json`): 10 cards, A = his ruling, B = suggestion. Two rule ideas from it: (R7) a line's first words moved ahead of the line before's English → tick after that English (his Owen, Butcher, Ross, Ostwald rulings); (fraction snap) R3/R4 must not split a phrase (60a1, 96a1, 8a35). Tested 12-21 (`apply/test7.py`): the snap fixed 1 and broke 3, dropped. R7 split John's taps about evenly (15 first word, 13 after), so he is ruling it: https://claude.ai/artifact/8SnH9eZeSoRUnxxnQu77zP (slug 3c4977fc-6df4-4153-948c-8e7f296e6128, db `r7/`, builder `apply/r7page.py`, key `apply/r7/key.json`): 32 cards, A = first word, B = after the earlier line's English; 55b10 left off. Rulings so far: `docs/level-columns/apply/spotcheck/taps.json` (merged from the db after each batch; chat rulings keep a `source` field).
- **John's taps are final (John 12-21, "Yes").** `apply/taps.py`: on the 212 lines he tapped, the site takes his latest answer (R7 page, then critique, then spot-check and round 3/pilot); `gen.py` calls `taps.place`. 61 lines differ from the rules; 59 placed, 2 dropped for want of a unique phrase (APr 65a40, Int 22a5: they fall back to the estimate). APr 55b10 keeps the rules' spot until he revisits it. Self-test `python3 -I taps.py`. `sources/` regenerated again.
- **Later (John 12-21): a page on the site that explains how the Bekker numbers are placed, with the difficulties, and the finished rules listed once the new placements are in.** Draft source: `docs/level-columns/bekker-placement-process.md` (with screenshots in `process-img/`).
- **R7 adopted 12-21 (John: "Sure"), uncommitted.** His 32 rulings on the R7 page (`apply/r7/taps.json`): 25 after, 6 first word, 1 both; four notes on the why-A page (`apply/r7why/notes.json`, https://claude.ai/artifact/68W2ux4CgoVpwwUVuXbjFW). `rules.place` is now R1-R7 (`r7`, MIN_AFTER 3); `rules.place_r6` keeps R1-R6 for the old keys. Self-tests: `rules.py` 106/132 on R1-R6; `test7.py` 113/132 and 67/80 with R7 (from 100 and 58). Tried and dropped: content words only, own words inside the earlier English (even), never onto the line's last words. R7 still misses his A on NE Ross 1152b30, Ostwald 1096a15, 1098b15. gen.py rerun and `out/` copied into `sources/` (700 ticks move; 8 fall back: APr 30b35, 31a15, 33b35, 36b5, Cat 15b10 no unique phrase; Peters 1121b30, 1172a30 not found once; Ross 1163a35 out of order). `out-r6/` holds the 12-18 rows. **Not yet built or run through verify.py.** R7 spot-check page: https://claude.ai/artifact/N7sCV3BucU5At4WxTobyPP (slug ab054f62-1188-483a-8b35-00782e1d56a2, db `r7check/`, builder `apply/r7check.py`, key `apply/r7check/key.json`): 40 R7 moves, 4 per translation.
- **APr 55b10 (Jenkinson), to revisit with John on a page that shows the full context.** He ruled it Wrong in chat, at "For (1) if A belongs to no B", 59 words after the rule's tick. Jenkinson puts the list of cases (the bracketed Greek, 55b8–9) ahead of line 10's sentence. Noted in `docs/level-columns/apply/spotcheck/taps.json`.
- **Ethics:** 16 of the 28 misses on John's taps are in Peters, Ross, and Ostwald. No rule tried fixes them.
- **R5's limits** were fitted to the same 132 ticks; the spot-check tests them.
- **Dropped for want of a safe phrase:** Int 5, APr 30, APo 3 rows keep their interpolated tick. Making the
  pipeline's prefix fallback accept only a match that runs to a piece's end would recover them, but it changes how
  every work's anchors resolve; not done.
- **Tried and dropped earlier:** narrowing R3 to flagged lines; a postpositive fix to R1; the unbroken-run rule; the
  spillover-skip refinement.

## Data and tools

- Word links: worktree `.claude/worktrees/word-hover-i3`; cuts in `~/Developer/word-hover-cuts/`.
- `audit/linestart/ls.py` chdirs on import: use absolute paths after importing it.
- Builds: `cd pipeline && uv run python -m aristotle_pipeline all --work X` (`--public` for Cat and Int). One at a
  time on the Mac. A pre-change copy of APo's dist was in the session scratchpad only.
- Ruling pages (private, each db keeps every tap): round 3 `JzhkzJXSwSL8WUpZumETPr` (`round3`), rules 1–4
  `WKJaZdRLk6gNMHPtrB2ax1` (`rules`), pilot `Q1vCbodfwM2SVGFDKSAZqE` (`rulespilot`), rules 5–6
  `Aafq7KGdxtZHFLeZC4F5Pc` (`rules2`), spot-check `2NEMUEC6J1Qargo6JP3YNC` (`spotcheck`), Haiku pilots
  `AZpk1kNAXp19JWRKKVrXfA` and `3q4eLxAJ84nz8TVcFKGeGd`.

## Rules that bind this track

- No commit, push, or deploy without John's explicit yes.
- Rulings come from his taps in an artifact; chat is discussion.
- Greek claims need a source (site analyses, LSJ), not memory.
- Pass `model:` on every agent and put the model in its label. Opus runs at effort high.
