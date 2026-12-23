# Draft the division of the text in the continuations of Aquinas's commentaries

Aquinas left five commentaries on Aristotle unfinished, and other men finished them: Cajetan (Peri hermeneias), Peter of Auvergne (De caelo and Politics), and unnamed authors (De generatione, Meteora). Aquinas's own divisions of the text are drafted. You draft the same for one continuator: the parts into which **he** divides Aristotle.

First read `../BRIEF.md` whole. Its rules for parts and headings are the owner's, and they hold here. This file says what is different. Where the two disagree, this file wins.

## Inputs (all paths from this folder, `sources/aquinas-divisions/continuators/`)
- `in/<Work>.json`: the author's paragraphs, `{k, lectio, la, author}`. Keys go on from Aquinas's: `2.3.1` is Book II, lecture 3, paragraph 1. In De caelo a "lecture" is a chapter, `3.c8`. Quote only from here, and **read every paragraph of your lectures whole**. The `.txt` beside it is a cut of the likely sentences, for finding your way; it misses things.
- `../<Work>.json`: Aquinas's outline of the same work. Look at its last thirty nodes for the voice and for where he stopped. Never edit it.

## What differs here
1. **These are not Aquinas.** Find out how your author announces a part before you mark any. See "How each author divides" below.
2. **Only what he announces.** A part needs his own words saying that Aristotle divides, does, proves, asks, or answers something here: a count ("tria facit", "dividitur in duas"), or an ordered pair or series ("primo ... secundo ..."). Where the plan names only the first member and the others appear later ("Secundo cum dicit ..."), the later member is a part, quoted from where he names it.
3. **Not parts.** Put these in the notes file instead, one entry each:
   - `pointer`: a "Deinde cum dicit ..." that answers to no announced member. It stays inside the part before it.
   - `closing`: a closing summary or epilogue he does not announce or count.
   - `doubt`: a doubt, question, or digression of the commentator's own ("Dubitatur hic", "Sed videtur", "Intelligendum est", "Dicendum quod"), as opposed to one Aristotle raises. Its inner "primo ... secundo" makes no parts either. The same for other men's expositions he reports, and for distinctions he draws inside his explanation.
   - `mismatch`: he announces a number and gives another, announces a member that never comes, or the text looks faulty.
4. **Counted series** (arguments, reasons, doubts, signs, examples, opinions, ways, conditions) are listed: `"arg": true`, headed "First argument", "Second argument", with his own word. If he divides a listed member further, the parts stand beneath it as ordinary parts (`"arg"` absent) with headings that name their matter. No part is added that he does not announce.
5. **Headings.** The owner rejects any heading that reports what was done to the matter: "The argument stated", "The doubt raised", "The intention stated", "The solution given", "The example set out". Name the argument, doubt, or solution itself. Where the Latin has only "primo proponit", take the matter from what he goes on to say. "Proof that ...", "Solution to ...", "Refutation of ...", "Objections to ..." are good where the act is the matter, and they too must say of what. Twelve words or fewer is the aim, sixteen the limit. For an introductory part ("praemittit intentionem suam"), name what is to be treated: "The matter to be treated: the number of the elements".
   Write "enunciation" for *enunciatio*. Say "the best constitution" or "polity" as the Latin term *respublica*, *politia* needs, and keep one English word for one Latin word.

## Fields
As in `../BRIEF.md` (`id`, `parent`, `en`, `la`, `said`, `first`, `ibi`, `lectio`, `broad`, `arg`, `unsure`), with the changes here:
- `author`: on every node, exactly as in `in/<Work>.json`.
- `ibi`: the lemma that opens the part. Take it from the paragraph `said` if he gives it there. If he gives none there, but the paragraph `first` opens the part with "cum dicit X", put X. It must be found in one of the two. `null` only if neither has one.
- `id`: prefixed with your file's tag.
- Your top nodes have parent `"W"`. A lecture that opens "Postquam ... determinavit, hic ..." is often a member of a division announced lectures earlier. Hang it there, and quote the place that announced it.
- `note` on a node, only if a reader of the outline needs it.

`notes.json`, beside your output: a list of `{k, kind, la, note}`; `la` is an exact quotation of up to 20 words.

## Before you finish
`python3 -I check.py <Work> <your file> --lectures <L1,L2,...>` must print OK. Then compare with the Latin once more, lecture by lecture: has every "primo ... secundo", every "ibi", and every "cum dicit" become a part or a note? Read the headings alone, top to bottom. Each must make sense in a list.

Write only in your own folder. No git. No network. Do not look in other folders of `drafts/`: another reader may be drafting the same lectures, and the two must not see each other.

## How each author divides
(To be filled from the pilot.)
