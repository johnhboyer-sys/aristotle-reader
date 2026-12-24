# Lines a translator prints out of order (2026-12-24)

How a move is declared: `moved_lines` under `english.primary` in the manifest, one entry per run.

- `{ column, from, to, before }`: the lines stand directly before the line `before`.
- `{ column, from, to, into, before }`: the same, in another column. A column takes lines from one other at most.
- `{ column, by_number: true }`: only the Greek is out of order.

- `{ column, from, to, into }`: the lines stand at the end of the column `into`. For a chapter the translator opens a
  column later than our Greek (Parts of Animals 673b1: Ogle opens III.11 at 673b4, our Greek at 673a32). The heading
  then stands at his words. The column needs a break at his first word (`cut: true, number: false`).

Where our Greek opens a chapter in a column's first line and the line begins in the chapter before (Generation of Animals
722a1), nothing is declared: with `anchor_cuts: true` the line-1 anchor breaks the column inside that chapter's English.
Where the translator opens the chapter on the column's first word, and our Greek in the column before (Eudemian Ethics
1241a1), that anchor also needs `cut: true`.

`pipeline/aristotle_pipeline/refs.py` (`printed_order`) and `shared/lib/moved-lines.ts` read it. If a column loses its
first line, its break needs an anchor on the next line: `cut: true`, and `number: false` to print no number there
(Politics 1315a2). In a column that takes another's lines, a moved number and the next one after it carry their
column's letter (a10, b40); line 1 shows as its column (1315a), as everywhere.

Screenshots: `before-`/`after-` for the Metaphysics, `after-` only for the Poetics and Politics.

## Other places

Found from the word links of every public translation: each Greek line's place in the English, compared with its
neighbours'. Metaphysics 1070a20 came out of the same search unprompted. 1029b did not: its links were cut at the
wrong chapter. The places below were then read in the text. The links are machine-made, so a short move can be missed.

### The translator moves lines, and a printed number is affected

| Place | What happens | State |
|---|---|---|
| Politics 1300b25, Jowett | The courts for homicide come after 1300b30 | Declared |
| Politics 1315a1, Jowett | "If men think that a ruler is religious" comes before 1314b40 (found by the Politics audit) | Declared; it crosses a column |
| Poetics 1456a7-10, Fyfe | Plot and denouement come before "There are four varieties", 1455b32 | Declared; it crosses a column. 1456a10 added, 1456a1 mended. The Poetics audit read both words blind and agrees |
| Poetics 1452b30, Fyfe | Chapter 13 opens on the words of line 30, before those of 28 (found by the Poetics audit) | Declared |
| Physics 227a7-10, the Oxford translation | "Every change implies a pair of opposites" comes before 226b32. The Greek moves these lines as well, to after 226b23; Bekker has them after 227a6 | Declared, in a commit of its own while John's card on 227a7 is open. 227a1 and 227a5, which had no number, are set with it: once 7-9 leave, the column opens at line 1. 226b35 now stands on its own words |

### The Greek is moved, and the English keeps the old order

The Oxford text we print moves these lines; the translations do not. The English numbers rise, so nothing fails; but in
a column whose Greek opens on a higher number, the lower ones get no number until it is declared `by_number`.

- De anima 430b14-15 (printed at 430b20), Smith.
- Physics 205a25-29 (printed at the end of 205a). 205a30 and 205a35 have no number on the site.
- Not settled here: Physics 227a1, 227a5 and 243a15-243a40 have no number either. 227a opens on line 7 in the Greek.
  243a runs 30-40, then 11-20, so its two parts need a look before it is declared.
- Prior Analytics 68a8-11 and 70a10, both translations.

### Moved, but no printed number runs back

Whole clauses set earlier or later by 40 words or more, between two numbers: Rhetoric 1388a24 (Freese), History of
Animals 528b2-3 and 524a8, Parts of Animals 687b20-21 and 655b36-37, Ethics 1112a28-29 and 1108a32 (Rackham),
Generation and Corruption 335b3. Shorter shifts of a clause inside its sentence are common and are not listed.

## The columns in KNOWN_BACK (preflight.py)

Eighteen columns whose numbers are misplaced, not moved. In nine the audits' proposed files put every number in rising
order: De caelo 270a; Generation of Animals 722b; Metaphysics 1012a; Parts of Animals 652a; Physics 225a; Politics 1276a,
1277a, 1287a, 1298b. Nine have no audit: Prior Analytics 56a, 70a; De interpretatione 19b, 21b, 22b; Topics 132b, 133a, 136a,
137a.

## Anchors on the Perseus texts

Freese's Rhetoric and Rackham's Ethics take their columns and numbers from the page and line marks of the Perseus files
(`stage1_english.py`). So do the private Metaphysics (Tredennick) and Politics (Rackham); the public builds of those
two use Ross and Jowett. A manifest can now give that path an anchors file:

```yaml
english:
  primary: { id: freese, anchors: "rhet-freese/anchors.yaml", anchor_cuts: true }
```

Column breaks and numbers then come from the file; a column with no entry keeps its Perseus page mark. Notes, paragraph
breaks and headings keep their words. The build stops if a phrase is not found exactly once, a break would put columns out
of order, or a chapter heading would leave its column. No manifest asks for it yet. `moved_lines` is not read here.

Trial with the audited file for Freese and the new book starts (`claude/rhetoric-book-starts`): all 1,026 numbers on
their words, with the 639 notes, 913 paragraph starts and every letter in place.

**For whoever applies the Rhetoric's files.** `test_the_check_sees_the_old_boundaries_lose_freese` rebuilds the old book
boundaries, which both audited files refuse. In `build()` of `test_rhet_book_starts.py`, after
`manifest.data["books"] = books`, add:

```python
        manifest.data["english"].pop("primary", None)
        for key in ("anchors", "anchor_cuts"):
            manifest.data["english"]["secondary"].pop(key, None)
```

## For whoever applies the audited files

All 43 proposed files were built together on 2026-12-24 with `anchor_cuts: true`. These points stopped a build:

| Work | What it needs |
|---|---|
| Generation of Animals | `moved_lines: { column: "755b", from: 1, to: 1, into: "755a" }`; keep the 755b2 entry |
| Parts of Animals | `moved_lines: { column: "673b", from: 1, to: 3, into: "673a" }`; keep the 673b4 entry |
| History of Animals | Take out the 511b2 entry; it is no longer needed |
| Politics, Jowett | Add 1315a2, "and they are less disposed to conspire against him", `cut: true`, `number: false` |
| De mirabilibus | Mark 833a1 `cut: true`: our Greek opens chapter 35 three words before the column |
| Ethics, Ross and Ostwald | 1139a1 cannot be a break, because of VI.2. The trial left out 1139a1-15, in Peters too |
| Rhetoric, both | Need the new book starts and the test edit above |

## Chapter starts in the Greek

Ten were mended on 2026-12-24, each read on the page scans of Bekker's Berlin edition of 1831 (archive.org,
b33521311_0001 and _0002): Politics V.11 (1313a18), VI.5 (1319b33), VIII.7 (1341b19); Rhetoric II.3 (1380a6); Generation of
Animals I.21 (729a34); De mirabilibus 60, 118, 121 (834b35, 841b15, 842a11); Problems 19.19 (919a9); On the Heavens IV.6
(313a14). A manifest names them under `chapters.starts`; On the Heavens has its place under `extra`.

Every chapter was then compared with the place where each translation with an anchors file opens it (3,283 openings, on the
audits' places). These disagree by a line or more in the only such translation of their work. None is changed: the division is the
edition's or the translator's own.

| Chapter | Our Greek | The translation opens it at | Berlin 1831 |
|---|---|---|---|
| Eudemian Ethics II.9, III.2, IV.5, IV.6, IV.7, IV.8 (Solomon) | 1225a34, 1230a34, 1239b3, 1240a5, 1240b38, 1241a34 | 1225a36, 1230a36, 1239b6, 1240a8, 1241a1, 1241a35 | IV.5 with Solomon; the others not read |
| Generation of Animals III.2, III.5 (Platt) | 752a9, 755a36 | 752a10, 755b1 | not read |
| Parts of Animals III.11 (Ogle) | 673a32 | 673b4 | new paragraph at 673a32, no number seen |
| History of Animals VIII.12 (Thompson) | 596b19 | 596b20 | not read |
| Magna Moralia II.9 (Stock) | 1207b19 | 1207b20 | not read |
| On Youth 4 (Ross) | 469a27 | 469a23 | new paragraph with ours |
| On Sense 2 (Beare) | 437a19 | 437a18 | new paragraph with ours |
| Metaphysics XII.2 (Ross) | 1069b7 | 1069b3 | 1069b7, with ours |
| Economics II.2 (Forster) | 1346a32 | 1346a25 | no number seen at either |
| Topics V.7 (Pickard-Cambridge) | 136b15 | 136b33 | new paragraph at both |
| Topics VI.12 (Pickard-Cambridge) | 149a29 | 149a38 | with ours |

In most of them the translator ends the chapter with the summary sentence ("So much then about ...") that opens ours. Where two
or more translations have settled places, only Ethics VI.2 disagrees in all of them; it waits for John.
