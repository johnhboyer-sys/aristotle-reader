# Aquinas on the Metaphysics: Latin and English by paragraph, placed against Aristotle's lines

2026-12-23. The counterpart, for the Metaphysics, of `../aquinas-da/`. It is data and reports. It is not a page, nothing here is served, and `Meta.json` and the source files were not changed. **Only Claude has checked any of it**; no reader of another family could be reached from the cloud.

- `aquinas-metaphysics.json`, made by `build.py`: every paragraph by Cathala's number, Latin beside Rowan's English.
- `placement/`: where each of the 150 lectures stands in the Greek and in Ross's English. Its README has the method, the counts, and the comparison of two readers. `placement/DOUBTS.md` lists everything not certain, and `placement/DIVISION.md` what looks wrong in the draft division.
- `rowan/REPORT.md`: what is wrong in Isidore's Rowan, with the words.
- `kenny-headings.json`: short headings that Joseph Kenny put into the page, left out of the English because they are not Rowan's.

## To look at again

**John to double-check when he has time: prefatory remarks that Aquinas takes into his first member.** He said “Yes” on 23 December 2026 to leaving such a remark under the heading for the whole part, and asked to look again. The example is 1071b3–5: the first member now begins at “For substances are the first of existing things” (1071b5), not at “Since there were three kinds of substance” (1071b3). All 51 starts it touches are listed together at the top of `placement/DOUBTS.md`, each with where it would move if he changed his mind.

## Where the texts come from

| Text | Source | Kept in |
|---|---|---|
| Latin | Corpus Thomisticum (corpusthomisticum.org), its text being Marietti's, edited by Cathala and Spiazzi, with the corrections already made | `../aquinas-latin/Meta.json` |
| English, base text | John P. Rowan, Regnery 1961, as Joseph Kenny's web page has it: isidore.co/aquinas, English alone | `../aquinas-meta-rowan/en/` |
| English, second copy | the same site, Latin beside English | `../aquinas-meta-rowan/la-en/` |
| English, third copy | archive.org, item `AquinasCommentaryOnTheMetaphysics`, two PDFs, open to anyone | not kept here |
| Aristotle in Latin | `../moerbeke/Meta.json` | there |
| Aristotle in Greek, and Ross's English (1928) | the site's own data, https://aristotle-data.johnhboyer.com | not kept here |

The first three were saved for the site before this work, and their READMEs say when and on what terms. The third copy was used to compare, and its two PDFs had these SHA-256 sums:

    e67c5763eef43d00b6bd08730fa6b6029f2b63b59436e741bfde1c4e97f2d2f2  Aquinas.CommentaryOnTheMetaphysicsOfAristotleI.pdf
    3399d216ec535905237c70c80eb7a00cc11979f848d2ed20a256860d9ba765a6  Aquinas.CommentaryOnTheMetaphysicsOfAristotleIi.pdf

**The printed page has not been checked.** The PDFs carry the title page of 1961 and its page numbers, but they are a transcription typed out afresh, with no photograph of a page. The check of Books I–V made on 6 December used the same item, so it too was against this transcription. The scans of the print that archive.org lends were left alone.

## How the paragraphs were matched

<!-- build -->
2670 paragraphs and the prooemium; 10 of them take their English from Isidore's other page. 262,287 words of Latin, 376,972 of English.
<!-- end -->

Numbers are Cathala's, 1 to 2663, kept as strings, with the lettered ones 1118a, 1442a to 1442f (there is no plain 1442), and 2137a, and `pr` for the prooemium. Row: `{n, book, lectio, ct_id, ct_n, la, en}`, and `en_from` and `en_why` where the English is from the second copy. The English is otherwise exactly as saved, slips and all.

**Where the numbering does not agree**

- Corpus Thomisticum runs nn. 445 and 446 together (III, lect. 9), and nn. 1984 and 1985 (X, lect. 4). The build splits them where Rowan's paragraphs begin.
- Isidore's English page lacks nn. 52, 123, 749, 750, 921, and 1772. It has only the end of n. 274, and n. 289 lacks a division. Where nn. 420 and 421 should be it repeats nn. 410 and 411. These ten come from the second copy.
- Both pages print wrong numbers: 1003 for 1103, 199 for 1519, 296 for 2516, and 299 for 2519. N. 388 has no number in either, and nn. 123, 421, and 750 have none in the second copy.

`build.log` has each with its first words. The build stops on anything it does not expect.

## Running it

    export AQM_SITE=…    the site's data: Meta-book-01.json to -14.json, Meta-chapters.json, and w/<Work>/NN.json
    export AQM_DIV=…     the draft division, Meta.json of sources/aquinas-divisions
    export AQM_PRINT=…   vI.txt and vIi.txt, pdftotext of the two PDFs (for the third copy only)

    python3 -I build.py                    the paragraphs
    python3 -I tools/check.py              21 checks over the whole placement; --test plants a fault for each
    python3 -I tools/doubts.py             placement/DOUBTS.md
    python3 -I tools/division.py --notes   placement/division-starts.json and DIVISION.md
    python3 tools/rowan_copies.py, rowan_sort.py, rowan_refs.py     the copies compared
    python3 tools/rowan_latin.py join      the readings against the Latin joined
    python3 -I tools/rowan_report.py       rowan/REPORT.md
    python3 -I tools/counts.py             the counts in the two READMEs

`tools/check.py` shares no code with `tools/place.py`, by which the readers worked. A check that examined nothing fails.
