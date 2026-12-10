# Corrections to Vetera Novis's Latin of the Cursus Philosophicus

A list of places where Vetera Novis (VN) does not read what Reiser printed, for VN's editor. A script rebuilds it from the rulings files, so it grows as John rules more lines.

## Files

- `vn-corrections.tsv`: one row per correction, in print order. Columns: `n`; `vn_part` and `vn_section` (where the error sits in VN's export); `vn_context` (VN's words around it, the error in `[[ ]]`); `vn_reads`; `should_read` (the print's reading in VN's own spelling: ae for æ, oe for œ); `kind` (word, punctuation, missing word, missing line, extra word); `print_location` (Reiser's page, then the scan's pdf page, column, and line counted from the top of the column's text, headings included); `basis`; `source_file`; `status`; `find` and `replace`.
- `vn-corrections.json`: the same edits as `{file, section_id, find, replace, print_location, basis, status}`. Each `find` occurs once in that section's `texts.la` when the edits are applied in order, so an editor can apply them one after another.
- `vn-emended-misprints.tsv`: the opposite case. Reiser misprinted a word and VN already has the right one (for example t2 p. 158 "com-tinua", VN "continua"). These are not corrections. They are kept as a list of the print's misprints.
- `build_ledger.py`: the script.

## Rebuild

    python3 docs/jst/corrections/build_ledger.py

It needs the scan work files (`sources/john-of-st-thomas-vetera-novis/scan/work/`: `cmp-kraken/lines.jsonl`, the hOCR in `out/`, and the word lists in `ww/`) and Diogenes' Latin form list. It prints what it read and why it skipped each difference. Then it runs a self-test and exits 1 if the test fails. The test checks that the known corrections are present, that "com-tinua" is in the misprint list, that no row comes from the three t2 pp. 25-26 placement rulings, that no row differs from VN only by VN's conventions, and that every edit applies cleanly to a copy of VN's text.

## Where the rows come from

- John's rulings (`docs/jst/rulings/`: `vn-adj-p*`, `spot-vn-wrong-*`, `probe-p*`, `vn-dropped-lines*`). A later file overrides an earlier one for the same line (`-rerule` over `-flags` over the base file). A "flag" verdict is not a ruling and is skipped. Each ruled line, with two printed lines on each side, is aligned with VN's text. Only differences on a ruled line count.
- The machine verdicts (`machine-vn-wrong-1.jsonl`): kraken, Calamari, and Opus all read the print against VN. John's spot check of 101 of them found VN wrong every time. They are marked as machine. Where John ruled the same line, his ruling is used.
- The line VN dropped at t1 pdf p. 496 R 8 has no card. HANDOFF-JST.md records it.

## Left out, and why

- VN's conventions: ae for æ, oe for œ, joined line-end hyphens, markdown stars and `#`, and its note marks against the print's superscript note numbers. Case is ignored too.
- The line builder's own slips: VN words placed on the wrong printed line, and split words whose other half the line list lost (an empty box, or a line taken for a heading). The three t2 pp. 25-26 rulings are of this kind.
- VN words just past a ruled line's edge. They may belong to a line John did not rule.
- Headings. VN keeps them as section titles and in its own order. A one-for-one change inside a heading, such as NIHILMINUS for NIHILOMINUS, is kept.
- Reiser's misprints that VN already corrects. These go to `vn-emended-misprints.tsv`, including those VN's own notes record ("the print reads X; read Y").
- t1 pdf p. 265: the scan has a leaf of Reiser p. 233 bound where p. 223 belongs. VN supplies p. 223 from Vivès and says so in a note. t1 pdf p. 93: the rotuli diagram, which VN sets out as a list.

## Status column

Empty means the row stands as it is. A `check:` note means someone should look at the page first. The notes are:

- The row rests partly on kraken's reading of a line John did not rule.
- The print's reading is in no word list, so it may be a misprint VN emended.
- Neither reading is in the word lists (names, coinages, mnemonic words).
- Opus's line differs from VN somewhere else nearby, as in a transposition.
- A VN note, italics, or paragraph break sits inside the span.
