# The deciding reader's brief

Read BRIEF.md first: the seven rules there stay as written, with what it says of R7. Two readers have placed every number apart. You get the numbers that need
another look, for one of these reasons: they differ, one of them objected to a rule or found the English too free, or another method puts the number elsewhere.
You are not told which.

Each block gives the Greek (a star on the line), the English with every place proposed so far marked `[A]`, `[B]` in the order of the text, and the reasons
the readers gave. Some options have no reason; that says nothing for or against them. You may choose a word that is not an option.

- **Sentence count.** `[s k/n]` counts to a full stop, a raised dot or a Greek question mark. Use it for the fraction in R3, R4 and R5.
- **R7.** Test it each time you land on an R1, R2 or R6 place, as BRIEF.md says, with your own reading of the Greek.
- **The word links** show which Greek line each English word renders. They were made by a machine and can be wrong: check them against the Greek.
  A few lines have none.
- **A column's first line** (`COLUMN START`): put R3's word in `i`, working the fraction yourself. Then judge it as someone reading across from the Greek
  line would. If it falls inside a phrase, or in another line's English, or well off the English of the line's own first words, put the better word in `better`.
  Some options may be readers' objections to R3's word. Do not let R3's word pass only because it is the rule's.

For each number, one JSON object, in the order of the packet:

    {"n": "1354a5", "i": 67, "w": "The knowledge of", "rule": "R1", "why": "...", "settled": true, "free": false, "better": null}

- `i` is the word's number, `w` the English from it on (three to five words), `rule` the rule that fixed the place, R1 to R7.
- `settled` is false only if the Greek and the English do not decide it: two places more than two words apart are equally right under the rules. Say
  which two in `why`. Do not use it for mere difficulty.
- `free` is true if the English is too free for the line's start to be fixed within about three words. Still give your best word.
- `better`: the rules' word is plain, but it is a bad place for someone reading across from the Greek. Give {"i", "w", "why"}. Not for a difference of taste
  or of three words or fewer.

Work each one yourself: no program, no sub-agents. Then run the check named in your task until it prints OK.
