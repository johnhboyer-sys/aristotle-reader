# Aquinas's division of De anima Book I, redrawn on Berquist's model

A reading site shows Aquinas's commentary on Aristotle's De anima beside Aristotle's text. It will show Aquinas's division of the text at two levels: a **broad outline** of the whole work (the plan across lectures), and the **full subdivisions inside each lectio**. A first draft of the division exists (`current-book1.json`) and the site's owner, a Thomist, rejected it on two counts. Your task: redraw Book I on the model below, both levels in one tree.

Work only in this folder. Write `out-1.json` (and a script that writes it, if you use one). Edit nothing else.

## Inputs (this folder)
- `book1.json`: every paragraph of Aquinas on Book I, `{n, lectio, la, en}`: n is Pirotta's (Marietti 1959) number, la the Latin, en Foster–Humphries (1951), a reading help only.
- `greek.txt`: Aristotle's Greek, one Bekker line a row (`403b24  …`). Use the line labels exactly; a few labels occur twice, keep that in mind.
- `current-book1.json`: the rejected draft, 110 nodes, same fields as the output. Its `la`, `said`, `first`, `ibi`, `from`, and `greek` were checked against the Latin and Greek by a second model and are mostly right; reuse them where the part survives. Its headings (`en`) are what was rejected.
- `check.py`: `python3 check.py book1.json out-1.json greek.txt` must print `OK`.

## What was rejected, in the owner's words
1. The first draft (154 nodes) made a part of every counted argument (Aquinas's "decem rationibus: quarum prima …", "secunda ratio …"). The owner: "This isn't a divisio." Those were pruned to the 110 nodes you have; prune any that remain. A series of reasons for one conclusion is one part, not one part per reason.
2. Headings like "About its substance", "About its parts", "The help its accidents give", "Against it" (against what?): they "aren't descriptions of what Aristotle is doing". Rewrites as sentences ("He asks whether…", "He shows that…"): "Those suck."

## The model: Berquist's division of Aquinas on the Posterior Analytics (Dumb Ox Books), transcribed
Whole work (lectio range, then Bekker with chapter):

```
I. The need for demonstration, I.1–3 (1.71a1–1.71b9)
II. The demonstration, I.4–44 (2.71b10–34.89b20)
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
    1. The four questions and their relation to the middle term, II.1
    2. Coming to know the middle term, II.2–19
      a. Definition, what a thing is, and the causes in relation to demonstration, II.2–12
        i. Definition and what a thing is in relation to demonstration, II.2–8
        ii. The causes in relation to demonstration, II.9–12
      b. Searching for definitions and causes, II.13–19
        i. Searching for definitions, II.13–16
        ii. Searching for causes, II.17–19
  B. The first indemonstrable principles, II.20
```

His closer division of I.9–25:

```
I. Definitions of "said of all," "per se" and "commensurately universal," I.9–12
II. The premises of demonstration, I.13–25
  A. The premises of the why-demonstration, I.13–22
    1. Necessary and per se principles, I.13–14
    2. Proper principles, I.15–22
      a. Proper principles as not extraneous and not common, I.15–17
        i. Proper principles as not extraneous, I.15
        ii. Definitions and demonstrations as eternal, I.16
        iii. Proper principles as not common, I.17
      b. Consideration of common and proper principles, I.18–22
        i. Differences among these principles, I.18–19
        ii. Relation of the demonstrative sciences to these principles, I.20–22
  B. The premises of the fact-demonstration, I.23–25
```

The owner underlined "Necessary and per se principles" / "Proper", and in a. "Proper", "not extraneous", "not common": the point to learn.

## Heading rules, drawn from the model
- A short noun phrase naming the matter of the part exactly, as Aquinas frames it, in his terms put into plain English ("why-demonstration" for propter quid, "per se", "commensurately universal"). Not a vague topic word, not a sentence, no pronoun without its noun ("Against it" fails), no "Aristotle", no "he shows". A phrase may name the act when the part is that act ("Proof that demonstrations cannot proceed infinitely", "Searching for causes"), and a disputed view by its holders ("Democritus and Leucippus on the soul", if that is the part).
- Parallel: siblings are named by the term that divides them. A parent's heading names the terms its children take up ("not extraneous and not common"); each child keeps the parent's word and adds its own difference ("Proper principles as not extraneous"). A part that falls outside the announced pair gets its own plain heading (ii above).
- Each heading must stand alone when read in a list with its siblings and parent: a reader seeing only the outline must know what each part treats.
- Reuse Aquinas's own words: the heading should be a fair English rendering of what his `la` announces.

## The two levels
- One tree, pre-order, every node with the fields of `current-book1.json` (`id, parent, en, la, said, first, ibi, from, greek, lectio`) plus `broad` (true or false).
- `broad: true` marks the broad outline: Berquist's level, the plan across lectures. Its leaves are a lectio or a run of lectiones; it does not go inside a lecture, except where Aquinas's major part begins mid-lecture (then it is still broad, since it carries the plan). Every broad node's parent is broad. Aim for the depth Berquist's whole-work outline has; Book I is one branch of the whole work, so perhaps three to five levels inside it.
- `broad: false` nodes are the subdivisions inside a lecture: every part Aquinas announces ("dividitur in duas", "primo … secundo …", "circa hoc tria facit", "ibi"), minus counted arguments, with headings under the same rules.
- Keep the whole-work root `W` as the first node (heading may change), with Book I's parts under it as in the draft.

## Check before you finish
`check.py` prints OK. Then read your broad outline alone, top to bottom, as Berquist's is read: it must give the plan of Book I with no gaps (every lectio 1–14 falls under some broad leaf) and no heading that needs the text to be understood.

## Report (final message only)
Output path, check.py result, node counts (broad, not broad), the broad outline itself as an indented list with lectio ranges, and every place you were unsure (paragraph, Latin, what you did), including any draft part you dropped or merged and why. Nothing else.
