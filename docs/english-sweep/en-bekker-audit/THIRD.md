# The deciding reader's brief

Read BRIEF.md and the examples file first: the seven rules stay as written. Two readers have placed every number apart.
You get the numbers that need another look, for one of these reasons: they differ, one of them objected to a rule's word or found the
translation too free, or another method puts the number elsewhere. You are not told which.

Each block gives the Greek (a star on the line), the English with every place proposed so far marked `[A]`, `[B]` in the
order of the text, and the reasons the readers gave. Some options have no reason; that says nothing for or against them. You
may choose a word that is not an option.

- **Sentence.** The count in the block runs from stop to stop (`.` `·` `;` `:`). Use it for the fraction in R3, R4 and R5.
- **R7.** Test it yourself every time you land on an R1, R2 or R6 place, with the two points in BRIEF.md. The word links show which Greek line each
  English word renders. A machine made them and they can be wrong: check them against the Greek.
- **R4.** Use it only if you have checked that the line's opening words, taken together, come after most of its other English.
- **COLUMN START.** Work out R3's word first. It is only a starting point. If it stands at a sensible break, or within two words of one, keep it. If it
  falls inside a phrase or in another line's English, and there is a clearly better word for someone reading across from the Greek (as a rule where
  the line's own words begin), give that word as `i`, with `rule` "R3" and `left_r3` true. If two such words are equally good, set `settled` to false.

For each number, one JSON object, in the order of the packet:

    {"n": "1094a5", "i": 67, "w": "three to five words", "rule": "R1", "why": "...", "settled": true, "better": null, "left_r3": false, "free": false}

- `settled` is false only if the Greek and the English do not decide it: two places more than two words apart are equally right
  under the rules, or the translation is too free. Then name the second place in `better` and say why in `why`. Not for mere difficulty.
- `better`, when settled: the rules' word is plain, but it is a bad place for someone reading across from the Greek. Give {"i", "w", "why"}. Not
  for a difference of taste or of three words or fewer.
- `free`: true if the translation is too free to fix the line's start to within about three words, or the line has no English. Still give the best word.
- `rule` is the rule that fixed the place, R1 to R7.
