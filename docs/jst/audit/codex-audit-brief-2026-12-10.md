# Codex audit brief, 2026-12-10: why do wrong correction rows keep getting through?

You are auditing a Python pipeline, findings only. Do not edit, create, or delete any file in this repository. Do not run `git` commands that change anything. Scratch files go in /tmp only.

## What the pipeline does

Repository root (run everything from here): `/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn`

The pipeline builds a list of corrections to a digital Latin text ("VN", Vetera Novis) of John of St. Thomas's *Cursus Philosophicus*, checked against scans of the 1930s Reiser print edition. Each correction row says "VN reads X; the print reads Y" at a page, column, and line.

1. `docs/jst/compare/compare_vn_ocr.py` places VN's words on printed lines (OCR line boxes from Tesseract, readings from kraken) and writes `sources/john-of-st-thomas-vetera-novis/scan/work/cmp-kraken/lines.jsonl` (101 MB, one JSON line per printed line: `id`, `ocr` [[word, box]], `vn` [[word, box-or-null]]). Do not load all of it at once in a long script. Use `grep` on the id.
2. Lines where VN and the readers differ become cards on review pages (`docs/jst/review/line_review.py build`). John taps accept (row 1's reading is the print), VN (VN is right), or flag (can't tell). His taps are in `docs/jst/rulings/vn-adj-p*.json` (`{id: {verdict, detail, base}}`; `detail` is the reading he accepted, `base` is VN's words as the card showed them).
3. `docs/jst/review/prune_queue.py` takes cards off a page before John sees it (footnote, heading, same, ledger, split).
4. `docs/jst/corrections/build_ledger.py` (1,789 lines) turns John's rulings plus machine verdicts (`docs/jst/rulings/machine-vn-wrong-*.jsonl`) into rows by comparing the whole printed text (John's reading where ruled, kraken's elsewhere) against VN's text, and writes `docs/jst/corrections/vn-corrections.tsv` / `.json` (2,243 rows), `row-gate.tsv` (rows it thinks need a look), and runs a self-test. `docs/jst/corrections/hand-fixes.tsv` holds hand drops and adds for rows no rule gets right.
5. Other new code from this week: `docs/jst/sweeps/read_unread.py`, `docs/jst/sweeps/unread_adjudicate.py`, `docs/jst/review/unread_cards.py`, `docs/jst/review/tall_crops.py`.

Read `HANDOFF-JST.md` sections "## 12-10: speed-up", "## 12-10 afternoon: the rebuild", and the Page 4 / Page 5 bullets for context. Earlier audits: `docs/jst/audit/rulings-audit-2026-12-09.md`, `docs/jst/audit/code-review-grok-2026-12-09.md`, `docs/jst/audit/code-review-grok-2026-12-10-unread.md`. Don't re-report what those already fixed.

## Already known (found today; don't spend time re-finding these, but do find their siblings)

- A. `t3 pdf p. 127 R`: Tesseract read "Mag." as "Mag-" at a line end; `print_units` joined it to the next line's "Bañez" and made the row `Mag. Bañez -> MagBañez`.
- B. `t3 pdf p. 262 L`: John accepted a misread "riru" (ink "riri"); the row `reperiri -> reperiru` got status "check: print reading may be a misprint VN emended", and `row_gate` skips any row whose status contains "misprint", so the gate never listed it.
- C. `t3 pdf p. 320 L 13`: the print line is the section label "ARTICULUS II."; VN keeps that label as section metadata and the line build placed VN's heading words "**QUOMODO INTELLECTUS" on it; the row `QUOMODO -> ARTICULUS` came out.
- D. Cards whose only difference is VN's words placed one line off at the line's edges (a whole word, not a half-word) survive `prune_queue.py` and confuse John (t3 pdf p. 217 L 32 "quod", p. 117 L 48 "generativa. DE", p. 158 L 14/16 where one Tesseract box spans two printed lines).
- E. Page 4: two rows at t2 pdf p. 545 L 44-45 left VN's period, paragraph break, and comma; replaced with a hand fix.
- F. Page 4: rows put the print's small capitals in place of VN's lower case. This is intended now (John: follow the ink).

## What to do

1. Audit the 2,243 rows in `docs/jst/corrections/vn-corrections.tsv` for wrong rows of the kinds above and any others. Look at least at: John-ruled rows (basis starts "John"), rows whose `should_read` contains a word in no Latin word list, joins of two words, heading/label words (ARTICULUS, QUAESTIO, DISPUTATIO, LIBER, CAPUT, SUMMA, roman numerals), rows that delete or insert more than one word, rows whose status starts "check:" (95 or so: is anyone ever shown them?), and rows on lines whose VN words sit one line off. For each suspect row give the row number, the line id, VN / print text, and why you think it's wrong. You cannot see the page images; say "needs the ink" where only the image can settle it.
2. Find the code paths that make each class of wrong row, and the gates (`row_gate`, the self-test, `prune_queue`, the `check:` statuses) that let them through. Name the function and line numbers.
3. Look for any gate that compares a thing to itself, skips silently, or reports clean when it examined nothing.
4. Check that `hand-fixes.tsv` entries still do what their `why` says, and that none is masking a rule bug that will recur on pages 6-23.

You may run read-only Python (`python3 -I`) that imports these modules from /tmp scripts and inspects data. Do NOT run `build_ledger.py`, `prune_queue.py --write`, `line_review.py`, or anything that writes into the repository.

## Return

A markdown report, findings ranked most harmful first. Each finding:
- **What**: the defect in one sentence.
- **Where**: file:line, function.
- **Evidence**: rows/ids and the data you saw (quote it).
- **Failure scenario**: concrete input -> wrong row or wrong card.
- **Count**: how many current rows/cards it affects (or "unknown, needs X").
- **Fix**: a suggestion (it's not a patch; I'll implement and test).

Then a separate list: suspect rows that need the page image, one per line (row n, id, VN -> print, reason).
End with what you did NOT check.
