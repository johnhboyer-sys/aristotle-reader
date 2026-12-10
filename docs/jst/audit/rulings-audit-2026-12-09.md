# JST rulings and ledger audit, 2026-12-09

Scope: `docs/jst/corrections/vn-corrections.tsv` (2,182 rows) and `vn-emended-misprints.tsv` (29 rows), as built by `build_ledger.py` from the rulings in `docs/jst/rulings/`, checked against `scan/work/cmp-kraken/lines.jsonl`, the VN JSON, and the page images. No existing file was changed. The ledger was rebuilt once into scratch (`build_ledger.OUT` redirected) with every skip logged; the scratch build matched the repo TSVs byte for byte and the self-test passed.

Locations give tome, pdf page, column, and the line id (`t1-p0073-R-18` is line 18 counted from 0; the ledger's `print_location` counts from 1). "Ink" means I cropped the page image and read it.

Known items from the brief, confirmed: column-foot hangs (244 columns) and `apply_hang` protect them when a ruled line has 2+ unboxed trailing words; t1 p.618 and t2 p.83 rows fixed; the 30 unboxed-deletion rows, including the three garbled joins (2027 "fulSi", 2169 "exThomae", 2170 "subCur"); t2 pdf p.370 L misplacement. A fourth garbled join of the same kind is finding 3 below.

## Findings, worst first

### 1. VN omissions of whole lines that the ledger drops (about 45 passages, 150+ lines)

VN leaves out one or more print lines. Where John ruled the first line, `compare_tome` sees the missing text only at the edge of its window and skips it ("difference at the window's edge"). Where no one ruled, nothing ever looked: the dropped-line sweep only looked for single-line gaps.

a. Ruled, then skipped at the window edge (9; no row):
t1 p52 R45 (missing p53 L0–2, 3 lines), t1 p193 L1 (L2–4), t1 p199 R19 (R20–21), t1 p199 R24 (R25–26), t1 p204 L6 (L7–8; see 2c), t1 p204 R31 (R32–35), t1 p327 R17 (R18–19), t1 p665 R27 (R28–30), t2 p237 R3–4 (R5–7). Two other window-edge skips (t1 p163 R26, p264 R26) are headings and are fine.

b. Unruled, VN runs from the line before straight to the line after; phrase search of the VN JSON confirms the text is absent (about 25 passages, 100+ lines; dense in t1 pp.177–204):
t1 p177 R28–32 (5) and R34–45 (12) (ink: VN "etiam in se». Ita D. Thomas. DICO TERTIO" skips both), p183 L28–38 (11), p183 R5–11 (7), p199 L37–R2 (6), p202 L24–25 (2), p204 L19–27 (9), p539 L30–32 (3), p840 L10–11 (2); t2 p232 R1–5 (5), p237 L1–2 and L4–5 (2+2, VN "individuatio ita est limitata" skips "particularis ... a Petro vel Ioanne, idem cadaver"), p242 R17–19 (3), p289 L15–18 (4), p534 R9–11 (3, "causam vitalem ... agere instrumentaliter"), p644 R44–46 (3), p796 R41–42 (2). The full list with VN neighbours is in scratch `omissions.json` (43 runs; those marked known are the 370 L and heading cases).

c. Machine verdicts dropped as "insertion point not found" (5, ink confirmed, no row): t1 p259 L6 "terminus potest fieri alius, v. g. ter-", t1 p410 R12–13 "hu-|manitas est animalitas, quia", t1 p466 L3 "ad contraria et", t1 p811 R38 "enim, quod D. Tho-|mas sumit", t2 p289 R41 "nullo modo attingitur,". VN eye-skips in each. (t2 p229 R42 and t2 p888 R41 from the same skip are covered by rows 1203 and 2030.)

Handling: an "insert" row for each passage, emitted when the whole run of lines is absent from VN, not just its first line. A sweep for runs of 2+ body lines with no VN words, inside a column, finds them all.

### 2. Rows that delete or replace good VN text (7 rows)

a. Rows 446 and 447, t1 p492 R38 (`t1-p0492-R-38`, ledger "line 39"), John p02. Ink: five unboxed lines at the column foot ("cam naturam, in qua conveniunt ... generica in-"). The rows delete VN's words for those lines and leave "dicit unicluditur in". VN's real faults here are only an eye-skip ("quantum dicit unicam naturam, in") and integram/integre. Handling: drop both rows; write the eye-skip and the one word by hand.

b. Row 1204, t2 p229 R43 (`t2-p0229-R-43`), John p03. Ink: two unboxed foot lines. The row deletes "calefaciunt ad invicem, ut stomachus effective", which the print has. Row 1203 (the insertion) is right. Handling: drop 1204.

c. Row 134, t1 p204 L0 (machine). VN has the sentence "In sententia S. Thomae clare constat ... univoca. Tract. de Enuntiat. cap." after "cap. 6." instead of at L7–8; the row replaces that sentence with "ubi", giving "cap. 6. ubi. 6.^[...". The matching insertion at L7 was skipped (1a), so the sentence is lost outright. Handling: one row that moves the sentence, and "ubi" after the note.

d. Row 1330, t2 p330 L18, John p03. Ink "q. 1. | § Ex dictis". Only Ea→Ex is wrong in VN; the row also deletes "1. §" and the opening `*`, leaving "q. Ex dictis*,". Handling: replace with Ea→Ex only.

e. Row 1838, t2 p629 L37 (`t2-p0629-L-37`), machine, "three readers, spot-checked". Ink "incompa-|tibilis"; VN reads "incompatibilis", which is right. The row writes "incompailis" (kraken fragment "ilis" glued to VN's first half). A false correction. Drop it.

f. Row 1195, t2 p221 R45 (`t2-p0221-R-45`), John p03. Tesseract put the column's top line ("ficiunt ad cuiuscumque rei constitu-", ink) at the bottom (lbox y=70 but line 45). The row writes "ficiunt ad cuiuscumque rei constitudependent" for "dependent". Drop it. The foot-hang entry `t2-p0221-L-44` "sufficiunt ad cuiuscumque" comes from the same misorder and is not an unread line. 80 lines are misordered this way; besides this one, only t2 p91 L46 (VN "constituere," placed there, no row) and t2 p67 R48 (no VN words) are body text; the rest are index and contents pages.

### 3. Rows whose should_read is a fusion, fragment, or heading (6 rows)

- Row 2123, t3 p210 R19 (ledger "line 20"), John p08: "communem et in spiritibus imprimuntur.\n\nQuapropter" → "commuQUAPROPTER". Ink: an unboxed short line "nem et in spiritibus imprimuntur." sits between R18 and R19. Same fault as 2027/2169/2170; a fourth. Handling: drop; the line is right in VN.
- Row 21, t1 p73 R18 (ledger "line 19"), John p02: "dictalitatis" → "materiaolitatis". Ink "materia-|20 litatis": kraken read the margin number into "olitatis". Should read "materialitatis".
- Row 1254, t2 p262 L36, machine: "dirigiblem" → "digibilem". Ink "diri-|gibilem". Should read "dirigibilem".
- Row 1317, t2 p313 L28, John p03: "clare" → "clarae. QUAESTIO XIV. DE MOTU ET ACTIONE", which puts the next heading into the body. Ink "satis claræ." then the heading. Should be clare → clarae only.
- Row 1018, t2 p86 R0, John p02: "prioritatis" → "prioritates l". Ink has no "l" (a kraken mark). Should read "prioritates".
- Row 1946, t2 p809 L note 4, John p18 notes: should_read "substantis separatiis (Pa", ink agrees, but both words are print misprints (substantiis, separatis). The row writes them into VN and its replace drops the opening `*` of `*Pa*`, leaving "(Pa* XVI.". Handling: send to the misprint list; no VN change.

### 4. Doubled words (9 rows, ink confirmed)

VN has a word in another place; the row inserts it where the print has it but never deletes VN's copy, so the result carries it twice: 14 praemissa (t1 p64 R9), 232 noster (t1 p287 R40), 322 genus (t1 p382 R38), 405 sic (t1 p445 L30), 456 propria (t1 p498 R1), 540 realem (t1 p572 L27), 695 sunt (t1 p684 R13–14, John p02), 886 passionem (t1 p839 L35), 1049 seq. (t2 p105 R20). 8 machine, 1 John. Two of them (405, 695) are the "order" skips at the window edge. Handling: pair each with a deletion of VN's other copy.

### 5. Lost single-word corrections (9 places, no row)

a. Machine verdicts skipped as "VN word not found on its line" (6): the record names the top line of a column, but VN's whole word sits on the previous column's last line. t1 p183 R0 constitutivae→-as, t1 p422 R0 intrinsica→-seca (ink), t1 p476 R0 aliquid→aliquod, t1 p494 R0 aliquid→aliquod, t1 p589 L0 uniuntur→unientur (ink), t2 p534 L0 substantialem→substantiae. (t2 p446 R35 "CoPhys." is rightly skipped; t2 p157 L0 and t2 p370 L30 are known.) Handling: look one line back across the column break.

b. `repair_splits` single-line rule has no hyphen test, so a whole print word that is the start of VN's word is taken as half a split word: t1 p221 L29 VN "contingentis", print "contingenti" (ink) — lost. 104 repair_splits skips; others sampled were true box-cut halves (ink t2 p310, p364, p410 ×2) or covered by rows.

c. habendi (t2 p352 R48, p14-badbox) and unita (t2 p683 L15): the handoff says they go to the misprint list; neither is in either TSV.

d. t1 p834 L19 (window-edge skip): VN "sicut e contra, in Theologia", print "sicut | in Theologia" (ink). Lost.

### 6. VN words on no line, beyond the column-foot list (218 places, 4,612 tokens)

VN tokens that map to no line box: 186 places at a column break (3,971 tokens) that are not in the 244-column foot-hang list (1 overlap; 7 heading-only), and 31 mid-column (638 tokens), among them the known gap pages t2 p319, 348, 508, 720, 370, and also t1 p793 L12 (61 tokens), t2 p543 R8 (29), t2 p546 L2 (19), t1 p687 L14 (15), t1 p713 L14 (10). `apply_hang` protects only the trailing words of a ruled last line, so rows next to these places can delete text the print has: 446/447, 1203/1204, 2123 above, and 1415 (check). 1041/1042, 1881, 1931, 1938 sit next to such places and are fine. Mid-column, 34 lines have 2+ unboxed VN words at one end with a line-height gap to the neighbour, i.e. an unread line between (t2 p362 L21, t2 p574 L13, t3 p163 R18, t1 p258 L0, t2 p437 L22, t3 p324 L33, t3 p337 R35, and headings). Handling: protect any VN token with no box, not only foot hangs; feed these places to the blla line-finder plan.

### 7. Unruled queues carry the same faults

Unruled cards in `scan/work/john-q/` p04, p05, p06, p07, p09, p10, p16-slips, and p20-gaps: 747. Of these:
- 47 are a column's last line with 2+ unboxed VN words (foot hang; `apply_hang` will protect them when ruled): p07 25, p05 9, p06 9, p04 3, p16 1. E.g. `t2-p0759-R-44`, `t3-p0107-L-45`.
- 36 sit next to VN words on no line (finding 6): p04 15, p05 8, p20-gaps 6, p07 3, others 1 each. E.g. `t2-p0642-L-44`, `t2-p0743-R-00`, `t2-p0750-L-00`.
- 8 have an unread line beside them mid-column, the row-2123 fault: `t3-p0210-R-18` (p05; the neighbour of 2123), `t2-p0362-L-21`, `t2-p0574-L-13` (p07), `t1-p0258-L-00` (p09), `t3-p0163-R-18` (p10), and three headings (`t1-p0793-L-13`, `t2-p0054-L-00`, `t2-p0430-L-01`).
- 129 have 2+ unboxed VN words at one end that belong to the next or previous line (38 in p16-slips, by design). A tap that leaves those words out deletes them.
- 2 sit next to a VN multi-line omission (`t2-p0546-R-00`, `t3-p0420-R-43`); 2 are on t2 p370 L (known).
Handling: before ruling, mark these cards or make the build treat unboxed words on them as protected.

### 8. Minor

- Rows 324–327, t1 p384 R0: punctuation rows replace one quote at a time, so 324 alone yields mixed marks "„animal»"; applied together they are fine. Order-dependent.
- Row 2154 quidditarem (t3 p342 R2, ink "quiddita-|rem") is a print misprint but stays in the ledger with a check status, because `typo_shaped` reads an ending change as another ending. 15 rows carry the misprint status this way.
- The commit that says p08, p11, and p17 rulings are "unscored" — the ledger glob already reads them: 39 rows. Only 2123 is bad; 2079 and 959 checked on the ink and fine.

## Checked and found clean

- Skips "difference not on a ruled line": 691; 8 had a VN word on the ruled line, all covered by rows (835, 1477) or headings and notes.
- Skips "continuation line missing" (16) and "rejoined" (9): clean; t2 p514 "a Deo" covered by row 1707.
- Window-edge skips: 50; about 18 column feet, 25 placement, box-cut, or line-end numbers, 4 headings; 3 real (5d, and the 405/695 doubles). Single-word paragraph-end hangs (t3 p85 L28, t3 p376 R46, t3 p235 R34) are not protected by `hang_split` (it needs 2 words) but were skipped correctly.
- "Placement only" lines: 193; 16 with John's words missing from VN, all accounted for above (omissions, 7 headings, contingenti, habendi, unita).
- John-basis rows against John's detail: 458 checked, 5 mismatches, all explained (88, 324, 1004, 1873 SEEN override, 2154). Uneven rows 35, 161, 171, 657, 750, 969, 1021 match John's lines (real VN variants).
- Rows whose should_read is not in the word lists: 46. Besides those above, the print reading is genuine for 382 analogari (ink), 1784 obedientalis (ink), 915, 1077, 18, 1220, 1385, and the rest read as real print words or print misprints.
- Rows that change markup counts (`*`, `[`, quotes, `\n`): 11; all are listed above or are real (88, 97).
- repair_splits: of the cases sampled, only contingenti was lost; two-line cases like "subXVII" and "maPrincipia" were kraken fragments, repaired correctly.

Scratch evidence (crops, logs, scripts) is in `/private/tmp/claude-501/-Users-johnboyer-Developer-aristotle-reader/7651045c-d82a-4913-b41f-600727ddb95d/scratchpad/audit/` and will not survive a reboot.
