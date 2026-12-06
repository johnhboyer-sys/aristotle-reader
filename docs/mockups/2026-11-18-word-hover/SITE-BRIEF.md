# Brief: word alignment on the site (Bekker placement and hover), 2026-12-04

You are a child session of the word-hover lead session (worktree `.claude/worktrees/word-hover-i3`, branch `claude/word-hover-i3-score`). Report to it with SendMessage (find it with ListAgents) at each stopping point: what you built, the branch, the numbers. It relays to John. John may also talk to you directly; give him any manual step once, short.

## What John asked (2026-12-04)

"Start/resume work on how the alignment is to be used for both bekker number placement (I'd assume it gets us closer than we were before?) and how to display it online. Get okay enough feature up with experimental label up and then refine later? Or wait til each has been checked? I'm leaning towards former." Then: "But I do need to check the outputs here."

Reading: build toward an experimental release, labelled as such, and refine after. Nothing goes live until John has checked the outputs. So part of the work is giving him a fast way to check them (pictures and tap rulings in an artifact, no typing), before any deploy.

## Read first

- `docs/mockups/2026-11-18-word-hover/PROCESS.md` (method, rulings) and `SITE-PLAN.md` (the 2026-11-23 plan: data file per book, converter + gates, reader changes, decisions for John). Start from that plan, don't redo it. Its §6 holds John's placement rulings of 2026-12-05 (switch, label, work page, phone tap); build to them.
- `HANDOFF-WORDHOVER.md`, State section, on branch `claude/word-hover-i3-score` (what is aligned, by which models).
- Repo `CLAUDE.md` (build/deploy invariants, gate rule: write the failing case first, a gate must say when it examined nothing).

## What exists (alignments are word links, Greek token → English word numbers in a frozen cut)

- **Two-model production (Literal = Opus ∩ Codex), ready to use:** Nicomachean Ethics in Ostwald, all ten books (`production/merged3/`, 112 cuts; John's golds for I.3–I.5); Categories and De Interpretatione in Edghill, Taylor, and Owen (`production/organon/merged/`, by Bekker column).
- **Opus only so far (Codex queued):** Prior and Posterior Analytics (Codex 393 of 862 Organon files), Topics and Sophistical Refutations (Pickard-Cambridge, Owen), the Ethics in Ross and Peters, the Poetics (Fyfe, Butcher; under way).
- Cuts (the English word numbering) are off git in `~/Developer/word-hover-cuts/` (README there). Never re-cut a chapter from the live site: map old cut words onto current text instead, as SITE-PLAN §2 says.
- Measured accuracy (held-out I.4/I.5, reader-visible): the two-model rule lights a wrong English word in ~2% of units; 9–15% of units miss a Literal word. No production chapter has been checked by John.

## Part A: Bekker placement

John's question: does the word alignment put Bekker line numbers in the English closer than the live corpus does? It has not been shown yet. The one test so far (Haiku v5 links, Ostwald Book I, 36 lines with printed margin numbers, `test-bekker/`; the bulk rule in memory "bekker-tick-pegs-to-line-bulk"): live corpus 58.3% of ticks in the printed line, Haiku links 50–53%. That was Haiku, not the production O∩C links.

1. Score the production links (Ostwald Book I, O∩C, merged3) against the same 36 printed lines, by the bulk rule, beside the live ticks. Then any other printed-margin gold that exists (memory "marginal-numbers-from-the-printed-page").
2. If the links win, propose where they replace the live ticks (which works, which translations), with the numbers. If they don't, say so and stop Part A; don't tune toward the gold.
3. Stacked ticks (>5% sharing an offset in a chapter) flag a bad alignment: report them.

## Part B: hover on the reader, experimental

Follow SITE-PLAN §1–§4, first scope Ethics Ostwald (all books) plus Cat/Int, the two-model works. Opus-only works wait for Codex.

- Design first, as pictures: the marking options on the real reader page, phone landscape included, in an artifact John rules by tapping (memories: show-design-options-dont-describe, rulings-in-artifact-only, design-bar-is-the-vase). The "experimental" mark is a label, nothing more: no explainer text in the reader (memory no-explainer-text-in-reader).
- The reader has a vision-impaired user on a phone in landscape: tap, not hover; never shrink type or tap targets.
- Converter + gates, data file per book (offsets and single words only; no translation prose in git or in new files beyond what the site already serves; gated translations never get a file).
- The check surface for John: a sample of real passages with the lit words shown, where he taps right / wrong / unsure per unit. Size the sample so his taps say something about the error rate (state the interval).
- Reader code on a branch from origin/main in your own worktree. Svelte styles go in global.css/b.css (memory svelte-styles-dead-in-built-site). `shared/` is copied to the Plato and Homer readers per hunk, not synced; desktop parity is a follow-up, not a blocker.

## Limits

- No deploy, no push to main, no merge, no API spend, no paid model runs without John's yes. Commit and push your own branch freely.
- Cross-family review (Codex or Grok) of the converter and reader changes before anything is called done. The Codex five-hour window is shared with the lead's alignment loop: ask the lead before a large Codex job.
- Do not touch `docs/mockups/2026-11-18-word-hover/production/` outputs or the lead's running jobs; read them only.
- New track handoff: `HANDOFF-WORDHOVER-SITE.md` at the root of your branch; rewrite it at each stop.
