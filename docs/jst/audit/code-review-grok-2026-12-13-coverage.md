=== grok delegate result ===
mode:    write-capable
effort:  high
stop:    end_turn
session: 364d7724-6d55-40ba-ab93-1bcde576ddb2

I'll review the correction-page code statically: the named diff, then the three full modules, then the review-page lookup those modules feed. No scripts, no data loads, no edits.

The diff is in. Next I’ll read the three gap modules in full and the review-page lookup they depend on.

The sort loop is in view. I’ll check id parsing, `covered()`, and the review-page word lookup against the code that builds those ids and pages.

The note-line boxes are None in the writer, so the shared line box may not do what it looks like. I’ll check ruling-file shapes from the writers and a key-only look, not the scan data.

Every `differ`, `punct`, or `empty` line that is not already covered is written to exactly one of `cards`, `quick`, `left`, or `dropped`, unless the p. 708 test raises and the run writes nothing. The exclusions below send real body lines to `left`, which is not a review page. They run only when `ours` is blank, except the missing-box test, which also takes lines that have words.

1. **`docs/jst/review/t1_gaps.py:25` and `:82`.** Failing input: `ours` blank, status `differ`, kraken or Opus text `vide (1027 b 25) in textu` or `Pa I. 20` or a line that starts `1)`. `NOTE.search` is unanchored for `\b(Pa|Le|Vi) [IVXL]+\.` and `\(\d+ [ab] \d+\)`, and the leading alternative matches any line that starts with `N)` or a superscript. The line is appended to `left` as a footnote.

2. **`docs/jst/review/t1_gaps.py:26` and `:80`.** Failing input: `ours` blank, status `differ`, print `in Cursus Philosophico dicitur`. `SIGN.search` matches `Cursus Ph` anywhere, and `THOMA,` anywhere. The line is appended to `left` as a signature. The same branch sends every blank-`ours` line on pdf p. 882 to `left`, whether or not the text is the colophon.

3. **`docs/jst/review/t1_gaps.py:78-79`.** Failing input: `ours` blank, status `differ`, id `t1-p0419-L-10`, print a real sentence. Every blank-`ours` line on pdf pp. 33, 34, 419, 420, and 421 goes to `left`. `line_status.py` only emits a line when that column has some VN words, so a blank line on a column that also has body text is included and then left off.

4. **`docs/jst/review/t1_gaps.py:82`.** For `t1-p0708-R-36` and `t1-p0708-R-36+u1`, `i[11:13]` is `36`, so both are inside 36–47. A blank-`ours` line with either id goes to `left` even when the suffix is a separate unit (`+u`, `+t`, `+h`) and the text is not the `Lu:` note. Failing input that aborts the run: `ours` blank, page 708, id `t1-p0708-R-n36`, and neither kraken nor Opus matches `NOTE`. `int("n3")` raises, and the four files are written only after the loop, so none of them is written.

5. **`docs/jst/review/t1_gaps.py:86-89`.** Failing input: status `differ`, `ours` `substantia est`, id absent from `cmp-kraken/lines.jsonl`. `i not in boxed` sets the reason “no line box” and the line goes to `left`. This test is outside `if not ours.strip()`, so a line that has body words is left off.

6. **`docs/jst/review/t1_gaps.py:35-45`.** Failing input: id `t1-p0681-L-n00` (a key of `docs/jst/rulings/machine-agreed-notes-1.json`) or `t1-p0104-L-n00` (the `id` of the first row of `docs/jst/rulings/notes-vn-wrong-1.jsonl`, whose basis says it was not spot-checked). `covered()` adds every top-level key of every `docs/jst/rulings/*.json` dict, and every `id` in every `docs/jst/rulings/*.jsonl`. `machine-agreed-*.json` is written by `split_opus.py:38` and `split_notes.py:37` with verdicts `machine: …`. `split_notes.key` drops case and punctuation; `note_gaps` then compares with `strict`, which keeps both. A note that differs only in case or punctuation is in the agreed file, `note_gaps.py:59` skips it, and it is not in `cards`, `quick`, or `status`. A body line in `machine-agreed-batch-1.json` is skipped by `t1_gaps` even when kraken’s `print` still differs. The same skip hits every id in `machine-vn-wrong-*.jsonl`.

7. **`docs/jst/review/t1_gaps.py:31-34`.** Any id in `entries` of any `scan/work/john-q/*/queue.json` is covered. The glob does not ask whether that directory is a page anyone serves. `queue.pre-prune.json` is not matched. After `prune_queue.py:208-210`, removed cards sit on `pruned`, and `covered()` never reads `pruned`, so those ids are not covered by the queue. I opened the start of `probe-p200.json`, `sample-30.json`, `gt-batch-1.json`, `vn-adj-p01.json`, `vn-adj-p18-notes.json`, `vn-dropped-lines.json`, `vn-dropped-lines-p25.json`, `machine-agreed-batch-1.json`, and `machine-agreed-notes-1.json`: each top-level key is a line id (`t1-p…`, including `-nNN`). No `quick-check-p*.json` is in that directory. A quick-check rulings file would be keyed by `page`, `rows`, `sig`, `rev`, `wrong`, `checked_at`, `check_op`, `seqs`, and `history` (`quick_check.py:84-86` and `:103-107`); none of those strings is a line id, and the row ids live under `rows` and `seqs`, so `set(d)` would not mark them covered.

8. **`docs/jst/review/note_gaps.py:85` with `line_review.py:359-361` and `:39-50`.** The last-OCR-word lookup does not run. `notes_lines.py:89` and `place_vn` store every note word box as `None` (`wbox` is `None`). `card_lines` rewrites only `ocr`, so every OCR word shares `lbox` and `by_box` keeps the last OCR word under that one key. The VN lookup is `by_box.get(...) if b else ""`. `b` is `None`, so the partner is `""`. Failing input: VN word `caelum` on a note line whose ink has `caelum`. `diplomatic` then replaces `ae` with `æ` because the partner is empty (`line_review.py:48-50`). The text row shows `cælum`. The quick/cards split at `note_gaps.py:65-68` still puts each uncovered t1 note in one of those two files: missing Opus becomes `""`, which fails `strict` against a real note and becomes a card; a Calamari-only difference stays on the quick page.

9. **`docs/jst/review/quick_check.py:37` and `:172`, and `:475-479`.** No finding on an ambiguous id or an escaping hole. `n?(\d\d)` has one full match: `t1-p0147-L-32` captures `32`; `t1-p0147-L-n04` captures `04` and `'-n' in lid` is true only for that note marker on a matching id. `label` adds 1, same as a body line (`n00` displays as note line 1). `row_html` escapes `id`, `label`, and `bin` with `html.escape(..., quote=True)` before the tag span. `--text` does not drop a row: a missing id aborts at `:278-279`, and an empty string still renders the row (`part_html` shows ∅). Two adjacent faults: a repeated id keeps the last JSON object only (`:277`), so an earlier `text` is never shown; `{"id":"t1-p0100-L-00","text":null}` is stored, and `esc(None)` in `row_html` raises, so that page does not render.

10. **`docs/jst/review/opus_cards.py:24` and `:41-42`.** Failing input: `ids OUT.jsonl 6 251`. The page test uses `lo`/`hi`, but Calamari is always read from `read-cal/t1-252.jsonl`. An early-page id missing there gets `cal: ""` and `cal_agrees` false whenever `ours` does not fold to empty. `annotate` (`:62`) then writes “Calamari differs too”. The line is still emitted.

11. **`docs/jst/review/cal_judge.py:75`.** Failing input: id `t1-p0010-L-05+u1` (the line-build form in `llm_read.py`), status `same`, inside `lo`–`hi`, present in the Calamari file and the Opus read, Opus folding equal to VN and Calamari not. `int(i.split("-")[3])` is `int("05+u1")`. The sort runs before the `items.jsonl` refusal, and the run stops with no items file. The same raise hits a note id `t1-p0100-L-n04` if one is in `line-status-t1.jsonl` and passes the same filters (`int("n04")`).

12. **`docs/jst/review/cal_judge.py:113-120`, after the refusal at `:79-80`.** Failing input: `build` with a cal file and a `lo`/`hi` that select no ids. The empty `items.jsonl` is written, then `page_of(ids[0])` raises. The next build hits the refusal and will not replace that empty file. `JUDGE_DIR` (`:44`) only changes the directory; it does not change this order.

Continue this thread: grok -c   (in the same directory)
