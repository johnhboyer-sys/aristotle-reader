# Outside check: headings for Aquinas's divisions

You are checking headings written by a model of another family. Read only, and write only the one output file named below. Do not run any program on the data: read the items file from start to end and judge from the Latin.

Background. Thomas Aquinas, commenting on Aristotle, divides the text: "Circa hoc duo facit. Primo … Secundo …, ibi, <the words where the second part begins>". An outline turns each part he announces into an entry with an English heading. The owner of the outline has made two rulings on the headings:
1. They are short and plain, and name the matter: "How change is divided", "The three kinds of change". They do not report an act ("The argument stated").
2. A heading asks only where the passage raises a question that the parts under it or beside it answer. Where Aquinas simply states something, the heading states it: "Shame as proper to youth", not "Whether shame belongs to every age". A heading that gives an answer must match what the section finally concludes, not only its opening sentence.

Input: `<ITEMS>`. It is laid out in sections: `# SECTION`, a parent, its parts in order with their places, the parts under those, and the Latin to the end of the section. `>>` marks a heading to judge, with its id. Where the Latin says "characters left out", the whole is in `../../../../in/<work>.json`, a list of `{k, la}`; open it when the cut could hide the conclusion.

For each marked heading, one line in the output, in this exact form:
`<work>|<id>|OK` or `<work>|<id>|FAULT|<kind>|<the deciding Latin, at most 20 words>|<a better heading, ten words at most>`

Kinds:
- FALSE: it says what the Latin does not, or the opposite.
- END: it gives an answer that the end of the section corrects, limits, or strengthens.
- ASKS: it asks where the Latin plainly states, or states where the Latin raises a question.
- WIDE: it covers more than this part, or would fit the parts beside it.
- NARROW: it names an example, a premise, or one member, and misses the matter of the part.
- VOICE: an objection, a doubt, or an opponent's view reads as the teaching of the text.
- SAME: it says what its parent or a sibling says.
- BARE: it cannot be understood beside its parent and siblings.

Leaving out details or reasons is not a fault, and neither is a wording you would only have put otherwise. "How", "What", "Which", and "Why" headings that only name a topic are allowed. If you are unsure, write `OK` and add `|unsure: <reason>`.

Output: `<OUT>`, one line for every marked heading, in order, and nothing else. Finish with a message of at most 100 words: the counts, and the commonest fault.
