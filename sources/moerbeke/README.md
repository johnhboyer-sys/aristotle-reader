# The Latin Aristotle printed with Aquinas's commentaries, and the Latin of those who finished them

Saved 2026-12-05 from aquinas.cc (the Aquinas Institute's site), owner's go-ahead the same day ("go with aquinas.cc. especially for the moerbeke"). Prep for the commentary layer; nothing reads these yet.

- `<Work>.json`, one row a block of Aristotle's text as aquinas.cc sets it before Aquinas's exposition: `{i, book, lecture, ref, la}`; `ref` is aquinas.cc's Bekker reference for the block. All twelve commentaries: Int, APo, Phys, Cael, GC, Mete, DA, Sens, Mem, Meta, EN, Pol (about 350,000 words).
- `../aquinas-latin/continuations/<Work>.json`: the commentary written by others where Aquinas stopped, as aquinas.cc heads them: Cajetan (Int, from II lect. 3), the anonymous authors (GC from I lect. 18; Mete II lect. 10–12 and from II lect. 16), Peter of Auvergne (Cael from III, Pol from III lect. 7). Rows `{i, author, book, lecture, ref, la}`.
- `build.py` makes both from the private copy (below).

This Latin is the translation Aquinas commented on, which for most works is William of Moerbeke's, for others an older translation Moerbeke revised; which is which has not been checked work by work. It is aquinas.cc's text (its Latin of Aquinas looks Leonine), not Parma's or Marietti's. aquinas.cc's footnotes (its own, e.g. "The Leonine edition reads *et*") are left out; tags are dropped.

## The private copy

`~/Developer/aquinas-private/` holds what was taken, outside git: the site's answers untouched (`aquinas-cc/<wid>-<name>/`: structure, Latin, English and Greek documents), tidy per-work files with footnotes and markup kept (`aquinas-cc/<name>.json`, by `normalize.py`), the fetch script (`fetch_acc.py`), and Isidore's pages. The English translations there are mostly in copyright and stay out of this repo, which is public.

## Gaps

- Peter of Auvergne on *De caelo*: aquinas.cc has his Latin only in eight large cells, a chapter each (III.4–8, IV.2, 3, 6; about 29,000 words), not split into paragraphs; its English runs paragraph by paragraph.
- English is missing on aquinas.cc for Peter on the *Politics* and for much of the anonymous continuations of GC and Mete.
- 115 Aristotle rows in Peter's part of *De caelo* are empty in the Latin; dropped. Every other work has at most three.
- Not checked against any printed edition.
