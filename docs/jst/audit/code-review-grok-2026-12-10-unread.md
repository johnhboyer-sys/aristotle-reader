# Findings

1. **High.** `unread_adjudicate.decide_one` (join at lines 118–120, guard at 138–140, `vn-wrong` at 141–142). A trailing hyphen is glued to the next line with no space (`text[:-1] + nxt["text"]`), then `fold` lowercases the glue, and the joined-capital guard never sees it. The guard tests only `f["ocr"]`, and only when a lower letter and an upper letter are adjacent. It misses a hyphen or dash between them, and it misses a capital that exists only on the next line.

   `decide_one({"vn": "qualitatum. Confirmatur", "ocr": "qua-Confirmatur", "class": "ocr-nonword"}, {"text": "substantia qua-"}, {"text": "Confirmatur quia"})` returns `vn-wrong`. The selftest’s `"quaConfirmatur"` (no hyphen) returns `john`. Same false edit if the next line is a new sentence: `decide_one({"vn": "subiiciatur", "ocr": "subiciatur", "class": "vn-nonword"}, {"text": "de substantia sub-"}, {"text": "Iciatur quod"})` glues `subIciatur`, folds it to `subiciatur`, and returns `vn-wrong`.

   The produced record `t2-p0811-L-45+u1` is this shape. Its saved `opus_line` is `tum vel tantum de substantia sub-`, which does not contain `subiciatur`. The `vn-wrong` is true only after the unsaved next line is glued on. The jsonl does not record that line, so the ledger edit cannot be checked from the verdict.

2. **High.** `unread_adjudicate.decide_one` line 116. A footnote is detected only by `\W?\d{1,2}\)` at the start or by the exact substring `THOMA,? Cursus` (one space, case-sensitive). A superscript digit or a dagger does not match. `\d` does not match `¹` (it is not a decimal digit). Kraken’s note test (`read_unread`, `^\W?[\dIl]{1,2}\)`) does not match it either, so the line is not dropped before compare.

   `decide_one({"vn": "intrinsice,", "ocr": "intrinsece,", "class": "neither"}, {"text": "¹ intrinsece, et"}, None)` returns `vn-wrong`. The same call with `"† intrinsece, et"` returns `vn-wrong`. Both should be `note` (no body edit).

3. **High.** `unread_adjudicate.decide_one` lines 124–128 and 141–142. `split` requires the ocr fragment to be a prefix or suffix of this line’s own VN words (`fv.endswith(fo)` / `fv.startswith(fo)`). If VN put the whole word on the previous line, `f["vn"]` is empty, `fv` is `""`, and both tests fail. An `ocr-only` fragment then falls through to `vn-wrong` and is inserted.

   `decide_one({"vn": "", "ocr": "tio", "class": "ocr-only"}, {"text": "tio in omni creatura est"}, None)` returns `vn-wrong`. The ledger inserts `tio`, the tail of a word already on the line above. The produced record `t2-p0276-R-43+u2` is the same class on a line that starts with that tail: empty `vn`, `ocr-only` `ei`, opus `tio in omni creatura est aliquid ei`. `ei` itself may be a real word; the decider has no way to refuse the tail.

4. **High.** `read_unread.fit`. If the box is shorter than the median height (`y1 - y0 <= h`), `fit` returns the box and does not look at the ink. A short box that sits on the line above is read as that line. Kraken and Opus then share the neighbor, and `decide_one` can emit `vn-wrong`.

   Ink of the line above on rows 100–111 (value 30) and of this line on 112–129 (value 40), `fit(rows, [0, 100, 50, 116], 18)` returns `[0, 100, 50, 116]`. Twelve of those sixteen rows are the line above. The selftest asserts the same early return for a box that is already on the line (`[0, 112, 50, 128]`), and that assert passes if the ink is empty or is the neighbor’s. The check does not examine the rows.

5. **High.** `read_unread.fit`, the `max` over `range(lo, hi + 1)`. The top of the band may start only 2px above the box, but the previous line’s ink inside the box is still a legal band. The darkest band wins. On a short or faint line the previous line’s descenders beat the line itself, so the fitted box lands on the neighbor. Same follow-on as finding 4: both readers agree on the wrong line.

   Using the selftest’s box `[0, 96, 50, 130]` and `h = 18`: set rows 96–103 to 50 and rows 112–130 to 5. The band at 96 sums to 400; the band at 112 sums to 90. `fit` returns `[0, 96, 50, 114]`, the descenders, not `mini.` at 112. The selftest only keeps the line because it sets those descenders to 3 and the line to 8.

6. **High.** `build_ledger.still_holds`. One word list only has to be some contiguous run inside the other, and the verdict’s words some run inside the shorter list. A repeated word makes that true after the judged copy has left the line. The branch that keeps the verdict does not `continue`; the edit is applied. `prune_queue` shows a row applied as a first match (`re.sub(..., count=1)`).

   `still_holds("et", ["et", "non", "et"], ["non", "et"])` is true. The first `et` is gone. The first-match replace now changes the `et` that stayed. The selftests only cover an edge word that still sits in the shared run (`adscendunt`, `caelum`) and two real rejects.

7. **Medium.** `read_unread.fit`, the `range(lo, hi + 1)` line. If the box hangs off the image, `lo > hi` and `max` raises `ValueError`. Nothing after that box on the page is read (`main` does not catch it). Concrete: `fit([0] * 100, [0, 95, 50, 140], 18)` (top in the last `h` rows, bottom below the image) and `fit([0] * 100, [0, -20, 50, 5], 18)` (box mostly above the image). Float box coordinates raise `TypeError` on the same line even when the box is in frame: `fit([0] * 200, [0, 100.0, 50, 130.0], 18)`. The sample run fitted integer boxes, so this did not fire there.

8. **Medium.** `unread_cards.dropped`, the line `b = [r["lbox"][0], rbox[i][1], r["lbox"][2], rbox[i][3]]`. `empty` is every selected id whose VN list is empty, including a stale verdict id. Stale ids are Tesseract ids. They are not in `unread/read.jsonl`, so `rbox[i]` raises `KeyError` before any card is written. `dropped` runs before the john-card build.

   Concrete: stale id `t2-p0370-L-45` (no `+u` / `+t`), `vn` now `[]`, `opus_line` `oculis adscendunt`. Not all capitals, so it is passed to `dropped`.

9. **Medium.** `unread_cards.main` (opus load at the `opus_line` assignment) and `dropped` (`"base": opus[i]`). An empty Opus string is not all capitals (`all_caps` requires a letter), so a line with no VN words is still sent to the dropped page, and a line that has VN words still gets a card. Row 1 becomes `opus.split()`, which is `[]`.

   Concrete: `{"id": "t2-p0842-R-38+u1", "text": ""}` in an unread chunk, and that id in `adj-john.jsonl` with `vn` `[]`. The dropped card’s insert text is empty. The same empty string on a line that still has VN words clears the reader row in the john queue (`e["ocr"] = ... opus[e["id"]].split()`).

10. **Medium.** `read_unread.main`, `note = note or bool(re.search(r"Cursus Ph", p.prediction))`. This is meant for the sheet signature. It also matches a body line that names the book. Compare then skips the line (`not r.get("note")`). Those words are placed on the neighbors.

    Concrete prediction: `ut in Cursus Philosophico dicitur`. `Cursus Ph` matches. The line is stored `note: true` and never enters `--extra`.

11. **Low.** `compare_vn_ocr.with_extra`. Inside one anchor the hundredths are unique and increase downward, and `+t` is only emitted when there is no line above (`read_unread` selftest: `above is None` → `c+t1`, otherwise `+u`). A single gap therefore does not collide, and this run’s ids do not either.

    The formula still collides if a gap is ever split into `+u` on line N and `+t` on line N+1. Nine `+u` lines after index 8 are `8.1` … `8.9`. One `+t` line before index 9 is `9 - 0.1 = 8.9`. Ten `+u` lines end at `round(8 + 10/100, 2) = 8.1`, which is also the first tenth of a `+t` run of nine lines before index 9 (`9 - 9/10 = 8.1`). Two printed lines then share a `line` value. `crops` sorts that column by `float(line)` and zips “next” from that order, so a hyphen join can use the wrong line. The docstring says no two lines share a number. The `> 99` guard does not catch this.

## Checked, nothing that fails

Punctuation-only differences do not return `vn-wrong`. `adjudicate_vn` describes `fold` as letters only, so `intrinsice,` and `intrinsice.` are one word. `holds` is then true for both sides and `decide_one` returns `john`.

A dagger or a superscript digit alone does the same: `fold` drops `†` and `²`, the stems match, and the result is `john`. There is no mark-only path to `vn-wrong`. The produced record `t2-p0132-L-44+u1` (`substantialis,†` vs `substantiali²`) is `vn-wrong` because the stems differ by `s`, not because of the marks. The replacement still writes `²` over `†`. That follows the raw-string rule; it is not a separate logic bug.

The next line is not another column or page. `crops` groups by `(tome, int(page), col)` before it sorts and zips. A hyphen on a column’s last line gets `next` unset (`f["last"]` is true), so it is not glued to the next column or the next page. That misses a real continuation and sends the flag to `john` or `spill`. It does not invent a cross-column `vn-wrong`.

`line_review.build` storing `crop_box` as the ink box is consistent with what `prune_queue` and `tall_crops` read. No defect there.

`hand-fixes.tsv`: the one `drop` is now two strings, and `numero` and the leading `non` are in neither. The note says the rebuild split the row. The run applied every ledger edit, so those two strings occur as written. Nothing else shows a bad drop.

`unread_cards` and `kr`: every id that is in `lines.jsonl` and in the filtered id list is stored in `kr` before `line_review.build`. I do not find a later `kr[e["id"]]` miss for those cards. The empty-VN Tesseract id fails earlier, on `rbox` (finding 8). For an unread id that is in `rbox`, the crop’s y is the fitted band (`rbox[i][1]` / `rbox[i][3]`) with the line’s x. That height is the one `fit` stored, not blla’s tall box.

`decide`’s `if not examined: raise SystemExit` does fire when every flag lacked an Opus read. It does not check that a saved `opus_line` contains the print words. Finding 1’s `subiciatur` record is the case that would fail that check.
