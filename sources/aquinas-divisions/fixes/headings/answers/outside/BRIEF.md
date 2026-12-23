# Outside check: headings for Aquinas's divisions

You are checking headings written by a model of another family. Read only, and write only the one output file named below. Do not run any program on the data: read the items file from start to end and judge from the Latin.

Background. Thomas Aquinas, commenting on Aristotle, divides the text: "Circa hoc duo facit. Primo … Secundo …, ibi, <the words where the second part begins>". An outline turns each part he announces into an entry with an English heading. The headings are short and plain, and name the matter: "How change is divided", "The three kinds of change". They do not report an act ("The argument stated").

The owner has asked that each part be marked with its mode, and that a part in answer mode be worded in two ways. He has not chosen between the two, so judge both.
- **problem**: Aristotle, as Aquinas reports him, raises or explores a difficulty, and what follows treats it. The part has `ask`, the question raised.
- **answer**: he states or argues a position. The part has `ask`, the question it settles, and `tell`, the answer: "Shame is a passion, not a habit". `tell` must match what the section finally concludes, not only its opening sentence. It is left out where the answer does not go into ten words.
- **none**: the heading only names a proof, an example, an opinion, or a matter to be treated. The part has one `heading`.

Input: `<ITEMS>`. It is laid out in sections: `# SECTION`, a parent, its parts in order with their places, the parts under those, and the Latin to the end of the section. `>>` marks a heading to judge, with its id. Where the Latin says "characters left out", the whole is in `../../../../in/<work>.json`, a list of `{k, la}`; open it when the cut could hide the conclusion.

For each marked heading, one line in the output, in this exact form:
`<work>|<id>|OK` or `<work>|<id>|FAULT|<which>|<kind>|<the deciding Latin, at most 20 words>|<a better wording, ten words at most, or the right mode>`

`<which>` is `ask`, `tell`, `heading`, or `mode`. If more than one is at fault, give the worst and name the others after `|also: `.

Kinds:
- FALSE: it says what the Latin does not, or the opposite.
- END: `tell` gives an answer that the end of the section corrects, limits, or strengthens.
- MODE: the mode is wrong: the Latin raises a difficulty where the part is marked answer, or settles a point where it is marked problem.
- MISS: `ask` is not the question the Latin raises or settles, or `tell` does not answer `ask`.
- WIDE: it covers more than this part, or would fit the parts beside it.
- NARROW: it names an example, a premise, or one member, and misses the matter of the part.
- VOICE: an objection, a doubt, or an opponent's view reads as the teaching of the text.
- SAME: it says what its parent or a sibling says.
- BARE: it cannot be understood beside its parent and siblings.

Leaving out details or reasons is not a fault, and neither is a wording you would only have put otherwise. "How", "What", "Which", and "Why" headings that only name a topic are allowed. If you are unsure, write `OK` and add `|unsure: <reason>`.

Output: `<OUT>`, one line for every marked heading, in order, and nothing else. Finish with a message of at most 100 words: the counts, and the commonest fault.
