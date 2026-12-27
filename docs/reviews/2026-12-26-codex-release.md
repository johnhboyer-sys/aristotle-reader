# Codex review of the 26 December release, and what came of it

Reviewed: `claude/release-2026-12-26-v2` at `3ff6492200` against `main`. Codex ran no browser and no corpus build; each
finding was then checked here against the code, a built site and the real corpus.

## Fixed before the merge

| | Finding | What was done | Shown by |
|---|---|---|---|
| 1 | A hit in a line printed in another column vanished from "Show the whole section" (Poetics 1456a9, Fyfe) | `sectionSpans`: the column's text, then the borrowed lines, marked | `moved-lines.test.ts`; "entanglement" in the browser |
| 2 | A Greek hit in such a line opened on the wrong English (λύουσι, 1456a10) | `printedAt` places it where it is printed | the same |
| 3 | Phone: the tapped word ended under the dictionary if the page was still scrolling, or a finger was on the panel | the word's place on the screen is the goal, not the distance; a touch on the panel is no scroll; looked at once more at the end | `docs/word-links/tools/tap-review.mjs`: 72 cases, 35 failing before, none after |
| 4 | Phone: a second word chosen at once was thrown off the screen | the movement turns to the second word | the same |
| 7 | Compare: two numbers on a line could run into the next column | `marginRoom` knows the other translations' columns | read in the code; not seen in a text |
| 8 | A timer not cleared when the reader closes | cleared | |
| 9 | A held-back translation in a public slot passed every gate | new gate `scripts/public-translations.mjs`: the served words, and the search index, against `sources/` | Rackham in the `english` of EE is refused (5% match); the real data match 97% and more |
| 10, 16 | A word-links file under another name passed | only the very names the reader asks for may be in the data | `deploy-cloudflare.test.mjs` |

Not taken from 1: the link goes to the first line of the passage (1456a7), as every hit's link does.

## Checked in the real corpus: no text is affected, so the guard waits

- 11 (printed order trusts the emitted moves): the nine moves in the data are the nine in the manifests.
- 12 (an anchor matched on its first words): 44 of them, each a phrase that runs over the end of its column, found once.
- 13 (an anchor inside a word): none, over all 47 works.
- 14 (an empty anchors file): none.
- 15 (a chapter's tail built but not shown): none of 2,271 passages.

## Waiting

- 5: a line number that occurs twice in a column (Physics 205a, 226b, 227a): a search hit in the second shows the first. On `main` too.
- 6: a place saved at 243a11 (Physics VII) resumes as chapter 1; it is in chapter 2. On `main` too.
- 11 to 15: the guards. 17: an empty list of posts stops the build. 18: italics and brackets in a post's link address.
- Resetting the settings also turns word links off, and two identical Compare choices become two different ones: both meant.

# The second look, at the fixes (`b2e29e9518`, `ebaa0e7563`)

Codex found the reported cases closed, and these left over. All were fixed.

| | Finding | What was done | Shown by |
|---|---|---|---|
| D1, D6 | A held-back translation, or word links, under a file name nobody checks | new gate: a file whose name is not on the list of what the data holds is refused | 12 odd names in `public-translations.test.mjs` |
| D2 | A search shard the listing leaves out | refused when it holds more than a stray word of the five works (the old ones on the server hold 3) | the same |
| D3, D7 | Slots of a few words, an empty index, or nothing read counted as a pass | every slot and index must be read; short texts are compared too | the same |
| D4 | A passage in an unknown field, or in double brackets | the fields of a book are listed; every string in every file of the five works is read; only the reader's own marks are taken out | the same |
| D5 | Ten strange words among a hundred passed at 90% | no share any more: more than six runs on end that the source lacks are refused. A word of ours breaks five at most, in 834,342 words read | the same |
| | (ours) The phrase index | its phrases of the five works are held to the same texts | the same |
| P1 | A word still in sight pulled the page back against the reader's scroll | that scroll is always the reader's | `tap-review.mjs`: 96 cases, none fail; 59 do on the build before the reviews |
| P2 | A drag on the panel moved the page behind it | `overscroll-behavior`, `touch-action`, and a moving finger on a panel with nothing to scroll ends the movement | a real drag in Chromium: the page moved 105 px, now 0 |
| S1 | A borrowed line's hit was marked in both columns | marked only in the column it is counted in | "denouement" in the Poetics: each mark once |
| S2 | A number inside a word would shift the marks | the borrowed lines are cut at whole words; no real number stands so | `moved-lines.test.ts` |
| U1 | Italics inside bold in a post | read, in headings too | `updates.test.ts` |

# Grok, on the same fixes

It read the version before Codex's second look was answered, and ran the unit tests. The reported cases closed there too.

- **Already answered above, now with its own inputs as tests:** files under other names and folders, `word_links`, `links` and `word-link`, a shard outside the listing, an empty index, four words alone, italics inside bold.
- **Fixed:** a tap still waiting when the reader closes does nothing; stars in a post's link address stay in the address.
- **Left as it is:** a whole section shows a borrowed line with the few lines around it. The numbers beside the English come every five lines, so the edges cannot be cut closer; it stands apart after an ellipsis, and is marked and counted once.
