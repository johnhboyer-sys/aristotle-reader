=== grok delegate result ===
mode:    write-capable
effort:  high
stop:    end_turn
session: 00baffc3-9ddb-4390-b0f6-1ed270c89e6c

I'll review the coverage fixes and the new Isagoge line code against the silent-drop rule, starting from the settled findings and the two commits.

The settled notes and the current review scripts are in. Next I’ll read the two commits and how verdicts and basis fields are written, so a silent drop can be checked against the actual shapes.

## 1. `machine()`

No finding. It matches every machine shape now in `docs/jst/rulings`, and it does not match a John ruling.

Checked the writers and the files. `machine()` (`t1_gaps.py:50-53`) is true when the value is a dict and `verdict` or `basis` starts with `machine`.

- JSON dicts (`machine-agreed-*.json`, from `split_opus.py:38` and `split_notes.py:37`): `verdict` is `machine: opus+vn+tesseract` or `machine: opus+tesseract (footnote)`. No `basis`. Caught on `verdict`.
- JSONL rows: every line of `machine-vn-wrong-1` through `-8` and `notes-vn-wrong-1` and `-2` has `verdict` or `basis` starting with `machine`. That includes the rows whose `verdict` does not (`machine-vn-wrong-3.jsonl` starts `VN writes e…`, `-4` starts `VN writes NIHILMINUS…`, `notes-vn-wrong-2.jsonl` starts `Phys.…`). Those are caught on `basis`.
- John JSON (`vn-adj-*`, `spot-*`, `probe-*`, `gt-*`, `sample-30*`, `vn-dropped-lines*`): no `verdict` or `basis` starts with `machine`. `line_review.py:244-245` writes `accept` or `flag` and no `basis`.
- John JSONL (`notes-vn-wrong-p18-john.jsonl`, `notes-vn-wrong-p18-hand.jsonl`): `basis` is `John, ruled against the print` and `verdict` starts `John's ruling on the footnote card` (`note_rulings.py:29` and `:128`; the hand file adds `; VN's note stops short…` after that). `machine()` is false, so those ids stay in `covered()`.

A hand-edited string that itself began with `machine` would be treated as a machine verdict. Nothing that writes a John ruling does that.

## 2. `extras()` and `lst()`

**Finding 1.** `t1_gaps.py:138-142` and `lst()` at `:79`. Failing input: a `machine-agreed-*.json` entry, for example `machine-agreed-batch-1.json` key `t1-p0047-R-31`, `verdict` `machine: opus+vn+tesseract`, fields `detail` / `base` / `as_is`, no `vn`. `extras()` reads only `docs/jst/rulings/*.jsonl` and then requires `"vn" in r`. `lst()` emits only `differ`, `punct`, and `empty`. `split_opus.py:33-38` puts the agreed id in the JSON file and leaves it out of the queue it writes. When line-status for that id is `same` (kraken matches VN) and no other queue lists it, neither function emits it. The confirmation never reaches a page. I did not open `line-status-t1.jsonl` (under `sources/`), so this is the code path, not a counted total.

Every current machine JSONL row does have `vn` (the `"vn"` count equals the line count in each of those files). The gap is the JSON agreements, not a JSONL row missing the key.

**Finding 2.** `t1_gaps.py:79` and `:142`, with the status assigned in `line_status.py:91-92`. Failing input: a machine JSONL row whose line-status `status` is `heading` (words still differ, the print is mostly capitals, and our words have no lowercase word). `extras()` requires `same`. `lst()` requires `differ`, `punct`, or `empty`. `heading_check.py` does not read these verdict files. The `vn` → `print` pair reaches no page from these scripts.

What does reach a page, so it is not a drop:

- `differ`, `punct`, and `empty`, when the id is not in `covered()`, go through `lst()`.
- A t1 `-nNN` machine row is absent from body line-status, so both functions skip it. `note_gaps.py:59-60` emits every t1 note id that `covered()` does not. Of the nine t1 rows in `notes-vn-wrong-1.jsonl`, eight are not keys of a John rulings JSON. `t1-p0216-L-n00` is a key of `vn-adj-p18-notes.json` with `verdict` `accept` and detail `1) cf. Log. 2. p. q. 12. art. 5.`, which is already the machine row’s print (`13` → `12`). John’s page has that reading.
- `machine-vn-wrong-*.jsonl` has no `-nNN` ids.
- pdf p. 265 is in the machine file (`t1-p0265-L-12`, `R-38`, `R-39`, `R-41`). `line_status.py:66-71` and `build_ledger.py:66-68` leave that misbound leaf out on purpose. I did not treat those four as a defect.
- I did not open `john-q/*/queue.json` (under `sources/`). Any id in those entries is in `covered()`, so a `differ` / `punct` / `empty` machine row on that id is in neither function because the queue is taken as its page.

## 3. Footnote right-half text

**Finding 3.** `t1_gaps.py:155-156`. The row is always appended. The text is wrong, and nothing tests the cut. The tag still quotes kraken, so both strings are on the page; a check of the page accepts the sliced text.

Failing input, extra words at the end rather than a left-column prefix. Kraken (right half) is `alpha beta` (2 words). Opus is `alpha beta gamma delta epsilon` (5). `5 > 2 + 3`, so the text becomes the last 2 Opus words, `delta epsilon`. Kraken’s `alpha beta` is discarded.

Failing input, a short left half. Kraken is 4 words. Opus is those 4 plus a 3-word left half (7 words). `7 > 4 + 3` is false, so the text is all 7 words, labeled as the right half.

The slice is empty only when both `split()` results are empty. The row is still written, with text `""`, and the quick-check page shows ∅.

## 4. `isagoge_lines.py`

**Finding 4.** `isagoge_lines.py:51-53` and `:64-67`. Failing input: kraken id `t1-p0419-L-00+h0` with the title, and the same ink under `t1-p0419-L-h00` and `t1-p0419-R-h00` in the Opus read and in `read-cal`. The regex `-[hn]\d\d$` drops every `-hNN` and `-nNN` id with no log line. `heading_check.py:445-456` is where those readers’ ids are mapped: a `+hN` line’s Opus/Calamari/ft2 ids are `…-L-hNN` and `…-R-hNN`, and Calamari never uses `+hN` (`heading_check.py:508`). The `+h` row looks up only its own id, so `op.get` and `cal.get` miss. The tag says `Opus has no line here; the text is kraken's` and `Calamari reads: (nothing)`. A disagreement on the title never reaches the page. The two hard-coded ids `t1-p0419-L-36` and `L-37` are the same kind of silent omit; the comment points them at the notes track as `t1-p0419-R-n00`.

**Finding 5.** `isagoge_lines.py:58-61`. Failing input: an id that passed the filter and is in none of `read-ft2/t1.jsonl` or `cmp-kraken/lines.jsonl` (for example a Calamari-only id on these pages). The loop prints `no box:` and continues. That id is in none of `ids.jsonl`, `text.jsonl`, `status.jsonl`, or `lines.jsonl`. The run still writes the other lines.

**Finding 6.** `isagoge_lines.py:58` against the docstring at `:8-9`. Failing input: `t1-p0419-L-00+h0` present in both `read-ft2/t1.jsonl` and `cmp-kraken/lines.jsonl`, with different `lbox` values. `ft2.get(i) or box.get(i)` takes the ft2 record whenever the id is there. The crop is ft2’s box. The docstring says a `+hN` heading takes cmp-kraken’s box.

Checked, and not a silent omit: `int(i[11:13])` runs only after `-hNN` / `-nNN` are removed, so `t1-p0419-L-n00` does not hit `int("n0")`. A `+h` id is kept; `t1-p0419-L-00+h0` gets line `-1` (`0 - 1`) and is still written. `PAGES` is both columns of 419 and 420 and only `421-L`, which matches the handoff (the block ends before the heading on 421 L). If the chosen text is `None` (`"" or None or None` when the only reader stored null), `text.split()` at `:75` raises after that id has already been written to three of the four files, and later ids are not written. That is a crash, not a quiet skip.

## 5. Sort, empty range, null text, both Calamari files

No finding that drops a line.

- `cal_judge.py:75`. The sort key is `(page, column, the fourth `-` field as text)`. `t1-p0010-L-05+u1` and `t1-p0100-L-n04` sort instead of raising. Every id that passed the filter stays in `ids`. Text order puts `05+u10` before `05+u2`. That reorders; it does not omit.
- `cal_judge.py:76-77`. An empty id list exits with `no lines in that page range: nothing written` before `items.jsonl` is opened. A range that selects nobody does not leave an empty items file.
- `quick_check.py:281-282`. `{"text": null}` and a missing `text` key both fall back to the line-status line (`g is not None` is false for `None`). The row stays, and the tag is still applied. `""` is kept and renders as ∅. The old `esc(None)` crash is gone.
- `opus_cards.py:24`. `t1.jsonl` is loaded first, `t1-252.jsonl` second, and the same id keeps the later text. The line is still emitted. It matters when one id is in both files and the texts differ: `cal`, `cal_agrees`, and the annotate note (`:41-42`, `:62`) follow `t1-252.jsonl`, and the earlier reading is discarded with no log. The comment treats the files as a partition (pp. 6–251 and 252–882). I did not open them (`sources/`), so I cannot name a shared id. On a clean partition the overwrite never runs. An id in neither file still gets `cal: ""` and the note `Calamari differs too`; the line is still written.

Continue this thread: grok -c   (in the same directory)
