# Citations, abbreviations, and sigla in Reiser's tome 1

Built 2026-12-13 from counts over the whole of tome 1: our body text (`ours`, 77,999 lines),
VN's 1,380 notes (`^[...]` in the two la-en parts), and three readings of the print (kraken,
Opus, Calamari). The machine form is `citations.json` beside this file; it is rebuilt by
`python3 -I docs/jst/sweeps/citation_sweep.py --build`, and the same script flags departures
(`scan/work/sweeps/citations/flags.jsonl`). Ids are `t1-pNNNN-col-line`; note lines end
`-nNN`.

Two hands write citations in this volume, and they write them differently:

- **John's text** (the body): `D. Thomas 1. p. q. 14. art. 4.`, `1. Periherm. lect. 5.`,
  `cap.` for caput, book number *before* the work (`7. Metaph.`).
- **Reiser's notes**: `c.` for caput, the edition and page (`Pa XX. 449 b`, `Le I. 20. n. 7.`),
  Bekker lines for Aristotle (`c. 4. (1027 b 25)`), book in roman *after* the work
  (`Metaph. V. c. 9.`).

So "normal" is judged within each layer, not across them.

## 1. Abbreviations

84 forms occur in VN (full list, with counts per reader and every variant id, in
`citations.json` → `abbreviations`). The print readings agree with VN's counts to within
a few, except where noted.

| form | expansion | VN body | VN notes | Opus | notes on use |
|---|---|---|---|---|---|
| q. | quaestio | 853 | 96 | 946 | always arabic after it |
| art. | articulus | 824 | 122 | 942 | arabic, or `ult.` (7) |
| D. | Divus (D. Thomas) | 821 | 1 | 820 | body only; `D. Thom` 808 |
| cap. | caput | 450 | 1 | 449 | John's form; Reiser writes `c.` |
| lect. | lectio | 401 | 37 | 440 | arabic, or `ult.` (16) |
| S. | Sanctus | 379 | 26 | 461 | body `S. Thomas`, `S. Doctor`; notes `S. Thom.` |
| c. | caput (notes); corpus articuli after `art. N.` (body, 3) | 5 | 391 | 405 | |
| p. | pars (`1. p.`), pagina (`supra p. 89`) | 275 | 58 | 336 | |
| etc. | et cetera | 323 | 6 | 332 | |
| Metaph. | Metaphysica | 258 | 9 | 269 | |
| n. | numerus | 13 | 200 | 212 | mostly Leonine `n.` |
| v. g. / V. g. | verbi gratia | 208 / 36 | 1 / 0 | 208 / 36 | `V. g.` only at a sentence start |
| opusc. | opusculum | 149 | 0 | 151 | |
| dist. | distinctio | 136 | 1 | 135 | |
| Periherm. | Perihermeneias | 104 | 14 | 117 | |
| quaest. | quaestio | 104 | 1 | 105 | used with `praec.`, `seq.`, `unica` |
| cit. | citatus | 100 | 0 | 101 | also `loco cit.` (25) |
| disp. | disputatio | 93 | 0 | 93 | |
| Poster. | Posteriora | 86 | 3 | 89 | |
| l. c. | loco citato | 0 | 88 | 134 | see VN error below |
| Log. | Logica | 3 | 63 | 66 | |
| praec. / seq. | praecedens / sequens | 64 / 62 | 1 / 1 | 64 / 62 | |
| Arist. | Aristoteles | 0 | 62 | 64 | notes only |
| tract. / tr. | tractatus | 50 / 2 | 11 / 18 | 60 / 21 | see Summa tot. below |
| Phys. | Physica | 58 | 3 | 60 | |
| tot. | totius | 0 | 59 | 59 | `Summa tot. Log. Arist.` |
| lib. | liber | 31 | 27 | 57 | |
| Gent. | (Contra) Gentiles | 45 | 0 | 45 | |
| Phil. nat. | Philosophia naturalis | 0 | 45 | 49 | |
| P. / Mag. | Pater / Magister | 31 / 39 | 10 / 0 | 44 / 39 | `P. Suarez`, `Mag. Soto`; notes `P.` is mostly Migne `P. L.` |

Smaller forms (each under 35): `ult.`, `Categ.`, `Summul.`, `sect.`, `quaestiunc.`,
`Thom.`, `Conimbric.`, `Quodlib.`, `Ethic.`, `Carmel.`, `dub.`, `Sentent.`, `Univers.`,
`sq.`, `cf.`/`Cf.`, `libr.`, `Spirit. creat.`, `Enuntiat.`, `P. L.`, `prooem.`, `ed.`,
`i. e.`, `Topic.`, `ibid.`, `pag.`, `Porphyr.`, `tom.`, `sup.`, `h. l.`, `argum.`,
`Generat.`, `incl.`, `solut.`, `Anal. pr.`, `Berol.`, `Hisp.`, `scil.`, `Parm.`, `not.`
(notabile), `dubit.`, `sol.`, `Ps.`, and single uses.

**Variants found** (VN's text unless marked):

- `opus.` for `opusc.` — t1-p0837-R-33, t1-p0843-R-32. The print has `opusc.` in both
  (I checked the first on the page image). **VN errors.**
- `notab. 5.` (t1-p0235-L-03) against `not. 5.` twice (t1-p0207-L-19, t1-p0215-R-12): the
  print has both, so it is John's or Reiser's own inconsistency, not a misreading.
- `D. Thomae. 1. p.` with a stray period — t1-p0634-R-04; the print has it too.
- `dubit.` (t1-p0324-L-12) beside `dub.` (16): a second abbreviation (dubitatio), in the print.
- No case variants (`Art.`, `Q.`) and no missing periods after an abbreviation turned up
  in VN's body text. The detectors are tested (`--selftest`) and did run over all 2.6
  million characters, so this is a real zero.

**VN's biggest systematic error: `1. c.` for `l. c.`** VN writes `1. c.` (the digit) where
Reiser's notes print `l. c.` (loco citato) in 38 notes; VN has `l. c.` correctly in 88
more. Opus reads `l. c.` in 37 of the 38; kraken and Calamari cannot tell l from 1 in this
type and mostly read `1.`. Two checked on the image (t1-p0067-L-n04, t1-p0121-L-n02): the
print has `l. c.`. All 38 ids are in flags.jsonl (kind `lc-digit`), pages 59-341 plus 788.

## 2. Citation patterns

Regexes are in `citations.json` → `patterns`. "Anchors" counts every place the pattern
starts; the difference from "full" is what departs from the grammar.

**John's text (body)**

| pattern | normal shape | full / anchors | example |
|---|---|---|---|
| own cross-reference | `q. 5. art. 2.` (art. optional) | 851 / 851 | t1-p0353-R-35 `q. 14. art. 9.` |
| Aristotle book + work | `7. Metaph.`, `1. Poster.` (arabic book first) | 518 / 518 | t1-p0275-R-48 |
| commentary | `... lect. 4.` or `lect. ult.` | 400 / 401 | t1-p0047-R-38 |
| Summa theologiae | `1. p. q. 13. art. 12.`; parts `1. p.`, `1. 2.`, `2. 2.`, `3. p.` | 361 / 361 | t1-p0065-R-14 |
| opusculum | `opusc. 48.` + `tract. de X` / `cap. N.` | 138 / 149 | t1-p0050-L-39 |
| Sentences | `3. dist. 6. q. 1. art. 3.` (often `in 1. dist.`) | 114 / 114 | t1-p0071-L-38 |
| disputed question | `q. 3. de Veritate art. 7.`; John's own logic questions take the same form, `q. 4. de Univers. art. 3.` | 107 / 122 | t1-p0408-L-04 |
| Contra Gentiles | `1. Contra Gent. cap. 34.` | 40 / 45 | t1-p0536-L-10 |
| Suarez | `disp. 6. Metaph. sect. 6. n. 8.` | 15 / 16 | t1-p0391-L-24 |
| back-reference | `Vide supra p. 89 b 32.`, `Ad pag. 106 b 32.` | 4 / 7 | t1-p0250-R-46 |

Other forms that recur: `ad 2.` (276), `textu 23.` (35), `§ Ostendit` (35), `q. unica` (10),
`supra` (213), `infra` (78), `ibidem` (21, against `ibid.` 5), `loco cit.` (25). John never
writes `l. c.` in the body.

**Reiser's notes**

| pattern | normal shape | full / anchors | example |
|---|---|---|---|
| Parma | `Pa XX. 449 b.`; inside parentheses `(Pa XVII. 54 a)` | 608 / 611 | t1-p0050-L-n04 |
| Leonina | `Le I. 20. n. 7.` (page, then paragraph) | 173 / 175 | t1-p0047-L-n00 |
| Bekker | `(1027 b 25)` after `c. N.`; bare `17 a 9.` when the text names the place | 259 (185 in parentheses, 58 bare at note start) | t1-p0049-L-n01 |
| Aristotle work + chapter | `Categ. c. 5. (4 b 8).`, `Metaph. V. c. 9. (1018 a 12).` | 166 / 176 | t1-p0182-L-n01 |
| Aquinas on the same place | `c. 4. (1027 b 25); S. Thom. in h. l. lect. 4. (Pa XX. 449 b).` | 19 / 24 | t1-p0056-L-n02 |
| loco citato | `l. c. 391 b.` or `l. c.` alone | 88 (VN) / 134 (Opus) | t1-p0306-L-n01 |
| Lyon variant | `Lu + text` (44), `Lu: text` (8), `Lu haec habet` (4) | 48 / 56 | t1-p0049-L-n00 |
| John's Phil. nat. | `Phil. nat. 1. p. q. 21. art. 3.` | 41 / 45 | t1-p0098-L-n00 |
| John's Logica | `Log. 2. p. q. 10.` | 5 / 5 | t1-p0128-L-n00 |
| Summa totius Logicae | `Summa tot. Log. Arist. tr. 6. c. 11. (Pa XVII. 90 b).` | 56 / 59 | t1-p0244-L-n01 |
| Migne | `Migne P. L. XXXII. 898.` | 10 / 10 | t1-p0164-L-n03 |

Rare variants of these patterns:

- `Phil. nat. p. 4. q. 12.` (order reversed) — t1-p0052-L-n02, t1-p0062-L-n00; the print
  has them so (41 others put the number first). Reiser's inconsistency.
- `Phil. nat. I. p.` (roman) — t1-p0267-L-n03, t1-p0569-L-n00. The print has `1. p.`
  (checked on the image for the first). **VN errors.**
- `Le I. 37 n. 8.` (no period after the page) — t1-p0176-L-n04. The print has it so
  (image). **Reiser misprint.**
- `Le III. cap. n. 10.` — t1-p0782-L-n03. VN's `cap.` is wrong; the image shows broken
  type that is not `cap.` (it may be a page number). **VN error; the true reading is not
  settled.**
- `Pa XX. 530 n.` — t1-p0720-L-n02; the print has `530 a.` (image). **VN error.**
- `S. Thom. in h. l. l. lect. 4.` — t1-p0261-L-n00; the print has `in h. l. I. lect. 4.`
  (image). **VN error.**
- `S. Thom. in h. l. lect. 30 (` (no period) — t1-p0240-L-n00; print agrees.
- `S. Thom. Le I. 136.` (no `lect.`) — t1-p0810-L-n00; print agrees.
- `Summa tot. Logicae Arist.` — t1-p0199-L-n00; `Summa tot. Log. Arist., tr.` (comma) —
  t1-p0508-L-n01; both in the print.
- `sq. sq.` doubled — t1-p0485-L-n00, t1-p0493-L-n03; in the print.
- `Phil. nat. 3. p. q. 9 art. 1.` — t1-p0562-L-n00; the print lacks the period too (image).
  **Reiser misprint.**
- Inside Summa totius Logicae, `tr.` (17) and `tract.` (8) both occur: no clear norm.
- Reiser writes `cf.` 13 times and `Cf.` 6 (at a note start).

## 3. Sigla

Reiser's own list, "ABBREVIATIONES", pdf p. 42 (crop: `scan/work/sweeps/citations/crops/p0042-abbrev.png`):

| siglum | stands for | line |
|---|---|---|
| (Aristotle) | "pagina, columna (a, b), linea editionis Berolinensis" | t1-p0042-L-01 |
| *Col.* | ed. Coloniensis 1638 | t1-p0042-L-03 |
| *Le* | ed. Romana Leonina operum S. Thomae 1882 ssq. ("vide supra p. XVII. nota 1") | t1-p0042-L-04 |
| *Lu* | ed. Lugdunensis prior 1663 | t1-p0042-L-06 |
| *Pa* | ed. Parmensis operum S. Thomae 1852-1873 ("l. c. nota 2") | t1-p0042-L-07 |
| + | addit | t1-p0042-L-08 |
| — | omittit | t1-p0042-L-09 |

The preface notes the list points to: t1-p0031-L-n01 (Leonine, "Romae 1882 ssq., hucusque
14 vol. in fol.") and t1-p0031-L-n02 (Parma, "Parmae 1852-1873, 25 vol. in fol."). Sigla are
set in italic in the print.

Used but not in the list: `Migne P. L.` (10), `ed. Berol.` (3, for Bekker's own chapter
counts), `ed. Parm.` / `Leon.` spelled out (t1-p0797-R-n00). There is **no `Vi` siglum** in
tome 1: Vivès appears only in the preface and in VN's own editor's note. `Col` appears
once in VN's notes ("Col haec habet: ...") and I could not find its print line.

**Which volume each work takes** (from VN's notes; the work is the one named in the note,
or else the last one named in the text before the note mark):

| work | volume |
|---|---|
| In Periherm., In Poster. | Le I (83, 53) |
| In Phys. | Le II (21) |
| In de Caelo | Le III (3) |
| In Metaph. | Pa XX (155) |
| In de Anima | Pa XX (7) |
| In Ethic. | Pa XXI (17) |
| Sent. 1 and 2 | Pa VI (49 and 7); one Sent. 1 note has XXII, see below |
| Sent. 3 and 4 | Pa VII (16 and 23) |
| Sent. ad Annibaldum | Pa XXII (13) |
| De veritate, Quodlibet | Pa IX (57, 16) |
| De potentia, De malo, De spirit. creat., Q. de anima | Pa VIII (41, 4, 11, 1) |
| De ente et essentia and other opuscula (De quatuor oppositis, De natura verbi, De fallaciis) | Pa XVI |
| Summa tot. Log. Arist. (opusc. 48), De natura generis, De universalibus, De natura loci, opusc. 70, In Boeth. de Trin. | Pa XVII |

No work's volume varies except in three notes:

- t1-p0837-L-n02 `In lib. Boetii de Trinitate (Pa XXII. 360 b)` — every other Boethius
  note is XVII (16), and the Boethius commentaries' pages in XVII (342 b, 381 a) bracket 360. The print has
  XXII (image). **Likely a Reiser misprint for XVII; not settled.**
- t1-p0549-L-n00 `Pa XXII. 171 b` for `1. dist. 19. q. 5. art. 2.`; the print has XXII
  (image). XXII is the Annibaldum volume; whether Reiser meant it or misprinted VI I
  cannot tell.
- t1-p0471-L-n00: two VN notes fell on one print line; the volume flag there comes from
  the alignment, not the print.

## 4. Number formats and note marks

- Every slot after `q.`, `art.`, `cap.`, `lect.`, `dist.`, `disp.`, `sect.`, `dub.`,
  `opusc.`, `quaestiunc.`, `Quodlib.`, `n.` is arabic in VN, without exception (body
  and notes). Word forms in the same slots: `ult.`, `unica`, `seq.`, `praec.`, `cit.`.
- Edition volumes after `Pa` (611) and `Le` (175) are roman without exception. Pages
  are arabic, Parma pages with the column letter (`449 b`) in about 555 of 611.
- Aristotle's book: arabic before the work in John's text (`6. Metaph.`); in Reiser's
  notes roman after the work (`Metaph. V.`, 10) or arabic before it (`1. Periherm.`, 8).
- Summa parts: `1. p.`, `1. 2.`, `2. 2.`, `3. p.` (arabic).
- Ordinal words in the body: primo 451, secundo 419, tertio 150, quarto 60, quinto 11,
  sexto 1, ultimo 111.
- Note marks: VN marks every note with `†` (1,379 in the body). Opus reads 1,370
  superscript numbers on the body lines, kraken 1,234. The print numbers notes `1)`, `2)` ...
  afresh on each page; VN drops those numbers.

## What I could not settle

- The two `Pa XXII` notes above, and the true reading of `Le III. cap.` (t1-p0782-L-n03).
- t1-p0235-L-n00 `1. Poster. c. 2. (25 a 6-26)`: 25 a is the *Prior* Analytics (I 2), not
  the Posterior. The print has `Poster.` (image), so it is Reiser's slip or misprint for
  `Prior.`, but John's text there ("Igitur Philosophus") does not name the book.
- Where VN's notes could not be placed on a print line (193 of 8,600 tokens: notes the print
  lines lack, as on the missing leaf of p. 223), no line id is given.
- Expansions are the standard ones of the period, not taken from the book (it gives none
  except the sigla).
