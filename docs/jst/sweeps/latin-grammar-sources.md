# Latin grammars and lexicons for JST sweep rules (research, 2026-12-08)

An Opus research agent's report, kept as returned in substance (John asked for grammars covering
medieval to early-modern Latin whose rules a script could apply). Counts are VN's text
(995k words), not checked against the print. Nothing here has been built unless noted.

**Headline.** VN's Latin is grammatically clean and orthographically uniform and classical
(quae 6870 / que 1; no michi; no accents). Spelling consistency, scholastic formulas, and
adjacent-word agreement will yield more than syntax rules.

## Sources

| Work | Covers | PD? | Machine-readable |
|---|---|---|---|
| Allen & Greenough 1903 | classical | yes | archive.org allengreenoughsn00alleiala; dcc.dickinson.edu; grammars.alpheios.net |
| Gildersleeve & Lodge 1895 | classical | yes | archive.org gildersleeveslat00gilduoft |
| Bennett, New Latin Grammar | classical | yes | gutenberg.org/ebooks/15665 |
| Beeson, Primer of Medieval Latin 1925 | medieval; grammar §§9–115 | yes (US) | archive.org in.ernet.dli.2015.73770 |
| Nunn, Intro. to Ecclesiastical Latin 1922 | Vulgate, Fathers | yes (US) | archive.org introductiontoec00nunnuoft |
| Harrington, Mediaeval Latin 1925 | anthology | 1925 yes | only the 1997 revision online (in copyright) |
| Strecker/Palmer; Norberg; Stotz | medieval | no | none |
| Schütz, Thomas-Lexikon 1895 | Aquinas's terms | yes | corpusthomisticum.org/tl.html (HTML per letter, ~1,960 entries) |
| Deferrari, Lexicon of St. Thomas 1948 | Aquinas | uncertain | HathiTrust page images |
| Goclenius, Lexicon philosophicum 1613 | scholastic | yes | archive.org bub_gb_czWCppqT9G0C, OCR unusable (long s as f) |
| Micraelius, Lexicon philosophicum 1653/61/62 | scholastic | yes | scans only (BSB, HAB, SLUB) |
| Chauvin, Lexicon philosophicum 1713 | scholastic | yes | archive.org bub_gb_MqF4GeoL4NYC, fair OCR, long s as f |
| Ijsewijn, Companion to Neo-Latin II | Neo-Latin | no | none |
| Ramminger, "Neo-Latin: Character and Development" (Brill 2014) | Neo-Latin | no | free PDF, warwick.ac.uk (IANLS) |
| Álvares, De institutione grammatica 1572 | Jesuit school grammar | yes | purl.pt/23043; Kemmler ed. eprints.ucm.es/5134 (not mined) |

No study of 17th-c. Iberian scholastic syntax or its Hispanicisms was found; Ramminger p. 28:
"Neo-Latin syntax has so far received little detailed study."

## Candidate checks, best yield per false alarm first

1. **Minority spellings**: a variant far rarer than its partner (tanquam 1 / tamquam 1207;
   subjectum 3 / subiectum 1173; quattuor 3 / quatuor 291; que 1 / quae 6870; charitas 1 /
   caritas 28). Mixed pairs need the print first (coelum 53 / caelum 126; unquam 4 / umquam 4).
   Beeson §9; Ramminger pp. 27–28. Needs form counts only. Whitaker's spelling swaps would
   hide these: flag a word that parses only through a swap.
2. **Near-misses on fixed formulas** (per se 1767, ex parte 1316, in actu 747, in quantum 529,
   de novo 244, in ordine ad 228, secundum quid 162, ad invicem 121, a priori 56, a posteriori 57,
   ab intrinseco 54): one-letter slips or a word added or missing. Schütz s.v. secundum, inquantum,
   per. Beeson §53: one- or two-word printing varies (inquantum 9 / in quantum 529: leave to check 1).
3. **ly** (Schütz s.v. ly: a stand-in for the missing article; any form follows, "ly alium").
   VN ly 503×. Exempt the word after ly from every case and agreement check (built into
   prep_case.py); flag ly before punctuation and misreadings of ly. Exempt words in „…" and «…».
4. **Preposition-check exemptions** (built into prep_case.py except where noted): in/sub/super/
   subter take either case (A&G 220.c; divido/distinguo/divisio in + acc. "into"); Beeson §40
   (in of rest/into confused); §26c coram + acc.; secundum the ordinal; single capitals are
   logic variables.
5. **Adjective/participle/gerundive next to its noun agree** (A&G 286, 500). Exempt substantive
   adjectives (Beeson §§18–19), gender shifts (§17), the word after ly, predicates. Needs gender
   from DICTLINE.
6. **Coordinated words share a case** (A&G 323): X et/vel/seu/aut Y where both have one case.
   Beeson §§55–56: connectives are loose. Expect alarms where clauses are joined.
7. **Demonstrative + relative agree** (id quod, ea quae; A&G 305–306): measured 592 pairs,
   7 mismatches, all comparative quam. Clean but found nothing here.
8. **Correlatives**: poor precision (tam without quam 65/381, many tam … sicut, Beeson §54;
   non solum without sed 144/810; tum quia without second tum 276/308). Only tam with neither
   quam nor sicut close by.
9. **Comparative + quam, same case** (A&G 407; exemptions Beeson §28, §61a; Nunn §32). Needs a
   parse; low yield.

Record as exemptions, do not build: quod/quia/quoniam + indicative or subjunctive after verbs of
saying (Beeson §80; Nunn §§109, 112, 133); cum + indicative (A&G 545; Beeson §97; VN ~217 subj.
to 8 ind., all temporal); ut + indicative "as" (Schütz s.v. ut b; A&G 527.f; Beeson §95a);
quamvis/quamquam either mood (A&G 527.e; Beeson §101); deponents with active endings (Beeson §64).

## Word lists that could extend the lexicon

- Schütz headwords, scrapeable from corpusthomisticum.org/tla.html … tlz.html (~1,960).
- Neulateinische Wortliste (Ramminger), ~22,000 lemmas 1300–1600, TTL at
  github.com/CIRCSE/NeulateinischeWortliste (licence stated two ways: CC BY-SA 4.0 / BY-NC-SA 3.0).
- LiLa Lemma Bank, 215,102 lemmas incl. Du Cange via Lemlat; SQL on GitHub, CC BY-SA 4.0 (KNOT).
- LEMLAT 3, github.com/CIRCSE/LEMLAT3 (lemlat_db.sql, CC BY-NC-SA 4.0): an analyser with
  Du Cange coverage, could stand beside Whitaker.
- **UD_Latin-ITTB**: 450,515 tokens of Aquinas and related authors, CoNLL-U with Case, Gender,
  Number, Mood; CC BY-NC-SA 3.0. Use to measure each finder's false-alarm rate on hand-checked
  scholastic Latin before running it on JST.

## Unsourced, to verify
Reiser's own orthographic note (not in VN's export); whether DICTLINE's AGE codes can weight
flags; a citation for subject–verb number agreement; whether quatenus/in quantum take the
indicative in JST; Strecker's copyright; whether Corpus Thomisticum's texts can be had in bulk
as a form list.
