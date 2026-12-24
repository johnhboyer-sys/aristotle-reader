# Handoff: word links on the site (the Ethics in Ostwald)

Track: the reader feature built from the alignments of `HANDOFF-WORDHOVER.md`. Branch `claude/word-hover-site`, from main at
f2b5ca73 (which is also what `deploy/2026-12-24` put live). **Not merged, not deployed, no pull request:** each needs John's
own yes. He would like it in an update he announces on Saturday 26 December 2026; the cutoff is Friday evening, Central.
If it is not ready it goes out later.

## Where it stands (2026-12-24)

- **Data: done.** All ten books: 91,103 links, all kept, none moved, none dropped. Ostwald's words have not changed since the
  alignments were made; 17 Greek words had a final sigma corrected and keep their links.
- **Reader: done behind the switch**, tested in Chromium at 402x714, 714x402 and 1280x800. **Not tested in Safari or
  Firefox**, and John's phone is Safari.
- **Waiting for John:** the design choices, the sample check, a try of the preview, the explainer's wording, and an outside
  review (`docs/word-links/REVIEW-PROMPT.md`), which his process requires before this is called done.

| Page (private to John) | Link | Answers |
|---|---|---|
| Design path, five choices | https://claude.ai/artifact/M1kY5Nc6ayQV2XtKFbkX7w | db `rulings`, docs `a`-`e`, {choice} |
| The real reader to try | https://claude.ai/artifact/WAYbSyneMc3i1QaMuHV2CF | none |
| Sample check, 60 units, seed 20261224 | https://claude.ai/artifact/Hb3TAW8PrzkPpBfSSeKHYZ | db `checks`, {v, why} |

## The choices on the design page, and what is built now

Built to the recommendation in each case. If he rules otherwise, change it here:

- **a, short name:** "Word links" (`LINKS_SHORT` in Reader.svelte; also the link on the work page, `Landing.astro`, and the
  text of `word-links.astro`). The long form, "Greek–English word links", is `LINKS_LONG`. The long form does not fit on
  Ostwald's line on the work page.
- **b, the note:** one note, "New in Aa: Word links, Level columns", while the Level columns note is due (to 6 January);
  "New in Aa: Word links" for a reader who closed that one. Once a device (`reader-word-links-notice`). It has no end date.
- **c, the three marks:** a key under the switch in Aa while it is on, with a link to the explainer.
- **d, place:** under Greek / Both / English, at the top of Aa.
- **e, a translation without links:** no row. The setting is remembered. The row shows only in Both view.

**Desktop clicks** follow his proposal (point lights, first click holds, second opens the dictionary). He wants to try it
before settling it.

## How it works

- **Source:** `pipeline/data/word-links/EN/ostwald.json`, 115 chapter groups (VI.1-2 joined), made by
  `docs/mockups/2026-11-18-word-hover/production/freeze_word_links.py` from `merged3/` and John's I.3, I.4, I.5. The English
  is one hash per word, never text.
- **Converter:** `pipeline/aristotle_pipeline/word_links.py`, run at the end of stage 7, or alone:
  `cd pipeline && uv run python -m aristotle_pipeline.word_links`. Writes `build/dist/EN/word-links/ostwald-NN.json`, then
  reads each file back and checks it against the book file with separate code. A book that keeps under 97% of its links fails.
- **Positions** are chapter word numbers, so Bekker numbers and column starts can move freely (`claude/bekker-rehearsal`).
- **Reader:** `shared/lib/word-links.ts` counts the words on the page and checks every one. A changed word loses its links; a
  chapter with a word added or lost inside it goes dark whole until the data is rebuilt.
- **Only translations with `wordLinks: true`** in `works.ts` and an entry in `CLEARED` in `word_links.py` get links. Never add
  a gated translation.

## To release it

1. John's yes to merge, then to deploy.
2. `build/dist` must hold the word-link files **before** the site is built and deployed. A deploy that reuses a copy of live's
   data does not have them: run the converter command above first. Without them the switch shows and says the links could not
   be loaded.
3. After the deploy, check `https://aristotle-data.johnhboyer.com/EN/word-links/ostwald-01.json` answers 200.
4. If `claude/bekker-rehearsal` is merged first, run the converter again; it should still report 0 dropped.

## Learned

- **The November book files the cuts came from** are in the GitHub release `deploy/2026-12-12`
  (`aristotle-reader-deploy-2026-12-12.tar.gz`, `./data/EN/`), not only on John's laptop. The live copies were replaced at
  17:09 UTC on 24 December. Their sha256 match `production/fable/src-2026-12-11.sha256`. `cut.py` on them rebuilds all 112
  merged cuts and I.3-I.5: every Greek word covered once, no English number out of range. `production/check_cuts_sense.py`
  shows the numbering is right: 79% of Literal links agree with a word list built from the other chapters, 15% if every number
  is shifted by one, and no chapter does as well shifted.
- **Never put a space in a span of its own.** It stops the browser hyphenating the next word and made a phone page 2% longer.
  With words and punctuation wrapped, a book moves by one line at most when links go on.
- **A word needs a `:hover` rule to take a tap.** Without one, touch browsers hand a tap near a footnote number to the number.
- **With Level columns on, the arrow is rarely needed:** in Book I, 0 of 1,030 words tried on a computer and 19 of 954 on a phone
  had their English off the screen.
- **A fault already on the live site, not touched here:** where a translation breaks exactly at a Bekker column and the Greek
  chapter runs a few words over, the page prints the next chapter's opening twice (`pieceCont` in Reader.svelte falls back to
  the first piece). Seen at NE VI.12 and VIII.5 in Ostwald. By the data, up to 14 places: 12 in the Ethics (Ross, Ostwald, Peters)
  and 2 in the Rhetoric.
- **Accuracy, recomputed** on I.4 and I.5 against John's corrections (Literal exactly right / wrong word lit / word missing,
  per 100 units): three models 89/3/8 and 92/3/5; two models 83-90 / 0-3 / 9-17. Three models did 102 of 217 passages, two did
  115: Books II, III, IV and X are all two-model.

## Checks

- `cd pipeline && uv run pytest`; `cd shared && npx vitest run`; `cd app && npx vitest run`.
  `s1-round3-real.test.ts` fails off John's Mac, on main too (it writes to `/private/tmp`). The `level-columns-smooth` timing
  test can fail when suites run side by side.
- With the dev server on port 4395 (`cd app && npx astro dev --port 4395`), from the repo root:
  `node docs/word-links/tools/books.mjs [plain|phone|nolevel|running|compare] [books]` (every link found, and what moves);
  `node docs/word-links/tools/flow.mjs <folder for pictures>` (the phone and desktop paths);
  `node docs/word-links/tools/same.mjs` (switch off against main, main served on 4396).
  `PW_FROM` names a file beside a Playwright install.
- `docs/word-links/tools/pack.py` packs a build into the private preview; `proto.js` and `shoot.mjs` drew the design page.
