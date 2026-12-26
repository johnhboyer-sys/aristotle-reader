# Where translators start a chapter at another place than our Greek

An audit of 24 December 2026. It changes nothing: `LIST.md` has every disagreement, `proposed-changes.json` the
changes proposed, and John decides kinds (c) and (d).

Checked: 46 works, 152 books, 2,616 Greek chapters, 59 translations, 3,189 chapter openings. The Nicomachean Ethics
is left out; it was audited before.

## What was found

| Kind | Openings | Chapters |
|---|---|---|
| (a) Our Greek is the odd one out | 33 | 31 |
| (a) Our Greek opens a word or more too early, inside a sentence | 9 | 9 |
| (b) One translator is off; the English break can move | 36 | 35 |
| (c) The translators divide differently | 8 | 7 |
| (d) The break falls inside an English sentence | 6 | 6 |

Nearly all are one pattern. Aristotle closes a subject with a sentence like "So much for X" and opens the next in the
same breath. One side puts that sentence at the end of the old chapter, the other at the head of the new one.

No book starts at a different place, and every translation has as many chapters in each book as our Greek.

## Method

1. `audit.py` reads the word links (`docs/mockups/2026-11-18-word-hover/production`: `fable/out`, `organon/out`,
   `topse/out`, `poetics/out`) against the live book files. At each chapter break it counts the Greek words with no English
   and the English words with no Greek, on both sides. The links were made chapter by chapter, so an unlinked run
   at the end of one chapter with a matching run at the start of the next means a different break. Runs of five or more
   (three or more on the other side) are listed; smaller ones were printed and read too.
2. The first four Organon works were linked by Bekker column. There a different break shows as links that cross it.
3. All 108 candidates were read, Greek beside English, with 19 smaller ones. False alarms were glosses, headings,
   words the Greek leaves out, and the two versions of Physics VII.2.
4. A second check, on the Greek alone, looked for chapters that open inside a sentence.
5. Each disputed place was then looked up in Bekker's Berlin edition of 1831, whose page and line are the Bekker numbers
   and which prints the chapter number in the margin (archive.org b33521311_0001 and _0002; where the binding hides the number,
   bub_gb_GSUR1vAyyj4C and aristotelisopera02arisrich). He sets the number beside the line in which the chapter begins,
   which is not always where he starts a paragraph. "Paragraph" in the list means that only the paragraph could be seen.
6. `findings.py` holds the readings. `build_list.py` checks every Greek word and English phrase in it against the live
   text, stops if one is not there, and writes `findings.json`, `proposed-changes.json` and `LIST.md`.

The links hold for today's text: every Greek word is known to them. In 45 chapters or columns the English has lost some words
since the links were made, mostly one to five. In two columns it is many: Taylor's Categories 14a (304) and Jenkinson's Prior Analytics 54b (28).
Taylor's chapter 12 starts in 14a and was read by eye: it agrees with our Greek. No chapter starts in 54b.

To run it again, fetch the live book files as `<Work>-<book, 2 digits>.json` from
`https://aristotle-data.johnhboyer.com/<Work>/book-NN.json` into one folder, then:

    python3 -I docs/english-sweep/chapter-breaks/audit.py <folder> <out.json>
    python3 -I docs/english-sweep/chapter-breaks/build_list.py <folder>

## What could not be checked

- Translations not on the public site: Ackrill (Categories, De Interpretatione), Tredennick (Metaphysics) and Rackham
  (Politics). Their sources are not in the repository. Rackham's Eudemian Ethics is; it was compared only at the
  nine places where Solomon differs.
- Whether our source files divide each translation as the printed book did. The files' own chapter marks were taken as the
  translator's.
- Bekker's number could not be seen at five places (marked "paragraph" in the list). The Isagoge and the Athenian
  Constitution are not in his edition.

## Before applying anything

- A Greek heading that moves changes which chapter some lines belong to, so the word links, level columns, and Bekker numbers
  of the two chapters on either side need rebuilding.
- If John moves a Greek heading in kind (c), the translator who agreed with the old place then needs the (b) treatment.
