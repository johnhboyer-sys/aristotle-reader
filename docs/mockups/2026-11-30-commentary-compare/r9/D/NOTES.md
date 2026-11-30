# D, round 9: what was verified

`node accept2.js r9 "^D-"` reports ALL 57 PASSED. `node accept.js r9` reports ALL PASSED. Both ran against the r9/B already in place. `r9/core.txt` is unchanged.

Data change: phil-1's quotation of 402a10 now dots only the words Philoponus takes over as Aristotle has them. It adds `variants` for his χαλεπώτατόν ἐστι (logged in data/CHANGES.md).

Checked in screenshots at 1440, 1024, 375, iPhone 13 and iPhone SE:

- The quoted-line panel opens his own wording first, with χαλεπώτατόν ἐστι underlined and explained; Aristotle's ἐστὶ τῶν χαλεπωτάτων is not dotted.
- On desktop the panel sits fixed at the foot of the window. After a 600px scroll it stays clear of the header and the strip.
- Quoted words carry hidden "quotation" text for screen readers, in the note and in the panel.
- Escape or Close on a lens opened from a strip word returns focus to that word, on screen.
- In each lens row the name and its link share the first line, with the citation below. Each link is named for its note, for example "Open Simplicius (?) 6,35".
