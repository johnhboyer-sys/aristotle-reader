# Commentary views, 2026-12-22

Mock-ups of the views around the book view (D). No site code. Open `index.html` from a local server or the private artifact; the buttons change the view, the option, phone or desktop, and light or dark. Every link inside works.

| Button | What it shows |
|---|---|
| Chapters | the index of chapters; one chapter (III.5); two ways in from the reader: a link by the chapter number, or red line numbers in the margin |
| Division | the whole division (drill-down on a phone, a list on a desktop); one part; that part's lecture |
| Compare | one commentator at a time in D's layout; or everyone under Aristotle's text, passage by passage |
| Depth | Book II lecture 16: the rail indents every level; in the text, headings stand flush and their level is told by size, by face, or by face with the whole path |
| Neighbours | Book II lecture 16: titles only, one lecture each way, all five senses |

Opens on the picks: the chapter link, one at a time, headings by face, all five senses.

## Rulings

- Depth (John, 2026-12-23): "indent works best for rail, not so well for the main reader. There, use formatting to help distinguish levels." The indent that stopped at the sixth level and the rail with path marks are gone. Phones keep their path marks. On which formatting he chose B, Typeface, on page 2 (bold, then italic, then sans), and said: "I went with B but let's have it be elegant. The opening looked like a pileup." How an opening is set was question 2b.
- The opening of a lecture (John, 2026-12-23): "2b. A all the way". One list, on laptop and phone: the outer headings in one small size, the last one large. On a laptop the marks stand in the margin and the ranges over the English; on a phone the path and range stand on a line above each heading. The drawing is `aligned` in `questions/opening.cjs`; `app.html` still has the old opening.
- Way in from the reader (John, 2026-12-23): A, the "Commentary" link that opens a list of commentators, on phone and laptop. "For 1, the new a looks good." On the laptop: "Yeah but it might need to change once we add more commentators." So the list must be able to grow, and he expects to look at it again; the row of names along the top of the commentary page has the same limit. Open: what the link does where a chapter has only Aquinas.
- Contents list (John, 2026-12-23, on the book view's question 3): "For 3, a". The open lecture shows all its parts. The pictures for question 4 already do.
- The rail (John, 2026-12-23, on question 4): "we want to emphasize the divisions relative to Aristotle's book and chapter divisions (this is the Aristotle reader, not aquinas reader). So add that to c and then we have two options (tabs at top: by lectures; by divisio) or something like that", then "Tabs at top of rail". So C, the whole group, stands, set out by chapter, with two tabs at the top of the rail. Drawn on page 4b, where he saved A (2026-12-23): the rail opens on "By lectures".
- Color (John, 2026-12-23, on the book view's question 6): "For 6: both black". Aquinas's headings and the Greek lemmata are both black. Red stays for line numbers and the reader's place in the contents. Page 5 has the black lemma since 2026-12-23; `app.html` was drawn before this and still shows it in red.
- The lecture heading (John, 2026-12-23, on the book view's question 7: B saved on that page, and "For 7, make it like BOOK I"): large black capitals, set as the site sets "BOOK I" (Oswald 700, 48px, 40px on a phone). The word is English: "Lecture 1" (John, 2026-12-23). `questions/build.cjs` draws it so from now on; `app.html` and the pages made before this show "Lecture 16" in Literata.
- The "Commentary" link while Aquinas is alone (John, 2026-12-23): "straight to aquinas until more are added". After that it opens the list ruled in question 1.
- The headings of lecture I.1 (the book view's question 9, 2026-12-23, saved answer B as the coordinating session reports it): the later division. The mock-up already uses it, from `2026-12-05-lectio-rail`.
- Aristotle's English beside Aquinas is Smith (1931). John, 2026-12-23: "Oh for artistitle's English? Smith". He decided without the page "Smith or Wallace?" below, so it needs no answer. New drawings use Smith; `app.html` and the finished pages still show Wallace. `questions/english.cjs` has Smith cut to the parts of lecture I.1; any other lecture has to be cut when it is drawn.
- The other choices are being put to him one at a time.

## What is real and what is missing

- Aristotle's Greek is the site's. The English in `app.html` is Wallace (1882). This was this session's choice, made because the brief allowed no English in copyright but Foster and Humphries, and Smith (1931) may be in US copyright until the end of 2026. The brief does not name Smith, and the site already serves his translation.
- Aquinas is whole: 56 lectures, 874 paragraphs, Latin and Foster–Humphries. The division is the 659 parts from `2026-12-05-lectio-rail`.
- The four Greek commentators are held for 402a1–403a2 only, which is part of I.1. Everywhere else the page says "Not here yet".
- Five lectures treat parts of two chapters: I.2, I.11, II.6, III.11, III.16. The chapter page shows which paragraphs treat which.
- Aristotle is set out part by part only in I.1, II.16 and III.10. In the other lectures the passage stands whole.
- Wallace's English is cut at the lecture edges by estimate; ten cuts were put right by hand (`tools/wallace-edges.json`). `build.py --edges` prints them all.
- D's quotation marks and tags are not redrawn here.

## Files

`index.html` is the page of buttons. `app.html`, `app.css` and `app.js` are the mock-up. `data/` is made by `tools/build.py` (its first lines say what it needs).

## Checks

`node tools/check.cjs` runs them all, at 390 and 1440 px, light and dark: text or controls on top of each other, sideways scrolling, 44 px tap areas, contrast, every link followed, options switching in place, no two levels of heading alike and none indented, every part of the division to its lecture and back, and every note word for word in D's data. `node tools/check.cjs --prove` breaks a copy once per check and wants each to fail.

## One page per question

John, 2026-12-23: "For each, I need a single artifact." Each open question has its own private page, with its options switching in place and a button that saves the choice. The numbers are those of the list John was given.

| | Question | Page |
|---|---|---|
| 1 | Way in from the reader | https://claude.ai/artifact/F81PjNbr9bgWN7guCAQMH3 |
| 2 | Heading levels in the text | https://claude.ai/artifact/HV41qTeHThq13XXp9NkiQV |
| 2b | The opening of a lecture | https://claude.ai/artifact/TQZFopRPRCZXpt68BtiaLv |
| 4 | Neighbouring lectures in the rail | https://claude.ai/artifact/QdzA8D5EK5nFU3Txkic8cT |
| 4b | The rail by book and chapter | https://claude.ai/artifact/Si1DXnMGNZdfbqfCAkkoT5 |
|  | Smith or Wallace? | https://claude.ai/artifact/TD7cvddk3CazJjppoAtHza |
| 5 | Comparing commentators | https://claude.ai/artifact/MbuG8U8Y2eVwDiXPr59cAY |

`questions/build.cjs OUT` takes the pictures from `app.html` (serve `docs/mockups` on port 8811 first) and writes the pages; `questions/check.cjs OUT` checks them. A saved choice is the document `answers/choice` in the page's own database. On a phone, pages 2b, 4, 4b and 5 show the laptop picture under the phone one, and a tap enlarges it.

On 1, John first said: "I incline toward A but it should not dump you directly on themistius. It should bring up the drawer so user can pick commentator." A tap on "Commentary" now opens the panel that the red numbers open, with one row for each commentator who has something on the chapter; the commentary opens after a pick. Drawn for the page only: in `app.html` the link still goes to the chapter page.

Question 2b is drawn by `questions/opening.cjs` over `app.html`, for its pictures only; `questions/opening-check.cjs` checks that every heading keeps its words, marks, range and typeface (`--prove` breaks a copy first). The most headings that open on one line in a lecture is seven, twice: 412a6 (Book II, lecture 1) and 429a10 (Book III, lecture 7). Next come 419b4 with six, and 405b31 and 424b22 with five. The part that names the whole lecture is not counted, since it stands under the lecture's number. For the picture of 429a10 the Greek and Wallace were cut where the first two parts begin; that cut is not in `data/`.

Question 4b is drawn by `questions/rail.cjs` over `app.html`, for its pictures only. "By lectures" lists every chapter of the book with the lectures on it; a lecture on two chapters stands under both, with the lines it treats in each. "By division" is C with each chapter named where it begins. De anima has no chapter titles on the site, so a chapter shows its number and lines. `questions/rail-check.cjs` checks both tabs for all 56 lectures, on phone and laptop (`--prove` breaks a copy first). Of the 29 chapters, 28 begin where a part begins; I.2 does not, since one part runs from 403a29 to 403b23, and that part is marked "to I.2".

"Smith or Wallace?" is drawn by `questions/english.cjs`, which reads both translations from the site's own data (`DA_DATA=folder node questions/build.cjs OUT en`), so no text of Smith's is stored here beyond the words that mark where a passage begins and ends. `questions/english-check.py` compares the passages with that data word for word, and with the archive.org text of the 1931 and 1882 printings.

"Both" in 1 and 5 is drawn for the picture only; `app.html` does not have it.

## Smith's text against the 1931 print (2026-12-23)

The site's whole De anima in Smith's English, compared with the scan the November sweep used. Nothing in the data has been changed; John decides on the private page https://claude.ai/artifact/MvuXkryyDRr7hGh1qEPv3b. `smith/findings.json` holds the list: 141 plain slips, 240 italics, and the questions he has to answer. `smith/build.py` draws the page from working files that are not kept here (page images, the site's text), and `smith/check.cjs` tests it.

The biggest group is not in the words. The English columns start at a guessed sentence break, because `sources/da-smith/anchors.yaml` has no entry for a column's line 1, except 402a1 and 431a1, and `manifests/DA.yaml` does not set `anchor_cuts`. 28 columns start two to six printed lines off, and the site marks those starts as certain. The aligner's own file, `alignment-results/smith/DA_smith_gloss_map.json`, has the starts, and all of them fall within two lines of the print. If John approves: add them to the anchors file, set `anchor_cuts: true`, and move 419b25 to "An echo occurs". That also repairs 416a35, 418b30, 419a35 and 428b30. This has not been tried in a build.

## Smith's text, line by line, with OCR-overlay-proof (2026-12-23)

John: "put up an artifact review page and use my overlay tool for this", "For OCR correction". Private page: https://claude.ai/artifact/BdumSZJ1Gv1GiR6hNYX85q. Nothing is approved and no site data is changed. Answers are saved in the page under `answers/<card id>`; the last button writes `answers/rest` with the ids it accepts. A card's own answer wins over `rest`.

**419a15 is ruled.** John, 2026-12-23: "keep "of the organ" as printed". The site keeps "the object of the organ". Do not change it back to "to".

John, 2026-12-23: "The buttons are still confusing. Label them based on what would be used." Each button now shows its reading, the print first. The stored values did not change: `accept` is still the proposed reading and `reject` the one on the site. The last button now covers only the 107 plain slips, not the six judgement cards, the italics or the Bekker numbers.

- `smith/overlay/prep.py` makes the tool's input. Letter places come from archive.org's own OCR of the scan (`worksofaristotle03arisuoft_chocr.html.gz`), so Kraken was not needed. Only text lines are pasted onto a white page: running heads, chapter numbers, footnotes and the numbers in the margin are left out. Raised note numbers in the text stay, and show blue.
- The type was learned in two halves of 44 pages, from the text with the 84 dashes put right and every line with another known slip left out. Each half checks the other. One thread per process (`OPENBLAS_NUM_THREADS=1`): two runs at once with the default were over ten times slower.
- `strips.py` draws each line, `build.py` makes the page, `check.cjs` tests it, `list.json` is the list of 115 cards.
- Result: 3,208 flags on 3,186 lines, each looked at. 144 stand at 97 of the 101 slips the overlay can show. None is a new error. The rest are faint letters, italics, Greek, raised note numbers, small capitals and specks. It missed four: `punct263-34`, `punct285-28`, `quote245-5`, `dash224-23`.
- The overlay cannot show missing italics (it learns italic letters as their own sorts, so an italic word is black either way), Greek, paragraphs, or ink as faint as the worn commas. Those cards show the plain picture.
