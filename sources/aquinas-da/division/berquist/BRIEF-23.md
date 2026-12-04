# Aquinas's division of De anima Book N (II or III), on the model of the finished Book I

A reading site shows Aquinas's commentary on Aristotle's De anima beside Aristotle's text, with Aquinas's division of the text at two levels: a **broad outline** (the plan across lectures) and the **full subdivisions inside each lectio**, plus a list of the arguments wherever Aquinas numbers them. Book I is done and the site's owner, a Thomist, likes it: `out-1.json` is your model. Your task: redraw Book N the same way.

Work only in this folder (the absolute path is given in your prompt). Write `out-N.json` (and a script that writes it, if you use one). Edit nothing else.

## Inputs (this folder)
- `bookN.json`: every paragraph of Aquinas on Book N, `{n, lectio, la, en}`: n is Pirotta's (Marietti 1959) number, la the Latin, en Foster–Humphries (1951), a reading help only. `book23.json` holds Books II and III together (some Book III parts are announced in Book II paragraphs).
- `greek.txt`: Aristotle's Greek, one Bekker line a row. Use the labels exactly; a few occur twice.
- `current-bookN.json`: the old draft for Book N. Its `id`, `parent`, `la`, `said`, `first`, `ibi`, `from`, `greek`, `lectio` were checked against the Latin and Greek by a second model; keep them where the part survives. Its headings (`en`) were written under a rule the owner rejected; write new ones.
- `arguments-bookN.json`: the numbered arguments taken out of the old draft (positions checked). They come back as a list (see below).
- `context-bookN.json`: the parts from earlier books that Book N's top parts hang under. Keep those parent ids exactly; do not output those nodes.
- `out-1.json`: the finished Book I. Read its headings top to bottom before you start: that is the voice.
- `check2.py`: `python3 check2.py book23.json out-N.json greek.txt context-bookN.json` must print `OK`.

## The owner's rules (all from his own words)
1. **What is a part.** "The guide is when Aquinas says 'Here Aristotle does n things' or 'first, he does…'": a part exists only where Aquinas states what Aristotle does ("circa hoc n facit", "dividitur in n partes", "primo … secundo …", with "ibi" or "cum dicit" marking where each begins). Nothing else makes a part: not a topic change you notice, not Foster–Humphries' paragraphing, not a sorting of problems ("quorum primum … secundum …" that only classifies).
2. **Numbered arguments are not parts but are listed.** "We could subdivide into list of arguments when Aquinas numbers them. First argument (n. 75); Second argument (n. 78); etc." Where Aquinas counts reasons for one conclusion ("probat sex rationibus", "primam rationem ponit … secundam …"), the part's heading names the count when he gives one ("Six arguments that the soul is not moved per se", from "probat … sex rationibus"), and the arguments follow as children with `arg: true`, `broad: false`, headed only "First argument", "Second argument", … (or "First saying", etc., if that is his word). Use `arguments-bookN.json` for their positions; add any he numbers that it lacks.
3. **Headings on Berquist's model** (Aquinas on the Posterior Analytics, Dumb Ox): short noun phrases naming the matter exactly, in Aquinas's terms in plain English, e.g. "The demonstration absolutely considered", "Proper principles as not extraneous and not common", "Proof that demonstrations cannot proceed infinitely". Not vague topic words ("About its substance"), no pronoun without its noun ("Against it"), not sentences ("He asks whether…"), no "Aristotle", no "he shows".
4. **Parallel siblings.** Siblings are named by the term that divides them; the parent names the terms its children take up; a child keeps the parent's word and adds its difference ("Proper principles" → "… as not extraneous" / "… as not common").
5. **Objections are headed as objections.** Where Aquinas says Aristotle argues against a view ("disputat contra", "improbat", "obiicit"), the heading says so: "Objections to the soul as self-moving number", "General objections to the soul being moved" / "Particular objections to the soul being moved", "Objections to Democritus on the soul's motion". A bare "The soul as moved" reads as Aristotle's own teaching and is wrong there.
6. **Small wording rulings.** "Solution to", never "Solution of". Opinions with a holder: the owner wrote "Democritus's opinion" for one heading; whether the possessive applies everywhere is not yet ruled, so use it and list in your report each heading where you did.
7. Each heading must stand alone in a list with its parent and siblings, and be a fair English rendering of what its `la` announces.

## Output: `out-N.json`
One list in pre-order, each node with the fields of `out-1.json`: `id, parent, en, la, said, first, ibi, from, greek, lectio, book, depth, broad`, and `arg: true` on listed arguments. Keep the old ids where the part survives; new ids for arguments as `<parent id>.a1`, `.a2`, …
- `broad: true` marks the broad outline: Berquist's level, the plan across lectures. Its leaves are a lectio or a run of lectiones; it goes inside a lecture only where a major part begins mid-lecture. Every broad node's parent is broad (or a context node). Every lectio of Book N falls under some broad leaf.
- `depth`: the old draft's depth for kept parts; parent depth + 1 for arguments.

## Before you finish
`check2.py` prints OK. Then read your broad outline alone, top to bottom: it must give the plan of Book N with no gaps and no heading that needs the text to be understood.

## Report (final message only)
Output path, check result, node counts (broad, other parts, arguments), the broad outline as an indented list with lectio ranges, and every place you were unsure (paragraph, Latin, what you did), including draft parts you dropped or merged and why. Nothing else.
