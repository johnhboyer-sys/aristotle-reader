TASK (a static read; run nothing but reading the one file named below and writing the findings file):

The file holds parts of Thomas Aquinas's division (divisio textus) of a book of his commentary on Aristotle's De anima, one part per entry: the id and English heading of the part and of the part it belongs to; the Latin words in which Aquinas announces it (with the sentence around them); his "ibi" cue, the opening Latin words of Aristotle (Moerbeke's translation) where the part begins; the paragraph where his commentary on it begins; and the Bekker line of the Greek where the part is said to begin, with the Greek words, and the lines either side.

For EVERY entry, check:
(a) ANNOUNCED: do the quoted Latin words really announce this part as a part of the part named as its parent (a "primo / secundo / tertio", "dividitur in", "ibi", "postquam … hic" statement), rather than an argument, an example, or a topic?
(b) HEADING: does the English heading say what Aquinas says the part does or is about? (Plain wording is intended; report only a heading that misstates his words.)
(c) BEGINNING: does the Greek at the given line begin what the ibi cue (Moerbeke's Latin) renders, or, where there is no cue, the part as Aquinas describes it? Moerbeke renders word for word (videtur autem = ἔοικε δέ / δοκεῖ δέ; amplius = ἔτι; quoniam = ἐπεί).

Write one JSON entry per part, ALL entries, to the findings file named below:
{"id": "...", "announced": "ok" | "wrong", "heading": "ok" | "wrong", "beginning": "ok" | "wrong" | "unsure", "evidence": "<the Latin words (and, for the beginning, the Greek words) your verdict rests on, quoted exactly>", "problem": "<if any verdict is not ok, one sentence>", "fix": "<suggested heading, line, or parent>"}
as {"examined": <count>, "parts": [ ... ]}. Do not edit any other file.
