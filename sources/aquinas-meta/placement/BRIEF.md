# Placing a lecture of Aquinas on the Metaphysics against Aristotle's lines

Aquinas's commentary on the Metaphysics (150 lectures, Books I–XII) will be read beside Aristotle in Greek and in W. D. Ross's English (1928). For each lecture you write one file, `B-LL.json` (book, and lecture in two digits: `4-06.json`), that says where things stand. A script builds everything else from it. Never retype Latin, Greek, or English from memory: copy it. The method is the one used for the De anima.

Commands (set the variables your prompt gives first):

    python3 -I $T/place.py worksheet B L          the Greek by line, Ross, the Latin Aristotle, the draft division, Aquinas in Latin and in Rowan's English
    python3 -I $T/place.py validate B L           must print OK
    python3 -I $T/place.py passage Phys 184a10 184a21     lines of a work with the English near them (Meta for the Metaphysics)
    python3 -I $T/place.py find Phys words        where words stand in a work, Greek (accents ignored) or English

Works: Meta DA Phys EN GC Cael Mete Sens Mem Somn Insomn DivSomn PA GA HA MA IA Cat Int APr APo Top SE Pol Rhet Long Juv.

The worksheet is long: send it to a file in your scratch folder and read all of it.

## The file

    {"book": 1, "lecture": 2,
     "ross":  [["982a4", "Since we are", "Ἐπεὶ δὲ ταύτην", "high", ""], …],
     "ross_end": "Ross's first words for the line after your last line (leave out at the end of a book)",
     "starts": [{"line": "982a4", "gr": "Ἐπεὶ δὲ ταύτην", "ids": ["M1:1.1.2"], "ross_line": "982a4", "ross_at": "Since we are",
                 "moerbeke": "Quoniam autem scientiam hanc", "pointer": ["1", "quoniam autem scientiam hanc"], "conf": "high", "why": "…"}, …],
     "paras":  [{"n": "36", "from": "982a4", "to": "982a21", "sets_out": true, "conf": "high", "why": "…"},
                {"n": "37", "from": "982a8", "to": "982a10", "conf": "high", "why": "…"}, …],
     "uncovered": [["1048b18", "1048b34", "not in the Latin Aristotle; Aquinas does not have it"]],
     "marks":  [{"n": "37", "la": "…", "en": "…", "greek": [["982a8", "…"]]}, …],
     "refs":   [ … ],
     "doubts": ["…"]}

Paragraph numbers are strings: "36", "1442a".

### ross: his English, line by line
One row for every Greek line in the worksheet's section 1 (but see the note there on a shared first line), in the worksheet's order: `[line, first English words of that line's piece, the Greek words, copied from that line, which those English words render, confidence, reason]`. A piece runs to the next row's first words, so together the rows cut Ross's text and lose nothing.

- Judge phrase by phrase from the Greek. The site's own marks in [[ ]] are loose, often several lines out; never lean on them.
- Break where a phrase or clause of the English begins, never in the middle of one ("on both | accounts"). When a clause opens with its first one or two words at the end of a line, it goes with the next line. When it opens with three words or more on a line, start it on that line, and break it again at the best phrase for the next line. A tail of one or two words at the start of a line stays with the line before.
- The count in that rule is of Greek words, even where one Greek word becomes a long English phrase.
- Ross's own number or letter, "(1)", "(a)", and an opening bracket or quotation mark go with the words that follow them, so a piece, and a `ross_at`, begins with the number. A joining word ("and", "but", "that", "for") goes with the clause it opens.
- Where Ross turns the order round, his order stays: put each break at the best place and say so (medium or low, with the reason).
- A line whose Greek has no English of its own gets `"="` for its words and a reason. Use it rarely.
- The words must be enough to be found once: if validate says they come twice, give more. No [[ ]] marks in them; copy hyphens and quotation marks as the worksheet prints them.
- high: the first English words plainly render words on this line, or one of the rules above settles the break. medium: a phrase could fairly go one line either way. low: the English is free or reordered and the break is a judgement. Medium and low need a reason; keep reasons to a few words.

### starts: where each passage of Aristotle begins that Aquinas opens
Two kinds, in one list, in the order of the Greek:
1. Every part of the draft division in section 5 (its `ids`), each id once. The draft gives only a rough place; do not trust it. Find Aquinas's own words ("ibi, …", or "cum dicit …" where he comes to it) in the Latin Aristotle, then the Greek those words render, and check that what follows in his exposition is about those lines. Ids that begin at the same words share one row.
2. Any pointer in this lecture ("ibi, …", "cum dicit …", "Et hoc est quod dicit, …" when it opens a new passage) to a place inside this lecture's lines that no id begins at: a row with `"ids": []` and its `pointer`. Do not make a row for words he merely quotes while explaining them; those are marks.

- `line` and `gr`: the first Greek words of the passage, copied from that line, found once in it.
- `moerbeke`: the first words of the passage in the Latin Aristotle, copied from section 3 (null only if you cannot find them; say why).
- `pointer`: [paragraph, Aquinas's quoted words, exactly]. Take them from the paragraph of this lecture where he comes to the passage, else from the "ibi" (which may stand in an earlier lecture). Leave the field out if he quotes none.
- `ross_line`, `ross_at`: the line, by your own rows, whose English holds the passage's first words, and those words, copied. They may fall in the row before (Ross often puts a connective early).
- A part with no "ibi" is usually a first member and begins where its parent begins. But the owner has ruled: where Aristotle has a distinct prefatory remark (he states the point, or says what he will do, before the argument starts), that remark goes under the heading for the whole part, and the first counted argument or first sub-part begins after it. Where he has none, both begin at the same words. Say in `why` when you use this.
- If his "ibi" and what he goes on to expound disagree about where a passage begins, follow the "ibi", mark it medium, and put both in `doubts`.
- You may not add, drop, move, or rename a part. The division is a draft and the owner will rule on it. Anything that looks wrong in it goes in `doubts`, with the paragraph and the Latin.
- high: his words, the Latin Aristotle, and the Greek agree and only one place fits. medium or low: say what else was possible.

### paras: the lines each paragraph is about
- `from`, `to`: the lines the paragraph expounds. A line shared with the next passage is included in both. The paragraphs together should cover the lecture's lines from first to last without a gap; if Aquinas passes over a line, put it with the paragraph beside it and say so. If the Latin Aristotle lacks a stretch altogether, list it in `uncovered`.
- A paragraph that only sets out how the text is divided: the lines of the outermost part it divides that belong to this lecture (stopping at the lecture's end if the part runs on), and `"sets_out": true`. If it goes on to expound the first lines as well, give the lines it expounds, without `sets_out`.
- A digression, a preamble, or a note of his own: the lines it explains or leads up to. If it belongs to no lines, `from` and `to` null.
- A paragraph does not go back before the one before it. If Aquinas really does take the text in another order than the Greek (the Latin has lines in another place, or he returns to an earlier line), give the true lines, `"back": true`, and the reason.
- Several paragraphs may share the same lines. Do not cut lines finer than Aquinas does.

### marks: Aristotle's words in Aquinas's sentences
- Every pointer in the lecture ("ibi, …", "cum dicit …"), and Aristotle's words where Aquinas plainly takes them up to explain them ("sapientem, idest …") or Rowan sets them in quotation marks. Leave out paraphrase and anything you are not sure of. Aim at what a reader would want marked: usually one to four in a paragraph.
- `la` copied from the paragraph; `en` the words of Rowan that give it, copied, without their quotation marks (leave the field out if he drops it; where Rowan heads a paragraph with the words of Aristotle and a section number in brackets, those words are the `en` of the pointer); `greek` one [line, words] for each line it covers, copied. If the Latin words stand more than once in the paragraph and you mean a later one, add `"nth": 2`; for the English words, `"nth_en": 2`. A pointer to a later lecture is marked too, if you find its Greek (`find Meta`, `passage Meta`).

### refs: other places Aquinas names or quotes
Mark one only when the work is named or its words are quoted **and** you found the passage. "ut dictum est", "supra", and mere likeness do not count, unless he names a book of this work ("in septimo huius") and you find the place. A bare title counts only if you find the passage he must mean.
- A work of Aristotle: `{"n": "5", "la": "in Ethicis", "en": "in the Ethics", "work": "EN", "cited": "1098a26", "lines": ["1098a26", "1098a32"], "en_from": "And we must", "en_to": "amateurs.", "conf": "high", "why": "…"}`: `la` and `en` the words that name it (copied); `cited` the line he means; `lines` a whole thought, at most 20 lines; `en_from` and `en_to` the first and last words of the English for those lines, at sentence ends, as `passage` or `find` prints it. A named book of the Metaphysics takes the same form with `"work": "Meta"`.
- The Metaphysics, quoted word for word from beyond the paragraph's own lines: `{"n": "5", "la": "the quoted words", "en": "…", "work": "Meta", "aristotle": [["1029a10", "Greek words"]], "conf": …, "why": …}`.
- Named, but not found or not held (Averroes, Avicenna, Plato, Boethius …): `{"n": "5", "la": "in Timaeo", "work": null, "why": "Plato, Timaeus 35a, perhaps; not held"}`, so that nothing is passed over in silence. A person named with no work ("Plato posuit") is not listed.

### doubts
Plain sentences, each beginning with the paragraph or line it is about: anything wrong in the draft division, a word of the Latin or of Rowan's English that looks like a slip, a sentence of Rowan's that says something different from the Latin, a line you could not place. Say only what you saw.

Work alone: do not look at any other placement of your lecture or in any folder but those named in your prompt, and start no other agents. Write only your placement file (and scripts in your own scratch folder). When done, reply with: the validate result; how many rows, starts, and paragraphs are medium or low; and the three most doubtful places with the words around them. Nothing else.
