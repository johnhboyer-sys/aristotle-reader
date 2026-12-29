# Handoff: Aquinas on the De anima, placed against Aristotle's lines

2026-12-29, for work done 22–23 December on branch `claude/nice-cerf-75dwsl` (taken from `claude/charming-pasteur-j0kmh9`; not merged; no pull request; nothing deployed).

**This is a section for `HANDOFF-COMMENTARY.md`, not a second handoff.** The current copy of that file is on `claude/determined-darwin-ldae53`, rewritten there on 23 December. The copy on this branch dates from 6 December and is out of date. `claude/aquinas-metaphysics-placement` has changed the file too. Whoever joins the branches should fold this section into the `determined-darwin` copy and delete this file.

## Finished

- **All 56 lectures are placed**: 874 paragraphs, 2,130 lines of Smith, and 395 places where a part begins. Only Claude has read the placements.
  - `sources/aquinas-da/placement/`: one file a lecture, `B-LL.json`. The `README.md` there says how it was done, how far two readers agreed, and what the page builder must know (the `row` field). `DOUBTS.md` lists every place not marked high.
  - `docs/mockups/2026-11-30-commentary-compare/data/`: the page data, `commentary-B-L.js`, and `lectures-all.js`. I.1 (`commentary.js`) and II.16 are the older files made by hand.
  - `sources/aquinas-da/second-reader/`: the second reader's nine lectures, behind the agreement figures.
- **Themistius, 403a3 to 403b19** (the end of *De anima* I.1): a draft in English, in `data/themistius-403a3-403b19.json`, made by `tools/themistius_403a3.py`. Nobody has checked it against the Greek.
- **Prompts for the outside check**: six, in `sources/aquinas-da/outside-check/prompts/`. None has been run. `tools/aquinas_outside.py score` marks the replies to 2, 3, and 4.
- **John's rulings on the division**, with his words: `sources/aquinas-da/division/berquist/README.md`, under 2026-12-23.

## Running the tools

They are in `docs/mockups/2026-11-30-commentary-compare/tools/`. They read the site's data from a folder named by `AQ_SITE`. From https://aristotle-data.johnhboyer.com, fetch these with curl (Python's urllib gets a 403):

| Address | Save as |
|---|---|
| `DA/book-01.json` to `book-03.json` | `DA-book-01.json` to `DA-book-03.json` |
| `DA/chapters.json` | `DA-chapters.json` |
| `<Work>/book-NN.json`, for the other works Aquinas cites | `w/<Work>/NN.json` |

    export AQ_SITE=/path/to/that/folder
    python3 -I aquinas_lecture.py validate 2 17   one placement file
    python3 -I aquinas_lecture.py build 2 17      its page data
    python3 -I aquinas_check.py                   eight checks over all lectures
    python3 -I aquinas_check.py --selftest        plants 18 faults; each must fail
    python3 -I aquinas_outside.py selftest
    python3 -I aquinas_midsentence.py selftest    with no argument, it rewrites the list of breaks inside a sentence

## The live text has changed since

Smith's *De anima* "as printed, with our own Bekker numbers" went live on 24 December (#260; `DEPLOY-STATUS.md` on `main`) and was still live after the releases of 26 December. The placements were made from the text of 22 December.

Checked on 29 December. Against the text of 22 December all eight checks pass. Against the live text three of the eight fail, and 45 of the 56 placement files still validate. The differences are small: 29 places in Smith, mostly punctuation, with Greek words for six transliterated ones, and three Greek lines where a final sigma stood inside a word. No line was added or lost. The eleven that do not validate:

| Lectures | Line | What changed |
|---|---|---|
| II.2, II.3, II.4 | Smith, 413a25 | "decay and growth" is now "decay, and growth" |
| II.12 | Greek, 417b28 | εἰςαῦθις is now εἰσαῦθις (a marked quotation) |
| II.17, II.18, II.19 | Greek, 421b3 | ὥςπερ is now ὥσπερ (the start of a part) |
| III.3, III.4 | Smith, 427b25 | "varieties, knowledge" is now "varieties—knowledge" |
| III.12, III.13 | Smith, 432a8 | "and (when the mind" is now "and (2) when the mind" |

Five places are at fault so far; the other lectures fail because they read a neighbor's file. The validator stops at the first fault in a file, so run it again after each repair. All 54 built data files should be built again after the repair, since the punctuation changed elsewhere too. The site also has its own Bekker breaks for Smith now. They have not been compared with the breaks in the placement files, and a reader would see the two disagree.

## Waiting on John

No answer to these had reached this session by 29 December.

1. **409b25** (Book I, lect. 12). "…but the theory necessarily involves itself in many impossibilities. | Its upholders assume that like is known only by like…" Should "First argument" move to the bar (409b26)? Recommended: yes. The Empedocles heading stays at "but the theory". The page for question 11 shows the place, but its text is older than this recommendation: https://claude.ai/artifact/5mP4XtHMEPKv859PKYQurZ
2. **415b12** (Book II, lect. 7). "That it is the last, is clear; | for in everything the essence is identical with the ground of its being…" Should "First argument" move to the bar? Recommended: yes. It has no page.
3. **Opening remarks.** The extended rule stands for now, and John wants to double-check it. It would move twelve starts; ten more are doubtful. None has been moved. The list is `division/berquist/REVISIT-opening-remarks.md`. The *Metaphysics* session has applied the same rule to its own files, so the two works differ until this is settled.
4. **The outside check**, by Grok or Codex: the owner pastes the prompts and brings back the replies (question 13: https://claude.ai/artifact/Fvu1XLXfe6ZVhRjmMMBEiK).

To look at again once the pages are built and John has read them: the seventeen passages with no part of their own (`REVISIT-seventeen-passages.md`; question 12: https://claude.ai/artifact/ATubEVf2PdVVZupnV5Zj5U), and the 78 places where a part begins inside a sentence (`REVISIT-breaks-inside-a-sentence.md`; John set no time for that one).

The artifact pages are private to John. The rulings on 11 and 12 were given by voice, so the pages record no choice.

## Next, in order

1. Repair the places in the table above against the live text until all 56 validate, rebuild the 54 data files, and run the checks with a fresh `AQ_SITE`. Compare our breaks in Smith with the site's new ones.
2. Apply John's answers on 409b25 and 415b12 in `placement/1-12.json` and `placement/2-07.json`, and rebuild those two.
3. Run the outside check. The files it reads quote Smith as he stood on 22 December, which is sound for judging the placement. Report each finding with the Greek or Latin that bears on it, and change nothing until John has ruled. A finding on a place already ruled on reopens it only if it shows the facts were wrong.
4. After John's double-check, move the twelve starts, or leave them.
5. Correct the Themistius draft from the outside check before it is shown to readers.
6. For the page itself, follow `docs/commentary-build-plan.md` on `claude/determined-darwin-ldae53`. The page must read the `row` field, or it will miss a start in II.9 (416b25) and in III.11 (430b20).

## Only in the cloud container

Nothing the work depends on. What will be lost is the downloaded site data (fetch it again), the scripts and screenshots of the three question pages (the pages are published), and the script that wrote `REVISIT-opening-remarks.md`, so that file is now edited by hand.
