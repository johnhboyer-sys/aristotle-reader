# The deciding reader's brief

Read BRIEF.md first: the seven rules there are John's and stay as written. Two readers have placed every number apart.
You get the numbers that need another look: the readers differ, one of them objected to a rule or found the English too free, or
another method puts the number elsewhere. You are not told which.

Each block gives the Greek (a star on the line), the English with every place proposed so far marked `[A]`, `[B]` in the
order of the text, and the reasons the readers gave. Some options have no reason. That says nothing against them. You
may choose a word that is not an option. The word links show which Greek line each English word renders. A machine made them, and they
can be wrong: check them against the Greek.

Work from the Greek. Read the line before, the line and the line after, find their English, then apply the rules in their order.
Test R7 as BRIEF.md says each time you land on an R1, R2 or R6 place. For R5, a `·` or `;` closes a sentence too, as the count does.

For each number, one JSON object, in the order of the packet:

    {"n": "1252a5", "i": 67, "w": "The knowledge of", "rule": "R1", "why": "...", "settled": true, "better": null}

- `i`, `w`, `rule`: the rules' word, and the rule that fixed it, R1 to R7.
- `settled` is false only if the Greek and the English do not decide it: two places more than two words apart are equally right
  under the rules, or the English is too free to fix the line's start to within about three words. Say why in `why`. Do not use it for
  mere difficulty.
- `better`: the rules' word is plain, but it is a bad place for someone reading across from the Greek. Give {"i", "w", "why"}. Do not
  use it for a difference of taste or of three words or fewer.
- **A column's first line (COLUMN START).** R3's word goes in `i`. It counts words and does not read, so weigh it each time. Where it falls
  inside a phrase or in another line's English, and the line's own start is clear and more than two words off, give that start in
  `better`. Where R3's word serves as well, leave `better` null.
