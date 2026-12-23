# Draft Aquinas's division of the text of one commentary (or some books of one)

A reading site shows Aquinas's commentaries on Aristotle beside Aristotle's text, with Aquinas's division of the text (divisio textus) at two levels: a **broad outline** of the whole work (the plan across lectures), and the **full subdivisions inside each lectio**, plus a list wherever Aquinas numbers arguments or another series. The De anima is done and its owner, a Thomist, has ruled on it. Your task: a **provisional draft** of the same for the books named in your prompt. It will be read and corrected later; get the parts right first, headings second, and say where you were unsure.

Write only your output file (path in your prompt) and, if you use one, a script beside it named after it (`out/<name>.py`). Edit nothing else. Do not run git.

## Inputs (folder `sources/aquinas-divisions/` of the worktree; absolute path in your prompt)
- `in/<Work>.json`: every paragraph of Aquinas's commentary, in order, `{k, lectio, la}`. `k` is the paragraph key, `"lib.lectio.n"` (Corpus Thomisticum's numbering: n restarts in each lectio; Meteora counts `cap.` in place of lectio, De sensu and De memoria count `tr.` in place of lib.), `"pr.N"` for a prooemium. `la` is the Latin (Corpus Thomisticum, the Marietti text). No English is given; read the Latin.
- `in/<Work>.txt`: the same paragraphs, one a line (`k | …`), cut to each paragraph's first sentence and every sentence with a division word (ibi, primo/secundo, dividitur, facit, circa hoc …). Read it to find the parts fast, but it can miss one: when a lectio's plan is unclear, read its paragraphs whole in the `.json`, and quote only from the `.json`.
- `../aquinas-da/division/berquist/out-1.json`: the finished De anima Book I (154 nodes) in the same shape, with headings the owner accepted. **Read its headings top to bottom before you start: that is the voice.** Its `depth` field is for indenting; you need not write depth.
- `check.py`: `python3 -I check.py <Work> <your output> --books <b,b> --context W` must print `OK`.

## The owner's rules (his words where quoted)
1. **What is a part.** "The guide is when Aquinas says 'Here Aristotle does n things' or 'first, he does…'": a part exists only where Aquinas states what Aristotle does: "circa hoc n facit", "dividitur in n partes", "primo … secundo …", with "ibi" or "cum dicit" marking where each part begins. Nothing else makes a part: not a topic change you notice, not a paragraph break, not a sorting of problems that only classifies them.
2. **Counted series are listed, not made parts.** Where Aquinas numbers arguments or reasons for one conclusion ("probat sex rationibus", "primam rationem ponit … secundam …"), or numbers any other series (difficulties, opinions, signs, conclusions, objections, solutions, questions), the part stays one part, and the members follow as its children with `"arg": true`, `"broad": false`, headed only by their place and his word: "First argument", "Second argument" … ("First sign", "First difficulty", if that is his word). The parent heading need not name the count.
3. **Headings on Berquist's model** (Aquinas on the Posterior Analytics, Dumb Ox Books): a short noun phrase naming the matter of the part exactly, in Aquinas's terms put into plain English: "The demonstration absolutely considered", "Proper principles as not extraneous and not common", "Proof that demonstrations cannot proceed infinitely", "Searching for causes". Not a vague topic word ("About its substance"), not a sentence ("He asks whether …"), no pronoun without its noun ("Against it"), no "Aristotle", no "the Philosopher", no "he shows". A heading may name the act when the part is that act ("Proof that …").
   **He rejects headings that report what was done to the matter instead of naming it**: "The argument stated", "The doubt raised", "The solution given", "The opinion set out", "The conclusion shown". His words, 2026-12-23, on "The argument stated: what comes to be goes to its end as to a principle": "The argument stated. That's so AI. I hate that." Name the doubt, the opinion, the argument, or the solution itself. Where the Latin has only "primo proponit rationem", take the matter from what the part goes on to say. A heading that names the act stays only where the act is the matter ("Proof that …", "Refutation of …", "Solution to …").
4. **Parallel siblings.** Siblings are named by the term that divides them; a parent names the terms its children take up; each child keeps the parent's word and adds its own difference ("Proper principles" → "Proper principles as not extraneous" / "Proper principles as not common").
5. **Objections are headed as objections.** Where Aquinas says Aristotle argues against a view ("disputat contra", "improbat", "obiicit", "reprobat", "destruit"), the heading says so: "Objections to Democritus's opinion on …", "Refutation of Plato's opinion …". A bare "The soul as moved" would read as Aristotle's own teaching.
6. **Small rulings.** "Solution to", never "Solution of". The possessive for a named holder: "Democritus's opinion", "Plato's opinion". Where the Latin says *simpliciter*, write `_simpliciter_` (printed in italics), never "simply"; the same for *per se*, written plain. Say Aquinas's term plainly ("the principle of local motion"), not an awkward coinage ("the mover in place").
7. Each heading must stand alone when read in a list with its parent and siblings, and be a fair English rendering of what its `la` announces.

## The two levels
- **`broad: true`** marks the broad outline, Berquist's level: the plan of the work across lectures. Its leaves are a lectio or a run of lectiones; it goes inside a lecture only where a major part begins mid-lecture. Every broad node's parent is broad (or `W`). Every lectio of your books falls under some broad leaf. Aquinas usually states the plan at the opening of a book or a major section ("Postquam Philosophus … in hoc libro …", "dividitur in duas partes"): build the broad outline from those statements.
- **`broad: false`** nodes are every part Aquinas announces inside the lectiones, and the listed series (rule 2).
- For an example of Berquist's broad outline, his Posterior Analytics, whole work:

```
I. The need for demonstration, I.1–3
II. The demonstration, I.4–44
  A. The demonstration absolutely considered, I.4–36
    1. The demonstration itself, I.4–30
      a. Demonstration as producing scientific knowledge, I.4–26
        i. The definition of demonstration, I.4–8
        ii. The premises of demonstration, I.9–25
        iii. The form of the demonstration, I.26
      b. Ignorance and error in the demonstrative sciences, I.27–30
    2. Proof that demonstrations cannot proceed infinitely, I.31–36
  B. Comparison of demonstrations and sciences, I.37–44
III. The principles of demonstration, II.1–20
  A. The middle term: the definition and the cause, II.1–19
    …
  B. The first indemonstrable principles, II.20
```

## Output: one JSON list, pre-order (each parent before its children, siblings in text order)
Each node:
- `id`: a path, e.g. `"1"`, `"1.2"`, `"1.2.3"`, listed series `"1.2.a1"`, `"1.2.a2"`. Unique in your file. For an output covering only some books, prefix every id with your file's tag given in the prompt (e.g. `"EN2:1.2"`), so files can be joined.
- `parent`: the parent's id; your top-level nodes take `"W"` (the work's root, which you do not write).
- `en`: the heading.
- `la`: Aquinas's words that announce this part, quoted exactly from paragraph `said` (a clause, not the whole paragraph; for a listed member, the words that open it: "Secundam rationem ponit").
- `said`: the key of the paragraph where Aquinas announces the part (usually the parent's division).
- `first`: the key of the paragraph where the exposition of the part begins.
- `ibi`: the cue Aquinas quotes from Aristotle where the part begins ("ibi, videtur autem et ad veritatem" → `"videtur autem et ad veritatem"`), exactly as in paragraph `said`; `null` when he gives none.
- `lectio`: the lectio of `first`, as in `in/<Work>.json` (e.g. `"3.4"`).
- `broad`: true or false. `arg`: true on listed members only.
- `unsure` (optional): one short line where you doubt the part or the heading.

A prooemium of Aquinas's own (keys `pr.N`) is not a division of Aristotle: make it one broad node "Prooemium" only if your books include it, with no children unless Aquinas divides Aristotle's text inside it.

## Before you finish
`check.py` prints OK. Then read your broad outline alone, top to bottom: it must give the plan of your books with no gaps and no heading that needs the text to be understood. Spot-check ten random lectiones: does every "primo … secundo … ibi" in them have its parts?

## Report (final message only, under 400 words)
Output path, check result, node counts (broad, other parts, listed members), the broad outline as an indented list with lectio ranges (lect. given as book.lectio), a proposed heading for the root W if your file covers the work's opening, how your top-level nodes should join the books before or after yours if your file covers only some books (quote the Latin that says so), and the places you were least sure of (key, Latin, what you did). Nothing else.
