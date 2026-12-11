=== grok delegate result ===
mode:    write-capable
effort:  high
stop:    end_turn
session: 03e42ac1-a605-4435-8827-69da11ad3fff

I'll review commit `460e4d1cf9` from the stored diff and the two functions it changes, then probe them with synthetic inputs only.

The chain and the footnote walk are the two places a box can change class. I'll run the synthetic tests and probe those paths with typed inputs.

Both synthetic tests pass. These are wrong results on typed inputs.

1. `docs/jst/sweeps/find_unread.py:84` — a column of four lines never uses its own spacing (`len(steps) >= 4` needs five lines). Three equal gaps of 50 still take `tome_step=30`. Tesseract lines at y = 100, 150, 200, 250, height 22. An unread box at y = 50 (one spacing above the first line) and one at y = 300 (one spacing below the last) are both absent. Expected: both kept. `1.3 × 50 = 65` and `1.45 × 50 = 72.5`. The same call keeps only a box at y = 65.

   The other way: four lines at y = 100, 120, 140, 160, height 14, `tome_step=30`. Got y = 70 (30 above the first line, 1.5 column spacings), y = 80, and y = 200 (40 below the last top, two column spacings). Expected: only y = 80. The true limits are `1.3 × 20 = 26` and `1.45 × 20 = 29`.

2. `docs/jst/sweeps/find_unread.py:84` — five lines is the first length that trusts its own gaps, and two missed lines flip that median. Tops 0, 30, 90, 120, 180 give gaps `[30, 60, 30, 60]`. `steps[len//2]` on the sorted list `[30, 30, 60, 60]` is 60, so the top window is 78 and the foot limit is 87. A box at y = −40 (40 above the first line; `1.3 × 30 = 39`) and a box at y = 250 (70 below the last top, 2.33 true spacings) are both returned. Expected: neither.

3. `docs/jst/sweeps/find_unread.py:88` and `:103` — if no blla box overlaps a Tesseract line by half the smaller height, `hm` stays 0 and the small-type test is off (`:96`). Tesseract lines y = 100, 130, … height 20; blla copies shifted down 12 px (overlap 8 < 10). Six footnote boxes of height 12 at y = 340, 370, 400, 430, 460, 490 are all returned. Expected: none of them. The old bottom bound was the last line’s bottom plus two spacings, 390, so the four from y = 400 on are new. One box that does overlap turns the height test back on, and the same six are absent.

4. `docs/jst/sweeps/find_unread.py:103` — the foot gap is measured from box top to box top. A box taller than `1.45 × step` makes the next line, sitting on its bottom edge, look like a footnote gap, and the chain stops. Ten Tesseract lines, step 30. Unread boxes at y = 400 (height 20), y = 430 (height 44, bottom 474), y = 474, y = 504. Got y = 400 and y = 430. Expected: those plus 474 and 504. Height 40 and height 37 (the test’s “tall” box) still keep the following lines; 44 is the break.

5. `docs/jst/sweeps/find_unread.py:99` — `merge` runs on every surviving box, then the chain runs. A footnote the chain would reject is already fused into a box the chain keeps. Eight Tesseract lines, last top y = 310. Unread box `[100, 340, 400, 400]` (height 60; 340 − 310 = 30, so it chains). Footnote `[100, 390, 400, 410]`: 390 − 340 = 50 > 43.5, so alone it would be dropped, but the overlap is 10, which is half the smaller height, so they merge. Got one box `[100, 340, 400, 410]`. Expected: `[100, 340, 400, 400]`.

6. `docs/jst/sweeps/find_unread.py:92` and `:107` — after a long foot the chain keeps another body-height box one spacing further down. Ten Tesseract lines, step 30, last top y = 370, then unread lines at y = 400, 430, 460, 490, 520, 550, then a full-width box at y = 580. Got all seven, including 580. Expected: the six from 400 through 550. A 50 px box at the same place (`[320, 580, 370, 600]`, column width 300, cutoff `0.12 × 300 = 36`) is also returned. A 30 px box is dropped. `read_unread.py:145` drops a later read only when it matches `1)`, the signature `A S. THOMA/TROMA, Cursus`, or a mostly-capital `+t` line. A catchword is none of those. A catchword placed under short footnotes is absent: those footnotes never enter the chain (probed, y = 700).

7. `docs/jst/sweeps/find_unread.py:80` and `:92` — the column’s x-span is the Tesseract boxes. Half of an unread box must lie inside it. Four short centered lines, x = 200–280. A full-measure unread line `[80, 220, 400, 240]` overlaps that span by 80 px; half of its width is 160. Got: no box. Expected: that box. A small overhang the other way (column 100–400, box 90–420) is kept.

8. `docs/jst/corrections/build_ledger.py:270` and `:275` — a line with VN words is left out of the page’s body height when its id contains `+u`. If those are the only lines with VN words, the height list is empty and the column is skipped. Four Tesseract lines, height 26, `vn=[]`, y = 100, 130, 160, 190; one unread line `…R-03+u1`, height 26, with a VN word; three footnote lines, height 16, `vn=[]`, y = 400, 420, 440. Got: `{}`. Expected: those three footnote ids. `0.68 × 26 = 17.68`, and 16 is under that. The same footnotes are found when the other column has ordinary Tesseract lines with VN words.

9. `docs/jst/corrections/build_ledger.py:270` — the same exclusion leaves the median on whatever non-unread lines still have VN words. Two headings, height 40, with VN words; six unread lines, height 26, with VN words (excluded); four unread lines `…R-01+u7` … `+u10`, height 26, `vn=[]`, y = 400, 430, 460, 490; three footnotes, height 16, y = 560, 580, 600. Median is 40, threshold `0.68 × 40 = 27.2`. Got: the four unread body ids and the three footnotes. Expected: the three footnotes. Height 26 is body against a median of 26, which is what those six excluded lines would have produced.

10. `docs/jst/corrections/build_ledger.py:270` — the test is the substring `+u`. A `+t` id is also a blla box (`read_unread.py:65` writes `<id>+tN` for a line above the first Tesseract line) and its height still enters the median. Two lines `…R-00+t1`, `+t2`, height 10, with VN words, plus one body line height 26. Median of `[10, 10, 26]` is 10, threshold 6.8. Three footnotes of height 16. Got: `{}`. Expected: the three footnote ids. One `+t` line among eight body lines does not move the median; those footnotes are found.

11. `docs/jst/corrections/build_ledger.py:285` — a tall unread line does not stop the walk, so a short line above it is marked even though the lowest line is body height. The input of test 11c: eight body lines height 26; `t1-p0001-R-08`, height 16, y = 340, `vn=[]`; `t1-p0001-R-08+u1`, height 50, y = 362, `vn=[]`. Got: `{t1-p0001-R-08}`. Expected: `{}`. `docs/jst/corrections/test_round_trip.py:188` only asserts that `+u1` is absent, so the test passes.

12. `docs/jst/corrections/build_ledger.py:289` — `len(ids) >= 2` counts lines that have VN words, and `:291` then hangs every `+u` line whose `split("+")[0]` is one of those ids. Those anchors are not footnote ids: `:292` returns a line only when it has no VN words. Eight body lines height 26; `R-08` and `R-09`, height 16, y = 340 and 360, each with a VN word; `R-09+u1` … `+u3`, height 30, y = 400, 430, 460, `vn=[]`. Got: the three `+u` ids. Expected: `{}`. Height 30 is above `0.68 × 26`. With the short lines’ VN words removed, the same call also returns `R-08` and `R-09`.

13. `docs/jst/corrections/build_ledger.py:291` — `split("+")[0]` is the Tesseract id. On a foot that is all unread lines, the notes’ ids are `R-07+u1` … and the Tesseract id `R-07` is a body line, so a tall box in that same run is not hung. Body through `R-07`, height 26; `R-07+u1` … `+u3`, height 16, y = 340, 360, 380, `vn=[]`; `R-07+u4`, height 37, y = 410, `vn=[]`. Got: the three short ids. Expected: those three plus `R-07+u4`. The mirror case is right: three body-height unread lines above the short ones stay out of the set, and the short ones are in it.

No finding

- A normal column still drops a box whose top is more than 1.3 spacings above the first Tesseract line (y = 40 against a first line at y = 200). A box one spacing above is kept. The removed bound was only the bottom.
- A gap of exactly `1.45 × step` is kept (`<=` at line 107); a hundredth more is dropped. The module docstring says “under”.
- With the height test on, height-12 boxes under a normal foot are absent. Short footnotes also do not carry the chain across a gap: a body-height box at y = 700 under height-10 footnotes was absent.
- Five lines spaced 50 apart use that spacing and keep a line one spacing above the first and one spacing below the last. Three lines with `tome_step=30` drop a box 50 below the last top (the existing T2 case).
- A box 30 px wide on a 300 px column is dropped. `cut` splits a line that clears the gutter by more than 12 px; a line that crosses by 10 px stays on the side of its midpoint.
- A foot of only short unread lines is entirely marked. A foot of only tall unread lines stays body. Both match the height rule.
- A page with no VN words on any line returns no notes. Lines without VN words never entered the median before this commit either.
- Test 11’s set matches its fixture. Test 11b is an empty set for height-30 unread lines under body lines. Test 11d fails if those height-10 `+u` lines are put back into the median (twelve 10s and eight 26s, median 10, footnotes of height 16 no longer qualify). The selftest’s six-line foot and its 2.0-spacing gap match the stated chain rule.
- `+tN` and `+hang` do not contain the substring `+u`. Production line ids are `<tess>`, `<tess>+uN`, and `<tess>+tN`. `footnote_lines` runs before `apply_hang` appends `+hang`. On a single `+`, `split("+")[0]` and `rsplit("+", 1)[0]` agree. A line already below a rule is in the note set from `range(rule, len(col))`, tall `+u` included.

Not checked

- Any run that loads line or VN data: `find_unread` main, `read_unread` main, `build_ledger` main, `line_status.py`. The commit’s counts (397 new boxes, four grown boxes, the t3 p. 13 median move, the dropped hand-fixes rows) were not checked against the corpus.

Continue this thread: grok -c   (in /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn)
