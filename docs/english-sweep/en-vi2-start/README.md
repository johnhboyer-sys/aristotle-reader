# Where Ethics VI.2 begins: a proposal, 2026-12-24

**Recommendation: open Ethics VI.2 at 1139a17 ("Τρία δή ἐστιν ἐν τῇ ψυχῇ"), where Bywater's own chapter numbers and three of our four translations open it, not at 1138b35, where the Perseus file took Bekker's number by mistake.**

Nothing is applied. The change is `proposal.patch`, against main: a line in `manifests/EN.yaml`, a small extension to `chapters.extra` (an entry may replace a chapter the TEI has, and may name the word it opens on), and a test.
Apply with `git apply docs/english-sweep/en-vi2-start/proposal.patch`.

## The evidence

The Ethics has two sets of chapter numbers. Bekker (1831) numbers his own way: his V.7, for example, opens at 1131b9. The other set is the one in common use.
Bywater (1894), the text this site follows, prints it in Roman numerals.

| Source | Chapter 2 opens at | Seen in |
|---|---|---|
| Bekker, 1831 | 1138b35, "2" beside Τὰς δὴ τῆς ψυχῆς ἀρετάς | page image, `bekker-1831-1138b.png` |
| Bywater, 1894, p. 114 | **1139a17, "II."** beside Τρία δή; he also prints Bekker's "2" at 1138b35 | page image, `bywater-1894-p114.png` |
| Susemihl and Apelt, 1903, p. 125 | 1139a17, "II" beside τρία δ' ἐστίν; the running head gives the other set, Z. 2 | page image (archive.org, aristotelisethic00aris) |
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
