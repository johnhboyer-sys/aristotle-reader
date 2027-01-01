# Brief: does the definition fit the word in its line?

A reader of Greek taps a word and gets a one-line definition. These words are used only a few times in this author, so the line on the sheet IS the use. Earlier checks compared the definitions with the
dictionary; an outside reviewer then found definitions that are true of the word and wrong for the line: γρύσει ἡ θερμότης (Problemata 876b18) read "grumble, mutter" where it is
"liquefy"; σῖτος ἀργός (Ath. Pol. 51.3) read "idle, lazy; (of land) untilled" where it is unprocessed grain. LSJ cites both passages.

Sheet: `lemma <TAB> ×uses <TAB> definition`, then each line: `work ref: text [form: parse]`.
For EVERY line on the sheet ask: what does the word mean here? Would the definition give a reader that, or mislead them? Is it really this lemma (not a homograph, a name, a letter, another word's form)?
- Technical uses are where errors hide: animals' parts and diseases, plants, cooking, winds, mathematics, law, metre, music, grammar; also metaphor, jokes and obscenity in comedy.
- Read more of the passage whenever the cut line doesn't settle it: `python3 /tmp/claude-0/s/179854040096/scratchpad/tools/ctx.py <reader> '<form in beta code>' 5`, several forms per shell loop.
- An abridged LSJ is at `/tmp/claude-0/s/179854040096/scratchpad/other/out/lsjtext.json` (Beta Code key -> text, often cut off); where it is silent use what you know of LSJ and the standard commentaries.

Write corrections only, to the file named in your task: `lemma<TAB>new definition`, at most 60 characters, lemma copied exactly. Keep what was right in the old one where there is room, the sense of these
lines first: `liquefy (of heat); grumble, mutter`. Plain modern English; Greek only in round brackets to mark a form; no rewriting for taste. Never guess: if a line is corrupt or the sense is disputed, leave it and report it.
If the form is really another word that stands among its readings, don't redefine the lemma: list `form -> right lemma (work)` under ORDER in your message (readings are in `data.json`, key `A`, in the reader's
folder; for aristotle `/tmp/claude-0/s/179854040096/scratchpad/allan.json`).
Work through the sheet in slices of about 120 words, writing as you go. Touch no other file and no git repository; start no other agents.
Final message, brief: words and lines read (say plainly if you skipped any), corrections written, the ten worst with the line that shows it, ORDER, doubts.
