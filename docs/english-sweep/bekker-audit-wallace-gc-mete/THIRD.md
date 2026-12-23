# The deciding reader's brief

Read BRIEF.md first: the seven rules there stay as written, R7 with its examples too. Two readers have placed every number apart.
You get the numbers that need another look, for one of these reasons: they differ, one of them objected to a rule's word or
found the English too free, or another method puts the number elsewhere. You are not told which.

Each block gives the Greek (a star on the line), the English with every place proposed so far marked `[A]`, `[B]` in the order of
the text, the word links, and the reasons the readers gave. Some options have no reason; that says nothing against them, and an
option's presence says nothing for it. You may choose a word that is not an option.

- **The word links** show which Greek line each English word renders. They were made by a machine and can be wrong: check them
  against the Greek.
- **R7.** From an R1, R2 or R6 place, look at the words up to the sentence end or the first word that renders a later line. If, up to the
  last earlier word, more of them render earlier lines than render this one, the number goes just after that last earlier word, provided
  at least three words of this line follow it in the sentence it would then stand in. Judge by your own reading, not by the links alone.
- **Column starts (R3).** The fraction is the starting point. If its word is sound, keep it. If it falls inside a phrase, in the
  next line's English or before words that plainly belong to the line above, and you find a better word (your own or an option),
  give the better word as `i` itself, keep `"rule": "R3"`, and say so in `why`.

For each number, one JSON object, in the order of the packet:

    {"n": "1172b5", "i": 412, "w": "but with a view", "rule": "R7", "why": "...", "settled": true, "better": null}

- `settled` is false only if the Greek and the English do not decide it: two places more than two words apart are equally right under
  the rules, or the English is too free to fix the line's start within about three words. Then give the two places in `why`, by
  their word numbers, and your best word in `i`. Do not use it for mere difficulty.
- `better` (not for R3): the rules' word is plain, but it is a bad place for someone reading across from the Greek. Give {"i", "w", "why"}.
  Do not use it for a difference of taste or of three words or fewer.
- `rule` is the rule that fixed the place, R1 to R7.
