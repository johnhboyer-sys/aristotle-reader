# Inventory of English Bekker ticks, and the column-start fault

Read-only audit, 2026-12-07. Code and manifests read from the `level-space` worktree (HEAD a69f8c7f16, 2026-12-06). The main checkout is at b7e502ff79 (2026-11-05) and lacks the Nov 6-7 works (MM, Plant, Prob, RhetAl, Spir, AthPol), so I did not use it for code. Corpus data: `/Users/johnboyer/Developer/aristotle-reader/build/dist` (built 2026-12-06, public build). Nothing was built or run beyond the stdlib scripts in this folder: `dist_ticks.py`, `anchors_inventory.py`, `column_starts.py`, `summarize.py`, `make_inventory.py`. Outputs: `dist_ticks.json`, `anchors_inventory.json`, `column_starts.json` (per-piece rows), `summary.md`, `inventory.md`.

## Part 1. Inventory

### How I enumerated

1. Every manifest English slot (`primary`, `secondary`, `third`, `overlays`) in `manifests/*.yaml`, using the `-public.yaml` variant for Cat, Int, EE, Meta, Pol (`anchors_inventory.py`, 73 slot rows with anchors file, entry count, first and last commit).
2. Cross-checked against what the built site carries: for each `book-NN.json` in dist, ticks in `english`, `ross` (secondary), `third` and `overlays.*`, split real vs interpolated (`dist_ticks.py`). A translation counts if a slot holds ticks.
3. Method from the anchors file's first commit, the commit message, `docs/alignment-status.md`, `docs/gloss-aligner-recipe.md`, `docs/corpus-expansion.md`, and `alignment-results/*/*_gloss_map.json` (present or absent).

**Count: 63 work x translation rows in dist; 62 show Bekker ticks** (Isagoge/Owen uses a Busse gutter, suppressed). Ackrill (Cat, Int) and Rackham (EE) are local-only and absent from dist; they are not counted. EN primary Rackham (Loeb 1926) is in dist (the deploy treats it as public domain).

Method tally of the 62: 18 gloss-aligned under the line-bulk rule (2026-10-25 batch); 18 gloss-aligned before it (Jun-Jul 2026: Sonnet gloss, Opus verify); 2 Opus phrase pinning (Cat Edghill, Cat Taylor); 1 partly gloss, mostly Ackrill-stamp keyed (Int Edghill); 1 hand (Int Taylor, John, 2026-11-07); 1 UGARIT machine (DA Wallace); 3 source markers (EN Rackham, Rhet Freese: TEI milestones; EN Ostwald: printed inline marks); 7 printed margins read from scan (Lin, Plant, Prob, RhetAl, Spir, MM; AthPol is one tick per section); 11 fully interpolated (Cat Owen, Int Owen, APo Bouchier, APo Owen, APr Owen, EN Peters, Poet Butcher, Pol Ellis, SE Owen, Top Owen, Rhet Roberts).

### Never through the gloss aligner (ticks shown on the site)

- **Cat / Edghill** (236 real ticks) and **Cat / Taylor** (236): Opus 4.8 re-pinned both onto a line-1/5/10 grid on 2026-06-18 (`7bf1ba82fe`, `6636c2b543`), each tick a verbatim phrase. This was before the July 31 line-bulk rule, and no Cat gloss map exists in `alignment-results/` (only `Cat_ackrill_gloss_map.json`, gated). Underneath, the earlier anchors were keyed to Ackrill's 93 paragraph stamps (`5487314dcc`, 2026-06-16).
- **Int / Edghill**: 68 Ackrill-stamp anchors plus 42 ticks from one Sonnet 4.6 gloss pass (`2521e1d2de`, 2026-06-21; no Opus verify named), trimmed to 51 anchors (`37666dbf0f`). Dist shows only 60 real vs 75 interpolated ticks.
- **Int / Taylor**: gloss pass 2026-06-21 (`62de82a49c`), then every tick set by hand by John 2026-11-07 (`aa31688a69`).
- **DA / Wallace**: UGARIT machine aligner, not the gloss pipeline.
- **EN / Rackham, Rhet / Freese** (TEI milestones), **EN / Ostwald** (printed marks), and the six margin-read works above.
- The 11 interpolated slots listed above.

### Posterior Analytics

APo has ticks and is absent from `alignment-status.md` and from the recipe. `grep` finds no APo entry in either, and `git log -S"APo"` on the status file returns nothing. Mure (primary) was gloss-aligned on 2026-06-21 in `225e6021a4` ("471-agent workflow: Sonnet glosses, Opus verify + correction ... 471 real ticks across 53 chapters"), wired through `sources/apo-mure/anchors.yaml` (469 anchors, 520 real ticks in dist). Bouchier and Owen carry no anchors: 490 interpolated ticks each. Mure predates the line-bulk rule and has had no re-run.

### Word-level data

The last column of the table reads `build/dist/<work>/level/book-NN.json`, field `t.<slot>.src`. Every work has a `haiku` word alignment there. The better-sourced ones match HANDOFF-WORDHOVER.md "State" (2026-12-05): Cat, Int (Edghill, Taylor, Owen) and APr, APo (all translations) are `opus+codex`; Top and SE (Pickard, Owen), EN Ross and Peters, Poet (Fyfe, Butcher) are `opus` only; EN Ostwald is `opus+codex`. EN Rackham is `haiku`. AthPol, MM, Plant, Prob, RhetAl, Spir have no `level/` dir.

### Table

Real / interp = ticks in dist (reader gutter); a tick counts real when `real: true`.

| Work | Translation | Real / interp ticks | How placed | Evidence | Gloss-aligned? | Word-level data in dist (src) |
|---|---|---|---|---|---|---|
| APo | Mure | 520 / 3 | gloss-aligned, Sonnet gloss + Opus verify, pre-line-bulk (Jun-Jul 2026) | 225e6021a4 2026-06-21 (not in alignment-status.md) | yes | opus+codex |
| APo | Bouchier | 0 / 490 | interpolated (every tick an estimate) | manifest has no anchors: for this slot | NEVER | opus+codex |
| APo | Owen | 0 / 490 | interpolated (every tick an estimate) | manifest has no anchors: for this slot | NEVER | opus+codex |
| APr | Jenkinson | 859 / 5 | gloss-aligned, Sonnet gloss + Opus verify, pre-line-bulk (Jun-Jul 2026) | bb23f68d6a 2026-06-21 | yes | opus+codex |
| APr | Owen | 0 / 814 | interpolated (every tick an estimate) | manifest has no anchors: for this slot | NEVER | opus+codex |
| AthPol | Kenyon | 298 / 0 | one tick per TLG section (298), not per Bekker line | a8b8f27b3b 2026-11-07 | NEVER | - |
| Aud | Loveday-Forster | 85 / 0 | gloss-aligned, Haiku gloss + Opus verify, line-bulk rule (2026-10-25 batch) | 4b3570f267 | yes | haiku |
| Cael | Stocks | 683 / 12 | gloss-aligned, Haiku gloss + Opus verify, line-bulk rule (2026-10-25 batch) | 3788576954 2026-10-25; sources/cael-stocks/anchors.yaml | yes | haiku |
| Cat | Edghill | 236 / 0 | Opus phrase pinning 2026-06-18 onto line-1/5/10 grid (NOT the gloss aligner) | 7bf1ba82fe; anchors from Ackrill-stamp keying 5487314dcc 2026-06-16; no Cat gloss map in alignment-results/ | NEVER | opus+codex |
| Cat | Owen | 0 / 236 | interpolated (every tick an estimate) | manifest has no anchors: for this slot | NEVER | opus+codex |
| Cat | Taylor | 236 / 0 | Opus phrase pinning 2026-06-18, "Greek-grounded verified pass" (NOT the gloss aligner) | 6636c2b543; text re-edited 05a377fb58 2026-11-07 | NEVER | opus+codex |
| Col | Loveday-Forster | 121 / 1 | gloss-aligned, Haiku gloss + Opus verify, line-bulk rule (2026-10-25 batch) | f39ac51368 2026-10-25 | yes | haiku |
| DA | Smith | 489 / 0 | gloss-aligned, Sonnet gloss + Opus verify, pre-line-bulk (Jun-Jul 2026) | 53597705e2 2026-07-06 (+5b pass) | yes | haiku |
| DA | Wallace | 424 / 0 | UGARIT machine word aligner (Tier 1), not human-reviewed | f6b2342395 2026-08-11; manifests/DA.yaml | NEVER | haiku |
| DM | Forster | 167 / 3 | gloss-aligned, Haiku gloss + Opus verify, line-bulk rule (2026-10-25 batch) | 4b3570f267 | yes | haiku |
| DivSomn | Beare | 31 / 0 | gloss-aligned, Sonnet gloss + Opus verify, pre-line-bulk (Jun-Jul 2026) | 222531ef3d | yes | haiku |
| EE | Solomon | 604 / 10 | gloss-aligned, Haiku gloss + Opus verify, line-bulk rule (2026-10-25 batch) | 4b3570f267 (EE.yaml + EE-public.yaml) | yes | haiku |
| EN | Rackham (Loeb) | 351 / 974 | TEI milestones: column start + ~line 20 real, rest interpolated | manifests/EN.yaml; stage1_english | NEVER | haiku |
| EN | Peters | 0 / 1327 | interpolated (every tick an estimate) | manifest has no anchors: for this slot | NEVER | opus |
| EN | Ross (secondary) | 1322 / 5 | gloss-aligned, Sonnet gloss + Opus verify, pre-line-bulk (Jun-Jul 2026) | EN_ross_gloss_map.json, shipped 2026-06-17 | yes | opus |
| EN | Ostwald | 1297 / 30 | printed inline Bekker markers (stage1_ostwald) | ostwald-ethics.md; stage1_ostwald.py | NEVER | opus+codex |
| GA | Platt | 1195 / 17 | gloss-aligned, Haiku gloss + Opus verify, line-bulk rule (2026-10-25 batch) | 4b3570f267 | yes | haiku |
| GC | Joachim | 383 / 0 | gloss-aligned, Sonnet gloss + Opus verify, pre-line-bulk (Jun-Jul 2026) | e05157386c 2026-06-23 | yes | haiku |
| HA | Thompson | 2276 / 13 | gloss-aligned, Sonnet gloss + Opus verify, pre-line-bulk (Jun-Jul 2026) | b2ab490af4 2026-06-22; 5b Bk 7-9 later | yes | haiku |
| IA | Farquharson | 159 / 0 | gloss-aligned, Haiku gloss + Opus verify, line-bulk rule (2026-10-25 batch) | 4b3570f267 | yes | haiku |
| Insomn | Beare | 62 / 0 | gloss-aligned, Sonnet gloss + Opus verify, pre-line-bulk (Jun-Jul 2026) | 222531ef3d; anchor_cuts later | yes | haiku |
| Int | Edghill | 60 / 75 | 68 Ackrill-stamp anchors + 42 Sonnet-4.6 gloss ticks (one pass, no verify named), trimmed to 51 anchors | 2521e1d2de, 37666dbf0f 2026-06-21; Int_edghill_gloss_map.json | partly (single pass) | opus+codex |
| Int | Owen | 0 / 136 | interpolated (every tick an estimate) | manifest has no anchors: for this slot | NEVER | opus+codex |
| Int | Taylor | 136 / 0 | hand: John anchored every tick, 2026-11-07 (earlier gloss pass 62de82a49c 2026-06-21) | aa31688a69; Int_taylor_gloss_map.json | superseded by hand | opus+codex |
| Isa | Owen | 20 / 93 | no Bekker ticks (Busse page gutter, suppressed in reader) | manifests/Isa.yaml | n/a | haiku |
| Juv | Ross | 208 / 1 | gloss-aligned, Sonnet gloss + Opus verify, pre-line-bulk (Jun-Jul 2026) | 222531ef3d 2026-06-22 | yes | haiku |
| Lin | Joachim | 80 / 32 | Joachim's printed margin numbers read from the scan | 94620676fe 2026-09-29 | NEVER | haiku |
| Long | Ross | 44 / 0 | gloss-aligned, Haiku gloss + Opus verify, line-bulk rule (2026-10-25 batch) | 4b3570f267 | yes | haiku |
| MA | Farquharson | 104 / 0 | gloss-aligned, Haiku gloss + Opus verify, line-bulk rule (2026-10-25 batch) | 4b3570f267 | yes | haiku |
| MM | Stock | 510 / 5 | Stock's printed margins (manifest) | 9997831365 2026-11-06 | NEVER | - |
| MXG | Loveday-Forster | 106 / 1 | gloss-aligned, Haiku gloss + Opus verify, line-bulk rule (2026-10-25 batch) | f39ac51368 | yes | haiku |
| Mech | Forster | 208 / 1 | gloss-aligned, Haiku gloss + Opus verify, line-bulk rule (2026-10-25 batch) | 4b3570f267 | yes | haiku |
| Mem | Beare | 57 / 3 | gloss-aligned, Sonnet gloss + Opus verify, pre-line-bulk (Jun-Jul 2026) | 222531ef3d | yes | haiku |
| Meta | Ross (public primary) | 1826 / 12 | gloss-aligned, Sonnet gloss + Opus verify, pre-line-bulk (Jun-Jul 2026) | 0f54bd5bbd 2026-06-20; wired c36076617a 2026-10-25 | yes | haiku |
| Mete | Webster | 806 / 5 | gloss-aligned, Sonnet gloss + Opus verify, pre-line-bulk (Jun-Jul 2026) | 6281333cc8 2026-06-24 (two-tier correction) | yes | haiku |
| Mirab | Dowdall | 341 / 3 | gloss-aligned, Haiku gloss + Opus verify, line-bulk rule (2026-10-25 batch) | 4b3570f267 | yes | haiku |
| Oec | Forster | 164 / 8 | gloss-aligned, Haiku gloss + Opus verify, line-bulk rule (2026-10-25 batch) | 4b3570f267 | yes | haiku |
| PA | Ogle | 937 / 8 | gloss-aligned, Haiku gloss + Opus verify, line-bulk rule (2026-10-25 batch) | 4b3570f267 | yes | haiku |
| Phgn | Loveday-Forster | 141 / 9 | gloss-aligned, Haiku gloss + Opus verify, line-bulk rule (2026-10-25 batch) | f39ac51368 | yes | haiku |
| Phys | Hardie-Gaye | 1252 / 6 | gloss-aligned, Sonnet gloss + Opus verify, pre-line-bulk (Jun-Jul 2026) | 75c56b8bba 2026-06-22 | yes | haiku |
| Plant | Forster | 265 / 1 | Forster's printed margin numbers | b7b2617013 2026-11-06 | NEVER | - |
| Poet | Fyfe | 257 / 0 | gloss-aligned, Sonnet gloss + Opus verify, pre-line-bulk (Jun-Jul 2026) | 90aa66b6e6 2026-06-24 + 63d41aa2 (8 human pins) | yes | opus |
| Poet | Butcher | 0 / 236 | interpolated (every tick an estimate) | manifest has no anchors: for this slot | NEVER | opus |
| Pol | Jowett-Ross | 1546 / 61 | gloss-aligned, Sonnet gloss + Opus verify, pre-line-bulk (Jun-Jul 2026) | d3222471b8 2026-06-17 (+ audit rounds); Pol-public.yaml | yes | haiku |
| Pol | Ellis | 0 / 1600 | interpolated (every tick an estimate) | manifest has no anchors: for this slot | NEVER | haiku |
| Prob | Forster | 1518 / 271 | Forster's printed margin numbers | 5d2568f58e 2026-11-06 | NEVER | - |
| Rhet | Freese (Loeb) | 261 / 761 | TEI milestones, rest interpolated | manifests/Rhet.yaml | NEVER | haiku |
| Rhet | Roberts | 0 / 1028 | interpolated (every tick an estimate) | manifest has no anchors: for this slot | NEVER | haiku |
| RhetAl | Forster | 472 / 0 | Forster's printed margin numbers | 7899555541 2026-11-06 | NEVER | - |
| SE | Pickard-Cambridge | 350 / 3 | gloss-aligned, Sonnet gloss + Opus verify, pre-line-bulk (Jun-Jul 2026) | 78eeef7516 2026-06-23 | yes | opus |
| SE | Owen | 0 / 326 | interpolated (every tick an estimate) | manifest has no anchors: for this slot | NEVER | opus |
| Sens | Beare | 176 / 16 | gloss-aligned, Sonnet gloss + Opus verify, pre-line-bulk (Jun-Jul 2026) | 222531ef3d | yes | haiku |
| Somn | Beare | 70 / 0 | gloss-aligned, Sonnet gloss + Opus verify, pre-line-bulk (Jun-Jul 2026) | 222531ef3d | yes | haiku |
| Spir | Dobson | 80 / 0 | Dobson's printed margin numbers | 2d20a37c61 2026-11-06 | NEVER | - |
| Top | Pickard-Cambridge | 1066 / 8 | gloss-aligned, Haiku gloss + Opus verify, line-bulk rule (2026-10-25 batch) | 4b3570f267 2026-10-25 | yes | opus |
| Top | Owen | 0 / 1020 | interpolated (every tick an estimate) | manifest has no anchors: for this slot | NEVER | opus |
| VV | Solomon | 44 / 1 | gloss-aligned, Haiku gloss + Opus verify, line-bulk rule (2026-10-25 batch) | f39ac51368 | yes | haiku |
| Vent | Forster | 12 / 0 | gloss-aligned, Haiku gloss + Opus verify, line-bulk rule (2026-10-25 batch) | 4b3570f267 | yes | haiku |

rows: 63


## Part 2. Column-start ticks

### Cause, with evidence

**Data fault. The reader is not at fault.**

1. **The cut.** `pipeline/aristotle_pipeline/stage1_ross.py:build_chunks` (lines 523-540) sets each column's English start. It uses the anchors file's line-1 offset only if an align map is passed in; otherwise `cut = _snap(text, round(len(text) * cum / total), cuts[-1])`. That is the share of Greek lines up to the column, turned into a character position, then moved to the nearest sentence end (`_snap`, line 387: sentence boundary first, then word). So a column's English opens at a sentence start near an estimate, not where the Greek's line 1 is.
2. **The caller never passes a map.** `stage1_archive.py:build_english` (line 330) builds the map from the anchors' `{column}1` entries only when the manifest sets `anchor_cuts: true`. Six manifests do (Lin, Insomn, Plant, RhetAl, Spir, Prob). The other 37 archive primaries do not. `_resolve_anchors` then runs after the cut and can only place ticks inside the chunks it was given. The Lin commit `94620676fe` states this: "An anchors file alone cannot move a primary translation's column breaks."
3. **Line 1 is pinned to the chunk start.** `stage1_english.py:add_bekker_gutter` (lines 182-183) does `reals.setdefault(first_line, 0)`: unless an anchor found a later line at offset 0, line 1 sits at offset 0 of the chunk. The gloss pipeline also omits the `column`-tier (line-1) ticks (`alignment-status.md`, APr entry: "`add_bekker_gutter` pins each column's first line structurally"). Result: the line-1 tick is wherever the sentence snap fell.
4. **Cat anchors repeat the error.** `sources/cat-edghill/anchors.yaml` entry `5b1` reads "For instance, should any one explain how long an action was", which is the first words of the cut chunk 5b (dist `Cat/book-01.json`, segment `1:5b`: tick 1 at offset 0, tick 5 at offset 61). The 5b4-5 Greek matches that phrase; line 1 belongs near the end of the 5a chunk. Opus pinned the 236 phrases inside already-cut chunks, so the line-1 phrase cannot sit earlier than the chunk. In dist, 24 of 30 Cat column-start ticks sit at offset 0.
5. **Display.** `shared/components/Reader.svelte` `joinFlow` (~line 1022) only tags a part with `column` when `p.n === 1`; it places no tick itself. In dist, the line-1 tick is at offset 0 in 100% of non-`anchor_cuts` primary pieces except Cat (24/30), Pol (96/177) and MM (40/62), where a hand anchor sits later. The reader draws what the data holds.
6. **Sentence snap, measured.** In the 2,266 column starts of the non-`anchor_cuts` primary slots, the previous English piece ends in terminal punctuation or the piece opens a paragraph in 2,266 (100%). In the six `anchor_cuts` works it is 94 of 327 (29%), so their cuts fall mid-sentence, as the Greek columns do.

The fault runs in both directions. When the snap lands after the true start, line 1's tick is late (Cat 5b: +3.1 lines). When it lands before, the chunk opens with English of the previous column and line 1 is early (Cat 8b: -3.4; 14b: -2.3). John's note describes the late case.

### Test

For each English piece whose first tick is Bekker line 1 (`column_starts.py`):

- `r` = median English characters per Greek line over consecutive real ticks at least 4 lines apart (needs 2 such pairs, else "untestable");
- `late_lines = (n_a - 1) - (offset_a - offset_1) / r`, where `a` is the first real tick after line 1.

Positive: the English between lines 1 and `n_a` is shorter than the column's norm, so the column's English begins late. Negative: it begins early. Flag `|late_lines| >= 2` (and `>= 3` for the clear cases). **Noise baseline**: the same deviation for interior 5-line intervals of the same pieces (3.2% of intervals differ by 2 lines or more across the treated works). **Control**: the six `anchor_cuts` works, whose cuts are not snapped. This test uses no Greek-English judgement. It measures how well line 1's tick fits the column's own tick spacing, so a column with dense non-uniform translation can flag falsely (the baseline estimates how often).

**Check against John's list** (`unmet-pairs-text.txt`, 13 line-1 pairs: Cat 5b, 8b, 14b; Pol 1259a; DA 416a, 421b; Meta 981b, 983b, 985a, 985b, 986a; Poet 1450a, 1461b): 8 flag at 2 lines or more (Cat 5b +3.1, 8b -3.4, 14b -2.3; DA 416a -2.2; Meta 983b +3.1, 985a -3.8, 986a +2.8; Poet 1461b +2.9); 3 more sit at 1.7-2.0 (Meta 981b, 985b; Poet 1450a); 2 do not (Pol 1259a 0.9; DA 421b 0.3). The test finds most of his cases and is not exact.

### Corpus count (English primaries and any slot with real ticks)

Treated works (all except the six `anchor_cuts` works), column starts tested **2,442** of 2,610 pieces:

| Measure | Treated | Control (`anchor_cuts`, 303 tested) | Interior-interval baseline |
|---|---|---|---|
| `\|late\| >= 2` lines | **565 (23%)** | 18 (6%) | 3.2% |
| `\|late\| >= 3` lines | **266 (11%)** | 4 (1%) | - |

Net of noise: about 420-490 column starts at 2 lines or more, about 235-260 at 3 lines or more. Per work and slot (all rows; `-` = no real ticks to test, i.e. interpolated or section-only):

| work/slot | col-start pieces | tested | abs late >=2 lines | >=3 lines | baseline: interior 5-line intervals off by >=2 |
|---|---|---|---|---|---|
| APo / english | 59 | 59 | 17 (29%) | 6 (10%) | 5.5% |
| APo / ross | 60 | 0 | - | - | - |
| APo / third | 60 | 0 | - | - | - |
| APr / english | 90 | 90 | 27 (30%) | 14 (16%) | 4.0% |
| APr / ross | 90 | 0 | - | - | - |
| AthPol / english | 69 | 0 | - | - | - |
| Aud / english | 9 | 9 | 3 (33%) | 1 (11%) | 0.0% |
| Cael / english | 92 | 90 | 19 (21%) | 8 (9%) | 3.2% |
| Cat / english | 30 | 30 | 5 (17%) | 3 (10%) | 8.0% |
| Cat / ov:owen | 30 | 0 | - | - | - |
| Cat / ross | 25 | 22 | 5 (23%) | 2 (9%) | 1.8% |
| Col / english | 18 | 18 | 6 (33%) | 2 (11%) | 5.3% |
| DA / english | 67 | 67 | 9 (13%) | 6 (9%) | 3.2% |
| DA / ross | 2 | 2 | 0 (0%) | 0 (0%) | 0.0% |
| DM / english | 22 | 22 | 6 (27%) | 4 (18%) | 1.8% |
| DivSomn / english | 4 | 4 | 1 (25%) | 0 (0%) | 0.0% |
| EE / english | 72 | 70 | 23 (33%) | 8 (11%) | 2.0% |
| EN / english | 174 | 0 | - | - | - |
| EN / ov:peters | 174 | 0 | - | - | - |
| EN / ross | 174 | 124 | 4 (3%) | 3 (2%) | 0.9% |
| EN / third | 174 | 123 | 5 (4%) | 2 (2%) | 3.1% |
| GA / english | 143 | 140 | 52 (37%) | 33 (24%) | 4.5% |
| GC / english | 50 | 50 | 10 (20%) | 4 (8%) | 2.3% |
| HA / english | 291 | 285 | 73 (26%) | 30 (11%) | 3.0% |
| IA / english | 20 | 20 | 1 (5%) | 0 (0%) | 2.4% |
| Insomn / english (anchor_cuts) | 9 | 8 | 1 (12%) | 0 (0%) | 5.3% |
| Int / english | 16 | 8 | 1 (12%) | 1 (12%) | 25.0% |
| Int / ov:owen | 18 | 0 | - | - | - |
| Int / ross | 18 | 10 | 1 (10%) | 0 (0%) | 12.5% |
| Isa / english | 20 | 0 | - | - | - |
| Juv / english | 26 | 26 | 6 (23%) | 4 (15%) | 2.7% |
| Lin / english (anchor_cuts) | 10 | 10 | 0 (0%) | 0 (0%) | 0.0% |
| Long / english | 6 | 5 | 1 (20%) | 1 (20%) | 0.0% |
| MA / english | 14 | 12 | 1 (8%) | 0 (0%) | 4.9% |
| MM / english | 62 | 62 | 9 (15%) | 7 (11%) | 0.8% |
| MXG / english | 14 | 14 | 4 (29%) | 1 (7%) | 2.9% |
| Mech / english | 20 | 20 | 4 (20%) | 2 (10%) | 1.0% |
| Mem / english | 8 | 7 | 5 (71%) | 4 (57%) | 9.7% |
| Meta / english | 221 | 216 | 58 (27%) | 25 (12%) | 2.1% |
| Mete / english | 102 | 101 | 28 (28%) | 11 (11%) | 4.1% |
| Mirab / english | 27 | 25 | 3 (12%) | 3 (12%) | 1.3% |
| Oec / english | 22 | 21 | 15 (71%) | 12 (57%) | 8.7% |
| PA / english | 117 | 116 | 37 (32%) | 15 (13%) | 4.6% |
| Phgn / english | 19 | 17 | 11 (65%) | 9 (53%) | 4.6% |
| Phys / english | 161 | 158 | 38 (24%) | 16 (10%) | 2.2% |
| Plant / english (anchor_cuts) | 30 | 27 | 1 (4%) | 1 (4%) | 1.1% |
| Poet / english | 30 | 30 | 5 (17%) | 2 (7%) | 4.9% |
| Poet / ross | 30 | 0 | - | - | - |
| Pol / english | 177 | 169 | 19 (11%) | 6 (4%) | 3.8% |
| Pol / ross | 180 | 0 | - | - | - |
| Prob / english (anchor_cuts) | 218 | 196 | 14 (7%) | 3 (2%) | 0.5% |
| RhetAl / english (anchor_cuts) | 54 | 52 | 2 (4%) | 0 (0%) | 2.8% |
| Rhet / english | 131 | 0 | - | - | - |
| Rhet / ross | 133 | 0 | - | - | - |
| SE / english | 40 | 38 | 7 (18%) | 2 (5%) | 1.4% |
| SE / ross | 40 | 0 | - | - | - |
| Sens / english | 28 | 24 | 5 (21%) | 4 (17%) | 8.0% |
| Somn / english | 8 | 8 | 4 (50%) | 2 (25%) | 2.4% |
| Spir / english (anchor_cuts) | 12 | 10 | 0 (0%) | 0 (0%) | 3.4% |
| Top / english | 126 | 124 | 37 (30%) | 13 (10%) | 2.7% |
| Top / ross | 124 | 0 | - | - | - |
| VV / english | 4 | 4 | 0 (0%) | 0 (0%) | 0.0% |
| Vent / english | 2 | 2 | 0 (0%) | 0 (0%) | 0.0% |

CONTROL (anchor_cuts) | ctrl | 333 | 303 | 18 (6%) | 4 (1%) | 1.4% |
TREATED (all other tested) | treated | 2610 | 2442 | 565 (23%) | 266 (11%) | 3.2% |
sentence-start share, non-anchor_cuts english slots (2266, 2266)
sentence-start share, anchor_cuts (94, 327)

Worst treated primaries by share at 2 lines or more (tested 10 or more): Oec 15 of 21, Phgn 11 of 17, GA 52 of 140 (24% at 3 lines), PA 37 of 116, EE 23 of 70, Top 37 of 124, APr 27 of 90, Meta 58 of 216, HA 73 of 285, Mete 28 of 101, Phys 38 of 158. Mem is 5 of 7 (small). EN Ross and EN Ostwald are low (3-4%): Ross is cut from the aligner map, Ostwald from its printed marks.

### Proposed fix (not made)

1. **Pipeline, general:** in `stage1_archive.py:build_english`, when the anchors file has no `{column}1` entry, build the column cut from the ticks it does have. For each column, extrapolate the first real tick `(n_a, offset_a)` back to line 1 at the column's own rate `r` (as the test above does), bound it between the previous column's last real tick and `offset_a`, and snap it to a word, not a sentence (a variant of `_snap` / `_snap_word`). Feed those cuts to `build_chunks` through the existing `align_map` shape that `_column_starts` already returns. Add a test first: build Cat 5a/5b and assert the 5b chunk opens with "...apply quantitative terms to other things" (or the Greek-matching words).
2. **Anchors, Cat/Int and the 6 hand-keyed works:** correct the 30 Cat line-1 phrases (Edghill and Taylor) and the Int ones, then set `anchor_cuts: true` in `manifests/Cat.yaml` and `Cat-public.yaml` (as Lin does).
3. **Gloss pipeline:** have `tools/gloss_map_to_anchors.py` emit the `column`-tier entry it now omits, with the aligner's window drawn across the cut (its context must include the end of the previous chunk), then set `anchor_cuts: true` per work. `anchor_cuts` already raises when a phrase is not found once and when a cut fails to take (`build_english`, lines 380-387), so a bad phrase stops the build.
4. **Reader:** no change.

Order by yield: HA, Meta, GA, Phys, Top, PA, APr, Mete, EE hold 375 of the 570 flagged English-slot starts (66%).
