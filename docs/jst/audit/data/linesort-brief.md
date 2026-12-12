# Review brief: docs/jst/review/line_sort.py (static read; findings only)

Do NOT edit any file. Do NOT load data under sources/ (files are 100+ MB). You may run only `python3 -I docs/jst/review/line_sort.py --selftest`.

## What it does
Project: correcting the Vetera Novis (VN) Latin text of John of St. Thomas against scans of Reiser's print. Each printed line has VN's words placed on it (`ours`) and two independent OCR readings: kraken (`print`) and Tesseract. The script sorts tome-1 lines that differ from kraken and are on no review page yet into bins:
- noise: every word where VN and kraken differ, Tesseract reads as VN (no card; VN stays);
- break: the difference is only where the line ends (no card);
- vn-suspect: kraken and Tesseract agree on a word against VN (card for the editor);
- split: neither reader agrees with VN and they disagree, or Tesseract is missing (card);
- punct-only, vn-lacks (no card).
Normalisation (æ/ae, œ/oe, u/v, i/j, case, punctuation spacing) applies before comparing. The author added rules: Tesseract's renderings of æ (ae, e, z, ze) count as one letter only when asking whether Tesseract reads as VN; split words compared whole across the line end; margin numbers on every fifth line dropped; a digit after a word VN marks † is the note number; spacing-only differences are noise unless Tesseract splits as kraken; Opus (a third reader, cold reads on some lines) agreeing with kraken sends a word to vn-suspect, and where Tesseract gives a third reading, Opus agreeing with VN makes it noise; a scrap of up to 3 letters from the other column before a word's second half is ignored.

## The one thing that matters
The editor's rule: no line where VN may be wrong may be hidden from him. So the costly defect is a line that lands in `noise`, `break`, or `punct-only` when the print may differ from VN. Find every path by which that can happen: normalisation that erases a real reading difference (e.g. u/v or i/j where the print's spelling is the reading; ae/e where Tesseract's "e" is a real e and VN's "ae" is wrong; case erasing a real word difference), the margin-number or 3-letter-scrap rules swallowing a real word, the † digit rule, word alignment that pairs the wrong words, Opus overriding, a word where kraken and VN differ but Tesseract is missing being treated as agreement, and bins assigned by "any word" vs "every word" logic.

## Output
Numbered findings, each: severity (defect = can hide a VN error / risk / nit), the line numbers, a concrete made-up line (ours, kraken, tesseract) that shows it, and a fix. No style comments. If nothing hides a VN error, say so and say what you checked.
