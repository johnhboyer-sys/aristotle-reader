# Aquinas's commentaries on Aristotle: the Latin, from Corpus Thomisticum

Saved 2026-12-05 (owner: "vendor every Aquinas commentary's latin"). Prep for the commentary layer; nothing reads these yet. Taken word for word from Corpus Thomisticum, as ruled for De anima on 2026-11-04 ("Yes, use it"; its notice claims rights only "quoad hanc editionem", see `docs/commentary-layer-plan.md`).

De anima is not here: it was saved first, to `../aquinas-da/` (`ct/can1–3.html`, joined with Foster–Humphries in `aquinas-de-anima.json`). With it, these are all twelve of Aquinas's commentaries on Aristotle. Not taken: the *Tabula libri Ethicorum* (CT `cte*`), an index of the Ethics, not a commentary; and *Super librum De causis* (`cdc*`), which is not Aristotle.

## Files

- `ct/*.html`: the pages as served by corpusthomisticum.org on 2026-12-05, untouched (ISO-8859-1), including the editor's notes (`*n.html`).
- `<Work>.json`, built by `python3 -I build.py`: one row a paragraph, `{ct_id, cite, loc, head, la}` (fields in `build.py`'s docstring). `ct_id` is the Index Thomisticus number CT prints in brackets; `loc` parses CT's reference (`lib`, `l`, `n`; `tr` for De sensu; `cap` for the Meteora; `pr` for a prooemium).

| Work | CT pages | Text CT gives ("Textum …") | Paragraphs | Words |
|---|---|---|---:|---:|
| Int: Expositio libri Peryermeneias | cpe | Leonine, Turin 1955 | 226 | 31,821 |
| APo: Expositio libri Posteriorum | cpa1–2 | Leonine, Rome 1882 | 597 | 86,954 |
| Phys: In octo libros Physicorum | cpy011–07 | Leonine, Turin 1954 | 1,173 | 198,352 |
| Cael: In libros De caelo et mundo | ccm0–3 | Leonine, Rome 1886 | 600 | 108,956 |
| GC: In libros De generatione et corruptione | cgc00–01 | Leonine, Rome 1886 | 118 | 22,058 |
| Mete: Sentencia super Meteora | cme1, cme213 | Leonine, Rome 1886; II.13–15 ed. K. White, *Mediaeval Studies* 1992 | 266 | 39,858 |
| Sens: Sentencia libri De sensu et sensato | css01 | Turin 1949 | 297 | 33,133 |
| Mem: De memoria et reminiscentia (De sensu, tr. 2) | css02 | Turin 1949 | 111 | 10,629 |
| Meta: Sententia libri Metaphysicae | cmp00–12 | Turin 1950 | 2,669 | 261,285 |
| EN: Sententia libri Ethicorum | ctc0101–10 | adjusted to the Leonine 1969, from its proofs | 2,178 | 201,237 |
| Pol: Sententia libri Politicorum | cpo | adjusted to the Leonine 1971, from its proofs | 400 | 56,533 |

CT's text is Busa's Index Thomisticus, converted by program and revised by Alarcón (see the commentary handoff on how far that is proofed). Where CT says "Leoninum" with Turin, it is a Marietti reprint of the Leonine text; Turin alone is a Marietti edition (Metaphysics 1950 is Cathala–Spiazzi).

## What Aquinas did not finish (CT's editor's notes)

The continuations by others are not in CT. Their Latin, from aquinas.cc, is in `continuations/` (see `../moerbeke/README.md`).
- Peri hermeneias stops at II, lect. 2; Cajetan finished it.
- De caelo stops in III (lect. 8); Peter of Auvergne finished it.
- De generatione stops in I (lect. 17); an unknown author finished it.
- Meteora breaks off at II.10 and resumes for II.13–15 (White's edition); the gap in the Index Thomisticus numbers between them is the only one in any work.
- Politics stops at III, lect. 6; Peter of Auvergne finished it.

## Checks (2026-12-05, in build.py)

- Every bracketed Index Thomisticus number on a page is a paragraph read, and every anchor agrees with its bracket: 8,635 paragraphs, the same as the pages' count of titled paragraphs.
- No number is read twice; inside each work the numbers run without a break (Meteora apart, above); no paragraph is empty; none carries the page footer.
- `ct/can1.html` fetched again the same day is byte-identical to `../aquinas-da/ct/can1.html` (saved 2026-12-03).
- Corrections: `corrections.json` (57 entries, 2026-12-05; five settled from the Leonine and Rowan's 1961 English) fixes keying slips found by comparing CT with aquinas.cc, read by two models of different families, with Moerbeke's text deciding disputes over quoted cues (see docs/aquinas-commentary/aquinas-cc-diff-2026-12-05.md). `build.py` stops if an entry does not find its text exactly once, or is never used.
- Not checked: the Latin against any printed edition.
