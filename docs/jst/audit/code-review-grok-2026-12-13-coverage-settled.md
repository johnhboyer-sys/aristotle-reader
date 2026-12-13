# Grok review 12-13 (coverage code): what was done

Findings in `code-review-grok-2026-12-13-coverage.md`, checked against the data.

1-3. Exclusions too broad (NOTE, SIGN, page lists). Checked all 73 lines left off: the 3 signature/colophon lines are real; the 46 on pp. 33-34 and 419-421 are the index and the Isagoge summaries (the summaries now on pages 127-128, John 12-13; the index awaits his ruling). The 22 "footnote" lines were real note text that **no page showed**: the right halves of notes set across both columns (the notes track's lines stop at the gutter). Now on pages 131-137 (`t1_gaps.py extras`).
4. p. 708 range test: `int(i[11:13])` replaced by an exact pattern (no crash on -nNN, no +u lines).
5. No-box test on lines with words: in the data only the "Lectori" preface lines (pdf pp. 43, 292, full width); they stay on the left-off list, with one machine correction on p. 43 F 3 ("diffuere" → "diffluere"), for a box first.
6. **Real and large.** `covered()` counted machine verdicts as coverage: 654 machine corrections of VN on t1 body lines (line-status reads them "same", since `ours` carries the ledger's edits), 95 machine-agreed note lines, and 8 machine note corrections reached no page. `covered()` now skips any ruling whose verdict or basis starts "machine". Pages 129-138.
7. Queue and rulings keys: checked; all top-level keys are line ids; quick-check rulings are covered by their queues. No change.
8. Ligature on note rows with no ink partner: 11 ligature words on pages 113-122, none against kraken's reading. No change.
9. `--text` with `"text": null` crashed the page: fixed. A repeated id keeps the last row: no repeats in any file built.
10. **Real.** `opus_cards.ids` read Calamari for pp. 252-882 only, so page 87's 13 cards said "Calamari differs too" with an empty row. Fixed (both files); page 87 re-annotated before any ruling (11 differ, 2 agree).
11. `cal_judge` sort crashed on "05+u1" / "n04": sorts as text now.
12. `cal_judge build` on an empty range wrote an empty items file: now refuses first.

## Second pass (`code-review-grok-2026-12-13-coverage-2.md`), checked against the data

1. Machine-agreed lines with status "same": every reader reads as VN, so the line does not differ from the print and needs no page (rule of 12-12 covers lines that differ). No change.
2. Machine rows with status "heading": none in the data (the 4 uncovered rows left are the misbound leaf p. 265 and p. 43 F 3, which has no box). No change.
3. Note-half text: real (p. 549 R 42 took another note's citation; p. 708 rows started mid-word or ran long). Now `t1_gaps.half()`: Opus from the point aligned with kraken's start, else kraken's text when digits differ, the match is weak, or the length is far off (4 rows); the tag gives kraken's and Opus's whole readings. Pages 131-137 rebuilt before any ruling.
4. Isagoge title rows: real; the tag now gives Opus's and Calamari's heading lines (-hNN ids; Opus reads "PORPHYRII¹"). Pages 127-128 rebuilt before any ruling. The two footnote ids stay out on purpose (the notes track holds the note).
5. No-box skip: no line skipped in the run. 6: docstring corrected. Calamari files share no id.
