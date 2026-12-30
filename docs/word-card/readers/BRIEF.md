# Brief: short definitions for a Greek reader

A reader taps a Greek word and sees a card: the dictionary headword, a one-line definition, the parse. The definitions come from an old
table that keeps the first italic words of the LSJ entry. Many are cut short ("of"), blank, hold untranslated Greek or raw code, or give LSJ's oldest sense where this
author means something else (φρόνησις "purpose, intention"). The owner, a classicist, calls these unacceptable. You write the replacements.

## The sheet
One entry per word: `lemma ×count  tags`, then `now:` (what readers see), sometimes `aristotle:` (a definition already written for a sister site on
Aristotle), `in:` (one or two lines of this author, the word itself in [brackets]), `LSJ:` (abridged; can be cut off or be a homograph).
Lemmas are Beta Code. `python3 /tmp/claude-0/s/179854040096/scratchpad/tools/ctx.py <plato|homer|plays> '<form>' 12` prints more lines for a form. Use it
whenever the sense or the word is in doubt.

## What to write
A line for every word whose `now:` is broken, blank, wrong, archaic, misleading, or missing the sense this author mostly means. Skip a word whose `now:` is
already right and clear. Don't rewrite for taste.
- **This author's usual sense first.** Take the `aristotle:` text only if it is right for this author: Aristotle's technical senses (ὕλη "matter") are wrong elsewhere.
- **At most 60 characters.** Plain modern English. Two or three near-equivalents, commas between, a semicolon between distinct senses.
- No untranslated Greek, unless in round brackets to mark a form: `rule; (mid.) begin`, `whole; (ὅλως) in general`.
- **Look at the bracketed word before trusting the lemma.** The parser files many forms under the wrong rare word. If the lines show that the word is a proper name (tag
  "always-capitalised"), write `(name) Bryson, a sophist`. If every form is really another word (τυροῦ "of cheese" under τυρέω "make cheese"), define what the reader has in front of them.
  If only some forms are, define the lemma truly and put the lemma on the ORDER list below.
- Never guess at a plant, animal, office or name. If the evidence gives nothing, leave the word out and list it under UNKNOWN.
- Definitions are your own wording. Don't copy a modern copyrighted lexicon or translation.

## What to hand back
Write the file named in your task: one line per word, `lemma<TAB>definition`, nothing else in it (no header, no quotes). Copy the lemma exactly, marks and digits included. Write in
batches as you go. Read the whole sheet: every entry counts. At the end run the check named in your task and fix what it reports.
Change no other file and touch no git repository.
Final message, brief: how many entries you read, how many lines you wrote, ORDER (forms where a wrong rare word stands first, `form -> right lemma`, at most 40), UNKNOWN, and any pattern worth knowing.
