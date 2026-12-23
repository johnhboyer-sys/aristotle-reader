# Question or answer: both, and the mode of each part

On 2026-12-23 John was shown Ethics IV, lect. 17, with two headings worded as questions (A) and as answers (B). He has **not** decided between A and B. This is what he said, by voice, in order:

> "Um, uh, sed magis assimilator passione quam habitui. Uh, but what does he end up concluding? Does he conclude it is just a passion? Or it is something between passion and habit, right? If we're giving the answer needs to track what's going to come at the end of that section, even if there's subsections underneath it. I don't mind the question if it's raising the question and then everything in the subsection divisio underneath it is set out to answer that. Um, uh, but straightforward things. Now, whether shame belongs to every age, shame is proper to youth. I'm kind of fine with A or B there. Although based off the way that he's talking, in that it looks a bit more like B is the proper heading. He's not really asking a question there. So much as stating that."

> "And also the notion is it beginning by raising a problem and then what follows treats of it, or is it really arguing a point or stating a point, right? What is Aristotle doing in this section? Is he first exploring a difficulty, right, or problem, or is he directly arguing a position? So what better categorizes, according to what Aquinas says, the mode Aristotle's in? Is it problem mode where he's considering a question, or is it answer mode?"

> "Yeah, so if we did B there, it would be fear, it'd be shame is a passion, not a habit. Or fear is a passion. Or whether fear is a passion."

> "Would be the proper heading. For A or B. I'm still not fully decided whether to go A or B, but I want that kind of clarity and precision."

What follows is our reading of it, not his words.

## First, the mode
Go by what Aquinas says is being done, in the paragraph and in the parts under it.
- **problem**: a difficulty is raised or explored, and what follows treats it. Signs: "movet quaestionem", "movet dubitationem", "inquirit utrum", "obiicit".
- **answer**: a position is stated or argued. Signs: "proponit quod intendit", "ostendit", "probat", "concludit", "determinat veritatem", "solvit".
- **none**: the heading only names a proof, an example, a summary, an opinion, or a matter to be treated, and asks nothing and takes no side ("Proof from the effect of shame", "Three opinions on comets"). A heading that names a step keeps its word and is always none: "Proof that …", "Refutation of …", "Objection that …", "Reply to …", "Solution to …", "Doubt about …", "Conclusion: …", "Example of …".

The verb is evidence, not a rule to apply by machine: "ostendit utrum", "dicit de quo est intentio" can go either way. A part inside a problem may itself be in answer mode ("solvit"); the part above it stays in problem mode. Every heading that opens with a question word (Whether, How, What, Which, Why, Where, When, Who, To whom, In what …) is problem or answer, never none. So is every heading that gives an answer ("Material principles as many").

## Then the headings
- **Problem mode**: the question alone (`ask`). It must be the question the Latin raises, exactly.
- **Answer mode**: both. `ask`, the question that the section answers, as exact as the answer; and `tell`, the answer, as a plain sentence with its verb: "Shame is a passion, not a habit", "Shame is proper to youth".
  - **`tell` must match what the section finally concludes.** Read to its end first: the parts under it, and the proofs, limits, and corrections in the parts beside it. If the opening and the end differ in strength or scope, follow the end.
  - An opponent's opinion, an objection, or a claim later corrected is never told as true.
  - A "How", "What", "Which", or "Why" heading that names a topic keeps it as `ask`, corrected if the Latin needs it. Give `tell` too if the answer goes into ten words. If it does not, leave `tell` out and say in `no_tell`, in a few words, why. For "Whether …" `tell` is always needed.
- **None**: the heading stays. Only if the Latin makes it false, or it gives an opponent's view as the truth, give `fix`, a better one.

## The manner of both
John wants clarity and precision. Plain words, about seven, ten at most. The answer and no more: no reasons, no details. Keep a limit the Latin sets. No "stated", "concluded", "shown", "made plain". No pronoun without its noun, no "Aristotle", no "he". Aquinas's terms in plain English, `_simpliciter_`, "Solution to", the possessive for a holder. No full stop. Neither wording may be the same as its parent, a part beside it, or a part under it, whose headings you can see. The rest is in `../../../BRIEF.md`, rules 3 to 7. Keep "enunciation".

Settled: Phys `P2:1.1.2.1.1`, `P2:1.1.2.1.1.2`, `P2:1.1.2.1.2`: `ask` is the heading as it is. EN `E2:2.2.2.1.1.2.1.2.2.1.1.1`: `tell` is "Shame is a passion, not a habit" (John's words).

## Your pack
`pack-<share>.txt` is laid out in sections: a parent, all its parts in order with their places, the parts under those, and the Latin to the end of the section. `>>` marks a heading to judge, with its id. Long Latin is cut in the middle or shown part by part; the whole is in `../../../in/<Work>.json`, a list of `{k, la}`. Open it whenever the cut could hide the conclusion.

Write `out-<share>.json`, a list with every marked heading once: `{"work","id","mode","mode_la","ask","tell","no_tell","la","fix","why","open"}`, leaving out what does not apply.
- `mode_la`: the exact Latin that shows the mode, up to 20 words. Needed for problem and answer.
- `la`: the exact Latin, up to 30 words, that `tell` or `fix` rests on; for `tell`, from the end of the section where it differs from the opening.
- `why`: one plain sentence, where `ask`, `tell`, or `fix` says something other than the heading now says.
- `open`: only where the text leaves the matter open, or its opening and its end pull apart, so that John must look. One plain sentence.

Write each judgment yourself, not by a script. Then run `python3 -I validate.py out-<share>.json` until it reports 0 faults. Change no other file. No git.
