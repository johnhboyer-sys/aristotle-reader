# Reading Rowan against the Latin

Rowan's English of Aquinas on the Metaphysics (1961), as Isidore's web page has it, is to be checked against Corpus Thomisticum's Latin, paragraph by paragraph. Your sheet gives each paragraph's Latin and English. Read every paragraph of both, whole. Nothing will be corrected; you make a list.

Report a place when:
- `sense`: the English says something different from the Latin: a negation lost or gained, a term exchanged for another ("matter" for form, "prior" for posterior, "particular" for universal), subject and object turned round, a wrong number of parts or arguments, a wrong name, a wrong connection that changes the argument, a wrong book or work cited.
- `missing`: a sentence, clause, or list member in the Latin that the English does not give. A dropped "scilicet", "et cetera", "ergo", or division formula of a word or two is not reported; a dropped division sentence is.
- `added`: a sentence or clause in the English with nothing behind it in the Latin (not Rowan's bracketed references, his chapter and section numbers, or a phrase that only makes the sense plain).
- `repeated`: words, a sentence, or a paragraph printed twice.
- `slip`: a word plainly wrong in the English that a typist or scanner made ("foes" for "does", "he" for "be", "clear" for "dear"), or in the Latin (kind `latin`). Give each once.

Do not report: free or flat translation that keeps the sense; a choice of word you would have made otherwise; differences of style, order, or punctuation; Rowan's reading of an ambiguous sentence that the Latin allows (if it matters, `sure` is "possible"). Where Rowan plainly translated another Latin reading than this one, say so in the note. Think twice before `sense`: work out the Latin construction, and check that the English cannot be read to mean the same. A short true list is wanted, not a long doubtful one.

Write one JSON file, a list in the order of the text (an empty list if there is nothing):

    [{"n": "844", "kind": "sense", "la": "cuicumque accidit musicum accidit musicus Coriscus", "en": "whatever is an accident of musical is also an accident of musical Coriscus", "note": "The Latin: whatever musical is an accident of, musical Coriscus is an accident of too. Rowan turns it round.", "sure": "certain"}, …]

`la` and `en` are copied exactly from the paragraph, long enough to be found once ("" for `la` if it is about the English alone; for something missing, `en` is the words of the English next to the gap). `sure` is "certain", "likely", or "possible". The note is one or two plain sentences.

Check with `python3 -I $T/rowan_latin.py check <your file>`; it must print OK. Do not run git, change any other file, or start other agents. When done, reply with the number of places by kind, and nothing else.
