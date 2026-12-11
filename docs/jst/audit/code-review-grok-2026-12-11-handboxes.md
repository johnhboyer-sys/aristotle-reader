=== grok delegate result ===
mode:    write-capable
effort:  high
stop:    end_turn
session: d4fc2db5-ae2f-40ad-9ef9-e5b140eb0805

I'll review `hand_records` against the id-stability invariant by reading the finder, how `read_unread` assigns ids, and the 30 hand boxes. No scripts, no edits.

The two overlaps are on tome 1, page 664, column R. `hand_records` keeps existing ids, names the same neighbours as the finder, and stops on a real `y_overlap` with a read line.

## Findings

**`docs/jst/sweeps/hand-boxes.json:25` and `:26` overlap.** Boxes `[556, 1404, 986, 1434]` and `[556, 1433, 986, 1463]` (same x). The y-intervals meet on `[1433, 1434]` (length 1), half-open `[y0, y1)` as well as closed. They should be disjoint. Tops still increase (1404 then 1433), so `ids()` would still number the 1404 box first.

**`docs/jst/sweeps/hand-boxes.json:26` and `:27` overlap.** Boxes `[556, 1433, 986, 1463]` and `[556, 1462, 986, 1492]`. The y-intervals meet on `[1462, 1463]`. They should be disjoint. `:25` does not meet `:27` (`1434 < 1462`).

`hand_records` never compares hand boxes to each other, so both pairs are returned.

## No finding

**Other boxes in `hand-boxes.json`.** All 30 have `x0 < x1` and `y0 < y1`. Within each column, tops strictly increase: page 119 R (16), 164 R (2), 664 R (9), 715 R (3). Consecutive pairs other than the two above have `y0` of the next ≥ `y1` of the previous (shared edge counts as no overlap: overlap height 0 under `y_overlap`). No non-consecutive pair overlaps.

**Anchor and side (`find_unread.py:141–145`).** `above` is the read line with the greatest top still above the hand box’s top; `below` is the least top still below it. That is the same rule as `unread_on_page` (`find_unread.py:120–122`). `ids()` (`read_unread.py:65`) then uses `+u` when `above` is set and `+t` when it is not. A box above every line in the column is `above: null`, `below` the first line, side `+t`. A box under at least one line is `+u` on that line.

**Id shift (`find_unread.py:145–149`).** `ids()` numbers by `(col, box top)` and counts on `above or below`, so `+t` and `+u` on the same line id share one counter. The guard refuses a hand box when any own record in that column with that same anchor has top ≥ the hand top, which is the case that sorts ahead of that record. A hand box with a greater top keeps every own id and is numbered after them.

Traced: own `{box:[100,115,400,128], above:"x-L-00", below:"x-L-01"}` and hand `[100,70,400,90]` (above the column). Both anchors are `x-L-00`; own top 115 ≥ 70, so the run stops. Letting it through would renumber the own line from `x-L-00+u1` to `x-L-00+u2`. The selftest foot box `[100,470,400,490]` stays `above:"x-L-09"` and does not move the own record at top 430. The selftest top box `[100,70,400,90]` is `below:"x-L-00"`, a different anchor from that own record.

**Overlap with a read line (`find_unread.py:138–140`).** The test is `y_overlap`: shared height at least half the shorter box, x ignored, same helper the finder uses. The selftest box `[100,158,400,178]` meets `x-L-02` `[100,160,400,180]` by 18px and stops. A graze under half the shorter height is kept, including a few pixels of the line above.

**Order of hand boxes.** `ids()` sorts a page by `(col, top)` before numbering, so two hand boxes on one anchor are numbered by top, not by their order in `hand-boxes.json`. The file already lists each column by increasing top.

## Could not check

Did not run the selftest or the finder, and did not read `lines.jsonl` or the page images. So I did not check whether any of the 30 boxes meets a real Tesseract line, which line it would name, or whether it would trip the id guard on the real own records. I also did not check whether the 28px gap on page 119 between `[571,1126,1030,1153]` and `[571,1181,1030,1213]`, or the short boxes `[571,1219,625,1245]` and `[571,1506,660,1534]`, are one body line each.

Continue this thread: grok -c   (in /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn)
