=== grok delegate result ===
mode:    write-capable
effort:  high
stop:    end_turn
session: 1f80344f-4fe8-4fd5-8216-79b79954611d

The review is a static read of the rule, its call site, and the new tests. I'll inspect the surrounding functions those depend on so each finding names a line, an input, and an effect.

**1. Misclassification**

A running head is kept when the top band has no digits-only word and the median height of the words that match the capital pattern is at least 0.019 of the page width.

```213:223:docs/jst/compare/compare_vn_ocr.py
    words = [wd for ln in every if ln["bbox"][1] < top + lh for wd in ln["words"]]
    caps = sorted(b[3] - b[1] for t, b in words if re.fullmatch(r"[A-IK-PR-Z]+\.?", t))
    opening = (caps and caps[(len(caps) - 1) // 2] + caps[len(caps) // 2] >= 2 * 0.019 * w
               and not any(re.fullmatch(r"\W*\d+\W*", t) for t, _ in words))
    ...
            if opening or ln["bbox"][1] >= top + lh:
                heads[side].append((k, ln))
```

- Width 1000, top-band word `LOGICA` at 20px, no digits-only word. Median 20 ≥ 19, so `opening` is true and the line is stored at k=0 as a heading. The same input with `12` on the line keeps `opening` false, and the line is counted in `running`, at 40px as well.
- A missing page number on a small head stays dropped. `INDEX` at 15px, no digit word: median 15, `opening` false, counted in `running`.
- A page number read as letters is the same gate. `XII` matches the capital pattern and fails the digit pattern. At 15px it is dropped. At 20px it is kept as a heading. The measured front-matter romans (≤ 17.7 per mille) stay on the drop side of this comparison.
- A capital body line in the top band takes the same path. `ERGO` at 25px with no digit word is kept as `+h0`. `ERGO` at 15px is counted in `running`.

The reverse also happens.

- Line 214. The capital pattern is ASCII `A–Z` except `J` and `Q`, plus one optional final period. `Æ`, `Œ`, and any lowercase letter fail it. Width 1000, sole top-band word `PRÆFATIO` at 40px, no digit word: `caps` is empty, `opening` is false, the line is counted in `running`. `PRAEFATIO` at 40px is kept. `APPENDiX` at 40px is a head line (`is_head` is 7/8 uppercase) and is dropped the same way, because that word never enters `caps`.
- A digits-only word anywhere in the band blocks `opening`, and gutter numbers are still on the line here (`strip_gutter_numbers` runs at line 331). Width 1000, top-band words `APPENDIX` at 40px and `5` at 18px: `5` matches `\W*\d+\W*`, `opening` is false, `APPENDIX` is dropped. The known `7` on t1 pdf p. 17 is this same test.

**2. Width argument**

`ocr_tokens` passes it correctly: line 305 calls `page_heads(cols, h, rec["w"])`. `ocr_reiser.py` stores `w` from the full page image (`img.size`), and the column hOCR boxes are in that same pixel scale. Image-less rows are skipped at line 300, before the lookup.

One call site still has the old arity. `docs/jst/process/figures_linecheck.py` line 133, `heading_figure()` (t1 page 88):

```133:133:docs/jst/process/figures_linecheck.py
    heads, bodies, running, lh = C.page_heads(cols, h)
```

Effect: `TypeError`, missing `w`. The split record for that page has `w`; the function already reads it for `h` and the gutter.

No empty-list median and no division. An empty page returns at lines 208–209. An empty `caps` list makes `opening` false before the index is used. `lh` is taken only after that empty-page return, so `hs` has an entry.

**3. The new tests**

`f8_opening_page_keeps_its_top_line` (line 762) does test the rule. Width 1000, `APP`/`ENDIX` at 40px, median line height 30, so those lines sit inside `top + lh`. Removing `opening or`, or flipping `>=` to `<`, drops them, and the `L-00+h0` assert fails.

`f8_running_head_without_its_number_still_goes` (line 774) stays green if `opening or` is removed. `INDEX`/`THOMISTICUS` are 15px at y=40, the other lines are 30px, so the median line height is 30 and both lines are already inside the old drop band. Flipping `>=` to `<` makes `opening` true (15 < 19) and that assert fails.

Neither new page contains a digit word. Deleting `and not any(...)` leaves both asserts green. The older `title()` case covers that conjunct: its running head is 30px (`ln`, line 604) and contains `12` and `13`, so without the digit test `opening` is true and `head_lines == 2` fails.

**4. Existing ids and line numbers**

`k += 1` runs on both branches (line 226), so a line that was already a heading keeps its `+hN`. Body lines are the same list as before: the `while` predicate is unchanged.

Two cases change an existing heading:

- The seam join keeps L and deletes R (`heading_lines`, line 288). A half that used to be dropped on L can now be kept and absorb an R heading that was already kept. Input: width 1000, median line height 30, top at y=40. L word `APP`, box `(400, 40, 500, 90)`. R word `ENDIX`, box `(0, 70, 80, 100)`. No digit word, so `opening` is true. The boxes overlap by 20px against a 15px minimum, and the gutter gap is 0, so they join. Before this change R’s line is `R-00+h0`. After it, that id is gone and the text is on a new `L-00+h0` (`APPENDIX`). An L heading already at k=1 keeps `+h1` and its line number.
- Line numbers of existing headings stay put while the column’s `before` list has 9 or fewer entries, because a new top line increases both `len(b)` and `n` by one (`with_extra`, lines 180–181). A 10th entry switches the divisor from 10 to 100. Input: width 1000, height 1200, top line `APPENDIX` at y=40 and 40px (kept), then nine capital lines at y=80, 98, …, 224 (all under `0.2 * h`, all already headings, k=1…9). `+h1`’s line number goes from −0.9 to −0.09.

Continue this thread: grok -c   (in /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn)
