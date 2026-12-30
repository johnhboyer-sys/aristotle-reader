# Handoff: the word card (tap a Greek word)

Branch `claude/word-card-refine`, from main at db90bf71. **Design stage. No site code changed, nothing merged or deployed.**
John asked (29 Dec 2026) for a refined, less obtrusive way for parse and definition to come up, above all on a phone, drawing
on Apple's and Google's handbooks. What they say: `docs/word-card/HANDBOOKS.md`.

## Where it stands (30 December 2026)

- **Waiting for John:** which phone design. Trial page, private to him: https://claude.ai/artifact/WHa3XSGW26hG4pPRefxd9F
  (slug ed294906-b722-4903-b895-231441ced006). Four choices at the top: Small sheet (recommended), Beside, One line, Today.
- **Next:** desktop and sideways versions of the one he picks; then build with tests; then a review prompt for Codex or Grok.
- **Not tried on a real iPhone or in Safari.** Checked in Chromium at 393x659 with touch, light and dark.

## Measured on the live site

| Word (Ethics VI) | Entries | Live card | Small sheet | Beside | One line |
|---|---|---|---|---|---|
| λέγει | 1 | 395px (60%) | 127 (19%) | 161 | 65 |
| τυγχάνομεν | 1 | 395 | 149 (23%) | 138 | 65 |
| νοῦν | 4 | 395, needs 1,084 | 190 (29%) | 183 | 65 |
| οὗ | 6 | 395, needs 1,185 | 297 (45%, scrolls) | 277 | 65 |
| Περικλέα (name) | 1 | 395 | 127 | 138 | 65 |
| θέσαν (no analysis) | 0 | 395, uses 138 | 127 | 115 | 65 |

- 79% of the running words in Book VI have one dictionary entry, 67% one parse.
- **νοῦν opens on "swim".** "mind" is the fourth entry, out of sight. The trial gives each headword one row, so it shows at once.
- **The live reader card has no movement.** The 600px, 260ms slide belongs to the `word-sidebar` branch.
- A click on the text closes the live card in Chromium. It listens for `click`, which an iPhone may not send for plain text;
  the trial uses pointer events. Ask John whether today's closes for him.
- Card shown 0.13-0.27s after a tap on the phone size (0.63s for the first word on desktop). The LSJ entry took 1.0s.
- Live buttons are 40px, under Apple's 44.
- **`word-sidebar` is still used** by the search page (`rail` and `searchSheet` in Search.svelte). Don't remove it.
- No reading is marked "less likely" in the Ethics data, and the `b` branch would not label one.

## Decisions to keep

- John's rulings: the tapped word scrolls clear of the card; "Word panel" row and Keep English visible on desktop; over the
  English at 701-960px with no bottom sheet (R-R8); an unanalysed word shows itself and its place only (R-E1).
- The trial drops the large tapped form and the place line from the small state; both are in the opened one.
- Readings limited to a dialect go last. This changes today's order; name it to John when he picks.

## For the build

- Word links: first tap lights, second opens the card (`takesFirstTap`). `linksBottom()` reads the top of `.b-side`, so a shorter
  card gives the pair more room. It must be read again when the card changes height.
- Level columns: opening pins the scroll for 360ms (`pinAcrossReflow`), and the phone text gets `padding-bottom: 60vh`. The trial
  has Level columns off, so this is untested. Test for jumps at every change of height.

## The trial's code

`docs/word-card/trial/`: `proto.js`, `proto.css`, and the scripts that captured the page (`cap.js`, `cap2.js`), built it (`build.py`)
and checked it (`check.js`; `live.js` and `sweep.js` measure the live site). The captured text and LSJ entries are not committed.
The English on the page is Peters (1893), out of copyright.
