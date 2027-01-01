# Handoff: the word card (tap a Greek word)

Branch `claude/word-card-refine`, from main at db90bf71. **The card design is still at the drawing stage; the definitions are built. Nothing merged or deployed.**
John asked (29 Dec 2026) for a refined, less obtrusive way for parse and definition to come up, above all on a phone, drawing
on Apple's and Google's handbooks. What they say: `docs/word-card/HANDBOOKS.md`.

## Where it stands (30 December 2026)

- **John, of the first four designs (30 Dec):** "Either small sheet or beside. Multiple meanings if there are multiple possible parses. Perhaps one
  of the issues is the size of the fonts here." One line is out.
- **John picked the phone design (1 Jan 2027): "Small sheet for mobile. But swiping to close (at least in artifact) isn't working well."** With a recording from
  his iPhone. Small type was recommended and is what he was using; he has not said so in words. **Desktop not picked yet.**
- **The swipe: "That worked" (John, 1 Jan 2027, on his iPhone, on the trial page).** The page: https://claude.ai/artifact/DJFjm7Z81NYHHgDVeBNcWQ
  (slug 639663e1-c31c-40c7-af19-30f3f7a2569d). The round-two Beside card is in git (`fb3611ac`).
- **Built on this branch, phone only (700px and under). Not merged, not deployed, not tried on a phone as built.** See "The phone build" below.
  - What the recording showed: a swipe on the entry only bounced it; a swipe on the bottom row scrolled the passage; twice the iPhone's own pull-down gesture
    (Reachability) took the swipe, and the page then dropped it.
  - What changed: **touch events with a cancelled `touchmove`**, not pointer events, from anywhere on the sheet. Down on the card closes all of it, down on the entry
    at its top closes the entry, up on the card opens it. 22px is enough. `touchcancel` counts as the end of the swipe, so a gesture the phone takes over still closes.
    The sheet keeps the whole `safe-area-inset-bottom` plus 6px. No site can switch the pull-down gesture off. `trial/swipe.js`: 14 swipes.
  - Chromium shows neither the bounce nor the pull-down, so **only his phone can pass this.**
  - He was right about the type: the passage is 18px, and round one's card had a 21-24px headword and a 17-18px definition (live: 32, 27 and 18.5).
    Round two, small / medium / large: headword 18 / 20 / 23, definition 15.5 / 16.5 / 18, parse 13 / 14 / 15.
  - Every possible word has a row with its meaning and all its parses, wrapped, not cut. οὗ (four words) fits without scrolling at every size at 393x659:
    42% of the screen in the sheet, 44% beside. One word: 15-20%.
  - Buttons keep 44px of height at every size. No overflow at 320px. When built, the card's type should follow the Aa Size setting.
- **New requirement (30 Dec), relayed by the managing session as John's words: "opening the full entry should not make the text shift."**
  - Live site, measured frame by frame at 393x659 and 1280x900, Both view, Level columns on and off, with the entry 3.5s late: the page and the first card's
    form, gloss and parse move 0px on opening and closing (`trial/entry.js`). By its layout, an open entry pushes the cards of the other possible words down.
  - The trial did move: the text 129px, the headword about 300px. Fixed in both new cards. The entry is now a panel against the card's edge, its height set
    before the fetch: above the sheet; for Beside, on the side away from the word where there is room. `trial/still.js`: 36 cases, entry 1.2s late, 0px.
  - **The cost, for John's choice:** the text never scrolls to make room, so the panel covers the tapped word when the word is in the middle or lower part of
    the screen (sheet), or in the middle (Beside).
  - For the build: a test that the scroll position, the word and the card's own lines are the same before, during and after, with a late entry, Level columns on
    and off. Write it to fail on the first trial (`git show 5f9cd334:docs/word-card/trial/proto.js`).
- **Next, once John picks both:** the sideways-phone version, then the build with tests, then a review prompt for Codex or Grok.
- **Not tried on a real iPhone or in Safari.** Checked in Chromium at 393x659 with touch, light and dark.

## The phone build (1 January 2027)

- `shared/components/WordPopup.svelte`, the `sheet` branch: the reader passes `sheet={vw <= 700}`, the Aa text size, the foot of the head, and `onSettled`.
  It keeps the class `b-side` (the reader, the print rules and a script look for it) and adds `b-sheet`. Search's `word-sidebar`, the desktop panel and the
  sideways panel (701-960px) are untouched.
- `shared/lib/word-rows.ts`: a row per headword, with LSJ's homographs together and dialect-only readings last (new: today they stand in Morpheus's order); and the entry's height.
- `shared/lib/sheet-swipe.ts`: the swipe, by touch events. `shared/styles/b.css`: the phone block; type is 18 / 15.5 / 13px times the Aa text size.
- `Reader.svelte`: `linksBottom()` uses the sheet's height, not its box, because a finger may be dragging it. `onSheetSettled()` brings the word clear once the
  sheet has its height, which is not known at the tap. A touch on the sheet no longer counts as the reader scrolling the page.
- **A tap on the passage closes by `pointerup`**, since an iPhone may send no click for plain text.
- Tests: `shared/__tests__/word-sheet.test.ts` (26; five deliberate breaks each fail it). In a browser: `docs/word-card/check/phone.cjs`, 75 checks in the real reader
  (Level columns on and off, word links, entry late, real touch events, Aa at 75% and 140%, 320px wide): 0px of movement on opening and closing the entry.
  It needs `astro dev` and the Ethics' data in `build/dist/EN` (book-06, chapters, manifest, analyses, footnotes, `level/book-06`) with `lemmata.json` and
  `lsj-heads.json`, from aristotle-data.johnhboyer.com. Move that folder away before the unit tests: some of them run only when a corpus is there.
- All unit tests pass: shared 2,405, app 273.
- The new definitions reach the site only with a data build; until then the sheet shows the old ones.
- **A test page of the real build, private to him:** https://claude.ai/artifact/WEDrnnNbhFeZPby6bZwitL (slug ecb19d4c-2449-4062-a2df-26f0406abd55), Ethics VI with Peters and
  Ross. Made by `docs/word-card/check/prev.py` (one page, no in-copyright English), `ent.js` (its LSJ entries) and `pack.py` (relative paths). All 82 checks pass on it
  (`PAGE=... TRANS=peters`). John could not turn λόγος from I to II on its first version: the entries there were still copies. In the real reader the numerals always worked;
  the page now carries the widget's own code, and the check taps them. What it cannot show is Safari's own bar; the viewer's frame is not a browser tab.
- **The card as built: "Yeah works" (John, 1 Jan 2027, on his iPhone, on that page).** Still to see once it is on the site: how the sheet sits above Safari's own bar.
  He did not say whether he tried VoiceOver.

### The Codex review (1 January 2027)

Read f512aac0. Twelve of its findings held and are fixed; the thirteenth can only be settled on a phone.

| Finding | What was done |
|---|---|
| The passage scrolled twice when the word's data came late | The word waits for the sheet's height (`toReveal`), then one movement. The reader scrolling meanwhile calls it off |
| "LSJ entry" and "Hide entry" differ in width, so the footer shifted 8-12px; the arrows left the screen on a narrow phone | Both labels hold their place; the footer wraps |
| A swipe's delayed close took the next word with it; a second finger left the sheet displaced | `reset()` in sheet-swipe.ts, on a new word, a new entry, or a second finger |
| A tremble upward lost a swipe on the entry (suspected, iPhone) | Direction is decided at 5px. **Try it on his phone** |
| The next word was not announced (suspected) | A status line says it; closing the entry from inside gives the focus back. Not tried with VoiceOver |
| `check/phone.cjs` passed with failures, and several of its cases proved nothing | Rewritten: exit 1, exact words and rows, every control watched, a count of what ran. **22 of its 79 checks fail on the code before the fixes, none after** |
| Word links were never really tested | On the site they are off, so on a phone they are tested in reader-word-links.test.ts: first tap lights, second opens, the arrow stands on the sheet's edge |
| τῇ φιλήσει opened on the verb | `reading_order.json` takes a work ("EN filh/sei"). The same fault was in νοήσει, διαλύσει, κτήσει, σκέψει and others, in three readers: 25 forms set right |
| γρύζω, ἀργός: true of the word, wrong for its one line | Fixed. **2 of 100 drawn at random**, so every table word used 5 times or fewer (3 in the other readers) was read again in its own lines, 5,999 words: 131 definitions changed (Aristotle 80 of 1,610, Plato 7 of 1,031, Homer 10 of 1,232, the plays 34 of 2,126) and about 47 forms reordered |
| `word_card check` passed on an empty file and on a missing word | It fails on both. A form that has lost the word in one work only is counted (Homer 5, plays 20: the capitals gap below) |

Two traps met on the way: the site's service worker answers data requests before Playwright can delay them (`serviceWorkers: 'block'`), and `astro dev` runs on after `pkill`
(use `npx astro dev stop`), so a "before" run can test the new code.

## The desktop (30 December 2026)

Relayed by the managing session as John's words: **"the side drawer thing on desktop is good because it doesn't cover greek, but it does take up too much
space. we want best of all worlds here with minimal trade offs. come up with best options."**

- **Waiting for John:** which desktop design. Private page: https://claude.ai/artifact/TZWgftCorZBAhDXU44UqBk (slug d717b2fe-9d82-46ef-b79e-2258fe871737).
- **Today's cost** (`trial/desk_live.js`, live, chapter 3 of Ethics VI). The panel is always 400px and full height, and 53-66% empty for φρόνησις.

| Window | View | Greek slides | Column narrows | Bekker lines wrapped, of 23 | Chapter's height |
|---|---|---|---|---|---|
| 1280 | Both | 285px | 550 to 352 | 0 to 22 | 1140 to 1844 |
| 1280 | Compare | | 337 to 216 | 22 to 23 | 1744 to 2783 |
| 1440 | Both | 393px | 588 to 432 | 0 to 15 | 1073 to 1475 |
| 1440 | Compare | | 371 to 269 | 22 to 22 | 1610 to 2213 |
| 1920 | Both, Compare | 256px | no | same | same |
| 1280, 1440, 1920 | Greek | 296, 376, 616px | no | same | same |

- **Three options, one page.** In all of them the text never moves and the Greek is not covered: 108 cases at the three widths and views, words at the top, middle, foot
  and right end of a line, entry 0.9s late (`trial/desk_test.js`).
  - **Corner (recommended).** One place, lower right, up to 340px wide and 102-273 tall. In the margin where there is 290px (Both at 1920, Greek alone at 1280 and up),
    otherwise over the last English column. It goes to the top right if it would cover the English that answers the word: 0 of 72 cases covered it.
  - **Level with the word.** Covers the English just under the line; moves with each word. Covered the matching line in 1 of 72.
  - **Heading bar.** In the empty part of the header; covers nothing. Holds 57% of words at 1280, 84% at 1440, 3% at 1100; the rest hang a card under the header, which
    covered the matching line in 9 of 72.
- The matching English line is estimated from the Bekker numbers, so it is a line or so rough.
- **All three make the Aa "Word panel" setting pointless** (his ruling, Keep English default). The page says so; he decides.
- Open for the build: Greek alone in a window of 961 to about 1,170px has too thin a margin, and the card covers some line ends. The LSJ entry can cover the matching English.
- Keyboard on the trial: Enter opens, arrows step, L opens the entry, Escape closes the entry and then the card, focus stays on the word. (Live gives focus to the panel; settle at the build.)
- Level columns is off on the trial. Nothing reflows now, so the pin across a reflow (`pinAcrossReflow`) should become unnecessary on a desktop. Test it.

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
Then, asked whether to fix Plato, Homer and the plays: **"Yep. Have subagents do through audit."**

**Built in all four readers. Not merged, not deployed.** Here on this branch; in the others on `claude/word-card-definitions`, each with
its own `docs/word-card.md`. In each: `word_card.py`, run last in stage 7, and two tables, its own.

- `word_definitions.json`. The fault was upstream: Morpheus's glosses stop at the first Greek word of the LSJ entry, come out blank, or give LSJ's
  oldest sense. This goes beyond `morphology_overrides.json`'s rule ("does not rewrite a gloss that names one sense of the right word"),
  on John's Go. That file is untouched, so Moerbeke is unaffected. A gloss written for one form (crasis, dialect, an override) is kept.
- `reading_order.json`. Readings came in alphabetical order, so ψυχῆς opened on ψυχάζω, τρεῖς on τρέω, πάλαι on "nugget".

| Live data | Aristotle | Plato | Homer | Plays |
|---|---|---|---|---|
| Running words | 995,770 | 561,531 | 199,080 | 342,002 |
| Definitions in the table | 2,978 | 2,919 | 2,705 | 4,377 |
| Forms reordered | 2,477 | 1,780 | 1,728 | 3,637 |
| Blank first card, before | 10,985 | 10,430 | 9,337 | 14,894 |
| Blank first card, after | 1 | 2 | 0 | 3 |
| Opens on another headword | 27,927 | 9,287 | 9,831 | 33,917 |
| Opens on another definition | 438,786 | 366,020 | 131,144 | 263,800 |
| Lexicon headwords that lose every use / gain one | 764 / 231 | 626 / 198 | 509 / 167 | 844 / 243 |

- **Who checked:** AI agents wrote the tables, and other AI agents checked the order, the definitions, the words that came first only after reordering,
  and the proper names. The last lines (names filed under a common word, about 270) had one writer and my own read-through, no second auditor. **John has not read them.**
- **Names** were the last hole found: Μενέλαος "Abiding-men", Λοξίας "the zodiac", Περικλῆς "twist round". About 2,900 are written. Where a name is under 3%
  of a common word's uses (Δικαία the mare, under δίκαιος), the card keeps the common word only.
- **To put it on the site:** a rebuild does it. Without Diogenes: `python -m aristotle_pipeline.word_card apply <dist>`, then `check`, then the
  lemma pages and search indexes must be rebuilt too. **Decide before any deploy** what the lexicon addresses that lose every use should do (they would be 404).
  Counted on the live Aristotle site: **427 of its 7,339 lexicon pages** lose every use (the 764 above counts headwords, many too rare to have a page), and for 426 of them one other
  word takes the uses (Γαῖα to γῆ, λευκόν to λευκός, ψυχάζω to ψυχή). Recommended to him: send each old address to that word. Not counted yet for the other readers.

**Known gaps**

- Forms with no right reading among their choices, which need an override. Aristotle: ὤτων, ὦτος, νεῷ, οἷ, Ἀργώ, Ἑρμείου (Hermias), Κλεομένης, Ἡρακλείδης. The other readers' are in their own notes.
- A form written with a capital anywhere keeps only its capitalised reading (Aristotle 53 forms, 215 uses). The definitions give the plain sense first; the real fix is in the parse filter.
- Juv. 468b32 Πέρη looks like a misprint for Μέρη in our Greek. Not touched. Vent. 973b16 Πηγαῖον may be Pangaeum.
- **Places where our Greek itself looks misprinted**, met while reading. None touched: Prob. 934a17 ἄψιν (ὄψιν?), Prob. 885a6 θένοντες (θέοντες?), Rhet. 1416b14 οὕ (οὔ?),
  Plant. 825a25 Τίνεται (Γίνεται?), Plant. 821a39 κάρου (καιροῦ?), Phgn. 807b35 ἀσμενής (ἀσθενής?). Check each against the edition before changing it.
- Aristotle and Plato file ἡδέως, ταχέως, εὐθέως and μακράν differently.
- **Plato's live card shows raw code**: ἀπορία reads `being <foreign lang="greek">ἄπορος</foreign>`. Fixed on its branch (stage 4).
- `history-reader` has no site yet; it will want the same.
- How the lists were made: `docs/word-card/glosses/` (Aristotle, first round), `docs/word-card/readers/` (all four: the briefs the agents had, and the scripts, which
  point at a scratch folder that is gone).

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
