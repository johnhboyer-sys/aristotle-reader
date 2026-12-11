=== grok delegate result ===
mode:    write-capable
effort:  high
stop:    end_turn
session: 8fe485ec-e237-4ee0-aadd-203e8a6f57f9

I'll review the diff against the earlier findings, reading the review first and then the changed functions only. No files will be edited and no repo scripts or data files will be run.

The earlier review and the diff are in. Next I’ll read the changed functions and the helpers they call, then try the edge cases on small inputs.

The helpers are in place. I’ll run the changed functions on small inputs I type, to check the edge cases the diff claims to fix.

The rewrite closes the original two-neighbour deletion and the tested regap cases. These still ship a wrong edit, or drop a real word.

1. **A note is cut at its first word, then `^[` is thrown away, and the row is accepted.** `round_trip`, `docs/jst/corrections/build_ledger.py:1659`, and `regap`, `build_ledger.py:1559`. The widen takes the next `UNIT`, and that unit is inside the note, so the gap regap sees is the unclosed prefix. `^` and `[` are punctuation, so `mark` drops them. This path was already wrong before the rewrite; the new `mark` still drops them. Input: text `xx homo ^[De anima 2]. animal`, edit `homo`→`vir` at `(3, 7)`, print `xx vir; animal`. regap is called as `regap(" ^[", ";")` → `"; "`. Shipped text: `xx vir; De anima 2]. animal`. Fix: choose the neighbour word outside `^[...]`, and make `regap` return `None` when `^[` is unclosed.

2. **A later full copy of the window beats the true place and the edit is rewritten from it.** `find`, `build_ledger.py:1643`. The score is `(whole window, punctuation agreements)`, so any later `off=0` match outranks the true `off=1` match at the start of the excerpt. Input: text `homo, est. animal`, edit `(6, 9, "sit")`, print `sit. animal xxx homo sit animal`. The true place has the period; the later copy does not. Output: edit `(4, 11, " sit ")`, shipped `homo sit animal`. The same score writes a period that is only on the later copy: print `homo sit animal xxx homo sit. animal` ships `homo sit. animal`. Fix: keep the earliest match that contains every index in `ew` (`off=0` before `off=1` at the same start). Use punctuation only after that place is chosen.

3. **Punctuation that sits between two spaces is deleted, the print's mark is placed at the left, and both spaces stay.** `regap`, `build_ledger.py:1558`. `place` only looks at `left` and `right`. A mark in `mid` is not a "mark", so it is dropped. The old regap kept one space and, when the note stood before the stop, left the stop after the note. Input: text `xx non - ens`, edit `non`→`non`, print `xx non, ens`. Output: shipped `xx non,  ens`. Input: text `xx homo ^[.]. animal`, edit `homo`→`vir`, print `xx vir; animal`. Output: shipped `xx vir; ^[.] animal` (the stop now stands before the note). On a whole gap, `regap(".^[n]» ", '."')` → `.»^[n] ` (the quote moves over the note; the note had stood between the period and the quote). A note that contains a word never reaches this second path: the widen cuts it first (finding 1), and a quote the fragment lacks makes `regap` return `None`. Fix: put each print mark where the VN mark in that position stood, including marks in `mid`, and leave a note that sits between two marks between them.

4. **A deletion whose window has no edit word passes while the deleted word is still in the print.** `find`, `build_ledger.py:1638`, accepted at `build_ledger.py:1648`. `ew` is empty, which is the right set, and `min(2, n)` is 1 when there is only one neighbour, so `pp` is empty and `all([])` is true. Input: text `est animal sed`, edit `(0, 4, "")`, print `est animal sed`. Output: no `review`, edit kept. The same after a note is unwrapped: delete `canis ` in `Videmus ^[1. canis latrat bene] mundum`, print `canis latrat bene`, and the row passes on `latrat` alone. A two-word deletion also passes on a later pair: delete `est ` in `homo est animal`, print `homo est animal sed homo animal`, and the row passes. Fix: if `ew` is empty and `n < 2`, return no match. If `ew` is empty, pass only when the deleted word's key occurs nowhere in the excerpt.

5. **A suffix the edit runs into takes the place of the word after, so that word is never checked.** `window_after_edit`, `build_ledger.py:1516`. `hi` stops at the glued unit, and `ew` is `{0}` on a one-word window. A glued prefix keeps the word after (`homove` + `est` when `que`→`ve`). Input: text `homoque est`, edit `(0, 4, "feli")`, print `felique sed`. Output: no `review`. `ferique est` is held, so the edit word itself is exact. Fix: when the next unit is glued, extend `hi` to the unit after that one and treat that unit as the neighbour.

6. **An unmatched real edge word is dropped when the padding stretch is only the start or the end of a note.** `align_column`, `docs/jst/review/column_page.py:108` and `:145`. `pad_first` / `pad_last` count `words()` on that stretch alone. An unclosed `^[hello` is one word there; on the full span the finished note disappears, and `ours[0]` or `ours[-1]` is the real word. A complete note (`^[hi]`) and a bare `*` produce no word, and the real word stays. Input: text `alpha ^[hello world] beta`, column tokens `world]` and `beta`, print `ZZZZ`. Output: `{}`. Input: text `alpha beta ^[hello world]`, column tokens through `^[hello`, print `alpha`. Output: `{0: ["alpha"]}` (`beta` is gone). Fix: count a padding word only when that word is still `ours[0]` or `ours[-1]` after `words()` on the full span.

7. **Test 5 stays green if the overlap check is removed.** `test_round_trip.py:71`. The stale windows are `(aa, bbcc)` and `(bbcc, dd, ee)`, which do not match `aa BB dd ee`, so `review` is set either way. The check does fire today (`review` is `round trip: overlaps another edit in its section`), and adjacent edits `aa`→`AA`, `bb`→`BB` both pass. Test 8b (`praeter` against `præ-`) also passes under the old `c.isalpha()` split, because that word has no `æ`. Fix: assert `"overlaps" in r["review"]`.

## No finding

- **`find`'s loop bounds.** `range(1 if off else len(pt))` tries `off=1` only at `i == 0`, and only when index 0 is a neighbour. `off=0` tries every print index. A token in front of the edit at the start of the excerpt fails the match and the row is held, which is the rule you stated.
- **The `pp` dict.** On a short segment the last pair is the last print token, whose punctuation `tokens()` already cleared. Dropping it matches that. A full match still compares every gap except the one after the window's last word.
- **`ew` for a deletion, a substitution at a section's start or end, a substitution inside a note after the unwrap, and a glued prefix.** The sets are `{ }` , `{0}`, `{n-1}`, `{0}` or `{1}`, and `{0}` with the following word kept. `feris latrat` is held; `felis latrat` passes.
- **Padding that is only a finished note or only `*` / `*` markup.** `pad_first` is 0 and the real unmatched word stays.
- **The overlap check on ranges that only touch.** `(0, 2)` and `(3, 5)` both pass. A zero-width insert exactly at `lo` is still outside the widen test (`x[1] > lo`); that is the case you left as finding 6.
- **The cross-line split.** A cut that lands inside `æ` (`præter` against `pæ-` / `ter`) keeps the whole word on the first line. A cut at the last letter with a trailing `.` yields `prae-` and `.`, and no empty second half. A line-end hyphen joins only the next line.
- **No test compares a value to itself.**

## Not checked

Did not run `build_ledger.py`, `test_round_trip.py`, `column_page.py`, or any `main()`, and did not load VN JSON, line data, or the ledger. Did not review `make_edit`, `find_replace` beyond the boundary insert, `print_units`, `column_runs`, or `line_status`. The calls above were `window_after_edit`, `regap`, `round_trip`, and `align_column` on inputs typed in the probe.

Continue this thread: grok -c   (in /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn)
