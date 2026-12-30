# HANDOFF: scholarly debates (pilot on analogy)

State on 30 December 2026. Branch `claude/scholarly-debates-analogy`. No merge, no deploy, no change to the site's data.

## What this is

A trial of a guidebook to scholarly disagreements. One debate: being and other things "said in many ways",
reference to one (pros hen), and analogy, in Aristotle, Aquinas, Cajetan, and modern scholars. The page is a
private artifact: https://claude.ai/artifact/5ErqgSDqujse17y7eePRug. It asks one question: is this worth developing, yes, yes with changes, or no?

John answered on 26 December 2026: yes, but better, with more sources: "Basically an introductory lit review that catches new readers up to
speed and scholars unfamiliar with the lit can use as a guide for jumping off." The page was rebuilt that way the same day: the debate in brief, points of
near agreement, terms, a reading order, seven questions (new: names or being; Scotus's challenge) each opening with "Start with", where the work stands,
openings for research, and a bibliography of 146 works tagged by question and by whether they are free online.

**Next:** wait for John's comments on that version. Suárez was added the same day (his Latin, disp. 28.3, and two open articles; no second reader). Known gaps: Henry of Ghent, Barth and Przywara; Zingano 2025; Aubenque 1962. Works to
look for are in `MISSING` in `page/content.py`, `MISSING.md`, and `notes/further-works.md`.

## The standard for quoting scholarship on the site

John, 23 December 2026, by voice: "No, basically, for quotations, just think about it like a journal article,
right? You are allowed to quote passages and as long and cite them from other people. Our standard here for
copyright material is going to be if it would be okay in a journal article, it's okay for our site."

So: quote as much as the point needs, always cited, always because the page discusses it. This is about
quotation. It clears no whole work or translation for hosting. Articles, PDFs, and long stretches saved for
reading stay out of this public repository.

## What John asked for

- Follow citations, not keyword searches. Start from works everyone answers.
- Organize by the questions in dispute, and give the answers as schools or approaches.
- Every sorting is partly an interpretation. Say whose it is, and where another author would divide differently.
- Proportion gets its own full treatment beside reference to one.
- Thomist authors stand as interpreters of Aristotle on equal terms with the rest, with the same scrutiny.
  Thomists disagree with each other, so no single Thomist view.
- Say pros hen, not "toward one" or "reference to one"; gloss it once or twice.
- No ad-copy style, in headings above all: no slogans, no paired fragments, no teasing questions. Name the topic
  plainly ("Pros hen and proportion", not "Two patterns, and one name for both").
- For pros hen, speak of the primary and secondary instances (or senses, for Owen), not "the first" and "the others".
- Never "our translation" or "our sorting". Say whose it is: "AI translation (Claude)", or John's by name if John made it.
- Italicize every transliteration (the builder does it: `italics()` in `tools/build_page.py`).
- Make the key phrase stand out in each passage, Greek or Latin and English (`MARK` in `page/content.py`).
- Approaches come in two groups: to pros hen, and to analogy in general (proportion, attribution, metaphor).
  Yves Simon, "On Order in Analogical Sets", stands for one Thomist approach.
- Open each question with the basic frame. For question 1: is pros hen equivocal but not by chance, between
  equivocal and univocal, or only said in many ways? (`FRAME` in `page/content.py`.)
- Each position needs a representative list of authors across the whole history, not only recent ones. Question 1
  now runs from Alexander (c. 200). Questions 2 to 5 have not been widened the same way.
- Cite the Metaphysics by Greek book letters (Γ.2, Ν.6). A quotation keeps its own numbering.
- Describe readings. Don't label a living scholar unless they do so in print or a cited source does.
- Guides: Shields, *Order in Multiplicity*; Zingano's 2025 book; Joseph Owens's footnotes; Rocca's 2004 book.
  All but Zingano's have been read, in part.

## What is here

| File | What it holds |
|---|---|
| `docs/scholarly-debates/READER-BRIEF.md` | The method as given to each reader, with the record format |
| `.../SECOND-READER-BRIEF.md` | The blind second reading |
| `.../MISSING.md` | Works not opened, in order of need, with pages |
| `.../data/works.json` | 199 records (a work read by two readers has two readings; the Stanford entry on analogy is there twice, as `ashworth1999` and `ashworthdettore2025`): catalogue details, what was read, theses and positions in our words, no quotations |
| `.../data/links.csv` | 588 links: who cites whom, for what, and agrees, disagrees, corrects, extends, reports, or mentions |
| `.../notes/part-a.md` to `part-d.md` | Each reader's notes: disputes, who answers whom, whose sorting, open points, wanted |
| `.../page/content.py`, `template.html`, `figures.py`, `bibfix.py` | The page's words, look, the two pictures, and bibliography fixes |
| `.../page/page.html`, `excerpts.json` | The built page, and the excerpts on it with their sources |
| `.../tools/checkquotes.py` | Checks quotations against page text; `test_checkquotes.py` holds the failing cases |
| `.../tools/build_page.py` | Builds the page; stops if any quotation or passage isn't where it says |
| `.../tools/packet.py`, `cmp.py` | Make a blind packet; set the two readings side by side (set `DEBATES_SCRATCH`) |
| `.../tools/count_analogia.py` | The count of words in ἀναλογ- on the page |

The texts that were opened and the full reading records, with their quotations, are in a private page that only John can open:
https://claude.ai/artifact/FWgzPnhoBCgT89324MfMKd (last saved 30 December 2026). They are not in this repository because many are in copyright, and
that page must stay private. It holds 234 records, 297 texts (many of them only the pages that were copied), notes, the second readings, the
readers' and checkers' reports, and the Greek and Latin that the builder checks against.

To rebuild or correct the page in a new session: save that page's files to a folder with `read_file` (use `paths`, one file at a time for the large ones), rename
`restore.py.txt` to `restore.py`, run `python3 restore.py SAVED_FOLDER OUT`, then `python3 tools/build_page.py OUT/rec OUT/prim page/page.html`
in `docs/scholarly-debates`. This was tested on 30 December from the same files: it gave the committed `page.html` exactly. When records or texts change, update that page too.
The full extracted text of the works from John's library is on his Mac, in `Documents/Said in many ways - library texts` (70 works, 16 MB, saved
30 December). For the longer works the private page has only the pages that were copied to the cloud. The skipped pages that mattered most were read on 30 December
and corrected several points; `read_extent` in `data/works.json` says what was read. `Owens-ocr.txt` is the usable Owens. No second reader has checked the new sentences.

The downloaded PDFs and web pages (305 files, about 205 MB) were not saved. `sources-not-saved.json` there lists them with checksums, and `opened_url` in
`works.json` says where the open ones came from.

## How it was made

1. Four readers took parts: (a) homonymy and focal meaning, (b) whether analogy is Aristotle's, (c) Aquinas and
   Cajetan, (d) medieval background and Scotus. Each started from works that answer the others, and followed the
   footnotes both ways.
2. A position counts only if it rests on words read, with the page. A work known through others is marked secondhand,
   with the reporter's words as evidence.
3. `checkquotes.py` passed every quotation in the records (599 across the four parts).
4. Four fresh readers reread 30 of the 72 opened works without seeing the notes. They wrote their own account first,
   then answered 119 questions drawn from the first records. Agreement: 117, and 2 in part (de Muralt 1966 and
   Crowell 2019, both on whether the Thomist account is Aristotle's; the page follows the second reader).
   Labels for citations: 89 of 102 the same, 6 near, 7 different.
5. A fresh checker went through about 150 statements in the page's own words and found 16 to correct, two of them false and
   one leaving out the best argued case on the Thomist side. All were corrected. The corrections were not checked again by a
   fresh reader. This step found more than the blind reading did: keep it.

Only Claude checked any of this.

## What we learned

- The two literatures hardly read each other. The counts are in `READS` in `page/content.py`; McInerny 1996 is the exception (discusses Owen, cites Aubenque).
- The hinge of question 4 is God, not the name: does Aristotle ever order substances to God by reference to one?
- Weakest parts: Zingano 2025 and Aubenque 1962, not opened; several long books read only in part (`read_extent`, `MISSING.md`).
- Secondhand accounts mislead. Reading the originals changed what the page said of Hamlyn (a critic of focal meaning, not a
  defender of dependence in being), Dewan (not a defence of Cajetan), Hochschild (does not put proportion before order), Owen (pros hen was not
  new in Metaphysics Γ, only its use for being), and Shields (keeps only Cajetan's root idea). Treat other secondhand entries with that in mind.
- Part d (Scotus, Henry of Ghent, the Arabic tradition) was read and recorded but is not on the page.
- Many open-access sites refuse a cloud client (PhilPapers, Project MUSE, Brill, Wiley, Érudit, Cornell). A person's
  browser opens them. We stopped at each refusal.
- archive.org has private uploads of Owens's book; they were not used. Vanderbilt's own scan (30081001321615) states no
  rights, so it was left alone too.

## Reading from the ReadCube library

The library is on John's Mac, through the connector in the readcube-mcp repo (`src/stdio.mjs`, JSON-RPC on standard input: `search_library`,
`get_items`, `read_pdf`). A cloud session reaches it with the Mac attached. Every command there asks John for approval, so put
all the work into one or two commands (search, extract, compress, print). One call for each file meant 28 approvals, which was too many.
One call returns at most about 29 KB, bytes and not characters, so text must be compressed (xz, then base 85: about 23 KB of packed text a call). For the second
batch John was asked, and chose, 18 approvals over a private repository or attaching a file. Ask before a transfer that needs more than a few.
Scans and PDFs with bad fonts were read with macOS text recognition. Keep PDFs and their text outside this repository.

1. Search for the titles in `MISSING.md`, in order.
2. Give each text to a reader with `READER-BRIEF.md`, then correct what the page says.
3. The 80 or so works read on 25 and 26 December had one reader each and no blind second reading. Two fresh checkers went through the
   page's sentences and found 26 to correct; the corrections were not checked again. Grok or Codex could do this, and would be the first check that isn't Claude's.
