=== grok delegate result ===
mode:    write-capable
effort:  high
stop:    end_turn
session: 422b0ac2-2b54-4b96-a6c2-37ca62e1714c

I'll read the second review and the current code for the four fixes, then report only what still fails.

The second review named four holes. I’ll read the functions that were changed and the tests that pin them.

The paste-point check, the anchor check, and the edge-mark filter close the three cases from the second review. `32h3` is right to pass: `at` still sits on the anchor and on `\n\n`, so the added paragraph is the third piece. `held_runs` does not close the "already at the destination, corrected" case.

## 1. Fewer than eight words always scores 0

`docs/jst/review/tome_align.py` lines 138–140 and 173. `range(len(sw) - 8 + 1)` is empty when the span has fewer than eight words, so `held_runs` returns 0. Head and tail are the whole span when it is under 60 characters, and both are case-sensitive, so a case change defeats them too.

Input: source `"Aa bb.\n\nOne two three four five six seven."`, cut from the paragraph break, destination `"Ff gg.\n\nOne two three four five SIX seven."`, `at` 6, anchor `"Ff gg."`. The anchor matches and `d[6:8]` is `\n\n`. Head and tail are the 36-character span; `"One two three four five six seven."` is not in the destination. No 8-word run exists. `pieces_of` splices the original span in beside the copy. Our text has the paragraph twice.

The same happens for any real word change, not only case. An 8-word span has one run, so one substituted word also scores 0 and gets through the same way.

## 2. Two substitutions inside the 60-character ends score under half

`docs/jst/review/tome_align.py` lines 138–140 and 173. One changed word knocks out at most eight overlapping runs. Two changes, one in the first 60 characters and one in the last 60, can knock out every run but one while both stored strings miss.

Input: span `"\n\n" + " ".join(f"Verbum{i:02d}" for i in range(20))` (181 characters, 20 words, 13 runs). Destination is `"Ff gg."` plus that span with `Verbum05` and `Verbum14` replaced by different words. `Verbum05` starts at character 47, inside the head. `Verbum14` starts at 128; the tail starts at 121. Head and tail are not in the destination. The two changes kill runs 0–5 and 7–12; only run 6 survives. Share is 1/13. The source still matches head and tail, so `pieces_of` splices the original 20 words into a section that already has 18 of them in order.

`32e3` stays green because `Verbum01` and `Verbum18` are case-only. `casefold` makes every run match, and even as real word changes those two positions would leave 9 of 14 runs (still at least half). It does not pin a change sitting further into each 60-character end.

## 3. One shared run stops a nine-word move

`docs/jst/review/tome_align.py` line 173. Half of the runs is one run when the span has eight or nine words. The "half, not one" rule holds only for a longer span.

Input: span `"\n\nalpha bravo charlie delta echo foxtrot golf hotel india"` (nine words, two runs, under 60 characters, so head and tail are the whole span). Destination `"Ff gg.\n\nalpha bravo charlie delta echo foxtrot golf hotel tomorrow."` The exact head and tail are absent. The first run is present, the second is not. Share is 1/2. `pieces_of` stops a move that has not been made.

Continue this thread: grok -c   (in /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn)
