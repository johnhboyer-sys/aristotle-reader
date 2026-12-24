# Where Ethics VI.2 begins: a proposal, 2026-12-24

**Recommendation: open Ethics VI.2 at 1139a17 ("Τρία δή ἐστιν ἐν τῇ ψυχῇ"), where Bywater's own chapter numbers and three of our four translations open it, not at 1138b35, where the Perseus file took Bekker's number by mistake.**

Nothing is applied. The change is `proposal.patch`, against main: a line in `manifests/EN.yaml`, a small extension to `chapters.extra` (an entry may replace a chapter the TEI has, and may name the word it opens on), and a test.
Apply from the repo root, in this order:

1. `git apply docs/english-sweep/en-vi2-start/proposal.patch`
2. `python3 docs/english-sweep/en-vi2-start/shift-level.py` (without it Rackham's level columns stop working through VI.2; no gate reports that)
3. the full build

## The evidence

The Ethics has two sets of chapter numbers. Bekker (1831) numbers his own way: his V.7, for example, opens at 1131b9. The other set is the one in common use.
Bywater (1894), the text this site follows, prints it in Roman numerals.

| Source | Chapter 2 opens at | Seen in |
|---|---|---|
| Bekker, 1831 | 1138b35, "2" beside Τὰς δὴ τῆς ψυχῆς ἀρετάς | page image, `bekker-1831-1138b.png` |
| Bywater, 1894, p. 114 | **1139a17, "II."** beside Τρία δή; he also prints Bekker's "2" at 1138b35 | page image, `bywater-1894-p114.png` |
| Susemihl and Apelt, 1903, p. 125 | 1139a17, "II" beside τρία δ' ἐστίν; the other set's "2" is on p. 124 | page image (archive.org, aristotelisethic00aris) |
| Rackham | 1139a17, "Now there are three elements in the soul" | our source file |
| Ostwald | 1139a17, "Now, there are three elements" | our source file |
| Peters | 1139a17, "Now, the faculties which guide us" | our source file |
| Ross, 1925 | one sentence before, 1139a16-17, "The virtue of a thing is relative to its proper work" | page image, `ross-1925-1139a.png` |
| The site, from the Perseus Greek file | 1138b35 | `sources/tlg0086.tlg010.perseus-grc2.xml` |

- **The site follows Bywater's Roman numerals.** About 48 of them can be read in the scan's text, and each stands where the site opens that chapter. VI.2 is the one place where the Perseus file has Bekker's number instead.
- **Ross's web copy is right.** His printed page has the "2" at "The virtue of a thing", and his footnote says why: ἡ δ' ἀρετή "is the beginning of the argument which occupies ch. 2".

## Other chapters

All 116 starts were compared, through the word links, with where each translation's chapter opens. No other chapter differs in two or more translations. Three differ in one, by one to three lines, and need nothing:

- VII.3: Ross opens at 1146b6, the site and the others at 1146b8.
- VII.4: Peters opens with the sentence before (1147b17-19).
- VIII.4: Peters opens at 1156b35, the site and the others at 1156b33.

## The trial build

`npm run build:public` with the change passed every gate: 7,561 pages, 422,052 links, 0 broken. The Python tests pass (4,426; 2 skipped). Without the change the same build gives the live Ethics data byte for byte, so every difference below comes from the change.

| What | Result |
|---|---|
| Greek | VI.1 is now 1138b18–1139a16, VI.2 is 1139a17–1139b13. No other chapter of the Ethics changes. |
| Words of the four translations | none changed |
| Ross, Ostwald, Peters | the end of their VI.1 now stands beside its own Greek. On the live site it stands beside 1138b18–34, and their marks in 1139a run out of order. |
| Rackham | his text is cut at the Greek chapter start, so the heading leaves the middle of a sentence and stands at "Now there are three elements" |
| Links to VI.2 | `#ch-6-2` still works and lands 17 lines later, at 1139a17. Links to a line (`1139a5`) are unaffected. Nothing written in the repo names Ethics VI.2. |
| Search | chapter ranges and counts for VI.1 and VI.2 follow the new start |
| Other works that use `extra` or `skip` | six, all unchanged |
| The proposed line numbers (`en-bekker-audit`) | Ostwald and Ross: all 1,327 of each land with the change, 1,323 without it |

Level columns, 1138b–1139a, distance between a Greek word at the reading line and its English word (median / 90th percentile, px):

| | Desktop, live | Desktop, changed | Phone, live | Phone, changed |
|---|---|---|---|---|
| Ostwald | 101 / 849 | 29 / 67 | 479 / 2027 | 68 / 183 |
| Ross | 95 / 749 | 33 / 67 | 113 / 1875 | 51 / 140 |
| Peters | 470 / 883 | 34 / 88 | 1212 / 2176 | 110 / 213 |
| Rackham | 34 / 67 | 33 / 67 | 73 / 143 | 60 / 125 |

Rackham's row is with step 2. Without step 2 only 41 of his 101 matched words there still match.
