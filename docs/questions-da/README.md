# Aristotle's questions in the De anima: a trial, 23 December 2026

A reading of the whole De anima, passage by passage, and one page made from it: every question he raises, where, the views he weighs, and where he answers.
Private page, not on the site. Everything here was read and checked by Claude only.

| Folder or file | What it is |
|---|---|
| `base.json` | every line, Greek (same letters as `corpus/greek/DA.tsv`) and the Smith that falls on it (line placements of `claude/nice-cerf-75dwsl`) |
| `BRIEF.md`, `CONCEPTS.txt` | how a reader reads and records; the size of a passage: one passage is one move, the stretch that does one thing on one question |
| `trial/` | the two trial chapters (I.1, III.4) and the first brief |
| `readers/a`, `readers/b` | the record by each reader (`B-CC.json`), the questions by stretch (`questions-1a` …), and each reader's list for the whole work (`questions-all.json`) |
| `REGISTER.md`, `SETTLE.md` | the briefs for the whole-work list and for settling the two lists |
| `final/` | the settled entries by share, `questions.json` (all of them), `see.json`, `scholars.json` |
| `aquinas/findings.json` | the comparison with Aquinas's division, made after both readers had finished |
| `check-final/` | the last check, by a reader who had not seen the arguments, and what was changed |
| `page/` | the page and its data |

## A "reader" is a team

Each reader is six Claude agents, one a stretch, and a seventh that made the list for the whole work from the full text. Reader A's agents and reader B's worked in separate folders and saw nothing of each other. Both are the same model, so they can share mistakes; agreement shows that the instructions give steady results, not that the reading is right.

## Agreement

| | |
|---|---|
| Passages | 371 and 379; 321 breaks on the same line |
| What a passage does; whose voice | same on 95% of lines, each |
| Questions listed for the whole work | 166 and 164; 146 are the same question |
| Where first raised | same lines for 144 of the 146 |
| Verdict (answered, in part, open, put off) | same for 127 of the 146 |
| Where answered | 109 have an answer in both lists; 107 of these share a place |

Differences were settled from the Greek, entry by entry (`differed`). In a few places both agreed and were overruled.

## Checks

- `tools/check.py`: every quotation stands word for word at its line, Greek and English; every line of the work is in a passage. `--selftest` plants 12 faults and must catch each.
- `tools/candidates.py`: 151 lines of the Greek have the wording of a question or a puzzle; each reader left 9 uncovered, and none of those raises a question of its own.
- Aquinas: 140 places where he marks a question; none that Aristotle raises was missing from both lists. It gave one more answer place (429b5-9).
- A last check of all 149 entries by a reader who had not seen the arguments: 10 faults, 2 of them serious (`check-final/faults.json`). Each was read against the Greek and mended in `tools/merge.py`.
- `tools/shots.cjs`: the page at three sizes, light and dark. `tools/live-links.cjs`: a spread of its links on the live site.

## Making it again

    AQ_SITE=<site data> python3 -I tools/make_base.py <files of claude/nice-cerf-75dwsl>
    python3 -I tools/merge.py && python3 -I tools/build_page.py
