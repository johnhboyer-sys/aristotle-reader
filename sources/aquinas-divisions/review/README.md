# Fable's review of the drafts, part by part (2026-12-06)

At the owner's request, Fable 5.2 agents read every part of the eleven drafts against the Latin, in 20 sections
(`prep.py` cuts them: `in/<chunk>.txt`, not tracked), findings only, on `BRIEF.md`. Each findings file
`out/<chunk>.json` passes `check.py` (each quote found word for word in its paragraph, each id a part of the section,
the reviewer's count of parts read equal to the section's). `summary.py` counts them and writes `findings.json`.

Fable is a Claude model, as the drafters (Opus) were: this review shares their blind spots. Grok's sample (`../grok/`)
remains the cross-family reading. Nothing here is applied to the drafts; every finding waits on the owner.

432 findings over 9,966 parts: HEADING 221, MISSING 110, LIST 34, PLACE 34, BROAD 21, NESTING 6, NOT-A-PART 6.
Every reviewer judged the parts sound and the faults mostly in headings (pronouns without their nouns, bare labels,
a few that misstate the Latin). The De sensu reviewer read the dividing paragraphs whole and found the rest by script.

General questions the reviews raise, for the owner:
- A counted series one of whose members Aquinas divides further. The draft `check.py` forbids children under a listed
  member (as in the De anima), so the drafters made such series parts, inconsistently; most LIST findings follow.
- Parts Aquinas announces but never reaches (Int II, GC II, Mete III-IV, Pol IV and VII): add them marked as not
  reached, or collapse the one-child levels they leave.
- Closing summaries without an announcement ("Ultimo autem epilogando concludit"): parts or not.
- Meta Books XI-XII: the plan of 11.1.1 against the plan of Book XII (finding on `M4:2`).
