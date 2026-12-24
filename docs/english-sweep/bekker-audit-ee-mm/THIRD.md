# The deciding reader's brief

Read BRIEF.md first: the seven rules there stay as written. Two readers have placed every number apart. You get the numbers that need another look, for
one of these reasons: they differ, one of them objected to a rule's word or found the English too free, or another method puts the number elsewhere.
You are not told which.

Each block gives the Greek (a star on the line), the English with every place proposed so far marked `[A]`, `[B]` in the order of the text, and the
reasons the readers gave. Some options have no reason; that says nothing for or against them. You may choose a word that is not an option.

The word links show which Greek line each English word renders. They were made by a machine and can be wrong: check them against the Greek.

Read the Greek and the English yourself first, place the number by the rules, and only then weigh the options. Work the count for R3, R4 and R5 out
afresh; find the sentence's first and last English word yourself. Test R7 at every R1, R2 or R6 place.

For each number, one JSON object, in the order of the packet:

    {"n": "999a5", "i": 67, "w": "The knowledge of", "rule": "R1", "why": "...", "settled": true, "better": null}

- `i`, `w`: the rules' word, always, even where you think another word is better.
- `settled` is false only if the Greek and the English do not decide it: two places more than two words apart are equally right under the rules, or the
  English is too free. Say why in `why`, and name the other place in `better`. Do not use it for mere difficulty.
- `better`: null, or {"i", "w", "why"} where the rules' word is plain but is a bad place for someone reading across from the Greek. At a COLUMN START, and wherever
  R4 or R5 gives a fraction, ask this every time: is its word inside a phrase, or in another line's English, and would a word near it serve better? Elsewhere do not use it for a
  difference of taste or of three words or fewer.
- `rule` is the rule that fixed the place, R1 to R7. `why` is one short clause.
