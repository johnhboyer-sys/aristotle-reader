# Commentary mockups: the book view and the comparison view

Working mockups for the commentary layer (track: `HANDOFF-COMMENTARY.md` at the repo root): the single-commentary book view (D) and the comparison view (B), on De anima 402a1–403a2 with Themistius, Philoponus, Simplicius, Sophonias and Aquinas, and Aquinas's Book II, lect. 16 in the book view. Not part of the site build; the plan for building it is `docs/commentary-build-plan.md`.

- Rounds 0–10 were scored by two Claude critics, out of 90. Round 9: D 90 and 86, B 84 and 90. Round 10: D 87 and 88, B 88 and 87.
- `r11/` is the current version: Aquinas read lecture by lecture, then changes made from the owner's artifact comments (2026-11-30 and 12-01). It was not scored. On 2026-12-22 the book view was matched to the redesigned site. What changed is in `r11/D/NOTES.md`. `r11/rulings/` holds the pictures of the choices still open.
- Published for review (private): the book view of 2026-12-22, https://claude.ai/artifact/8J6rg43dJ357NyPf8Vptha; the open rulings, https://claude.ai/artifact/7c8ch1Hrht3xqw1h8ktZdm. The one John commented on, kept as it was: book view and comparison, https://claude.ai/artifact/83BZEsmwNjTWv5uDPYdMg3 (comment threads: https://claude.ai/code/artifact/38fdf6a3-89ca-427d-9c2f-b9a143cde4f8). `python3 bundle.py r11` builds the publishable copy in `publish/`.

## Contents

- `r9/`, `r10/`, `r11/`: each round's two pages, `D/index.html` and `B/index.html`. Open D in a browser; Compare leads to B and Back returns. All rounds read the same `data/`, the latest.
- `data/`: the text (CAG Greek via Open Greek and Latin; Aquinas from Corpus Thomisticum; Aquinas's English Foster–Humphries, 1951; the Greek commentators' English drafts made for the mockups; Smith and Wallace from the site's data) and `CHANGES.md`, the log of every edit. `lens.js` is the word data for the lens, built by `tools/build_lens.py` from the site's own analyses and lemma map.
- `tools/`: `build_lens.py` (lens data) and `wallace.py` (Wallace's English, each sentence placed by hand at the Greek it renders). Both read site data saved in `tools/sitedata/` (not committed): `DA/book-01.json` as `da-b1.json`, `DA/analyses.json` as `da-analyses.json`, and `lemma-map/{letter}.json` as `lm-{letter}.json`, from https://aristotle-data.johnhboyer.com (use curl). Run them from this folder.
- `AQUINAS-BRIEF.md`: the brief for Aquinas in the book view.
- `BRIEF.md`: the design brief and scoring criteria. `RUBRIC-10.md`: the written standard for a 10.
- `accept.js`, `accept2.js`: acceptance tests (Playwright). `shoot.js`: screenshot helper.
- `critiques/`: every critic's report, rounds 0 to 10.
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

`node accept2.js r11 '^D-|^DATA-'` runs the book view's checks: 82 results, all passing on 2026-12-22. It takes about ten minutes in one process. D-L5 reads the repository's texts, so set `A2_REPO` when running from a copy elsewhere. The comparison view's checks (B-…) fail on r11, since B has not been brought up to D. `node accept.js r11` is the older set: on 2026-12-22 all of it passed for D, and eight checks failed for B, the same eight as before. Retired checks print their reason.
