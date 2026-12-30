# HANDOFF: guide to scholarly debates (first subject: analogy)

State on 30 December 2026. This file is on `main`. **Everything else is on the branch `claude/scholarly-debates-analogy`**: the page, its
builder, the records, and the notes, in `docs/scholarly-debates/`. The branch is pushed. It has not been merged or deployed, and nothing on the site has changed.

## What it is

An introductory literature review of one debate: being and other things "said in many ways", pros hen, homonymy, and analogy, in Aristotle, Aquinas,
Cajetan, and modern scholars. John's aim, 26 December 2026: "Basically an introductory lit review that catches new readers up to speed and scholars
unfamiliar with the lit can use as a guide for jumping off."

| | |
|---|---|
| The guide (private, John only) | https://claude.ai/artifact/5ErqgSDqujse17y7eePRug |
| The reading archive (private, **keep it so**) | https://claude.ai/artifact/FWgzPnhoBCgT89324MfMKd |
| Full extracted texts from John's library | on his Mac: `Documents/Said in many ways - library texts` (70 works, 16 MB) |

The guide has the debate in brief, points of near agreement, terms, a reading order, approaches, seven questions (each with works to start with,
passages, positions, objections, an exchange by date, and open points), where the work stands, openings for research, and 146 works tagged by question
and by whether they are free online.

## Where it stands

John approved developing it, and called the version of 30 December good work. The page has no open request that is not answered.

**Decisions for John:**
1. Should it go on the site, and where? It is an artifact only. Nothing has been designed for the site itself.
2. Merge the branch, or leave it as it is until there is a place for the page?
3. Is another debate next? The method below should carry over.

**Work that would improve it, most useful first:**
1. A check by something that isn't Claude (Grok, Codex, or a scholar). There has been none. Start with what no second reader has seen: Suárez, and the
   corrections of 30 December from Shields, Ward, Long, Montagnes, and Joseph Owens.
2. Read what is missing: Zingano's 2025 book, Aubenque 1962, Hochschild 2010 after the introduction, D'Ettore 2019. The lists are `MISSING` in
   `page/content.py`, `MISSING.md`, and `notes/further-works.md`.
3. Widen questions 2 to 5 beyond mostly modern authors, as question 1 is. John was asked whether he wants this and has not said.
4. Not covered: Henry of Ghent, Karl Barth and Erich Przywara, and most of the Arabic tradition. Records on Henry and the Arabic authors exist already (reader d).

## What John asked for

- Follow citations, not keyword searches. Start from works everyone answers.
- Organize by the questions in dispute, and give the answers as schools or approaches: to pros hen, and to analogy in general.
- Every sorting is an interpretation. Say whose it is, and where another author would divide differently.
- Thomists stand as interpreters of Aristotle on equal terms with the rest, with the same scrutiny. They disagree with each other, so there is no single Thomist view.
- Open each question with the basic frame. Give each position a representative list of authors across the whole history.
- Describe readings. Don't label a living scholar unless they do so in print or a cited source does. Use names, not he or she, for modern scholars.
- Say "pros hen". Speak of primary and secondary instances (or senses, for Owen). Give each view to its owner: the four causal relations are Cajetan's.
- No ad-copy style: no slogans, paired fragments, or teasing questions. Name the topic plainly.
- Never "our translation" or "our sorting". Say "AI translation (Claude)", or John's name if John made it.
- Greek letters for the books of the Metaphysics (Γ.2). Transliterations in italics. The key phrase marked in each passage.
- Bundle approvals on the Mac (see below).

**Quotation.** John, 23 December 2026, by voice: "No, basically, for quotations, just think about it like a journal article, right? You are allowed to
quote passages and as long and cite them from other people. Our standard here for copyright material is going to be if it would be okay in a journal
article, it's okay for our site." So quote what the point needs, always cited. This clears no whole work: articles, PDFs, and long stretches stay out of
this public repository.

## What is on the branch, in `docs/scholarly-debates/`

| File | What it holds |
|---|---|
| `page/content.py` | All the page's words. Edit here |
| `page/template.html`, `figures.py`, `bibfix.py` | Look, the pictures, bibliography fixes |
| `page/page.html`, `excerpts.json` | The built page, and the excerpts on it with their sources |
| `tools/build_page.py` | Builds the page. It stops if a quotation or passage isn't where the record says |
| `tools/checkquotes.py`, `test_checkquotes.py` | Checks quotations against page text, with the failing cases |
| `tools/export_records.py`, `packet.py`, `cmp.py`, `count_analogia.py`, `ocr.swift` | Record export, blind packets, comparison, the word count, Mac text recognition |
| `data/works.json`, `links.csv` | 199 works and 588 links (who cites whom, and how), without quotations. `read_extent` says what was read |
| `notes/`, `MISSING.md`, `READER-BRIEF.md`, `SECOND-READER-BRIEF.md` | Readers' notes, works wanted, and the method as given to readers |

## To change the page

1. Save the archive's files to a folder with `read_file` (use `paths`, one at a time for the large ones). The records and texts are not in the repository.
2. Rename `restore.py.txt` to `restore.py` and run `python3 restore.py SAVED OUT`.
3. In `docs/scholarly-debates`, edit `page/content.py`, then run `python3 tools/build_page.py OUT/rec OUT/prim page/page.html`.
4. Update the guide's artifact from `page/page.html`. If records or texts changed, update the archive too.

Steps 2 and 3 were tested on 30 December from the same files and gave the committed page exactly. A small wording change can be made straight in
`page.html`, but then make it in `content.py` too, or the next build will undo it. The downloaded PDFs (305 files, 205 MB) were not kept; the archive lists them.

## Method

1. Readers each take a part, start from works that answer the others, and follow footnotes both ways. One record for each work, with quotations and pages.
2. A position counts only if it rests on words read. A work known through others is marked secondhand, with the reporter named.
3. A script checks every quotation against its page.
4. Fresh readers reread a sample without seeing the notes (30 of the first 72 works: they agreed on 117 of 119 questions).
5. Fresh checkers compare the page's own sentences with the texts. **Keep this step: it found the most**, 16 errors in the first version and 26 in the rebuilt one.

## What we learned

- **Secondhand accounts mislead.** Reading the originals changed what the page said of Hamlyn, Dewan, Hochschild, Owen, Shields, Irwin, and Yu.
- **Reading by keyword misleads too.** Only the pages with the most hits were first copied from the long books. The skipped pages changed the account of Shields and
  Ward. For a book that matters, read the whole argument, and say "not read", never "missing from the copy", unless it is.
- The two literatures, on homonymy in Aristotle and on analogy in Aquinas, rarely cite each other, and no survey of both was found.
- Many sites refuse a cloud client (PhilPapers, Project MUSE, Brill, Wiley, JSTOR). A person's browser opens them. We stopped at each refusal, and used no
  lending-library copies or pirate sites.

## John's library on the Mac

ReadCube is read through `readcube-mcp` (its `data/library.db` and `data/pdfs.json`, keyed by library key such as `Simon1960`; read-only). 70 works are already
extracted in the Documents folder above, so look there first. `Owens-ocr.txt` is the usable Owens; the Greek in it is garbled.

Every command a cloud session runs there asks John for approval. 28 in a row was too many. Put the work in one or two commands, and ask first if more than a few are needed. A
command returns at most about 29 KB (bytes, not characters): compress with xz, then base 85, for about 23 KB of packed text each. A session on the Mac itself avoids all of this.
