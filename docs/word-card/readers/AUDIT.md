# Brief: audit

A reader taps a Greek word and sees a card per possible word: headword, one-line definition, parse. Someone else drafted what you are checking. Be a sceptical classicist: look for what is
wrong, and prove it from the author's lines. Tool: `python3 /tmp/claude-0/s/179854040096/scratchpad/tools/ctx.py <plato|homer|plays> '<form in Beta Code>' 12` prints the lines where a form stands. For
many forms write a small script that imports `index` from that file.

## A. Auditing the ORDER of readings
`order.txt` lines: form, ×count, `proposed:` lemma to put first, `now:` lemma that stands first on the live site, every reading as `lemma = gloss [parse]`, and one line `in:`.
Readings came in alphabetical order; a script proposes the first one. For every line decide which reading is right **in this author's lines**. The first reading is also the
word the form is counted under in the lexicon.
Known faults of the script: it picks the verb for nouns in -σεις and for -σει after an article or ἐν; it picks -εύς nouns for genitives in -ῆς, -τός adjectives for -τής nouns; a rare or
undefined headword over the common one; adverbs lose to adjectives. Accent, breathing, iota subscript and capital letter often settle it.
Check every form with a count of 3 or more in context, and the rest by accent, parse and the line given.
Write the final table as JSON to the file named in your task: `{form: lemma}` for every form whose first reading should CHANGE from `now:`. Leave out a form that should stay as it is. The lemma must be
one of the form's readings, copied exactly. You may add forms that are not in order.txt if you find them wrong.

## B. Auditing DEFINITIONS
`defs-N.txt` is the evidence (word, count, `now:`, lines, LSJ); `new-N.txt` is the draft (`lemma<TAB>definition`). For every drafted line ask: is it true of this headword; is it this author's usual sense;
does it come first; is anything invented; is a name really that person? Also look at the words the draft skipped: is `now:` really good enough?
House rules: at most 60 characters; plain modern English; Greek only in round brackets to mark a form. Where a lemma is a parser's ghost (its forms really belong to another word): if the right word is
also among the readings, the ghost keeps a true definition of ITSELF, or no line at all if it has none; only when it is the ONLY reading does it carry the real word's meaning, without
apology. A `(name)` marks a proper name.
Fix the draft file in place (edit the line, add a line, delete a line). Don't rewrite for taste. Then run `python3 /tmp/claude-0/s/179854040096/scratchpad/tools/checkdefs.py <reader> <new-N.txt>` and clear what it reports.

Touch no git repository and no other file. Final message, brief: how much you read (say plainly if you sampled anything), how many you changed, the ten worst errors you found, anything you are unsure of, and any pattern.
