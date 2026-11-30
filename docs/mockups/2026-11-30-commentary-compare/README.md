# Commentary comparison: round 9

Working mockups for the commentary layer (track: `HANDOFF-COMMENTARY.md`): the single-commentary book view (D) and the comparison view (B), on De anima 402a1–13 with Themistius, Philoponus, Simplicius and Aquinas. Not part of the site build.

Round 9 scores (two Claude critics, out of 90): D 90 and 86, B 84 and 90.

## Contents

- `r9/D/index.html`, `r9/B/index.html`: the two pages. Open D in a browser; Compare leads to B and Back returns.
- `data/`: the text (CAG Greek via Open Greek and Latin; Aquinas from Corpus Thomisticum; English drafts made for the mockups) and a log of edits.
- `BRIEF.md`: the design brief and scoring criteria. `RUBRIC-10.md`: the written standard for a 10.
- `accept.js`, `accept2.js`: acceptance tests (Playwright). `shoot.js`: screenshot helper.
- `critiques/`: every critic's report, rounds 0 to 9.
- `ref/`: the original D mockup the owner chose.
- `CODEX-PROMPT.md`: the prompt for an independent Codex review.

## Running the Codex review

From this folder:

```
npm i -D playwright
npx playwright install chromium
codex exec --full-auto "$(cat CODEX-PROMPT.md)"
```

Codex writes `codex-review.md` here. If Chromium will not start inside Codex's sandbox, run the last command with `--sandbox danger-full-access` instead of `--full-auto`; it then runs without Codex's file and network limits, so use it only in this folder.

## Running the tests

`node accept.js r9` and `node accept2.js r9` (the second takes about 20 minutes and runs the first).
