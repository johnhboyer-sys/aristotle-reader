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

## The definitions and the order of readings (30 December 2026)

John, of ἰατρικός shown as "of": **"Regardless of which style, a summary def like this as "of" is unacceptable."** Asked whether to
rewrite the 1,000 commonest words and every broken one: **"Go."** Then: **"Let's fix this and see if it's broken on the other readers too."**

**Built on this branch, not merged, not deployed:** `pipeline/aristotle_pipeline/word_card.py`, applied last in stage 7, with two tables.

- `word_definitions.json`, 1,796 words. The fault was upstream: Morpheus's glosses stop at the first Greek word of the LSJ entry, or give LSJ's
  oldest sense. This goes beyond `morphology_overrides.json`'s rule ("does not rewrite a gloss that names one sense of the right word"),
  on John's Go. That file is untouched, so Moerbeke is unaffected.
- `reading_order.json`, 1,782 forms. Readings came in alphabetical order, so ψυχῆς opened on ψυχάζω, τρεῖς on τρέω. Begun by a rule (non-Attic
  readings last; a word Aristotle hardly uses can't outrank one he uses often), then corrected by hand.
- **Who checked:** written by an AI model; four fresh AI readers then read every definition against LSJ and every reordered form, many in
  context. About 240 of their corrections are in. The last 180 or so (names, and words newly first) had no second reader. **John has not read them.**
- Many proper names are filed by Morpheus under a common word (Ὅμηρος "pledge, surety, hostage", Καλλίας "tame ape"). About 130 now say "(name) ...".
  The headword on the card can still be the common word's (Σωκράτης under σωκρατέω).

| Live Aristotle data, 995,770 running words | Before | After |
|---|---|---|
| No definition at all (names apart) | 3,979 | under 40 |
| First word shown changes | - | 24,633 |
| First definition shown changes | - | 436,644 |

- **To put it on the site:** a rebuild does it. Without Diogenes: `python -m aristotle_pipeline.word_card apply <dist>`, then `check`, then the
  lemma pages and search indexes must be rebuilt too. **The order moves lexicon counts:** 333 lemma pages lose every use (ψυχάζω, ἀρετάω, Γαῖα to γῆ) and 122
  words gain one; ψυχή goes from 445 to 908. Decide what the 333 old addresses do (they would be 404) before a deploy.
- 1,438 running words are names with no definition. The search page says "proper name"; the reader says nothing.

### The other readers (live data, read only; nothing changed there)

| Reader | Definitions blank / Greek or code in them / cut short | Order of readings |
|---|---|---|
| Plato | 1,004 / 129 / 5 | mostly right (`rank_parses` and 430-odd overrides); ἡμέρας and ὕπνον still wrong |
| Homer | 558 / 50 / 3 | alphabetical: ψυχῆς opens on ψυχάζω |
| Plays | 1,569 / 170 / 12 | alphabetical |

- **Plato shows raw code** on the live card: ἀπορία reads `being <foreign lang="greek">ἄπορος</foreign>` (67 words). Aristotle strips the tag in stage 4.
- The oldest-sense fault is in all of them (the glosses are the same Morpheus table).
- **What carries over:** the code as it is; most of the definitions of rare and broken words. **What doesn't:** the Aristotelian senses (ὕλη "matter" is wrong for Homer), the names, and the
  order table, which each reader must make from its own counts (`docs/word-card/glosses/`).
- `history-reader` has no site yet.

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
