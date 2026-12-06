# Second reading: Aquinas's division of the text, a sample of drafted parts

You are checking drafts made by another model. Read only; write only the one output file named below. Do not run any program on the data; read the items file.

Background. Thomas Aquinas, commenting on Aristotle, divides Aristotle's text ("divisio textus"): "Circa hoc duo facit. Primo … Secundo …, ibi, <the words of Aristotle where the second part begins>". A drafted outline turns each such announced part into a node with an English heading. The owner's rules:
1. A part exists only where Aquinas states what Aristotle does in it ("primo … secundo …", "circa hoc n facit", "dividitur in n partes", "ibi"/"cum dicit"). Not for a topic change, a paragraph break, or Aquinas's own aside.
2. Where Aquinas numbers arguments or another series, the members are listed (excluded from this sample).
3. Headings: a short noun phrase naming the matter exactly, in Aquinas's terms put into plain English ("Proper principles as not extraneous", "Proof that demonstrations cannot proceed infinitely"). Not a sentence, no "Aristotle"/"he shows", no pronoun without its noun, no vague topic word.
4. Siblings are named by the term that divides them; a heading must stand alone beside its parent and siblings.
5. Where Aquinas says Aristotle argues against a view (improbat, disputat contra, obiicit, reprobat), the heading says so ("Objections to …", "Refutation of …").
6. "Solution to", never "Solution of"; the possessive for a named holder ("Plato's opinion"); _simpliciter_ in italics markup, never "simply".

Input: `<ITEMS>`. Each item: `### <work>|<id>`, the heading, its parent's and siblings' headings, whether it is in the broad outline, Aquinas's announcing words (quoted from paragraph `said`), the cue, and an excerpt of that paragraph.

For each item, one line in the output, in this exact form:
`<work>|<id> | OK|HEADING|PART|PLACE | <short reason; for HEADING a better heading>`
- OK: a real announced part, heading fair to the Latin and within the rules.
- HEADING: the part is real, but the heading misrenders the Latin or breaks a rule (say which, and give a better heading).
- PART: not a part by rule 1 (Aquinas does not announce it), or two parts merged, or a part split.
- PLACE: a real part hung under the wrong parent or in the wrong order, as the Latin shows.
Judge from the Latin. Mere taste in wording is OK, not HEADING. When unsure, write OK and say "unsure" in the reason.

Output: `<OUT>`, one line per item, every item, nothing else. Then finish with a final message of at most 150 words: counts per verdict and the commonest kind of fault.
