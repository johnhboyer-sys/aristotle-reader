# Outside check: short headings for Aquinas's divisions

You are checking headings written by a model of another family. Read only, and write only the one output file named below. Do not run any program on the data: read the items file from start to end and judge from the Latin.

Background. Thomas Aquinas, commenting on Aristotle, divides the text: "Circa hoc duo facit. Primo … Secundo …, ibi, <the words where the second part begins>". An outline turns each part he announces into an entry with an English heading. The owner of the outline rejected headings that report an act ("The argument stated") and chose short, plain ones, such as "How change is divided", "The three kinds of change", and "Which kinds of change are motion". They name the matter. They do not give the result, on purpose.

Input: `<ITEMS>`. Each item has `## <work> <id>`, the heading to judge (`>>`), the headings above, beside, and below it, Aquinas's announcing words, and the Latin of the part. " …" at the end means that the Latin is cut there. The whole is in `../../../../in/<work>.json`, a list of `{k, la}`; open it when the cut hides what you need.

For each item, one line in the output, in this exact form:
`<work>|<id>|OK` or `<work>|<id>|FAULT|<kind>|<the deciding Latin, at most 20 words>|<a better heading, ten words at most>`

Kinds:
- FALSE: it says what the Latin does not, or the opposite.
- WIDE: it covers more than this part, or would fit the parts beside it.
- NARROW: it names an example, a premise, or one member, and misses the matter of the part.
- VOICE: an objection, a doubt, or an opponent's view reads as Aristotle's own teaching.
- SAME: it says what its parent or a sibling says.
- BARE: it cannot be understood beside its parent and siblings.

Leaving out the result is not a fault, and neither is a wording you would only have put otherwise. If you are unsure, write `OK` and add `|unsure: <reason>`.

Output: `<OUT>`, one line for every item, in order, and nothing else. Finish with a message of at most 100 words: the counts, and the commonest fault.
