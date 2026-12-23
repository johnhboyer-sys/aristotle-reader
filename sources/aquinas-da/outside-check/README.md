# Files for the outside check

A model of another family reads the Themistius draft (403a3–403b19), nine sample lectures of Aquinas, and the doubtful placements. The owner pastes each prompt into Grok or Codex and brings the reply back.

- `prompts/`: one block of plain text for each run. Numbers 1 to 5 link to commit `f32671c7`; number 6 was written later and links to its own.
- `read/`: what the reviewer reads first. It holds no answer of ours.
- `answers/`: our answers, which the reviewer opens only after giving its own.
- Written by `docs/mockups/2026-11-30-commentary-compare/tools/aquinas_outside.py`, which also scores a reply against our placement (`score`) and tests itself (`selftest`). Do not edit the files by hand.
- Nothing is changed because of a finding until the owner has ruled on it.
