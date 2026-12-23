# Draft the division of the text in the continuations of Aquinas's commentaries

Aquinas left five commentaries on Aristotle unfinished, and other men finished them: Cajetan (Peri hermeneias), Peter of Auvergne (De caelo and Politics), and unnamed authors (De generatione, Meteora). Aquinas's own divisions of the text are drafted. You draft the same for one continuator: the parts into which **he** divides Aristotle.

First read `../BRIEF.md` whole. Its rules for parts and headings are the owner's, and they hold here. This file says what is different. Where the two disagree, this file wins.

## Inputs (all paths from this folder, `sources/aquinas-divisions/continuators/`)
- `in/<Work>.json`: the author's paragraphs, `{k, lectio, la, by}`. Keys go on from Aquinas's: `2.3.1` is Book II, lecture 3, paragraph 1. In De caelo a "lecture" is a chapter, `3.ch4`. Quote only from here, and **read every paragraph of your lectures whole**. The `.txt` beside it is a cut of the likely sentences, for finding your way; it misses things.
- `../<Work>.json`: Aquinas's outline of the same work. Look at its last thirty nodes for the voice and for where he stopped. Never edit it.

## What differs here
1. **These are not Aquinas.** Find out how your author announces a part before you mark any. See "How each author divides" below.
2. **Only what he announces.** A part needs his own words saying that Aristotle divides, does, proves, asks, or answers something here: a count ("tria facit", "dividitur in duas"), or an ordered pair or series ("primo ... secundo ..."). Where the plan names only the first member and the others appear later ("Secundo cum dicit ..."), the later member is a part, quoted from where he names it.
3. **Not parts.** Put these in the notes file instead, one entry each, `{k, kind, la, note}`:
   - `pointer`: a "Deinde cum dicit ..." that answers to no announced member. It stays inside the part before it. Give two more fields: `en`, the heading it would have if it were a part, and `under`, the id of the part it stands in. The owner may later rule that some of these are parts.
   - `corollary`: a corollary or closing remark Aristotle draws, which the author neither announces nor counts.
   - `closing`: a closing summary or epilogue he does not announce or count.
   - `doubt`: a doubt, question, or digression of the commentator's own ("Dubitatur hic", "Sed videtur ... Dicendum", "Sed instatur", "Intelligendum est"), as opposed to one Aristotle raises.
   - `exposition`: another man's exposition he reports, or a distinction he draws to explain the text.
     The "primo ... secundo" inside a `doubt` or an `exposition` makes no parts.
   - `beyond`: a member announced here that begins outside the lectures you were given.
   - `mismatch`: he announces a number and gives another, a "primo" has no second, a member never comes, or the text looks faulty.
4. **Counted series** (arguments, reasons, doubts, signs, examples, opinions, ways, conditions) are listed: `"arg": true`, headed "First argument", "Second argument", with his own word ("motivum": "First ground"). List a series that he counts or numbers member by member, even if he gave no total at the head; do not list one of which only some members have a number. `la` for the first member is the words that open it ("In prima dicit", "dicens primo quod"), not the count, which belongs to the parent. If he divides a listed member further, the parts stand beneath it as ordinary parts (`"arg"` absent) with headings that name their matter. No part is added that he does not announce.
5. **Headings.** The owner rejects any heading that reports what was done to the matter: "The argument stated", "The doubt raised", "The intention stated", "The solution given", "The example set out". Name the argument, doubt, or solution itself. Where the Latin has only "primo proponit", take the matter from what he goes on to say. "Proof that ...", "Solution to ...", "Refutation of ...", "Objections to ..." are good where the act is the matter, and they too must say of what. Twelve words or fewer is the aim, sixteen the limit. For an introductory part ("praemittit intentionem suam"), name what is to be treated: "The matter to be treated: the number of the elements".
   Write "enunciation" for *enunciatio*. Say "the best constitution" or "polity" as the Latin term *respublica*, *politia* needs, and keep one English word for one Latin word.

## Fields
As in `../BRIEF.md` (`id`, `parent`, `en`, `la`, `said`, `first`, `ibi`, `lectio`, `broad`, `arg`, `unsure`), with the changes here:
- `by`: whose division it is, on every node, exactly as in `in/<Work>.json`: "Cajetan", "Peter of Auvergne", or "Anonymous".
- `ibi`: the lemma that opens the part. Take it from the paragraph `said` if he gives it there. If he gives none there, but the paragraph `first` opens the part with "cum dicit X", put X. A first member for which he quotes no words of its own takes `null`: do not repeat its parent's lemma.
- `id`: prefixed with your file's tag.
- Your top nodes have parent `"W"`. A lecture that opens "Postquam ... determinavit, hic ..." is often a member of a division announced lectures earlier. Hang it there, and quote the place that announced it.
- `note` on a node, only if a reader of the outline needs it.

Notes go beside your output, as `<name>.notes.json`. `la` is an exact quotation of up to 20 words.

## Before you finish
`python3 -I check.py <Work> <your file> --lectures <L1,L2,...>` must print OK. Then compare with the Latin once more, lecture by lecture: has every "primo ... secundo", every "ibi", and every "cum dicit" become a part or a note? Read the headings alone, top to bottom. Each must make sense in a list.

Write only in your own folder. No git. No network. Do not look in other folders of `drafts/`: another reader may be drafting the same lectures, and the two must not see each other.

## How each author divides (from the pilot, 2026-12-23: eight lectures, each drafted twice)

The two readers found the same parts. What they learned:

**Cajetan (Peri hermeneias).** He announces at the head, with a count, and gives a lemma from the second member on: "Et circa hoc tria facit: primo ...; secundo ...; ibi: X". "Deinde cum dicit: X" resumes each. Watch for:
- a count with only the first member named ("quatuor facit. Primo ...", 2.10.6), the others following in later paragraphs as "Secundo cum dicit", "Tertio cum dicit";
- arguments called "motivum", far apart, with doubts between them (2.10.13, 2.10.17);
- "Et primo, hoc proponit ..." with the proof coming in the next paragraph without a "secundo" (2.7.6-7): make the pair parts, `unsure`;
- his own doubts, long and many, after the exposition: "Dubitatur hic", "Sed instatur", "Occurrit dubium", "Oritur dubitatiuncula", "nota". The text comes back at "Deinde cum dicit" or "addit cum subdit". A doubt is Aristotle's only if Aristotle is the one who raises it ("movet quandam dubitationem ... ibi").

**Peter of Auvergne on the De caelo.** He hardly ever says "ibi". The members are "primo ...; secundo cum dicit, X, ...", at the head of the paragraph that opens the parent, usually two. "Deinde cum dicit X" resumes. "Circa quod primo praemittit intentionem suam", then "Deinde cum dicit ... prosequitur", are two members. Arguments: "ponit rationes duas; secundam cum dicit", or both in one paragraph ("Secundam rationem ponit dicens"). His own doubts are buried in mid-paragraph ("Et, si arguatur ... dicendum", "Ad cuius evidentiam est intelligendum") and can run for pages.

**Peter of Auvergne on the Politics.** "Et dividitur in duas. In prima ... In secunda ..., ibi, X", nested by "Adhuc prima in duas", with whole trees at one head (4.10.4). Often only the later members are named: "Et dividitur in duas ... Secunda, ibi, X". Then the first is a part all the same, quoted from "In prima dicit". Arguments: "secundum quod probat per quatuor rationes. Secunda, ibi, ...". Few digressions ("Circa quod intelligendum est").
Words, to agree with Aquinas's outline: *politia* and *respublica* are both "polity" (never "constitution" or "republic"; "polity called by the common name" for the kind); *status popularis*, *popularis potentia*, *democratia* are "democracy"; *paucorum status*, *paucorum potentia*, *oligarchia* are "oligarchy"; *optimatum status* is "aristocracy"; *regnum* is "kingship"; *medii* are "the middle citizens"; *seditio* is "sedition". The printed text puts *respublica* and the like where the older one has *politia*.

**The author of the De generatione's continuation.** As Aquinas does: "Et circa hoc duo facit: primo ...; secundo ..., ibi: X", with the lemma for every member but the first. Arguments: "per duas rationes. Quarum primam ponit ... Secundam rationem ponit ibi". Conditions numbered as they come ("Secundo ibi:", 1.18.5) without a total are listed. His own remarks come at the end of a paragraph ("Ad evidentiam ... considerandum est"). *Tactus* is "contact", *mixtio* "mixture".

**The author of the Meteora's continuation.** In II and III much as above, but looser lower down: some lemmas come only on arrival, and there are bare pointers. III.6 has a string of numbered questions ("Quarto quaeritur, utrum ..."): these are the commentator's own, `doubt`. **Book IV is different.** Many lectures open "Determinat de ..." or "Prosequitur de ...", with no plan, and go on by "Deinde cum dicit ... determinat de X" with nothing announced (4.9 has four). Under the rule such a lecture is a single part, and each pointer goes in the notes with its `en` and `under`. A counted series inside such a stretch ("patet triplici signo") gets one part to stand under, headed by what the series shows, `unsure`. *Iris* is "the rainbow", *halo* "the halo", *parelii* "mock suns", *virgae* "rods", *coagulatio* "coagulation", *liquefactio* "liquefaction", *homoeomera* "homogeneous bodies".

**All of them.**
- "Dicit", "probat", "concludit", "ostendit" have Aristotle as subject. "Intelligendum", "considerandum", "sciendum", "dicendum" are the commentator's.
- The lemma where a part is announced sometimes differs from the lemma where it opens. Use the one in `said`; note it if the place is in doubt.
- A member of one lecture's division may begin lectures later: "Postquam determinavit de X, hic ..." is usually its opening. Do not start a new top part if the member was announced in your run.
