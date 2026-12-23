# The shorter headings (manner C)

On 2026-12-23 John was shown Physics V.1 (lectio 5.2) with three sets of headings: A as they stand, B the first new drafts (`../headings.json`), C a shorter set drafted by the coordinating session. His words: "C seems best". The three pairs he saw:

| Part (Phys) | A, now | B | C, his choice of manner |
|---|---|---|---|
| P2:1.1.2.1.1 | The division of change stated | Division of change by affirmed and denied terms | How change is divided |
| P2:1.1.2.1.1.2 | The division of change concluded | Conclusion: change from subject to subject, to non-subject, and from non-subject | The three kinds of change |
| P2:1.1.2.1.2 | The parts of the division of change made plain | Generation and corruption as not motion, the remaining change as motion | Which kinds of change are motion |

He chose the manner, not any other wording. What follows is our reading of it, not his words.

## The manner
- Name the matter in plain words, as briefly as it can be done. Most headings should run four to seven words. Ten is the most, not the aim.
- Do not pack the result of the passage into the heading. The reader is about to read it. "The three kinds of change", not the three kinds.
- Write as a person would in a table of contents. "How …", "Which …", "Whether …", and "Why …" are good where Aristotle settles just that. Prefer them, or a plain noun phrase, to "X as Y" and to a colon with a summary after it.
- No heading that reports what was done to the matter: no "stated", "concluded", "made plain", "shown", "explained", "Statement of", "Determination of", "The proposition".

## What shortening must not do
- **Make it false or too wide.** If Aquinas limits the point, the heading keeps the limit: "Circular motion alone as endless" is not "Endless motion". Check: would the heading fit a part that says something else? Would it cover the parts beside it?
- **Repeat the parent, or read the same as a sibling.** The heading says what this part adds. In a pair "the point / its proof", the first names the point ("Whether rest is opposed to generation"), the second the proof, with its ground if the Latin gives one briefly ("Proof from the kinds of motion").
- **Hide whose view it is.** An objection, a doubt, or an opponent's opinion is marked, with the holder where the Latin names one: "Objection from the senses", "Plato's opinion on place", "A doubt about slaves".
- **Lose the step where the step is the point.** Keep "Proof that generation is not motion", "Objection from …", "Reply to …", "Solution to …", "Refutation of …", "Example of …".
- **Lean on a pronoun or a bare word**: "its cause", "the argument", "the second point". It must be understood in a list with its parent and siblings. It may use a word its parent has just made clear, but it names its noun.

The rest of `../../../BRIEF.md`, rules 3 to 7, stands: Aquinas's terms in plain English, `_simpliciter_`, "Solution to", the possessive for a holder, no "Aristotle", no "he". Keep "enunciation" (John has not ruled on the word). Oxford comma. Sentence case, no full stop.

## Examples of ours, not seen by John
- "Privation and habit as the first contrariety" is short and exact already: keep it.
- "Quality, quantity, and place as the three genera in which there can be motion" → "The three genera that admit motion"
- "Virtue as an elective habit in the mean relative to us, determined by reason" → "The definition of moral virtue"
- "A resulting doubt: whether friends are needed more in good fortune or in bad" → "Whether friends are needed more in good fortune or bad"

## Drafting
Your pack `pack-<share>.txt` has one entry to a part: its id, the headings above it, beside it, and below it, Aquinas's announcing words, and the Latin of the part (cut at about 1,300 characters; the whole is in `../../../in/<Work>.json`). `[*]` marks neighbours that are being redone too; the wording shown for them is the old one, so plan each family of parts together. Headings without `[*]` do not change.

1. Read the Latin of the part. Write the heading from it, not from the old wording.
2. Only then look at B (`../headings.json`, `new`, with `key_la`). It was checked against the Latin. If B shows that you missed the point of the part, correct yourself. Do not trim B.
3. Write `out-<share>.json`: a list, one entry for each part of the pack, in its order: `{"work","id","c","key_la","unsure"}`. `key_la` is an exact quotation (up to 25 words) from the part's Latin that carries the heading. `unsure`, only where you are, is one plain sentence.
4. Run `python3 -I validate.py out-<share>.json` in this folder until it reports 0 faults. Its notes are not faults, but look at each one.
Do not write headings by a script. Change no other file. No git.
