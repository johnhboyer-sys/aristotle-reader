# Handoff: word links on the site (the Ethics in Ostwald)

Track: the reader feature built from the alignments of `HANDOFF-WORDHOVER.md`. Branch `claude/word-hover-site`, from main at
f2b5ca73 (which is also what `deploy/2026-12-24` put live). **Not merged, not deployed, no pull request:** each needs John's
own yes. He would like it in an update he announces on Saturday 26 December 2026; the cutoff is Friday evening, Central.
If it is not ready it goes out later.

## HELD BACK (26 December 2026)

**John took word links out of the release of 26 December.** He found a link that breaks the rule he expects: the links follow two rules for repeated
words, and he has looked at only a few of the corrections. They wait; they are not dropped.

- **One setting:** Ostwald's `wordLinks` list in `shared/lib/works.ts`. Without it there is no switch, no note at Aa, no line on the work page, no `/word-links/`
  page, no data files, and the deploy refuses any that are left over. Its place and value are in a comment there.
- **To bring them back:** put the list back, build the Ethics (or run `python -m aristotle_pipeline.word_links` in `pipeline/`), build the app, and turn round
  the lines in three tests that say "held back since 26 Dec 2026". Below is how things stood when they were taken out.
- **What stays in the reader for everyone:** on a phone the dictionary no longer covers the tapped word ("Where the page goes after a tap").

## Where it stands (2026-12-25)

- **Data: done.** All ten books: 92,904 links with the corrections (1,977 rows), 91,103 before them; none dropped, 92,902 written, two pairs joined in one word each. Ostwald's words have not changed since the
  alignments were made; 17 Greek words had a final sigma corrected and keep their links.
- **The switch shows only in books that passed**, now all ten (`wordLinks` in `works.ts` is a list of books; the table below).
- **Reader: done behind the switch**, tested in Chromium at 402x714, 714x402 and 1280x800. **Not tested in Safari or
  Firefox**, and John's phone is Safari.
- **The explainer page** says how the links were made, and was corrected on 25 December to say that an AI model read every link
  afterwards and that no person has checked the chapters outside I.3-I.5. The wording is John's to finish.
- **The private preview is older than all this:** it holds the links as they were before Books II to X were corrected.
- **The whole site builds** with this branch: 7,562 pages, 422,079 links checked, 0 broken.
- **Waiting for John:** the design choices, the sample check, a try of the preview, the explainer's wording, and an outside
  review (`docs/word-links/REVIEW-PROMPT.md`), which his process requires before this is called done.

| Page (private to John) | Link | Answers |
|---|---|---|
| Design path, five choices | https://claude.ai/artifact/M1kY5Nc6ayQV2XtKFbkX7w | db `rulings`, docs `a`-`e`, {choice} |
| The real reader to try | https://claude.ai/artifact/WAYbSyneMc3i1QaMuHV2CF | none |
| Sample check, Book I, 40 units, seed 20261225 | https://claude.ai/artifact/Hb3TAW8PrzkPpBfSSeKHYZ | db `checks`, {v, why} |

## Reading the links book by book

Asked for by John on 24 December, as the managing session relayed it: "go book by book and let's make sure it's good", then
"go on with Books II to X, one book at a time, in order, but make no more sample pages or cards for him. The Book I page he has
now is the last." **A book is ready only when a fresh reader's draw of 100 shows no wrong word lit.** A book that isn't ready
stays out of `wordLinks` in `shared/lib/works.ts` and shows no switch. Every link of every book has now been read by the
session doing this work, an AI model of the same family as one of the aligners. **Not every chapter was checked by a person.**

| Book | Units | Random 50, uncorrected (right / word missing / wrong) | Correction rows | Fresh readers' draws of 100: wrong words | Ready |
|---|---|---|---|---|---|
| I (without 3-5) | 3,781 | 48 / 2 / 0 | 240 | 1, 1, 1, 0 with one mark I counted against it, 1, then 0 | yes; John's own sample unfinished |
| II | 3,267 | 47 / 3 / 0 | 172 | 0 | yes |
| III | 4,924 | 50 / 0 / 0 (late) | 265 | 0 | yes |
| IV | 4,696 | 45 / 5 / 0 (late) | 344 | 1, then 0 | yes |
| V | 5,031 | 49 / 1 / 0 (late) | 150 | 0 | yes |
| VI | 3,312 | 48 / 2 / 0 | 101 | 2, then 1, then 0 | yes |
| VII | 5,094 | 45 / 5 / 0 | 203 | 0 | yes |
| VIII | 4,560 | 49 / 1 / 0 | 103 | 0 | yes |
| IX | 4,228 | 49 / 1 / 0 | 118 | 1, 1, 1, 1, 1, then 0 | yes |
| X | 4,852 | 49 / 1 / 0 | 281 | 0 | yes |

- **Late:** the 50s for III, IV and V were skipped at first and judged on 24 December after those books were corrected. They are
  drawn from the uncorrected alignment, but the judge had already read the book.
- **What a clean draw means:** 0 wrong in 100 puts the true rate below about 3 in 100 (95%), not at zero. Drawing again until a draw is
  clean also flatters a book. Taking every draw of Books I and IX together, about 1 link in 100 was wrong, most of them small words,
  and each was fixed where found and looked for in all ten books. Books III to VIII and X were corrected a little after their clean draw for
  that reason, and were not drawn again.
- **What was wrong, mostly:** a word that one aligner gave as Literal and the vote did not confirm was dropped altogether. Each was
  read in place and put back. Wrong words were rare, and each kind found was searched for in all ten books:

| Kind | First seen | Tool |
|---|---|---|
| an article lighting a relative's word; a verb's prefix as Supplied | VI | `articles.py` |
| half of ἐάν τε … ἐάν τε lighting both halves | VI | `pairs.py` |
| a correction that added a word and left the old link | VI | `moved.py` |
| a form of "to be" lighting another verb's preposition | IX | `be_words.py` |
| ἄν or another particle lighting the verb's word | IX | `particles.py` |
| a linking verb cut off from the word that completes it (γένοιτο δῆλον "clarify") | I, IX | `linking_verbs.py` |
| a form of "to be", or a plain word, lighting a neighbour's words | I, IX | `borrowed.py` |
| a Supplied "it", "he", "they" hung on the wrong noun | I, IX | `pronouns.py` |
| καί lighting an "even" from another clause | I | `kai.py` |
| separate links lighting the same English words | all | `same_english.py` |
| English far from its Greek neighbours | all | `strays.py` (read through for IV, V, VI and X only) |

- **Doubtful cases did not go to John** (his ruling, relayed): Loose rather than Literal, or no English rather than a guess. Each is
  a line with its reason in `docs/word-links/tools/fixes/book-NN.txt`. The ones worth a look if he ever wants them: 1094a13 κατὰ τὸν
  αὐτὸν τρόπον, Loose "and"; 1134b14 εἶναι and 1152a33 εἶναι, now no English; 1133a7 ἐφ' ᾧ four times on one "Let … be"; 1152a34
  τί ἐστι on "our definitions of"; 1172a22 δεῖ twice on "one should"; 1173a24 καθάπερ … οὕτω, one phrase.
- **A pronoun replaced by its noun** ("egoist" for αὐτό) is Loose where a reader pointed it out and Supplied in other places. The
  word lit is right either way; the mark is not consistent.
- **Corrections:** `pipeline/data/word-links/EN/ostwald-corrections.json`, one row a unit, each with a reason. The alignment stays
  as it was. A row that stops fitting fails the build. I.3-I.5 stay as John made them: the converter refuses to change them.
  Book I's rows were written by the older `correct_book.py` and by hand; **do not run `fix_book.py` on Book I**.
- **To do a book again:** set `WL_WORK` to a folder holding `cuts` (see Learned). From the root: `read_book.py sample <book> 50`;
  `read_book.py t <book> <ch> <ch> …` (« » marks a word one aligner gave and the vote dropped); write the exceptions in
  `fixes/book-NN.txt`; `sh docs/word-links/tools/do_book.sh <book> <seed>`; the search tools above; then give the 100 it draws to
  a fresh reader with `FRESH-READER.md`. **A move needs two lines:** the word added to its new unit, and `none` for the old one.
- **John's Book I page:** 19 of its 40 answers were in on 24 December (17 right, unsure of 1096b31 and 1101a18), given before the
  page had definitions and context. It shows Book I as it was before its last twenty corrections. No more pages are to be made.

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
- **Only translations with a `wordLinks` list** in `works.ts` and an entry in `CLEARED` in `word_links.py` get links. Never add
  a gated translation.

## To release it

In this order. The word-link files must be in the data before the app that asks for them is live.

1. John's yes to merge, then to deploy.
2. `npm run build:public` at the root, which writes `build/dist/EN/word-links/` in stage 7. If `build/dist` is a copy of live's data
   instead, run `cd pipeline && uv run python -m aristotle_pipeline.word_links` **before** the app is built: 0 dropped in ten books.
3. Build the app with `PUBLIC_DATA_ROOT=https://aristotle-data.johnhboyer.com` (`docs/cloudflare.md`).
4. `npm run deploy:cloudflare:dry`. Its "word links" gate refuses if a book in `wordLinks` (`shared/lib/works.ts`) has no file.
   The upload plan should name the ten files.
5. `npm run deploy:cloudflare`. It uploads the data to R2 first and the app after.
6. Check that `https://aristotle-data.johnhboyer.com/EN/word-links/ostwald-01.json` answers 200, and `ostwald-10.json` too.
7. On the live page, Ethics I in Ostwald: turn Word links on in Aa and tap a word.

**To leave the word links out:** drop their commit. The gate asks for nothing when no translation has `wordLinks`.

## The Bekker branch and VI.2 (checked 2026-12-24)

John approved moving the start of VI.2 in the Greek from 1138b35 to 1139a17. I built the Ethics from `claude/bekker-rehearsal` at
be0e2e31, with the heading in each place. The word-link files of all ten books are byte for byte today's in both. In the reader
every link was found (Books I, III, V, VI on a computer, VI, VIII, X on a phone), and words at 1138b35 and 1139a17-18 light the
same English. Nothing to change here. **`vi2.patch` does not apply** to that commit: it expects a `starts=` option in
`__main__.py` and `stage1_chapters.py` that neither it nor main has. I left that line out for the test.

## On the release branch (`claude/release-2026-12-26`, 25 December)

Squashed onto the Bekker branch at e52b9dbb67, which is newer than the one checked above. **One word needed a change here.** The
site used to break a column inside "who" at 1111a1 ("w" | "ho acts in ignorance"), so the alignment has two pieces. The new column
starts make it one word, and its two links had nothing to fit. `_rejoin` in `word_links.py` gives both to the whole word, only
where the pieces are its two halves to the letter. Of the 93,005 links 93,004 are written, those two as one; 0 dropped in all ten books.

**After the outside review of a8302a39** (25 December), changed in the same commit: the deploy gate above; the converter refuses a file
without every chapter of the source, or a promised book that was not written; "No English for this word" shows on the page, at the foot
of the English; the light goes out when the pointer leaves by way of the arrow; the text has click and pointer listeners only while
links are on; four facts in the explainer.

## The slide: a far partner comes level with the tapped word (25 December, its own commit)

John: "When the linked English is far away, tapping on the Greek (or English) makes the linked word scroll to be level with the word clicked."
`shared/lib/word-slide.ts`, and `bringLevel` in Reader.svelte. It can be dropped alone: the arrow is then as it was.

- **When:** a tap, a click or Enter, never pointing. The partner is the nearest Literal one, or the nearest of any kind. Far is out of
  sight, behind the phone's word panel, or more than 3.5 lines off (`FAR`). Not 3: with Level columns on the columns mostly stand
  whole lines apart, and a limit on a whole line moved some words and not others the same distance off.
- **How:** the partner's column gets a `translate` of its own. Level columns uses `transform`, so the two add up and neither knows of
  the other. While the tapped word is on screen the offset also makes up for Level columns' waits and catch-ups, so the pair stays
  level through scrolling. One movement of 320 ms there, one back. The tapped word never moves.
- **The way out:** letting the word go sends the column home. Scrolling on does too: once the tapped word has left the screen the
  offset runs out with the scroll, at half the page's speed, and coming back finds the pair level. It is a function of the scroll
  position, with no timer, so nothing moves by itself while John reads.
- **It refuses** where text would lie over a heading: the chapter's top is on screen and the English would have to go up, or its end is and
  it would have to go down. Then nothing moves; the arrow shows if the partner is out of sight. This is common on a computer in
  short chapters. There is no half-way slide.
- **`setupColumns` takes the offset off** before it measures and puts it back after (`lift`). Anything new that measures the columns must too.
- **`overflow-y: clip` on the text while slid** (b.css): without it a column slid down in the book's last chapter made the page longer, and
  the scroll animation, whose steps are shares of the page's length, put the pair 300 px off.
- **Compare:** the linked translation's column slides, the other stays. On a phone the second translation stands under the Greek, so nothing slides
  to it.
- **Tools:** `slide-check.mjs <base> <book> <WxH> <level 0|1>` (random far words: how level, what moved, whether all goes back);
  `slide-cases.mjs <base>` (real taps: chains, mid-movement, dictionary, resize, less motion, print, Compare).

**Measured** on Books I, VI and X, 200 random far words a language, screen and setting; share brought level (the rest had no room):

| | Phone, Level columns on | Phone, off | Computer, on | Computer, off |
|---|---|---|---|---|
| Greek word tapped | 91% | 96% | 78% | 85% |
| English word tapped | 96% | 99% | 86% | 95% |

Chromium, 4,800 words; WebKit on Linux agrees on about 4,000. In both the pair ended within 1 px of level, the tapped word moved 0 px,
and everything went back. With Level columns on, 14 to 54 taps in 100 found a far partner; with it off, 66 to 95. **Not tried on a real iPhone.**
With word links off, 12 pages are the same as before to the pixel, and the 5,370 pairs of Level columns stand where they stood.

## Where the page goes after a tap (26 December, its own commit)

John: "If it's covering the word you just tapped, the word you just tapped should scroll above it", and "Add scroll to match when word is tapped in
link mode". `shared/lib/tap-scroll.ts` decides, one place for both; `showTapped` and `pinAcrossReflow(el, true)` in Reader.svelte move the page.

- **Nothing moves while word and match are in sight.** Else the page goes the shortest way to where both are, with a line to spare at the edges if there is
  one. Where they can't both fit, the word stays and its match comes as near as it can; the arrow is there for the rest.
- **After the slide.** The column slides first (above); only a match it could not bring is scrolled to. Pointing never scrolls.
- **The dictionary on a phone** is a sheet over the lower 60%. The word is lifted above it as it opens, by the code that holds the word still through a reflow,
  so there is one movement. The same for Previous and Next word, with links on or off, in any view. On a computer nothing changed.
- **A phone turned sideways** has the dictionary at the side, over the English. That is as it was.
- **Safari's engine found what Chromium did not:** where its frames are few the whole way is one step, and Level columns can hold the Greek back to a quarter
  of the page's pace. So the position is searched for (`scrollPlacing`), never reached by the word's own rate, and the search looks four times as far.
- **Test:** `tap-cases.mjs <base> [part]`, real taps on the built site. Parts: kyria, sheet, alone, match, computer.

## A word with no English fades the rest too (26 December, its own commit)

John, on τινὰ at 1094a5: "The sentence should still be highlighted", "I mean the others greyed out". The word's own sentence stays dark, and so does
the English sentence of the nearest word in it that has English, Literal or Loose first, else Supplied (`beside` in `word-links.ts`).

- With no such word nothing fades, as before: 14 of 1,214 tried, those looked at nearly all in bracketed Greek that Ostwald leaves out.
- Where one Greek sentence is two of his, the nearest word decides, the earlier of two as near: the two sides disagree for 28 of 1,017.

## The small words read again (25 December, its own commit)

The managing session had all 3,421 small Greek words with Loose or Supplied English reread in the ten books, then 1,000 fresh links drawn and judged.
John said yes to the result: 154 rows changing 147 units (I 12, II 10, III 21, IV 11, V 32, VI 7, VII 28, VIII 13, IX 6, X 7), at the end of
`ostwald-corrections.json`. Most take an English word off the Greek beside it and give it to its own; the rest take off words the Greek does not
say, or Ostwald's own (a), (b), (c). 0 dropped, and no unit changed that a row does not name. The draws in the table above are from before this.

## Ostwald's eight margin numbers (25 December, from `claude/ostwald-stray-numbers`)

The numbers left his sentences after the alignment was made. In all ten books only VI.11 (one word fewer from 285) and VII.4 (one fewer from 432)
shifted: 235 and 645 links moved with their words, none was lost, and every other link is as it was. "suchand" | "-such" is one word again,
"such-and-such", so its two links are one (`_rejoin`): 93,003 written of the 93,005 there were then, two pairs of them joined.

## The second outside review (25 December, of 5a878837)

Each point was tried before it was changed, and each change has a test that fails without it.

- **A tap on nothing outside the text** (the bar, the margins) now puts a held light out, as the explainer says. It reads `pointerup`: a phone sends no click there.
- **One translation on both sides of Compare** could come only from a pair saved by the old settings; the reader now never opens one.
- **After a text correction** a link beside a repeated word is dropped when it could belong to either (`_line_up`). Today's ten files are the same to the byte.
- **A number just before an apostrophe** ("man" | "'s") counts as one word. It happens nowhere in the ten books.
- **`verify` and the reader** refuse a file made for another work.
- **Not changed:** Greek words can be reached by keyboard and English ones can't; the note at Aa shows while the switch is off.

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
- **With Level columns on, the arrow was rarely needed even before the slide:** in Book I, 0 of 1,030 words tried on a computer and 19 of 954 on a phone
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
