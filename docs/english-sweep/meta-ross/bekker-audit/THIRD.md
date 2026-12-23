# The deciding reader's brief

Read BRIEF.md first: the seven rules there stay as written. Two readers have placed every number apart. You get the numbers
that need another look, for one of these reasons: they differ, one of them objected to a rule or found Ross too free, or
another method puts the number elsewhere. You are not told which. You may use everything in the block.

Each block gives the Greek (a star on the line), Ross's English with every place proposed so far marked `[A]`, `[B]` in the
order of the text, which Greek line each stretch of English renders by the word links, and the reasons the readers gave. Some
options have no reason; that says nothing against them. You may choose a word that is not an option. The word links were made
by a machine and can be wrong: check them against the Greek.

First find the place by R1, R2, R5 and R6 (R3 and R4 where they apply), with your own reading of the Greek. If it is an R1, R2 or R6
place, test R7 as BRIEF.md explains it. The sentence count is given in the block; use it for R3, R4 and R5.

For each number, one JSON object, in the order of the packet:

    {"n": "981a5", "i": 67, "w": "The knowledge of", "rule": "R1", "why": "...", "settled": true, "better": null}

- `i`, `w`, `rule`: the word the rules name, and the rule that fixed it, R1 to R7. `why`: one or two short sentences.
- `settled` is false only if the Greek and the English do not decide it: two places more than two words apart are equally right
  under the rules, or Ross is too free. Say why in `why`, and put the other word in `better`. Do not use it for mere difficulty.
- `better`: the rules' word is plain, but it is a bad place for someone reading across from the Greek. Give {"i", "w", "why"}. Do not
  use it for a difference of taste or of three words or fewer.
- COLUMN START in a heading: R3 applies. Give R3's word in `i`. Then ask whether another word is clearly better for someone reading
  across, more than three words away; if so put it in `better`, if not leave `better` null. Judge each on its own.
