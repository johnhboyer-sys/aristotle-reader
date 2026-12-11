=== grok delegate result ===
mode:    write-capable
effort:  high
stop:    end_turn
session: 1d3edccc-6ea3-44ef-96d1-184ebde81965

I'll review the round-trip diff and the four source files it touches, looking only at the code for offset, alignment, and regap bugs.

The diff is in. Next I’ll read the helpers those functions call — `key`, `punct`, `print_units`, `lev` — so the offset and match logic can be checked against what they actually return.

The helpers are in place. I’ll run the round-trip and alignment logic on small inputs to confirm the offset and match failures before writing them up.

## Findings

1. **A deletion, or any edit whose following word merely occurs somewhere in the excerpt, passes without the neighbors being checked.** `round_trip` / `find`, `docs/jst/corrections/build_ledger.py:1596` and `:1612`. For a two-word window (word before, word after), `off=1` is tried at every print position, and its full segment is one word. That word is index `n - 1`, so it is left out of `pp`. `hit` is `{}`, and `all([])` is true, so the row is kept. This happens before the kraken check. Input: VN `homo est animal`, edit deletes `est ` (`o0=5`, `o1=9`, `new=""`), print `homo est animal sed animal`. Output: pass (`hit={}`), and the deleted word is still in the print. Fix: use `off=1` only at `i==0`, require every edit word and at least one real punctuation comparison, and treat an empty `pp` as no match.

2. **The same search can lock onto a later copy of the edited words and ignore the true place.** `find`, `build_ledger.py:1596` and `:1608`. `off=1` does not require the word before the edit, and the winner is whichever candidate agrees on the most punctuation. Input: window `(homo, ","), (sit, "."), (animal, "")` after `est`→`sit` in `homo, est. animal`; print `homo sit animal xxx sit. animal`. The true alignment agrees 0 times; the later `sit. animal` agrees once. Output: `hit={1: "."}`, the row passes, and the comma and period at the real spot stay. If that false hit disagrees on another gap, the widen writes the false punctuation into the edit. Fix: require the word before whenever the print has a word there, and break ties by preferring a full window over a higher punct score.

3. **The edit’s own first or last word is allowed to differ by two letters, and a short match at the end of the excerpt can drop it entirely.** `find`, `build_ledger.py:1602` and `:1604`. `near()` is applied to indexes `0` and `n - 1` even when those slots are edit words (no neighbor on that side, including the first word of a note after the note is unwrapped). `pairs[-1][0] < n - 2` only requires the match to reach index `n - 2`, so when the window has no word after the edit, the last edit word is optional. Input: section `canis latrat`, edit `canis`→`felis`, print `feris latrat` (`lev=1`). Output: pass. Second input: window `(est, ""), (felis, "")`, print `homo canis est`. Output: pass on the final `est` alone (`hit={}`), with `canis` never compared. Fix: mark which window indexes are edit words and require equality on all of them; allow a short match only when the missing slot is a neighbor, not an edit word.

4. **`regap` rebuilds the gap in an order the print did not have, and the row is then accepted with no second check.** `regap`, `build_ledger.py:1529`. Notes are always placed before closers; `*` / `_` that are neither a prefix nor a suffix are dropped; anything not in `CLOSE` (hyphen, dash) is placed after the space. Input: gap `". ^[De anima 2] "` and print punct `";"` → `"^[De anima 2]; "` (the note moves in front of the semicolon). Gap `".* "` and print `"."` → `". "` (the italic mark is gone). Gap `" "` and print `"-"` → `" -"`, so `non ens` becomes `non -ens`. A quote is rebucketed by the VN glyph after spaces have already been stripped, so gap `" «"` and print `"."` (period plus a closing quote) → `". «"` (the quote opens the next word). Fix: keep each note and mark where it stood, split the print gap on its space before classifying, and put hyphen/dash on the side of the space where the print had it.

5. **Overlapping edits are applied with stale offsets, so the window’s neighbor is not the real next word.** `window_after_edit`, `build_ledger.py:1499`. Edits are applied right to left at their original offsets. `shift` counts only an edit that ends at or before `o0`, so an edit that starts inside the current span changes the length and the current edit’s end is wrong. Input: `"aa bb cc dd ee"`, this edit `(3, 8, "BB")`, other `(6, 8, "CCCC")`. Output text `aa BBCC dd ee`, window tokens `(aa, bbcc)` instead of `aa`, `BB`, `dd`. Fix: reject overlapping others, or apply only non-overlapping edits and compute both marker indexes from the shifted start and end.

6. **A widened edit does not see a zero-width insert at its start, so both ship.** `round_trip` widen, `build_ledger.py:1628`. The test is `x[1] > lo`. An insert `(lo, lo, …)` fails it. `find_replace` also misses the clash when the insert is applied first (`o0 < x[1]` is false). Input: insert `"non "` at offset 4 in `"homo est animal"`, and widen `est`→`sit` to `(4, 9, ", sit ")`. Output: `"homo non , sit animal"`. Fix: treat `x[0] < hi and x[1] >= lo` as overlap, and the same for a zero-width `x` in `find_replace`.

7. **In `align_column`, unmatched words inherit line `-1` and vanish, and an unmatched real edge word is dropped.** `align_column`, `docs/jst/review/column_page.py:118`, `:139`, `:144`. A head join stores the print word at line `-1`. The fill loop then assigns every following unmatched VN word to `-1`, and `line_status` only walks real lines. Separately, the first and last VN words are dropped whenever they are unmatched, including when the span was not extended by a padding word. Input: ours `instrumentis`, `OMISSA`, `nova`; head `instru-` joined with `mentis` (line `-1`) and `nova` on line 0. Output: `OMISSA` is on line `-1` and is not shown; the line can score `same`. Input: ours `alpha`, `beta` and the print has only `alpha` (no following padding word). Output: `beta` is dropped. Fix: give unmatched words the next real line index, never `-1` or `len(cl)`; drop index 0 or -1 only when that slot is the padding word.

8. **The cross-line split counts `æ`/`œ` as two letters and, if the cut is longer than the word, emits an empty second half.** `letters` and the cut loop, `column_page.py:83` and `:153`. `letters()` runs `vnconv` (`æ`→`ae`); the split counts `c.isalpha()` on the display word. Input: print half `præ`, our word `præter`. Output: `præt-` on this line and `er` on the next, not `præ-` / `ter`. Input: cut 6 on `prae`. Output: `prae-` and `""`. Fix: count letters with the same function on both strings, and skip the split when the cut is 0 or greater than the word’s letter count.

9. **A row with no edit is never examined and stays in the export.** `round_trip`, `build_ledger.py:1569`. `if not e: continue` does not set `review`. The “examined no rows” stop does not fire if some other row had an edit. Input: a row with `edit` missing. Output: it is not in `held-review.tsv` and remains in `rows`. Fix: set `review` on a row with no edit, or keep it out of the export the same way.

## No finding

- **Marker index `b -= 1`** on a non-overlapping edit, including an empty replacement: after both markers are removed, `b` is the first character after the edit.
- **`shift`** for edits that end at or before `o0` and do not overlap: right-to-left application plus the sum of length deltas places the markers on `new` (checked with a longer preceding replacement, `homo`→`homines`).
- **Paragraph gaps:** a newline in the gap makes `regap` return `None` and the row is held. (`para` stays `False`, so the `"\n\n"` branch is dead; the newline return is the guard.)
- **Quote-count mismatch and gap-count mismatch** fail closed (`None`, or no widen).
- **An interior edit word** (not index `0` or `n - 1`) is exact-matched on a full `off=0` alignment. The `pp` condition does drop the fake empty punct of the last print token when the match runs off the end of the excerpt.
- **`by_sec` remove-then-append** after a widen that passed the overlap test: the old tuple is replaced by `(lo, hi, out)`. The bug is the predicate in finding 6, not the list update.
- **No check compares a value to itself.** The green-on-nothing case is the empty `hit` in finding 1.
- **A hyphen in the middle of a line is not joined** (`pw[-1][1] < li` and `cut is None`). When the letter counts agree and there is no `æ`/`œ`, the foreign half of a head/tail join is stored on line `-1` or `len(cl)` and only this column’s half is shown.

## Not checked

Did not run `build_ledger.py`, `column_page.py`, `column_runs.py`, or `line_status.py`, and did not load line data, VN JSON, or ledger output. Did not review `make_edit`, `print_units`, or `L.take`, or `find_replace` beyond the zero-width clash in finding 6. Did not review `column_runs`’s run classification or `line_status`’s heading rule except where they use `align_column`.

Continue this thread: grok -c   (in /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn)
