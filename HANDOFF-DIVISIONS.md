# Handoff: Aquinas's divisions of his other eleven commentaries

Written 2026-12-06. Branch `claude/charming-pasteur-j0kmh9` (worktree `.claude/worktrees/commentary`); never main. The wider commentary track is `HANDOFF-COMMENTARY.md`. This file covers only the provisional divisions of Int, APo, Phys, Cael, GC, Mete, Sens, Mem, Meta, EN, and Pol. The De anima division is done and lives in `sources/aquinas-da/division/berquist/`.

## Where it stands

- **Drafts:** all eleven are drafted in `sources/aquinas-divisions/`, which has its own README. There are 9,977 nodes, and `check.py` passes on every work. The drafts page is https://claude.ai/artifact/5KLBDqELVpNqF6ex3VAZy9 (slug `22f3c2a1-15a0-4995-b282-ee7191323ae0`, version `1796540234-67ef`), built by `page.py`.
- **Grok's reading:** Grok read a sample of 275 parts. 86% passed, and 34 heading changes were applied through `grok/fixes.json`.
- **Fable's review:** at John's request, Fable read every part. It found 432 findings across 20 sections, in `review/` (README there). Every file passes `review/check.py`. None of it is applied.
- **Questions for John:** four general questions are on https://claude.ai/artifact/P4zeBpP1d5GjSqMZe2wPV8 (slug `b2b7cdf0-5558-478a-983d-bce9bd028d17`). Its source is `sources/aquinas-divisions/rulings.html`. John said on 12-06: "I'll do tomorrow."
  1. Listed members that Aquinas divides further.
  2. Parts Aquinas announces where a continuator finished the work.
  3. Closing summaries Aquinas doesn't announce.
  4. Which plan to follow for Metaphysics XI–XII.
- **Open comment thread (unanswered):** thread `a89239dc` on the drafts page, John's "Enunciation??" on the Int root heading. I offered three choices: "statement" (recommended), "enunciative speech", or keeping "enunciation". 52 of the 192 Int headings use the word.

## Next, in order

1. **Read the rulings.** The page writes `rulings/q1` … `rulings/q4` (`{choice, at}`) to its db. Read them with `db_get` on slug `b2b7cdf0…`. Saving is untested: if a doc is missing, ask John whether he tapped, then fix the page. Rulings come only from the page or from his explicit word (memory: rulings-in-artifact-only). Read the open thread for the enunciation answer.
2. **Apply the four rulings.**
   - **Q1:** if listed members may have parts, change `check.py`, which now refuses children under an `arg` node. That refusal is why the drafters made counted series into parts, and 34 findings turn on it. Then make the series consistent in every work.
   - **Q2:** the parts to add, with their Latin cues, are proposed in findings `IntGC-Int#0` and `#1`, `IntGC-GC#0`, `Mete#8`, and `Pol#19` and `#20` (`review/findings.json`, by `n`). The continuators' Latin is in `sources/aquinas-latin/continuations/`. The continuators take up Aquinas's announced parts in his words; the evidence is on the questions page.
   - **Q3:** about 200 sentences of this kind; about 40 are already parts.
   - **Q4:** the alternative plan is spelled out in finding `Meta-4#0`.
3. **Build a page for the 432 findings.** Group the findings the general rulings settle and take them off the page. Then give one card per finding, showing the quoted Latin, the current heading, and the proposed fix, with Accept and Reject. No typing. Ruled cards collapse. Use the format in memory `adjudication-ui-rules`.
4. **Apply what John accepts.**
   - `assemble.py` applies only heading changes (`grok/fixes.json`, keeping `en_draft`). Structural changes (new, moved, or re-listed parts) need a mechanism of their own: a checked fixes file that `assemble.py` applies after joining, so the drafts in `out/` stay as the agents wrote them.
   - Then run `python3 -I assemble.py` (it runs `check.py` and `anchor.py`) and `page.py`, and republish the drafts page.
   - Before calling the fixes done, give them a cross-family check (Grok or Codex). Fable and the drafters are both Claude models.

## Facts worth knowing

- **Missing cues:** `prep.py`'s `.txt` digest cut some cues off. The drafter missed those cues and set `ibi` to null. Only 17 parts have a null `ibi` where the paragraph opens "Deinde cum dicit". Most null cues are first members, which need none.
- **The De sensu review is lighter:** that reviewer read the dividing paragraphs whole and found the rest by script. The later reviewers were told not to.
- **The continuators' own parts are not divided:** Cajetan, Peter of Auvergne, and the anonymous authors. Their Latin is in `sources/aquinas-latin/continuations/`.
- **Bekker references are approximate:** each is the start of the Moerbeke passage that holds the cue. Many APo cues aren't found, because Aquinas quotes a different Latin version.
- **The Q2 evidence:**
  - De generatione: the anonymous author opens I.18 with "incipit determinare de quibusdam quae ad haec requiruntur". That answers Aquinas's 1.1.2.
  - Peri Hermeneias: Cajetan opens II.3 with Aquinas's next announced part, from 2.2.1.
  - Politics: Peter of Auvergne opens IV.1 and VII.1 as Aquinas's 3.1.1 said.

## Also done in the same session (recorded in HANDOFF-COMMENTARY.md, not this track)

- **Rowan's Metaphysics against the print:** Isidore's Rowan, Books I–V, checked against the 1961 print's OCR. 60 slips were fixed, so `sources/aquinas-meta-rowan/corrections.json` now holds 209 corrections.
- **Held for John:**
  - Book III §§420–421 repeat §§410–411.
  - §274's division and §§749–750 are missing.
  - 19 places show Isidore's text was revised from the 1961 print. That bears on the rights ruling, which covers only 1961.
- **The 14 other Metaphysics Latin fixes:** Rowan supports 12, 2 are undecidable, and none is contradicted.
- **Possible CT slip, unchecked against a print:** De sensu I lect. 2 reads "inferiorem", probably for "interiorem".
- **Details:** `docs/aquinas-commentary/aquinas-cc-diff-2026-12-05.md`, last section.

## Commands

From `sources/aquinas-divisions/`:
- `python3 -I prep.py`: rebuilds `in/` (not tracked).
- `python3 -I assemble.py`: joins the drafts, applies the fixes and Bekker references, and runs the checks.
- `python3 -I page.py`: rebuilds the page into `page/`, which is not tracked.
- `python3 -I review/prep.py`, `review/check.py <chunk> <file>`, and `review/summary.py`: the review's tools.

## Standing rules for this track

- Pass `model:` explicitly on every spawn, and run Opus at effort high. At most five agents run at once, and each agent's label names its model.
- Cross-family verification is required.
- Use the Oxford comma.
- Follow John's divisio rules in `sources/aquinas-divisions/BRIEF.md`.
- In-copyright English stays in `~/Developer/aquinas-private/`.
