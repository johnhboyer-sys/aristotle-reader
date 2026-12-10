# Code review, 2026-12-09 — column-foot hang

Static read of `docs/jst/corrections/build_ledger.py` (current file) and of today's diff: `apply_hang` / `hang_split`, the `load_lines` fields, the `self_test` asserts, the block in `main`, plus `docs/jst/review/foot_hang.py`, `docs/jst/sweeps/kraken_seg_test.py`, and `docs/jst/kaggle-align/build_seg.py`. No script was run and no data file was opened.

Line numbers are the current files.

---

## Findings

### 1. A case or æ mismatch marks the line unsure, and the whole ruling and every machine verdict go — bug

`docs/jst/corrections/build_ledger.py`, `hang_split` lines 286–291, `main` lines 1269–1273.

The hyphen test is raw `startswith` / `!=`. It does not lower-case and it does not turn æ/œ into ae/oe. Everywhere else the ledger treats those as the same word (`key`, `vnconv`). John's ruling is the print form (the review text row writes æ). VN's word on the line is VN's own spelling (ae). Kraken's token can differ the same way, or by a capital.

When the test fails, `sure` is False but the hang is still returned (the new assert locks this in). `apply_hang` still moves the words, using the ruling's word count to decide the cut. `main` then:

- `ruled.pop` on that id, so every other word John ruled on the line is thrown away, not only the split word;
- drops every machine record with that id, including a verdict on a different word.

After the pop, `print_units` reads kraken's `ocr`, not the ruling that was just used to cut `vn`. If those two strings have different word counts, the words left on the line no longer match the text the comparison will use, and the suffix is not handed across, so a real hyphen in the ocr joins to the first hanging word.

Concrete input:

```python
hang_split(
    [["Sed", [1]], ["caelorum", [2]], ["in", None], ["materia", None]],
    ["Sed", "cælo-"])
```

`cælo` does not begin `caelorum`, and `caelorum` != `cælo`, so the result is `(["Sed", "caelorum"], ["", "in", "materia"], False)`. `main` drops a ruling whose other words were real corrections, and drops a machine record `{"id": "<that line>", "vn": "Sed", "print": "Set"}` on the same id.

The same call with `"Caelo-"` against `"caelorum"` is False for the same reason. The self-test only uses `"contine-"` / `"continetur"`.

### 2. One extra print word cancels a two-word hang — bug

`docs/jst/corrections/build_ledger.py`, `hang_split` lines 282–284.

`k` is raised to the print word count before the "at least two left" test. The raise does not check that the extra print word is the unboxed word it absorbs. If the raise leaves fewer than two words, the function returns the original word list, `sure=True`, and nothing moves. The trailing words stay on the line, so a ruling can still delete them. That is the bug this change is there to stop. The early return also skips the hyphen test, so a bad line-end hyphen on that same line is not added to `unsure`.

`k = max(k, min(len(pw), len(words)))` does this whenever the print has at least as many tokens as VN has words: every trailing null is absorbed and the hang never runs. VN having fewer words than the print is the same path.

Concrete input:

```python
hang_split(
    [["de", [1]], ["fine", [2]], ["TERTIA", None], ["SPECIES.", None]],
    ["de", "fine", "5"])
```

Boxed count is 2. `min(3, 4)` raises `k` to 3. One word is left, which is under 2, so the return is `(["de", "fine", "TERTIA", "SPECIES."], [], True)`. `TERTIA SPECIES.` stays on the line.

The self-test's "box missed the last word" case still has two words left after the raise (`de` + borrowed `explanaverat.` + `TERTIA` + `SPECIES.`). It does not catch a raise that leaves one.

### 3. A one-letter stem is accepted as the hyphen — risk

`docs/jst/corrections/build_ledger.py`, `hang_split` lines 286–289.

Any non-empty stem that is a prefix of `words[k - 1]` sets `sure=True` and copies the remainder onto the synthetic line's `ocr`. There is no minimum length. Combined with finding 2, `k` may point at an unboxed word that merely shares that prefix. `print_units` then joins the hyphen to that remainder and the joined word compares equal, so a real difference on the ruled line is hidden. `sure` stays True, so the ruling is kept.

Concrete input:

```python
hang_split(
    [["autem", [1]], ["aristoteles", [2]], ["in", None], ["re", None]],
    ["autem", "a-"])
```

`aristoteles` starts with `a` and is longer, so `rest` is `ristoteles` and `sure` is True. The synthetic line's print starts with `ristoteles`. Joined to `a-` that is `aristoteles`, which matches VN. If the ink's `a-` was the first half of a different word, the ledger reports agreement.

### 4. Full-width pages, including t2 p. 405, never get a hang line — risk

`docs/jst/corrections/build_ledger.py`, `apply_hang` line 249 (`not ln["_fw"]`).

`load_lines` sets `_fw` on every line taken from `fullwidth/lines-read.jsonl`. That file is the joined preface lines and the re-cut t2 p. 405 columns (`fullwidth_lines.py` `PAGES` and `REGUTTER`; `fullwidth_adjudicate.py` writes every one of them). `place_vn` still parks a delete on the previous line, same as on a normal column. `apply_hang` skips the page, so those trailing words stay where a ruling can delete them.

Concrete input: the last `F` line of t1 p. 43, or the last `L`/`R` line of t2 p. 405, with `vn` ending `[..., ["in", None], ["materia", None]]`. `_fw` is true, `last` never records the column, no `+hang` line is inserted.

`_kind == "body"` does not do extra work on `cmp-kraken/lines.jsonl`: those records have no `kind`, and `ocr_tokens` already dropped running heads and footnotes before numbering. A section heading that remains in the body is still eligible, which is what we want. Footnote lines are not in this file, so they cannot steal "last line" from the body.

### 5. The inserted line changes which rulings share a window — risk

`docs/jst/corrections/build_ledger.py`, `apply_hang` lines 260–261, `compare_tome` lines 629–638.

The synthetic line is a real list entry between the column's last line and the next column. Clusters and windows use list positions, not `line`.

Concrete input: the left column's last line is list index 100 and is ruled, and the right column's line at index 103 is ruled. Distance 3, one cluster, one window. After the insert at 101 the right-hand ruling sits at 104. Distance 4, two clusters. The old window for index 100 was `[98, 99, 100, 101, 102]`. It becomes `[98, 99, 100, +hang, old 101]`. The line that used to be two past the foot (old 102) falls outside. A difference that depended on that neighbour, or on the two rulings being aligned together, changes or disappears. Reverse-order insert is safe for the indices `apply_hang` itself walks; this is the later pass.

### 6. Prune can drop a card that is not that column's last body line — bug

`docs/jst/review/foot_hang.py`, `is_hang_card` lines 51–54, `prune` lines 89–93.

The card is treated as the column foot when `(tome, page, col, line)` equals the last body line in `cmp-kraken/lines.jsonl`. The id is not compared. Note lines use the same column key and their own 0-based index (`notes_lines.py`: id `…-L-n02` is stored as `line` 2). A short body column's last index collides with a note index. `last_lines` only reads body lines, so the note is not "last" of anything; the numbers merely match. Prune then drops the note card when the ledger split is confident and the kept words match Opus.

Concrete input: body column `t1` pdf p. 10 `L` has last line index 2 (`t1-p0010-L-02`). The notes queue has `t1-p0010-L-n02` with `"line": 2` and

```python
vn = [["Vide", [0]], ["quod", None], ["supra", None]]
ocr = [["Vide", [0]]]
```

`is_hang_card` is true. `hang_split` keeps `Vide`, hangs the other two, `sure` is True. `same_print` matches. The notes rulings file is not `vn-adj-<notes-queue>.json` (or does not exist, so `R` is `{}`). The note card is dropped.

A one-line body column (last index 0) collides with that column's first note line the same way.

### 7. Prune ignores every rulings file except one, and a one-letter stem counts as the same word — risk

`docs/jst/review/foot_hang.py`, `same_print` lines 35–37, `prune` lines 86–93.

`R` is only `docs/jst/rulings/vn-adj-{queue directory name}.json`. An accept that lives in `vn-adj-…-rerule.json`, `vn-adj-…-flags.json`, `spot-vn-wrong-*.json`, `probe-p*.json`, or `vn-dropped-lines*.json` is treated as unruled. The ledger would keep that ruling. Prune removes the card.

`same_print` is true when the last tokens have equal length and VN's last word starts with the print token minus a final `-`. One letter is enough, and `¬` is not treated as a hyphen (the ledger treats `¬` in `hang_split`). A `¬` card is kept; an `a-` card is dropped.

Concrete input: opus `["alpha", "a-"]`, keep-list `["alpha", "aristoteles"]`, card id absent from `vn-adj-{dirname}.json` but present as an accept in `spot-vn-wrong-1.json`. `same_print` is true (`aristoteles` starts with `a`). The card is dropped.

The self-test checks `mo-` / `moveat` and does not call `prune` or `is_hang_card`.

Running prune twice replaces `queue.json.bak` with the already-pruned queue, so the first backup is gone. The second run only drops cards that are still there.

### 8. Overlap treats a short box as the same line — bug

`docs/jst/sweeps/kraken_seg_test.py`, `overlap` lines 75–76.

The test is vertical overlap ≥ half the **shorter** height, and it does not look at x. A short kraken box that covers half of itself and little of the Tesseract line matches. That Tesseract line is not counted in `missed`, and the short box is not counted in `extra`. `found_foot` and `found_gap` only look at `extra`, so the match also hides a foot or a gap. A zero-height box makes the right-hand side 0, and `overlap_px >= 0` is true for every box in the column.

Concrete input: Tesseract `[0, 100, 400, 140]` (height 40), kraken `[0, 100, 20, 106]` (height 6). Overlap is 6, half the shorter height is 3, `overlap` is true. The Tesseract line is "found" by a speck.

The self-test uses two boxes of equal height (`[0, 10, 5, 30]` vs `[0, 20, 5, 40]`, and a non-overlap). It never passes a shorter box, so it stays green.

`cut` (lines 64–71) leaves a line that crosses the gutter by less than `slack` (12px) on whichever side the midpoint falls. Concrete input: gutter 400, box `[390, 10, 700, 30]`. It is not cut (`390 < 388` is false). The midpoint is on the right, so the whole box is `R`. The left-column Tesseract line at that height is `missed`, and the right-column line can match a box that is mostly the other column. The self-test cuts a line that clears the slack (`100…700`) and keeps a line that stops 10px short of the gutter (`100…390`). It does not cross by less than the slack.

### 9. The foot window counts the wrong line as found, and misses a line that sits a little lower or that overlaps the line above — bug

`docs/jst/sweeps/kraken_seg_test.py`, `compare` lines 109–119.

`found_foot` is true if any `extra` box in the column has its **top** strictly between the hang line's top + 8 and the hang line's bottom + 30. It does not check that the box sits under the hang line, or that it fails to match that line.

False find. Hang line `lbox` `[100, 900, 400, 920]`. A second kraken box of the same line, `[100, 915, 400, 935]`, overlaps the Tesseract box by 5px, which is under half of 20, so it is `extra`. Its top 915 is inside `(908, 950)`. `found_foot` increments. A footnote kraken found at y 940, which is not in `lines.jsonl` (notes are not body lines) and so is also `extra`, counts the same way: 940 < 950.

False miss. The real next line at top 951 is `951 < 920 + 30` false, so it is not found. A real next line whose box overlaps the hang line by half the shorter height is removed in the `extra` filter (lines 109–110) before this test runs, so it is not found either. Concrete input: hang line `[100, 900, 400, 940]`, kraken foot `[100, 925, 400, 955]`. Overlap 15 ≥ half of min(40, 30). Not in `extra`. `found_foot` stays 0.

`column-foot-hang.jsonl` is every last body line with two trailing nulls (`foot_hang.list`), not a line already shown to have a missing line under it. `want_foot` therefore includes columns where the thing in the 30px band is a footnote or noise.

### 10. The gap window requires the kraken box to fit inside the ink box, and a speck inside it counts as the gap — bug

`docs/jst/sweeps/kraken_seg_test.py`, `compare` lines 120–123.

`found_gap` requires `b[1] >= bx[1] - 4` and `b[3] <= bx[3] + 4`, plus any x overlap. Column is ignored (`for _, b in extra`).

False miss. Gap ink `[100, 500, 400, 520]`. Kraken line `[80, 496, 420, 530]` covers the ink but sticks out 10px below. `530 <= 524` is false. The gap is scored as not found. A line that matched some Tesseract box is not in `extra`, so it cannot count even when it is the gap line.

False find. A speck `[150, 505, 160, 515]` is inside the box and x-overlaps, and it is `extra` if it matched no Tesseract line. `found_gap` increments. A gap record with several ink rows (`rows` > 1) is one box; a single box anywhere inside that union marks the whole gap found.

Concrete cross-column find: the gap box's right edge passes the gutter and a right-column `extra` box overlaps it in x. There is no `c == column` check.

### 11. The notebook writes an empty page as success, and the file count still passes — bug

`docs/jst/kaggle-align/build_seg.py`, the script in `SEG` lines 33–40, and the notebook assert lines 77–78.

If `pdfimages` returns no PNG, the page is written as `[]` and the loop `continue`s. `n` is not increased, but the later cell does not read `n`. It counts `seg/*.json` and expects `882 + 914 + 637`. An empty file counts. A page that exists from an earlier attempt is `continue`d at line 34, including a `[]` left by this path, so a re-run of the cell does not fill it in. `blla` returning no lines writes `[]` too (`json.dumps(rows)`), and that path does increment `n`; the assert still cannot tell it from a page of real boxes.

The largest PNG is the page image (line 38, same choice in `kraken_seg_test.segment` line 54). A larger mask or soft-mask is segmented instead, the JSON is a normal list, and the count matches. The smoke cell checks t3 p. 390 only.

Concrete input: `pdfimages -f N -l N -png` exits 0 and writes no `i-*.png`. `seg/t1-0NNN.json` is `[]`. The process prints `done:` (flush is on), return code 0, `glob` count stays 2433 if every page got a file. The assert passes. `kraken_seg_test.compare` would show the hole (`kraken 0`); the notebook never runs that check.

`pdfinfo` failing is loud (`re.search(...).group` throws, `sh` checks the smoke cell). A non-zero `blla` or `pdfimages` exit fails the return-code assert. The silent hole is the empty file that still counts.

### 12. The new self-tests stay green on the inputs above — risk

`build_ledger.py` `self_test` lines 1176–1183, `foot_hang.py` `selftest` lines 57–64, `kraken_seg_test.py` `selftest` lines 79–82.

They are real equality checks, not a value compared with itself. They also never reach the broken paths:

- `hang_split` is only called with lowercase Latin, a stem of several letters, and a remainder that stays ≥ 2 after the count raise. `apply_hang` is never called. `æ`, a capital, a print list one word longer than the boxed count, and `main`'s `unsure` filter are untested. Asserts fire as `AssertionError` after the ledger has already been written, not as a `SELF-TEST FAIL` line.
- `foot_hang` checks `hang` and four `same_print` cases. It does not build a card, does not compare line numbers, and does not read a rulings file.
- `kraken_seg_test` checks one full cut, one box that does not reach the gutter, and two equal-height overlaps. It does not call `compare`, so the foot band and the gap box are untested.

---

## Checked and sound

- **Cut position in `hang_split` when the counts already agree.** Trailing `None` boxes set `k`. If at least two words remain past `max(boxed, min(len(pw), len(words)))`, those words move and the earlier ones stay. The self-test case (boxed `de`, unboxed `explanaverat.`, then `TERTIA SPECIES.`, print length 2) does that.
- **Hyphen suffix when the strings really match.** `rest` is `words[k - 1][len(stem):].lstrip("-¬")`. `apply_hang` puts that suffix on the synthetic line's `ocr` only (`rest[1:]` is the `vn`). `print_units` uses the same ruling / `SEEN` / `ocr` choice as `apply_hang` (lines 253–254 and 350–351) and drops a final `-`/`¬` before the next line's text. For `contine-` + VN `continetur` the joined print word is `continetur` and the whole VN word stays on the upper line, so `map_lines` sees it once. An empty `rest` is filtered by `if w`.
- **`+hang` ids and `line + 0.5` do not reach a ledger row.** Rows take `lines_used` only when the id is in `ruled_text` (`emit` line 811, `row_base` line 745). Machine rows use the verdict's id (`machine` lines 902–910, 1019–1020). Nothing puts `id + "+hang"` into `ruled` or into `recs`. `loc_str` (line 484) would print `line 46.5` for a line number 45.5, and a float would sort between the neighbouring integers, but no current row passes the synthetic line to `loc_str` or into `sort`. Note rows parse the id with `int`, not this line list (`notes` line 1082).
- **Insert order.** `sorted(last.values(), reverse=True)` inserts from the bottom of the list, so earlier indices stay valid. In `cmp-kraken` each column is written top to bottom (`ocr_tokens`), so the greatest `line` is that column's last record, and the synthetic line sits before the next column, not in the middle of this one.
- **Headings and notes inside `cmp-kraken/lines.jsonl`.** Running heads and footnotes are removed before line numbers exist. They do not appear later in the column with a higher index and push the hang onto the wrong line. A section heading that is still a body line can be the last line and can hang; that is a body line the file actually contains.
- **`_fw` detection itself.** After `fw[pg] = []` the key remains, so joined lines are marked `_fw` and the page's later half-lines add nothing. A page that is not in the full-width file stays `_fw` false. The gap is that those marked lines are then skipped entirely (finding 4), not that the flag is set on the wrong page.
- **Unsure cards are not pruned.** `prune` requires `sure`. A line `hang_split` does not trust stays in the queue. `same_print` also rejects a length mismatch, so the "print is longer and the extra token is not the unboxed word" case is kept.
- **`map_lines` after the split.** `main` maps only once `apply_hang` has returned. The upper line's `vn` is the kept words; the synthetic line's `vn` is the hanging words without the stem suffix. A word VN already stores with a final `-` takes the old first-half path (`map_lines` lines 308–311); `lstrip("-¬")` leaves `rest` empty so the suffix is not also copied into `ocr`.
- **`kraken_seg_test` page ids and listing.** `id[:8]` of `t2-p0319-R-21` is `t2-p0319`. `pages()` prints `p[:2]` and `int(p[4:])` (`0664`, not `p0664`). `compare` builds the same `t2-p0319` key for gaps. `segment` skips an existing JSON only after a previous write of a full `json.dumps`; a crash before `write_text` leaves no file.
- **`build_seg` failure that is not empty output.** `pdfimages` / `blla` raising, a non-zero return, or a page count other than 2433 fails the notebook cell. The two processes write `t1` vs `t2`/`t3` filenames into one directory. The smoke cell checks a real box on t3 p. 390. `MODEL` / `LINES` are stripped from the setup cell and the module assert checks that. Progress lines and `done:` pass `flush=True`, so the log redirect still sees them.
