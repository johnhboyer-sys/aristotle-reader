# Aquinas on De anima: all 56 lectures placed against Aristotle's lines

2026-12-22, for the commentary book view (D). One file a lecture, `B-LL.json`, says where Aquinas's sections begin in the Greek and in Smith's English, how Smith's English falls line by line, which lines each paragraph is about, and what he quotes. The tool turns a file into the page's data. Nobody but Claude has read these placements.

- `BRIEF.md`: the file form and the rules the readers worked by.
- `DOUBTS.md`: every place not marked high, with the words around it, and the readers' notes on slips, readings, and gaps in the division. Written by `tools/aquinas_doubts.py`.
- Tools, in `docs/mockups/2026-11-30-commentary-compare/tools/`: `aquinas_lecture.py` (worksheet, validate, build), `aquinas_check.py` (the checks, which share no code with the builder), `aquinas_compare.py` (against the hand-made lectures), `aquinas_agree.py` (two readers), `aquinas_doubts.py`.
- Output, in the same folder's `data/`: `commentary-B-L.js` for 54 lectures, and `lectures-all.js`, the list of all 56. The hand-made `commentary.js` (I.1), `commentary-2-16.js`, and `lectures.js` are as they were.

The tools read a folder named by `AQ_SITE`: `DA-book-01.json` to `-03.json`, `DA-chapters.json`, and `w/<work>/…` from https://aristotle-data.johnhboyer.com, fetched with curl.

    python3 -I aquinas_lecture.py build 2 17
    python3 -I aquinas_check.py             eight checks over all lectures
    python3 -I aquinas_check.py --selftest  plants 18 faults; each must fail

## What was done

I.1 and II.16 keep the hand placement. Each of the other 54 was placed by one Claude agent from a worksheet: Aquinas's "ibi" words, Moerbeke's Latin in `sources/moerbeke/DA.json`, then the Greek; Smith by judgement, phrase by phrase. I then read every row, start, and reference not marked high.

2130 lines of Smith: 1843 high, 271 medium, 16 low. 395 starts: 386 high, 9 medium. 874 paragraphs, each once, 107 of them medium. 2548 marked quotations of De anima. 157 references to other places, 134 of them found; the other 23 are to works we do not hold, or give only a title, or could not be settled.

## Two readers

A second agent, which did not see the first's answer, placed nine lectures (16 per cent of 56): I.3, I.8, II.4, II.9, II.14, II.21, III.3, III.11, and III.15. Both readers are Claude, so they may share mistakes.

| | compared | exact | within one line | worse |
|---|---|---|---|---|
| Smith, where each line begins | 410 | 373 (91%) | 37 (9%) | 0 |
| Start of each section, Greek | 76 | 76 | 0 | 0 |
| Start of each section, Smith | 76 | 76 | 0 | 0 |
| Lines of each paragraph | 149 | 139 (93%) | 6 (4%) | 4 (3%) |

The four worse: n. 112 (eight lines), nn. 115, 267, and 505 (two lines each).

Two things were changed in the second reader's files because the tool was at fault, not the reader. In II.4 the tool would not take a start after a dash, so a start at 414a13 stood on the wrong word; it was set to the word the reader had said it wanted. In III.11 the worksheet gave the reader one line too many (431a4), and Moerbeke for the wrong lecture; the extra line was left out of the count, and the reader had put it at the same words as the first.

## Against the two hand-made lectures

**II.16.** 656 values compared. 83 differ, of which 61 are things the hand file does not have (marked quotations and their Greek, three references, `ibi`). The other 22:

- the citation form, "Book II, lect. 16", as John ruled (six notes);
- "idest" is printed "id est", as in I.1 (nn. 442 and 450, each in the paragraph and in the note);
- a part that ends where the next begins in the middle of a line now ends on that line (420b5, 420a26, and 420a19 for 420b4, 420a25, and 420a18);
- three small things: `start` and `tail` are a word or more longer, so that they are found only once, one lemma follows the opening paragraph's words, and `_about` says something else.

Greek, Smith by line, paragraphs, English, sections, headings, and starts are the same.

**I.1.** The Greek, sections, starts, and ranges match. The differences: ids, headings, and lemmas written by hand; hand marks and draft English in the notes, for which the built file has Foster and Humphries; "us-with" for "us—with" and like slips in Smith's dashes and quotation marks; two logged corrections; and parts of the hand file that are not this tool's work (Wallace, the lens, the other commentators). The older breaks in Smith's lines in I.1 look mechanical, and a fresh placement agrees with the two hand lectures together on 39 of 84 lines exactly and on 45 within one. The hand files were left alone.

## For whoever finishes the page

- **`row`.** Five numbers stand on more than one line of the site's Greek (416b25, 417a30, 428b20, 430b20, and 434a30). Where a part begins on a later one, the part has `row`, counting from 1. The page's `lineAt` takes the first and does not find the start. This matters in two places: II.9 (416b25) and III.11 (430b20). The other lectures I opened gave no error: I.2, I.5, I.9, I.14, II.1, II.10, II.11, II.16, II.17, II.24, III.1, III.5, III.6, III.17, and III.18.
- 430b20 stands twice with no letter. In the placement files, and only there, the second is `430b20c`.
- A line two lectures share belongs, for Smith, to the lecture it begins in; `smith_end` gives his first words for the line after the last. Building a lecture needs the next one's file in this folder.
- Nn. 413–426 (light and the transparent, II.14) are a digression after the last part, and are given no lines.
- A paragraph may not go back before the one before it, so a digression takes the nearest lines, marked medium.

## For John

**Seven parts moved** (ten nodes, counting the parents that begin with them); the list is in `DOUBTS.md`. I put a part where Aquinas begins to expound it. In five of them, I.11, I.12, III.4, III.5, and III.14, it is a first argument that the division starts with its parent, a line or more earlier. John ruled on 2026-12-23: a distinct prefatory remark goes under the heading for the whole part, and the first argument begins after it. That settles III.4, III.5, III.14, and I.11 as they are placed here. I.12 (409b25) is still open. The rule is in `../division/berquist/README.md`.

**No part in the division.** Aquinas opens or closes something here, and the division has no part for it. Nothing was added; the paragraph sits in the part that holds its lines. Nn. 37 (404a20), 42 (404b7), 63–64 (405b5), 66 (405b19), 145 (408a29, which does not belong where it falls), 167 (408b30), 278 (414a27), 292–294 (414b16), the end of 302 (415a12), 349 (416b30), 436 (419a23), 438 (419a32), 529 (423a17), 550 (424a15), 595–596 (426a20), 614 (427a14), and 670 (429a8). John ruled on 2026-12-23 that these stay as they are for now; when to look again, and at what, is in `../division/berquist/REVISIT-seventeen-passages.md`. In II.17 an outer part ends in .2.2 with no .2.1 before it.

**The site's own text.** Greek: 423a14 τῆς for γῆς, 423a20 ἡ ἀφή with a smooth breathing, 421b3 ὥςπερ, and 431b10 ἓν for ἐν. Smith: stray quotation marks at 419a6 and 420a23, and "wrongness-rightness" for "wrongness—rightness" at 427b9. None was changed; each needs a look at the printed page.

**The Latin and Foster and Humphries** have many slips of transcription ("fight" for "light", "five" for "live"). They stand as in the source and are listed by lecture in `DOUBTS.md`. Two are more than spelling: the English of n. 583 repeats the end of n. 582, and that of n. 638 says the opposite of the Latin.
