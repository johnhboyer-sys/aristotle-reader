# aquinas.cc against Isidore and Corpus Thomisticum, whole works (2026-12-05)

Made by `~/Developer/aquinas-private/diff_isidore.py` (private: it reads the copy of aquinas.cc and Isidore kept outside git; full per-paragraph results in `diff-isidore.json` and `diff-ct.json` there). Method: both texts one word a line (lower case, punctuation and digits dropped; Latin also j→i, v→u), aligned by `diff`. "Kept" is the share of aquinas.cc's words the other text has in the same order. Paragraphs are aquinas.cc's numbered ones; Aristotle's text and headings are left out on its side, and the other side's extra matter only adds.

## Against Isidore (texts we took only from Isidore, and the English we hold privately)

| Text | aquinas.cc words | Kept | Paragraphs identical / ≤3 words off / ≥95% / 80–95% / <80% |
|---|---:|---:|---|
| Int, Cajetan's Latin | 30,257 | 100.0% | 147 / 6 / 0 / 0 / 0 |
| GC, the anonymous Latin | 31,603 | 99.7% | 102 / 55 / 6 / 0 / 0 |
| Mete, the anonymous Latin | 34,232 | 100.0% | 126 / 2 / 0 / 0 / 0 |
| DA English, Foster–Humphries | 120,611 | 67.0% | 4 / 24 / 9 / 172 / 665 |
| Meta English, Rowan | 375,894 | 96.4% | 440 / 1,075 / 671 / 457 / 21 |
| EN English, Litzinger | 253,038 | 96.5% | 224 / 1,026 / 518 / 393 / 19 |
| Sens English, White | 47,287 | 98.8% | 53 / 200 / 42 / 2 / 0 |
| Cael English, Larcher–Conway | 146,646 | 96.8% | 110 / 98 / 226 / 159 / 10 |
| Phys English | 266,563 | 92.9% | 13 / 82 / 319 / 693 / 65 |
| GC English | 30,625 | 93.4% | 3 / 11 / 57 / 42 / 5 |
| Mete English | 59,720 | 74.9% | 12 / 17 / 63 / 103 / 47 |
| Mem English | 16,276 | 47.4% | all 112 under 80% (aquinas.cc's is a new translation) |
| Int English, Oesterle | 85,002 | 95.5% | not split: aquinas.cc does not number these paragraphs the usual way |
| APo English, Larcher | 118,766 | 94.7% | not split, as Int |
| Pol English, Fortin–O'Neill | 79,071 | 13.3% | Isidore has only Book I lect. 1 and III lect. 1–6 |

Readings: the continuations' Latin is the same text on both sites. Rowan and Litzinger on aquinas.cc are the old translations lightly edited, as the 36-lecture sample of November found; a paragraph off by one to three words is where Isidore's slips or aquinas.cc's edits will be found (word lists in `diff-isidore.json`). Foster–Humphries on aquinas.cc is a heavy revision, so it cannot check Isidore's Foster–Humphries; the print can.

## Aquinas's Latin: aquinas.cc against Corpus Thomisticum (the repo's text)

Rerun after the house-style change (owner, 2026-12-05: "etc." spelled out, "idest" as "id est"; the diff counts those forms as equal).

| Work | Words | Kept | Paragraphs identical / ≤3 / ≥95% / 80–95% / <80% | CT's text |
|---|---:|---:|---|---|
| Phys | 199,679 | 100.0% | 1,159 / 11 / 0 / 0 / 0 | Leonine (Turin 1954) |
| Cael | 109,724 | 100.0% | 584 / 16 / 1 / 0 / 0 | Leonine 1886 |
| GC | 22,282 | 100.0% | 113 / 5 / 0 / 0 / 0 | Leonine 1886 |
| Meta | 262,278 | 100.0% | 2,606 / 55 / 1 / 2 / 0 | Marietti 1950 |
| EN | 203,759 | 99.0% | 1,428 / 564 / 102 / 82 / 2 | adjusted to the Leonine 1969 |
| Pol | 57,010 | 99.0% | not split | adjusted to the Leonine 1971 |
| Mete | 40,184 | 98.9% | 203 / 1 / 5 / 18 / 0 | Leonine 1886; II.13–15 White 1992 |
| APo | 88,099 | 97.2% | 77 / 258 / 144 / 113 / 3 | Leonine 1882 |
| Int | 31,866 | 94.4% | 12 / 54 / 59 / 96 / 4 | Leonine (Turin 1955) |
| DA | 92,272 | 94.3% | 56 / 259 / 145 / 411 / 3 | Marietti 1959 |
| Mem | 10,996 | 92.8% | 5 / 22 / 10 / 75 / 0 | Marietti 1949 |
| Sens | 34,421 | 92.3% | 8 / 61 / 32 / 193 / 3 | Marietti 1949 |

Readings: where both give the same edition (Phys, Cael, GC, Meta) they agree to within a few words a work; those few words are where one site or the other has a slip. DA, Sens and Mem part where CT has Marietti and aquinas.cc the later Leonine (Gauthier); Int and APo where CT has the old Leonine and aquinas.cc the revised Leonine of 1989.

## Errors found from the diffs (2026-12-05)

Every place where two copies disagree was listed with its context (`~/Developer/aquinas-private/hunks.py`), and spelling habits were set aside (ae/e, ti/ci, y/i, set/sed, doubled letters, m/n, in quantum/inquantum, Roman numerals against number words; for Rowan, aquinas.cc's own rewordings: which/that, i.e./that is, added Bekker letters). That left 995 places (`candidates.py`). Each was judged by a first reader (Opus for the Latin, Sonnet for Rowan): our copy wrong, the other copy wrong, a real variant, or unsure. Every fix that the first reader proposed and that turned on judgment then went to a second reader of another family (Grok, a static read of the quoted passages). Where the two disagreed, a third witness decided when one existed: Moerbeke's Latin for a quoted cue, or Isidore's page itself. The rest are held for John.

| Text | Places read | Our copy wrong (first reader) | Applied | Held |
|---|---:|---:|---:|---:|
| CT Latin: Phys, Cael, GC, Meta, Mete; continuators | 111 | 25 | 21 (Phys's repeat, two places, as one) | 3 |
| CT Latin: EN | 241 | 20 | 18 | 2 |
| CT Latin: Pol | 119 | 14 | 13 | 1 |
| Rowan (Isidore) | 524 | 149 | 148 | 1 |

The Latin fixes are in `sources/aquinas-latin/corrections.json`, applied by `build.py` (and by `../moerbeke/build.py` for the continuations); the Rowan fixes are in `sources/aquinas-meta-rowan/corrections.json`, checked by `sources/corrections.py`. Each entry gives the reason and who checked it. Each `old` must occur exactly once, or the build stops.

What CT's slips look like: a wrong letter that makes another word (fundebatur for fodiebatur, paratas for separatas, animatis for inanimatis, utiliter for universaliter), a case the construction will not take (absque discretionem, per huic), a phrase keyed twice (Phys IV l.4 n.10, five in EN), and four eye-skips where a line dropped between two like words (Meta XII, EN ×3). Moerbeke's text of the quoted cues settled five disputes, each for the fix (Meta facere, inter, vim; Pol haec; EN circa). aquinas.cc's English often follows CT's slips against its own Latin ("virtue", "usefully", "and so also of the unjust"), so its translators worked from a CT-like text; it is no independent witness.

Rowan on Isidore is unchecked OCR: "dear" for "clear", "foes" for "does", "wilt" for "will", "lionor", "inovrr", run-together words, letters for digits in the cross-references ("ig6i" for 1961). The diff only finds slips where aquinas.cc's text differs; the readers saw more nearby ("in.itself"). A word-list sweep of all twelve files, then the 1961 print, should come before Rowan is published.

Settled from the print the same night (archive.org): the Leonine Ethics (1969, vol. 47, `operaomnia0047thom` and `_o0f2`) and Politics (1971, vol. 48, `operaomnia0048thom`) are open, CT's own bases for those works; the Marietti Metaphysics (1950) is borrow-only, but Rowan translated it, and his English shows what it read. The seven held places:
- Meta IX l.4 n.3: Rowan "Another qualification which he lays down": praemittit. Applied.
- Meta XI l.6 n.12: Rowan "no reason why a thing cannot be unchanging as to its quality": manere secundum qualitatem; CT was wrong in both words, aquinas.cc in the second. Applied.
- Meta XII l.12 n.25: Rowan "he said above that they generate the world": generant. Applied.
- Pol I l.3 n.1: Leonine "habet aliqualiter ueritatem". Applied.
- EN: Leonine "circa uniuersalia puta geometriam". Applied.
- EN "raras autem": the Leonine reads as CT does ("Circa hoc autem tria facit. Primo ostendit propositum duabus rationibus. Quarum..."): no omission; aquinas.cc supplied the division. No change.
- Rowan: the 1961 print (`AquinasCommentaryOnTheMetaphysics`, Books I–V, open) reads "And there is also the problem". Applied.
Every applied EN and Pol fix was also sought in the Leonine OCR: each one found there reads as corrected (the rest are lost to OCR breaks, none contradicted).
The first readers were also unsure at ten more places (Phys, Meta, Mete, EN ×3, Pol ×2, Rowan ×2); see the private verdict files.

## The print checked further (2026-12-06)

**Rowan Books I–V against the 1961 print.** Isidore's pages (with the corrections above applied) were diffed word for word against the OCR of the 1961 print, vol. I (`~/Developer/aquinas-private/rowan_print.py`): 2,077 places, 172 left after OCR noise (footnote letters, running heads, Isidore's section letters) was set aside. A Sonnet reader judged each against both texts: 63 slips in Isidore, 83 noise, 19 where the print reads otherwise but Isidore's wording is no slip, 7 unsure. Grok read the slips: 58 agreed, 2 amended (the print's "(84:C 177)" and "[all]"), both confirmed in the OCR. 60 corrections added to `sources/aquinas-meta-rowan/corrections.json` (209 in all; three of the reader's were tidied by hand: junk kept, junk missed, two overlapping).
Held for John:
- Book III §§420–421 in Isidore repeat §§410–411; the print's §420 (third argument) and §421 (fourth) are missing. The only text to hand is the OCR, unchecked against the page.
- Isidore lacks §274's three division paragraphs (Book II lect. 1) and §§749–750 (Book V lect. 1).
- The 19 places where the print differs: 9 where the print ends a division sentence with the lemma ("Hence, since the term") and Isidore does not, 10 single words where Isidore reads as well or better, once against the print and with the Latin (Book I: print "sight and hearing", Isidore "sight and touch", *visus et tactus*). So Isidore's text is not the 1961 print as set: it was revised somewhere, by Kenny's editing or from the 1995 Dumb Ox reissue. Not settled. It bears on the rights ruling, which covers the 1961 text.
- Unsure: three words the print has and Isidore lacks ("also", "out", "particular"), and the Greek prefix "αν" against the print's alpha (twice).
- Books VI–XII are in the borrow-only vol. II and are not checked.

**The 14 other Metaphysics fixes against Rowan.** (The three settled the night before are above.) A Sonnet reader found Rowan's English for each: 12 support the correction (e.g. #3 "his making the dyad" for facere, #35 "the intellect becomes actual inasmuch as it receives"), 2 cannot decide (#15 in potentiam/potentia, #21 huic/hunc: the English is the same either way), none contradicts. Verdicts in `~/Developer/aquinas-private/print-check/meta-verdicts.json`.

**A possible CT slip in the De sensu**, seen by the division drafter: 1.2.1 reads "cognitionem sensitivam inferiorem" where "interiorem" is likely meant (memory as interior sense). Not checked against a print.
