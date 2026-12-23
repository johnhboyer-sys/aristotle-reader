# Question or answer

On 2026-12-23 John was shown Ethics IV, lect. 17, with two headings worded as questions (A) and as answers (B): "Whether shame is a passion or a habit" or "Shame as more a passion than a habit", and "Whether shame belongs to every age" or "Shame as proper to youth". He said, by voice:

> "Um, uh, sed magis assimilator passione quam habitui. Uh, but what does he end up concluding? Does he conclude it is just a passion? Or it is something between passion and habit, right? If we're giving the answer needs to track what's going to come at the end of that section, even if there's subsections underneath it. I don't mind the question if it's raising the question and then everything in the subsection divisio underneath it is set out to answer that. Um, uh, but straightforward things. Now, whether shame belongs to every age, shame is proper to youth. I'm kind of fine with A or B there. Although based off the way that he's talking, in that it looks a bit more like B is the proper heading. He's not really asking a question there. So much as stating that."

## The rule as we read it (our words)
1. **A question where a question is raised.** The heading asks if the Latin asks: "movet quaestionem", "dubitat", "quaerit", "inquirit utrum", "est dubitatio utrum". Either the parts under this one are set out to answer it, or this part raises it and the parts beside it answer it.
2. **A statement where he states.** "Proponit quod intendit. Et dicit quod …", "ostendit quod …", "concludit quod …": the heading says what is said. "Ostendit utrum" is not asking, if what follows is a plain statement.
3. **An answer follows the end of the section.** Before you word a heading that gives an answer, read to the end of the section: the parts under it, and the proofs, corrections, and limits in the parts beside it. If the opening and the conclusion differ in strength or in scope, follow the conclusion. An opponent's opinion, an objection, or a claim later corrected must be marked as such ("The opinion that …", "Objection that …").
4. **"How …", "What …", "Which …", "Why …" that only name a topic may stay**: "What prudence is", "How change is divided", "The three kinds of change", "Why health arises by chance and houses never". Change one only where it hides a plain statement that could be put as briefly ("Which age has shame" → "Shame as proper to youth"), or where it takes for granted something the section does not grant. "Whether …" is the form to look at hardest.

## The manner, unchanged
Plain words, about seven, ten at most. No "stated", "concluded", "shown", "made plain". No pronoun without its noun, no "Aristotle", no "he". Aquinas's terms in plain English, `_simpliciter_`, "Solution to", the possessive for a holder. A noun phrase, not a sentence: "No motion of motion", "Shame as proper to youth", "Prudence and incontinence never together". Keep a limit the Latin sets. Do not pack in the reasons or the details: the answer, and no more. Different from the parent, from the parts beside it, and from the parts under it, whose wording you can see. If the part beside it reads "Proof that shame befits youth", do not write "That shame befits youth". The rest is in `../../../BRIEF.md`, rules 3 to 7. Keep "enunciation".

These are settled; keep them as they are: Phys `P2:1.1.2.1.1`, `P2:1.1.2.1.1.2`, `P2:1.1.2.1.2`. These too, as changes: EN `E2:2.2.2.1.1.2.1.2.2.1.2.1.1` becomes "Shame as proper to youth"; EN `E2:2.2.2.1.1.2.1.2.2.1.1.1` waits on John: keep it, with `open`.

## Your pack
`pack-<share>.txt` is laid out in sections: a parent, all its parts in order with their places, the parts under those, and the Latin to the end of the section. `>>` marks a heading to judge, with its id. Long Latin is cut in the middle or shown part by part; the whole is in `../../../in/<Work>.json`, a list of `{k, la}`. Open it whenever the cut could hide the conclusion.

Judge **every** marked heading, whatever it opens with. A heading that opens with no question word may still give an answer ("Material principles as many") and falls under rule 3.

Write `out-<share>.json`, a list with every marked heading once: `{"work","id","kind","do","la","new","why","open"}`.
- `kind`: `question` (it asks), `answer` (it gives an answer or a view), or `topic` (it names a matter, a proof, an example, a summary, and takes no side). Judge the heading as it reads now.
- `do`: `keep` or `change`.
- `la`: an exact quotation, up to 30 words. For a kept question, the words that raise it. For a kept answer, the words at the end of the section that bear it out. For a change, the words the new heading rests on. Not needed for a kept topic.
- `new` and `why` (one plain sentence): for a change only.
- `open`: only where John must decide, since the text leaves the matter open, or its opening and its end pull apart. One plain sentence.

Write each judgment yourself, not by a script. Then run `python3 -I validate.py out-<share>.json` until it reports 0 faults. Change no other file. No git.
