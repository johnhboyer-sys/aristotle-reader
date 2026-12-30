# Brief: proper names on the word card

First read `/tmp/claude-0/s/179854040096/scratchpad/other/out/BRIEF.md`: same card, same house rules, same tool (`ctx.py`). This sheet is only capitalised lemmas that nobody has looked at.
They came from an old table that translates names literally or takes them for other words: Μενέλαος "Abiding-men", Λοξίας "the zodiac", Πρωτεύς "eyesalve",
Κρέων "ruler, lord, master", Ἕλλην "the Thessalian tribe of which Hellen was the reputed chief", Διονύσιος "of Dionysus", Λιβύη "the west bank of the Nile".

Sheet: `lemma ×count`, `now:` what readers see, sometimes `<sister site>:` a line already written for another author, then up to four lines of this author, `[the word]`.

Write one line per lemma whose `now:` is blank, wrong, a literal translation, archaic, odd, or too bare to help:
- People and gods: `(name) Menelaus, king of Sparta, husband of Helen`. Say who it is in **this author's lines**; if one lemma serves several, name the commonest one or two ("...; also ...").
- Places: `(name) Phlius, a town in the Peloponnese`.
- Peoples and adjectives from names need no `(name)`: `Greek, a Greek`, `Spartan, a Spartan`, `of Heracles`.
- A capital that is only sentence- or verse-initial, or an epithet that is also a plain word: the plain meaning first, then `; (name) ...`.
- `now: Socrates`, `Zeus`, `Athens`, `Achaean`: famous and clear, leave them out. A name an undergraduate might not place gets the short identification.
- At most 60 characters (count them). No Greek. English spelling as usual in English books (Achilles, Croesus), Latinised.
- Never guess. Check in context (`ctx.py`, several forms per shell loop, more lines for a common name) whenever the lines on the sheet don't settle who it is. If you can't tell, say only what the lines show
  ("(name) an Athenian archon", "(name) a Trojan killed by Ajax") and if nothing, leave it out and list it under UNKNOWN.
Work through the sheet in slices of about 120 entries and write each batch as you go. Read every entry. At the end run
`python3 /tmp/claude-0/s/179854040096/scratchpad/tools/checkdefs.py <reader> <your file>` and fix what it reports (ignore a complaint that the matching defs- file is missing; run it on a copy named to suit if needed).
Touch no other file, no git repository, and start no other agents.
Final message, brief: entries read, lines written, ORDER (forms standing under the wrong name, `form -> right lemma`), UNKNOWN, doubts.
