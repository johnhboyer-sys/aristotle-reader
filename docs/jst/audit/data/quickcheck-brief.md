# Review brief: docs/jst/review/quick_check.py (static read; findings only)

Do NOT edit any file. Do NOT load data under sources/. You may run only `python3 -I docs/jst/review/quick_check.py --selftest` (it may need Pillow; if it cannot import, read instead).

## What it does
A small HTTP server and page builder for an editor (John) checking printed lines against our Latin text. Each row: a crop of the printed line and our text under it; a break row also shows the line before or after. John taps a row to mark it wrong (tap again to clear); "Checked this page" records that he looked at every row, so rows not marked wrong count as right. Every tap saves at once to `docs/jst/rulings/quick-check-pNN.json` (`{"page","rows","wrong","checked_at","history"}`). These files must never be read by the ledger (`docs/jst/corrections/build_ledger.py` RULING_GLOBS) and never change the text; lines marked wrong get full cards later.

## What matters
1. A row must never count as checked-right unless John pressed "Checked this page" after it was on the page. Find any path where `checked_at` is set without a press, survives a change to the page's rows (a rebuilt queue with different rows), or where a mark is lost (concurrent taps, a failed save the page does not show, a reload showing stale state, a phone that sleeps mid-save).
2. Atomic, locked writes; nothing written outside the rulings path given; refusal of a ledger-glob filename.
3. A tap on one row marking a different row (index/id mixups, duplicate ids, break partner rows).
4. Anything that lets an id not on the page into `wrong` or `rows`.
5. HTML injection from the text shown (our text may contain < > & and quotes).
No style comments.

## Output
Numbered findings, each: severity (defect / risk / nit), the line(s), a concrete sequence of requests or inputs that shows it, and a fix. If none, say so and what you checked.
