# The deciding reader's brief

Read BRIEF.md first: the six rules there stay as written, R7 with its examples too. Two readers have placed every number apart.
You get the numbers that need another look, for one of these reasons: they differ, one of them objected to a rule's word or
found the English too free, or another method puts the number elsewhere. You are not told which.

Each block gives the Greek (a star on the line), the English with every place proposed so far marked `[A]`, `[B]` in the order of
the text, the word links, and the reasons the readers gave. Some options have no reason; that says nothing against them, and an
option's presence says nothing for it. You may choose a word that is not an option.

- **The word links** show which Greek line each English word renders. They were made by a machine and can be wrong: check them
  against the Greek.
- **R7.** Make the count BRIEF.md describes, by your own reading and not by the links alone, on every R1, R2 or R6 place.
- **Letters.** Never decide on a letter alone; the same A, B and C stand all through the chapter.
- **The fraction (R4, R5) and openings.** Give the rule's word in `i`, as BRIEF.md does. If it falls inside a phrase or in another line's English, put the
  better word in `better`. Both are kept.

For each number, one JSON object, in the order of the packet:

    {"n": "1172b5", "i": 412, "w": "but with a view", "rule": "R7", "why": "...", "settled": true, "better": null}

- `settled` is false only if the Greek and the English do not decide it: two places more than two words apart are equally right under
  the rules, or the English is too free to fix the line's start within about three words. Then give the two places in `why`, by
  their word numbers, and your best word in `i`. Do not use it for mere difficulty.
- `better`: the rules' word is plain, but it is a bad place for someone reading across from the Greek. Give {"i", "w", "why"}. Do not use it
  for a difference of taste or of two words or fewer.
- `rule` is the rule that fixed the place: R1, R2, R4, R5, R6 or R7.
- Where the English renders other Greek than ours, say so in `why`, and add `"text": "what differs"`. A row may also say the translator has no English for the line.
- Words are counted afresh in every block, from its own first word. The Greek and the words shown are enough for most; the reader's whole packet is named in the block if you need more.
