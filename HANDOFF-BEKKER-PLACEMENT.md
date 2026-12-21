# Handoff: where English Bekker numbers sit, 2026-12-21

**Goal:** every English Bekker tick on the site sits where a reader citing that line would want it ("They matter for
citation", John, 12-07). The sister track (the scrolling line lock) is in `HANDOFF-LEVEL-COLUMNS.md`.

## Where it stands

- **Rules R1–R7 are settled by John's taps.** Read `docs/level-columns/bekker-tick-rules.md` first. The whole process,
  the difficulties, and screenshots of every review page: `docs/level-columns/bekker-placement-process.md`.
- **Applied to all ten Opus-linked translations, built, and verified.** Cat and Int Edghill, APr Jenkinson, APo
  Mure, Top and SE Owen, Poet Butcher, NE Peters, Ross, and Ostwald (Book I only). verify.py: every anchored tick
  sits on its phrase (Cat 233, Int 125, APr 798, APo 508, Top 993, SE 306, Poet 224, Peters 1,225, Ross 1,306,
  Ostwald 113). Column 1139a is out of line order in Ross and Ostwald, as on live.
- **On every line John has tapped (212), the site takes his tap** (`apply/taps.py`), not the rules' spot. Where his
  tap cannot be written as a unique phrase, `gen.py` falls back to the rules' spot. On APr 65a40 and Int 22a5 the
  rules' spot cannot be written either (as on 12-18 and live), so they stay on the estimate. APr 55b10 keeps the
  rules' spot until he revisits it.
- **Commits on `claude/level-space`** (worktree `.claude/worktrees/level-space`): `438944159a` (R1–R6 applied, 12-18)
  and `dc69a02f21` (R7, taps final, process write-up, 12-21), The fallback in `gen.py` (no change to any output) and this handoff are uncommitted.
  **None pushed:** origin is at the 12-18 backup `60012d2a57`. Push, PR, and deploy each wait for John's yes.

## Waiting on John

1. **R7 spot-check page:** https://claude.ai/artifact/N7sCV3BucU5At4WxTobyPP (slug
   `ab054f62-1188-483a-8b35-00782e1d56a2`, db `r7check/`, builder `apply/r7check.py`, key `apply/r7check/key.json`).
   40 ticks R7 moves, 4 per translation, none on a line he has tapped. Read taps with `db_list`, save to
   `apply/r7check/taps.json`, rebuild the page to trim ruled cards (the builder drops them). A wrong rate well above
   the first spot-check's (21 of 80) means stop and look.
2. **APr 55b10 (Jenkinson):** he ruled it Wrong in chat, at "For (1) if A belongs to no B", 59 words after the
   rules' tick, then asked to revisit it on a page that shows the full passage. Jenkinson puts the list of cases (the
   bracketed Greek, 55b8–9) ahead of line 10's sentence.

## Next steps (each on John's yes)

1. Push, open the PR, and let CI run the full rebuild and link gate. **Compare every work with live**: the
   cherry-picked `_extrapolated_starts` (12-18) reaches all 48 manifests with `anchors:`, not just these ten.
2. One Codex review at the PR.
3. Deploy only on a separate yes; run the leak check.
4. **Later:** a page on the site explaining how the Bekker numbers are placed: the difficulties, the human review,
   and the finished rules once the new placements are in (John, 12-21). Draft: `bekker-placement-process.md`.
5. **Later:** Ostwald Books II–X (printed marks today) and the other works. They need word links
   (`origin/claude/fable-hover-pilot`), a case loader, and a pilot in fresh chapters before the rules reach them.
   Keep gated Rackham (Pol to 2028, EE and AthPol to 2031) off ruling pages; NE Rackham is fine.

## Record of 12-19 to 12-21

- First spot-check (80 R1–R6 moves): 59 Right. Rulings `apply/spotcheck/taps.json` (chat rulings carry `source`).
- Critique of his rulings (10 suggestions): 9 accepted, Cat 3b5 both fine. `apply/critique/`.
- R7 page (32 lines, A = first word, B = after the earlier line's English): 25 B, 6 A, 1 both.
  `apply/r7/taps.json`. Why-A page with notes: `apply/r7why/notes.json`.
- R7 scores (`apply/test7.py`, which fails unless it reproduces them): 113 of 132 earlier taps within two words (100
  under R1–R6) and 67 of 80 spot-check taps (58). Still misses his A on Ross 1152b30, Ostwald 1096a15 and 1098b15.
  Tried and dropped: the fraction snap; R7 on content words only; holding off when the line's own words sit inside the
  earlier English (even); never landing on the line's last words.
- Ruling pages (private; each db keeps every tap): round 3 `JzhkzJXSwSL8WUpZumETPr` (`round3`), rules 1–4
  `WKJaZdRLk6gNMHPtrB2ax1` (`rules`), pilot `Q1vCbodfwM2SVGFDKSAZqE` (`rulespilot`), rules 5–6
  `Aafq7KGdxtZHFLeZC4F5Pc` (`rules2`), spot-check `2NEMUEC6J1Qargo6JP3YNC` (`spotcheck`), critique
  `3kdN69GmkbEH1jCnKUp127` (`critique`), R7 `8SnH9eZeSoRUnxxnQu77zP` (`r7`), why-A `68W2ux4CgoVpwwUVuXbjFW`
  (`r7why`, notes in `r7why-notes`), R7 spot-check `N7sCV3BucU5At4WxTobyPP` (`r7check`).

## Tools, `docs/level-columns/apply/`

Run from `pipeline/` with `uv run python -I -W ignore ...` (gen, verify), or `python3 -I` (the rest).

- `rules.py`: the rules. `place` is R1–R7; `place_r6` is R1–R6, which the old answer keys were made against.
  `BASE = 438944159a^` pins the anchors the earlier taps were scored on. Self-test: 106 of 132 on R1–R6.
- `taps.py`: John's taps, latest answer first; `taps.place` is what `gen.py` uses. Self-test: all 212 found.
- `gen.py [srcdir...]`: writes `out/<dir>.anchors.yaml` and `out/<dir>.json` (each row's rule and status), and
  Ostwald's `out/ostwald.bekker_corrections.json`. Copy them into `sources/` by hand. Rows that cannot be written
  stay on the estimate (primaries) or `keep_unanchored` (overlays).
- `verify.py <Work> <srcdir> [slot]`: slots are `english` (primaries), `ross` (Top, SE, Poet secondaries and NE
  Ross), `third` (NE Ostwald; copy `out/ostwald.anchors.yaml` into `sources/ostwald/` for the run, then delete it),
  `peters` (overlay). Exit 1 on any miss or if it checked nothing.
- Page builders: `spotcheck.py`, `critique.py`, `r7page.py`, `r7why.py`, `r7check.py` (from the taylor-page-3
  template; each embeds the tap-to-define data and drops ruled cards). `out-r6/` (untracked) holds the 12-18 rows
  that `r7check.py` compares against.
- Builds: `cd pipeline && uv run python -m aristotle_pipeline all --work X` (`--public` for Cat and Int). One at a time.
- `audit/linestart/ls.py` changes directory on import: use absolute paths after importing `rules`.
- Word links: worktree `.claude/worktrees/word-hover-i3`; cuts in `~/Developer/word-hover-cuts/`.

## Pipeline changes (in `438944159a`)

- `stage1_ross.py`: `_apply_anchor_phrases` lays `english.secondary.anchors` over the gloss map.
- `stage1_archive.py`: `_extrapolated_starts` (cherry-picked `d444e96b2e`); overlays honour `anchor_cuts`;
  `keep_unanchored`; the whole phrase is sought before any prefix (`_find_whole`). Tests for each.
- Manifests: `anchor_cuts: true` on APo, APr, Cat, Cat-public, Int, Int-public; Top, SE, Poet (secondary) and EN
  (overlay `peters`) gain `anchors:`, `anchor_cuts`, `keep_unanchored`; EN `english.secondary.anchors`.
- Three departures from a plain reading of the rules: a column's line 1 within 3 words of a chapter start moves to it;
  `cut: true` for a column whose spine opens below line 1 (SE 164b20); `keep_unanchored` on overlay lines with no
  usable phrase (Top 27, SE 19, Poet 12, Peters 109).

## Rules that bind this track

- No commit, push, or deploy without John's explicit yes.
- Rulings come from his taps in an artifact; chat is discussion, unless he states a ruling plainly (record it with a
  `source`).
- Greek claims need a source (site analyses, LSJ), not memory.
- Pass `model:` on every agent and put the model in its label. Opus runs at effort high.
