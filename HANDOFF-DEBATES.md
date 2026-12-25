# HANDOFF: scholarly debates (pilot on analogy)

State on 25 December 2026. Branch `claude/scholarly-debates-analogy`. No merge, no deploy, no change to the site's data.

## What this is

A trial of a guidebook to scholarly disagreements. One debate: being and other things "said in many ways",
reference to one (pros hen), and analogy, in Aristotle, Aquinas, Cajetan, and modern scholars. The page is a
private artifact: https://claude.ai/artifact/5ErqgSDqujse17y7eePRug. It asks one question: is this worth developing, yes, yes with changes, or no?

**Next:** wait for that answer. If yes, fill the gaps in `docs/scholarly-debates/MISSING.md` from the PDFs on
John's computer (see "Picking it up there").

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
  Yves Simon, "On Order in Analogical Sets", stands for one Thomist approach. It is not opened yet, so the page
  does not say what it argues.
- Open each question with the basic frame. For question 1: is pros hen equivocal but not by chance, between
  equivocal and univocal, or only said in many ways? (`FRAME` in `page/content.py`.)
- Each position needs a representative list of authors across the whole history, not only recent ones. Question 1
  now runs from Alexander (c. 200). Questions 2 to 5 have not been widened the same way.
- Cite the Metaphysics by Greek book letters (Γ.2, Ν.6). A quotation keeps its own numbering.
- Describe readings. Don't label a living scholar unless they do so in print or a cited source does.
- Guides: Shields, *Order in Multiplicity*; Zingano's 2025 book; Joseph Owens's footnotes; Rocca's 2004 book.
  None of the four could be opened from the cloud.

## What is here

| File | What it holds |
|---|---|
| `docs/scholarly-debates/READER-BRIEF.md` | The method as given to each reader, with the record format |
| `.../SECOND-READER-BRIEF.md` | The blind second reading |
| `.../MISSING.md` | Works not opened, in order of need, with pages |
| `.../data/works.json` | 125 records (a work read by two readers has two readings; the Stanford entry on analogy is there twice, as `ashworth1999` and `ashworthdettore2025`): catalogue details, what was read, theses and positions in our words, no quotations |
| `.../data/links.csv` | 248 links: who cites whom, for what, and agrees, disagrees, corrects, extends, reports, or mentions |
| `.../notes/part-a.md` to `part-d.md` | Each reader's notes: disputes, who answers whom, whose sorting, open points, wanted |
| `.../page/content.py`, `template.html`, `figures.py`, `bibfix.py` | The page's words, look, the two pictures, and bibliography fixes |
| `.../page/page.html`, `excerpts.json` | The built page, and the excerpts on it with their sources |
| `.../tools/checkquotes.py` | Checks quotations against page text; `test_checkquotes.py` holds the failing cases |
| `.../tools/build_page.py` | Builds the page; stops if any quotation or passage isn't where it says |
| `.../tools/packet.py`, `cmp.py` | Make a blind packet; set the two readings side by side (set `DEBATES_SCRATCH`) |
| `.../tools/count_analogia.py` | The count of words in ἀναλογ- on the page |

The texts that were opened lived in the session's scratch folder and are gone when it ends. `opened_url` in
`works.json` says where each came from. `build_page.py` needs those texts and the full records again, so after
this session change the page by editing `page.html`, or fetch the texts and redo the records you change.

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

- The two literatures hardly read each other. In the works opened on homonymy, no one names Montagnes, Klubertanz,
  or Hochschild. In 13 works after 1960 opened on analogy in Aquinas and Cajetan, no one names Owen, Irwin, Shields, or Aubenque.
- The hinge of question 4 is God, not the name: does Aristotle ever order substances to God by reference to one?
- Weakest parts: question 4 without Rocca's and McInerny's chapters on Aristotle; Owen, Irwin, and Shields mostly
  through critics; Hochschild 2013 through one encyclopedia entry.
- Part d (Scotus, Henry of Ghent, the Arabic tradition) was read and recorded but is not on the page.
- Many open-access sites refuse a cloud client (PhilPapers, Project MUSE, Brill, Wiley, Érudit, Cornell). A person's
  browser opens them. We stopped at each refusal.
- archive.org has private uploads of Owens's book; they were not used. Vanderbilt's own scan (30081001321615) states no
  rights, so it was left alone too.

## Picking it up there

1. Search the drive for the titles in `MISSING.md`, in order.
2. Give each PDF to a reader with `READER-BRIEF.md`. Keep PDFs and their text outside the repository.
3. Start with Owens 54–60 and its notes, Rocca 77–92, McInerny 30–48, Irwin 531–532, and Shields 217–270. For each, check what
   the page now says secondhand, and correct it.
4. Have a second reader reread what changes the page. Grok or Codex can do this from the laptop, and would be the first
   check that isn't Claude's.
