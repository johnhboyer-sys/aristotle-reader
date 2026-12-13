# Grok review of docs/jst/review/cal_judge.py (2026-12-12)

Grok 4.6, high effort, static read of the file only (no data). Fifteen findings; each was checked against the real files before acting.

| # | Finding | Checked | Done |
|---|---|---|---|
| 1 | `sort` takes a falsy or unknown verdict as quick | 0 bad verdicts in the 3,471 rows | `sort` now refuses it |
| 2 | a repeated `n` overwrites the first | 0 repeats | refused |
| 3 | a row filed in another batch's file is taken | 0 such rows | refused |
| 4 | a crash mid-loop leaves both files truncated | — | files written to .tmp, then renamed |
| 5 | both files | none | — |
| 6 | `*` stripped from Fable's ink | 0 inks with `*` | left (VN's marker) |
| 7 | both/neither whose ink equals VN go to quick | intended: the line is still on a quick-check page | docstring |
| 8 | red bar over the glyphs when the box starts at x<40 | 34 such lines; crop 0038 looked at: the bar is clear of the ink | left |
| 9 | page image = largest pdfimages PNG | as the pilot and quick_check; crops looked at are right | left |
| 10 | tabs or newlines in a reading break the batch file | 0 | left |
| 11 | `card_lines` silent on an id missing from the line build | `line_review build --ids` then exits non-zero | left |
| 12-13 | card text row: kraken's `print` put in, and a case difference not caught | real on one card, p. 647 R 15 ("ET" for VN's "Et") | the row is now VN's `ours` whenever `strict` differs; p62 re-annotated |
| 14 | Calamari and Fable rows in different shapes | matches `line_review.card_html` (ocr pairs, alt2 words) | — |
| 15 | annotate raises on a context line | `--ids` keeps only cards in the queue | — |

After the fixes all five sorts were rerun: cards.jsonl and quick.jsonl byte-identical to before.
