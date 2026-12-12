=== grok delegate result ===
mode:    write-capable
effort:  high
stop:    end_turn
session: 101f0c11-275f-41bf-b118-4d80d0d30a54

I'll review the move and the waiting-row gate from the diff and the functions it touches, and report findings only.

The ledger’s own find/replace applies this one move once, and a second pass through `ours_of` stops if the source text is already gone. Several guards do not actually pin that, and one supported paste case deletes the span.

## 1. Applied twice, or not at all

**Two moves that share a section: the first cut is dropped, the span stays and is also pasted.** `ours_of` checks each move against the original text, then replaces that section’s piece list instead of composing it.

```150:151:docs/jst/review/tome_align.py
        pieces[src] = [(src, 0, o0), (src, o1, n)]
        pieces[dst] = [(dst, 0, at), (src, o0, o1), (dst, at, len(vn.sections[dst]["text"]))]
```

Concrete input: move A cuts section 1 at `[10, 40)` onto section 2, move B cuts section 1 at `[80, 100)` onto section 3. Both head checks pass. The second assignment leaves `[10, 40)` inside section 1 and also splices it into section 2. `moves.tsv` has one row, so this does not fire on the current file. The function is written for a list.

**A stale `ledger-moves.json` whose first 60 characters still match moves the wrong slice, and nothing stops.** `ours_of` only checks `span.startswith(head)` (`tome_align.py` 141–142) and whether that slice’s `strip()` is already in the destination (143–144). It does not check the end. Input: `o0` still points at `\n\n## SUMMA…`, but a character was inserted after the first 60, so the stored `o1` now falls before the paragraph end. The tail stays in section 11000 and is missing from 11012. The reverse, a deletion inside the span, makes `o1` swallow the next paragraph. `resolve_move` checks the paragraph end at build time (`build_ledger.py` 535–536); `ours_of` does not repeat it.

**Destination already holding the corrected span is not seen as “already moved”.** The check compares the uncorrected slice. Input: section 11000 still has the original span (so `head` matches), section 11012 already has that span with an in-span edit applied (the paste row’s text). `span.strip() in dst` is false. `ours_of` splices the span again and `corrected()` reapplies the edit. A full cut-and-paste on the files does stop, because the source no longer starts with `head`.

The designed split does not double-apply: `ledger-edits.json` omits move rows (`build_ledger.py` 2317), and `line_status.py` splices once via `ours_of`. Applying `vn-corrections.json` in row order cuts, then pastes the corrected span, once.

## 2. Rows inside the span, and the edges

In-span edits are applied on the source before the cut, and the paste inserts that corrected slice (`build_ledger.py` 1530–1545). They are not left at the old offsets and not applied again. Paragraph breaks are kept: the cut takes the leading `\n\n`, and a paste at a following `\n\n` leaves one break on each side of the span.

**An edit that begins at the paste point, or crosses it, deletes the span and does not paste it.** `check_move_edges` only rejects a zero-width insertion at `at`:

```552:553:docs/jst/corrections/build_ledger.py
            if sid == mv["src"] and (e0 < a < e1 or e0 < b < e1 or e0 == a or e1 == b) \
                    or sid == mv["dst"] and e0 == e1 == mv["at"]:
```

Input: paste point `at = 6` in `"Ee ff.\n\nGg hh."`, and an edit `(dst, 6, 9, "ZZ")` or `(dst, 4, 8, "XX")`. The edge check passes. `find_replace` then treats the paste as overlapping (`1546–1548`) and `continue`s with `find` still `""`, after the cut row has already stored a deletion (`1539–1541`). The self-test then fails on “no find string”, but the ledger files are written before that (`2300`, then `2366`). This needs text after `at`. It does not arise when `at` is the end of the section, which is the Categories paste if `quae ex dictis manet probata.` really ends section 11012.

**`column_page` and `column_runs` show the span on the wrong side of the anchor.** Both call `map_lines`, which now runs `place_moves`. On t1 pdf p. 564 R the anchor is line 9 and the target lines start at line 10. `align_column` / `column_runs` walk tokens in index order, so section 11000’s span is emitted before section 11012’s last words (`column_page.py` 93–117, `column_runs.py` 42–65). The print has the opposite order. `align_column` also steps one word back from the first token (`column_page.py` 106–107), so the word before the cut, still on its old line, is repeated on that column. `line_status.py` uses `ours_of` and does not do this. That matches the measured line check.

**Span tokens already sitting on a target line are kept there and appended again** (`build_ledger.py` 603–629). `compare_tome` records a token’s line with `setdefault` (`1013`), so the opcodes line loses and the map_lines line wins. A second cluster that also holds the token can build another row; `L.overlaps` drops it only when the spans overlap.

## 3. Stops that do not fail when the guard is removed

**`resolve_move`’s “target already holds the text” check is unreachable, and the self-test stays green if it is deleted.** The stripped span starts with `cut_from`, so the earlier stop already fired:

```523:524:docs/jst/corrections/build_ledger.py
    if any(sid == dst for sid, _ in cf):
        stop(f"the target section {dst} already holds {m['cut_from']!r}")
```

```539:540:docs/jst/corrections/build_ledger.py
    if t[o0:o1].strip() in d:
        stop(f"the target section {dst} already holds the text")
```

The test at `2037` builds a destination that contains `## HEAD`. Deleting either stop leaves the other one raising `SystemExit`.

**The source-text check in `ours_of` is not what test 32d pins.** `gone`’s section 1 is `"Aa bb."`, so the slice at `o0` is `""`. `"".startswith(head)` fails (`tome_align.py` 141–142). Deleting that check still stops, because `"" in dst` is true (`143–144`). A non-empty slice that does not start with `head` is the case the head check is for, and no test builds it. Test 32c does pin the “already in the destination” check.

**Crossing the cut’s end is untested.** In `check_move_edges` (`552`), the self-test’s “ending at its end” case is `(1, o0+4, o1)`, caught by `e1 == b`. An edit `(1, o1-1, o1+1)` is caught only by `e0 < b < e1`. Removing that disjunct leaves every `assert stops(...)` at `2039–2045` green. The same hole is in `ours_of` (`146`): test 32 crosses `o0` only.

**`check_ruled_targets` passes for any non-empty `toks`.** The stop is `ln.get("move") and not ln["toks"]` (`560`). The passing test uses `"toks": [5]` (`2047–2048`), not a token from the span. A ruled target line that kept an ordinary line-build token never trips it, including when the move placed no span word there. The log line `ruled target lines with none: 0` (`2349`) is a fixed string.

The other `resolve_move` stops (cut or paste off a paragraph edge) and the tested edge cases (`e0 < a < e1`, `e0 == a`, `e1 == b`, insertion at `at`) do fail when that condition is removed.

## 4. `needs`

A flag or reject alone does not unlock a row. `main` stores only `verdict == "accept"` (`2186–2188`), and `hand_fixes` checks key membership (`1602`). The self-test pins the wait: an empty `ruled` dict makes no row (`2054–2056`); a dict with those ids makes one per `needs` row (`2057–2059`).

**An accept can be removed before the gate.** `apply_hang` drops a column’s last line when the line-end hyphen does not begin VN’s word (`2207–2209`, `339–341`). Excluded pages are deleted next (`2223–2227`). `hand_fixes` then runs on what remains (`2273`). Input: John accepts `t1-p0717-L-45`, that line is the column’s last, and `hang_split` returns `sure=False`. The id is gone from `ruled`, the add is counted as waiting, and no row is made. Neither needs line is on an excluded page (`p0093`, `p0265`). `t1-p0713-L-14` is not a column foot; `L-45` can be.

Rows without `needs` are unchanged. The new leading-space branch (`1635–1636`) runs for every add with an empty `should_read`, not only `needs` rows. The one older deletion is `e contra,` (`hand-fixes.tsv` line 28). Its match is `sicut e contra, in Theologia`, so the text has a space after the comma and the old branch (`1633–1634`) still takes it.

## 5. Elsewhere

No other ledger rows change shape. `place_moves` only rewrites lines that held span tokens, and the target lines. The `needs` column is empty on older hand-fix rows, and the phrase check for an `add` still runs before the wait (`1607–1613`).

The behavior outside the two new rows is the callers of `map_lines`: `column_page.py` `189` and `column_runs.py` `35` now relocate this span, then read it in token order, as in section 2. `row_gate` only adds a listing line per move row (`1961–1964`); it still removes nothing.

Continue this thread: grok -c   (in /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn)
