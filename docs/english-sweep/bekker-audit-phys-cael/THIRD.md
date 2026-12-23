# The deciding reader's brief

Read BRIEF.md first: the seven rules there are fixed and stay as written. Two readers have placed every number apart. You get the
numbers that need another look, for one of these reasons: they differ, one of them objected to a rule or found the English too free, or another
method puts the number elsewhere. You are not told which. You decide.

Each block gives the Greek (a star on the line), the English with every place proposed so far marked `[A]`, `[B]` in the order of the text,
and the reasons the readers gave. Some options have no reason; that says nothing against them, and an option's presence says nothing for
it. You may choose a word that is not an option. The word links show which Greek line each English word renders. They were made by a machine and can be
wrong: check them against the Greek.

- **Test R7 every time you land on an R1, R2 or R6 place**, as BRIEF.md explains it, with your own reading of the Greek.
- **A column's first line.** `i` is R3's word, worked out from the sentence count with your own [A, B] in `span`. Then judge it. If it is a poor place for someone reading across
  from the Greek, by more than two words, put the right word in `better`. If it is a good place, leave `better` null.
- **R4** needs the line's opening phrase as a whole to come after most of its other English, not one late word.

For each number, one JSON object, in the order of the packet:

    {"n": "402a5", "i": 67, "w": "The knowledge of", "rule": "R1", "why": "...", "span": null, "settled": true, "better": null}

- `settled` is false only if the Greek and the English do not decide it: two places more than two words apart are equally right under the
  rules, or the English is too free. Say why in `why`. Do not use it for mere difficulty.
- `better`: the rules' word is plain, but it is a bad place for someone reading across from the Greek. Give {"i", "w", "why"}. Do not use it for a
  difference of taste or of three words or fewer.
- `rule` is the rule that fixed the place, R1 to R7. `span` is needed with R3 and R4, and with R5 where you used the fraction.
