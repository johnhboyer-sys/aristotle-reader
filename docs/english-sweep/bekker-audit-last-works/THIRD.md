# The deciding reader's brief

Read BRIEF.md first: the rules there stay as written, and its page on R7 above all. Two readers have placed every number apart. You get the
numbers that need another look, for one of these reasons: they differ, one of them objected to the rules' word or found the translator too free, or
another method puts the number elsewhere. You are not told which.

Each block gives the Greek (a star on the line), the English with every place proposed so far marked `[A]`, `[B]` in the order of the text, and the reasons
the readers gave. Some options have no reason; that says nothing against them. You are not told where an option came from. You may choose a word that is
not an option. The word links show which Greek line each English word renders. They were made by a machine and can be wrong: check them against the Greek.

Place each number yourself first, by the Greek and the rules, then weigh the options.

**Column starts.** R3's fraction is a starting point there, not the last word. Give as `i` the word that should stand: R3's word, unless another is plainly
better for someone reading across from the Greek line, by more than two words. The marks of a poor R3 word: it falls inside a phrase, or in English that
renders another line, while the line's own opening has a clear place. Put R3's own word in `r3` whenever `i` is not that word, and set `rule` to the
rule that fixed `i`. If you cannot say which of the two is better, set `settled` to false.

For each number, one JSON object, in the order of the packet:

    {"n": "999a5", "i": 67, "w": "The knowledge of", "rule": "R1", "why": "...", "settled": true, "better": null, "r3": null}

- `i` is the word's number, `w` the English from it on (three to five words), `why` one short clause.
- `settled` is false only if the Greek and the English do not decide it: two places more than two words apart are equally right, or the translator is too
  free. Say why in `why`, and put the other place in `better`. Do not use it for mere difficulty.
- `better`, on a number that is not a column start: the rules' word is plain, but it is a bad place for someone reading across from the Greek. Give
  {"i", "w", "why"}. Do not use it for a difference of taste or of three words or fewer.
- An untranslated line, or one whose English is in the neighbouring chapter: keep `settled` true and begin `why` as BRIEF.md says.
- `r3` is null or R3's word as {"i", "w"}.
