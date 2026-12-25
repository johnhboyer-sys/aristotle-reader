# Handoff: suggested corrections to word links

Track: readers suggest corrections to the Greek–English word links, and John reviews them. **Explored, not built.**
John saw the mockup and the recommendation on 25 December 2026 and said "Looks good": build the reader's panel and the review page
together, **after the word-links release is out**. No service is set up. Setting one up, merging and deploying each still need his own yes. Branch
`claude/word-link-corrections-explore`. Nothing here belongs in the 26 December release.

## The mockup

- Source: `docs/mockups/2026-12-25-word-link-corrections/`. `build.py` fills `template.html` with a short passage and the site's
  fonts and refuses to write inside the repo, because the built page holds a few lines of Ostwald. The published page is private to John.
- It needs a folder with `EN/book-02.json` (from the live data) and `EN/word-links/ostwald-02.json`
  (`python -m aristotle_pipeline.word_links --dist <folder>`).
- `node check.mjs <page> <folder>` runs both sides in Chromium at 390x760 and 1280x800, light and dark. The rows it accepts were
  run through `apply_corrections` and `convert_book` on Book II: all six applied, 0 links dropped, and a row with a wrong word was refused.
- Not tried: Safari, Firefox, a real phone, a screen reader.

## Proposed shape

- **Reader:** a word held by a tap shows "Suggest a correction". It opens a panel with the Greek sentence and the English sentence in
  large type, each word 44 px. Choose a mark, tap the words, send. A reason is optional, 200 characters. No name or email.
  The panel exists because words in the page's own columns are too small and close to be 44 px targets.
- **Submission:** work, translation, book, chapters, Greek words by line and position, the unit's English before and after with marks,
  the reason, and the first 12 characters of the SHA-256 of the word-link file the reader had. The page can work that out from the file,
  so the release needs no version added.
- **Service:** a second, separate Worker with a D1 database, so the site stays static files. It checks each submission against the published
  word-link file and refuses any whose words or marks do not fit. The bot check loads only when a reader opens the panel.
- **Review:** one card a Greek word, suggestions that agree counted together, those that differ offered as a choice. Behind a login.
- **Into the site:** accepted rows are fetched by a script and added to `ostwald-corrections.json` in an ordinary commit; the converter checks
  them and a deploy publishes them. The service has no write access to the repo.

## Rules for the build

- `why` is fixed text. A reader's own reason is never copied into the repo, into the page, or into a prompt as an instruction. Show it as text only.
- **Word numbers:** the page counts words in today's text and a corrections row counts them in the alignment. They are the same in Book II;
  in VI.11 and VII.4 they are not (and wherever a word is later added or removed). The export script has to map one to the other, and the
  word itself in the row catches a mistake.
- **I.3–I.5 are John's own reading** and `apply_corrections` refuses a row there. A suggestion there can be reviewed, but an accepted one has to be made
  in the source by hand. He may prefer the button not to show in those chapters.
- A move is two rows: the word added to its new Greek word, and `none` for the old one. The review page offers the second.
- Joining or splitting Greek words is not offered to readers. They can say so in the reason.
- A suggestion that already matches the present links closes itself. One sent against older links is shown with a note.

## Later, not now

`kind` in the submission is `word-link`. A Bekker number or another translation would be another kind, with its own panel and its own card, on the same
table, queue and login.
