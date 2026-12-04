# Aquinas's division of one book of De anima (Sententia libri De anima), as a tree

A reading site shows Aquinas's commentary on Aristotle's De anima beside Aristotle's text. Its contents sidebar will show Aquinas's division of the whole work as one outline. Lectio 1 of Book I is done by hand and checked; it is the model (`lectio1-gold.json`). Your task: build the division for one whole book, in the same form, resting every part on Aquinas's own words.

## Inputs (in the same folder as this brief)
- `bookN.json`: every paragraph of Aquinas's commentary on Book N, `{n, lectio, la, en}`: n is Pirotta's (Marietti's) paragraph number, la the Latin (Corpus Thomisticum), en Foster–Humphries' English (1951), a help for reading only.
- `greek.txt`: Aristotle's Greek, one Bekker line a row (`412a3  Τὰ μὲν δὴ …`). The line numbers are the site's; use them exactly.
- `lectio1-gold.json`: Book I lectio 1's division, the model for headings and depth. `la` there is a short Latin label; in your output `la` is Aquinas's verbatim words (see below).
- `check.py`: run `python3 check.py bookN.json out-N.json greek.txt`; it must print `OK`.

## How Aquinas divides
He states divisions in so many words: "dividitur in duas partes", "Primo … Secundo …", "circa hoc tria facit", and marks where each part begins with "ibi" and the first words of the Latin Aristotle (Moerbeke's), e.g. "Secundo … ibi, videtur autem". He also often says at the start of a paragraph "Postquam philosophus … hic …", which locates a part already announced. A part exists only where Aquinas announces it. Do not make parts out of topics, out of Foster–Humphries' paragraphing, or out of your own sense of Aristotle's structure. Where he announces a part but never subdivides it, it is a leaf.

## Output: `out-N.json`, a JSON list of nodes in reading order (pre-order: a part, then its parts)
Each node:
- `id`: unique, hierarchical, e.g. "II", "II.1", "II.1.2" (Book N's root is the Roman numeral; the root stands for the whole book's commentary).
- `parent`: the id of the part it belongs to (null for the root).
- `en`: a short English heading in the model's manner: plain, a few words, what the part does or is about ("Its dignity", "Making the hearer attentive", "What enters the definition", "The definition of the soul", "Whether the intellect is separate"). No numbering, no "Aristotle", no "he shows that". Sentence case.
- `how` (optional, top levels only, as in the model): a short phrase saying how, from Aquinas ("by showing the dignity and usefulness of the science").
- `la`: Aquinas's own Latin that announces this part, copied exactly from paragraph `said` (a phrase or clause, at most about 30 words; for the root, the sentence that states the book's division).
- `said`: the paragraph number where that Latin stands.
- `first`: the number of the first paragraph whose commentary treats this part.
- `ibi`: the Latin Aristotle words Aquinas cites for where the part begins, copied exactly as they stand in paragraph `said` (the words after "ibi", e.g. "videtur autem"); null where he gives none (usually the first part of a division).
- `from`: the Bekker line (from `greek.txt`) where this part of Aristotle's text begins.
- `greek`: the first Greek words of the part, copied exactly from that line in `greek.txt` (they may start mid-line).
- `lectio`: the lectio in which the part's commentary begins.

## Rules for `from`
Find the Greek that Moerbeke's Latin in `ibi` (or the part's first words) renders, in the Aristotle the lectio treats. Moerbeke translates word for word, so the Greek words correspond closely (videtur autem = ἔοικε δέ / δοκεῖ δέ; amplius = ἔτι). The first part of a division begins where its parent begins. A part's `from` may not come before its parent's `from`; siblings go forward.

## Checks (must pass before you finish)
`check.py` tests: every `la` and `ibi` is found in paragraph `said`; every `greek` is on line `from`; ids are unique and parents exist and come earlier; `said` ≤ `first`; within each parent, children's `from` and `first` go forward. Fix and rerun until `OK`.

## Book I only
Your tree must contain lectio 1's division as in `lectio1-gold.json` (same parts, same English headings, same `from` lines allowing for the site's lineation in `greek.txt`), as a branch of the Book I root. If you think the model wrong at some point, keep it and say so in your report.

## Report
Your final message: the output path, the `check.py` result, the number of nodes and the deepest level, and every place you were unsure (paragraph, Latin, what you did): a part whose `from` you could not pin to a line, an announced part Aquinas never marks with ibi, a division that seems to skip or overlap. Nothing else. Do not edit any file but your output (and a script that writes it, if you use one).
