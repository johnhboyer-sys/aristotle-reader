Review a change in the public repo `johnhboyer-sys/aristotle-reader`, branch `claude/word-card-refine`, against `main`
(`git diff origin/main...origin/claude/word-card-refine`). Report findings only. Do not edit, push, merge or deploy.

Read first: `CLAUDE.md`, then `HANDOFF-WORD-CARD.md`. The owner's decisions are quoted there; don't argue with them, but do say where the code breaks one.
Ignore `docs/word-card/trial/` (throwaway drawings) and `docs/word-card/glosses/`, `docs/word-card/readers/` (notes and scratch scripts).

## Part 1: the phone's word card

Tapping a Greek word at 700px wide or less now opens a small sheet at the foot of the screen in place of a 60%-high panel.
Files: `shared/components/WordPopup.svelte` (the `sheet` branch), `shared/lib/sheet-swipe.ts`, `shared/lib/word-rows.ts`, `shared/components/Reader.svelte`,
`shared/styles/b.css` (the phone block), `shared/__tests__/word-sheet.test.ts`, `docs/word-card/check/phone.cjs`.

What it must do:
1. Opening, late loading and closing the dictionary entry move nothing: not the passage, not the card's own lines.
2. The tapped word is brought clear of the sheet in one movement, and only if it would be hidden. Level columns must not jump.
3. Every word a form could be is listed with its meaning and all its parses, none cut short.
4. An unanalysed word shows itself and its place only.
5. A swipe works from anywhere on the sheet, and the passage never scrolls under the finger. A swipe the phone takes over (`touchcancel`) still counts.
6. Nothing changes above 700px, on the search page (`word-sidebar`), or in print.

Look hardest at:
- **iPhone Safari.** It was tested only in Chromium. Is cancelling `touchmove` on the sheet enough there? Rubber-banding, `touch-action`, the collapsing toolbar with
  `dvh` and `position: fixed`, `env(safe-area-inset-bottom)` when the viewport tag has no `viewport-fit=cover`, text selection inside the entry.
- **Races.** A new word while an entry is loading; `lexId`, shared between the card's lookups and the word's; `settle()` against a fast second tap; the swipe's 150ms
  timer when the card is closed or changed meanwhile; an inline `transform` left on a sheet that stays open for another word; `vw` crossing 700 with the card open.
- **`onSettled` with `pinAcrossReflow` and `showTapped`** in `Reader.svelte`: two movements, a movement lost, or a fight with the reader's own scroll.
- **Closing twice or wrongly.** `pointerup` and the captured `click` both lead to `onClose`. What about a footnote marker, an English word link, the header, a long press?
- **Word links**, which are off by default but must still work: the arrow (`.wl-edge`), `linksBottom()`, first tap lights and second tap opens.
- **Accessibility.** Focus on open, step and close; `aria-live` or its absence when the word changes; the entry's tab stop; names of buttons; 200% text; contrast at 13px.
- **The desktop app** (Tauri), which uses `useLocalLexicon` and renders bundled LSJ in the same sheet when its window is narrow.
- **Tests that prove nothing.** This repo has been bitten by checks that compare a thing to itself. Which of the new tests would still pass with the feature broken?

## Part 2: definitions and the order of readings

`pipeline/aristotle_pipeline/word_card.py`, its two tables (`word_definitions.json`, 2,957 entries; `reading_order.json`, 2,446), `stage7_emit.py`, `pipeline/tests/test_word_card.py`.

- Can `dress()` drop a reading, lose a field, or change data it should leave alone? Is it safe to run twice? Does `check` fail whenever it should, and when it examined nothing?
- The first reading of a form is also the word the lexicon counts. What else reads that order (search indexes, lemma pages, lemma accents, proximity search) and would now disagree?
- Take 100 definitions and 100 reorderings at random, say which, and check them against the Greek in `corpus/greek/` and LSJ. AI models wrote these and no person has read them.
  Report wrong senses, wrong people and wrong words, with the line that shows it.

## How to report

Most serious first. For each: file and line, what goes wrong, exact steps or input that show it, and the smallest fix. Mark each "confirmed" (you ran it or traced it fully)
or "suspected". Leave out style, naming and taste. End with what you did not check, and say plainly if you could not run something. If you find nothing serious, say that.

To run: `cd shared && npm ci && npx vitest run`; `cd pipeline && python -m pytest -q tests`. The browser check needs the data described in the handoff.
