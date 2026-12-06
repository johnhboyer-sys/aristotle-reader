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

| Work | Words | Kept | Paragraphs identical / ≤3 / ≥95% / 80–95% / <80% | CT's text |
|---|---:|---:|---|---|
| Meta | 261,292 | 100.0% | 2,601 / 59 / 2 / 2 / 0 | Marietti 1950 |
| Phys | 197,741 | 99.7% | 795 / 350 / 25 / 0 / 0 | Leonine (Turin 1954) |
| Cael | 108,702 | 99.7% | 416 / 176 / 9 / 0 / 0 | Leonine 1886 |
| GC | 21,981 | 99.6% | 65 / 51 / 2 / 0 / 0 | Leonine 1886 |
| Mete | 39,856 | 98.9% | 202 / 2 / 5 / 18 / 0 | Leonine 1886; II.13–15 White 1992 |
| Pol | 56,531 | 98.5% | not split | adjusted to the Leonine 1971 |
| EN | 202,612 | 97.5% | 682 / 922 / 291 / 281 / 2 | adjusted to the Leonine 1969 |
| APo | 87,011 | 96.9% | 67 / 244 / 151 / 128 / 5 | Leonine 1882 |
| DA | 91,731 | 94.2% | 51 / 251 / 147 / 419 / 6 | Marietti 1959 |
| Int | 31,859 | 93.4% | 6 / 44 / 51 / 118 / 6 | Leonine (Turin 1955) |
| Mem | 10,888 | 93.4% | 5 / 23 / 19 / 65 / 0 | Marietti 1949 |
| Sens | 34,129 | 92.6% | 8 / 57 / 39 / 190 / 3 | Marietti 1949 |

Readings: where both give the same edition, they agree: in Phys nearly every difference is "etc." against "et cetera" (601 of the 612 differing words); in Meta most are word division ("ad invicem", "sibi invicem"). DA, Sens and Mem part where CT has Marietti and aquinas.cc the later Leonine (Gauthier); Int and APo where CT has the old Leonine and aquinas.cc the revised Leonine of 1989. The normalization does not yet treat "etc."/"et cetera" or "id est"/"idest" as equal, so every figure is a little low.
