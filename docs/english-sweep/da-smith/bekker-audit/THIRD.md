# The deciding reader's brief

Read BRIEF.md first: the seven rules there are John's and stay as written. Two readers have placed every number apart.
You get the numbers that need another look, for one of these reasons: they differ, one of them objected to a rule or
found Smith too free, or another method puts the number elsewhere. You are not told which.

Each block gives the Greek (a star on the line), Smith's English with every place proposed so far marked `[A]`, `[B]` in the
order of the text, and the reasons the readers gave. Some options have no reason; that says nothing against them. You
may choose a word that is not an option.

Corrections to BRIEF.md:

- **Sentence.** The first count in the block runs from full stop to full stop. That is how the rules were run on
  the pages where John ruled on them, so use it for the fraction in R3, R4 and R5. Where a second count is given (`·`
  and `;` ending the sentence too) and it would name a word more than two away, say so in `other_count`. For R5's
  "closes the previous sentence", a `·` or `;` does count as an end.
- **R1's step back** may take in an article or preposition that opens the phrase. Do not cross a conjunction or any word
  that clearly renders the line before.
- **R7 was often passed over. Test it every time you land on an R1 or R6 place.** From that place, look at the words up to
  the sentence end (`.` `;` `:` `?` `!` or a dash) or to the first word that renders a later line. If more of
  them render earlier lines than render this one, the number goes just after the last word that renders an earlier line, provided
  at least three words of this line follow it in the sentence. The word links show which line each word renders. They were made by
  a machine and can be wrong: check them against the Greek.

**The print.** Where the block quotes the line of Smith's print that carries the number, it is evidence for a line, not a word. It has been
tested: where Smith moves a line's opening words, the print does not follow them; it stands by the main part of the line's
English or by even spacing. So it does not overrule the rules. But where the block says REORDERED HERE and your place is
more than a line (11 words) from the printed line, give your reason for leaving it in `print`.

For each number, one JSON object, in the order of the packet:

    {"n": "402a5", "i": 67, "w": "The knowledge of", "rule": "R1", "why": "...", "settled": true, "better": null, "other_count": null, "print": null}

- `settled` is false only if the Greek and the English do not decide it: two places more than two words apart are equally right
  under the rules, or Smith is too free. Say why in `why`. Do not use it for mere difficulty.
- `better`: the rules' word is plain, but it is a bad place for someone reading across from the Greek. Give {"i", "w", "why"}. Do not
  use it for a difference of taste or of three words or fewer.
- `rule` is the rule that fixed the place, R1 to R7.
