=== grok delegate result ===
mode:    write-capable
effort:  high
stop:    end_turn
session: e09ef4cc-1974-4a3f-839c-04cad7fc6ec2

I'll read the first review and the current code, then check each of the eight fixes against the code as it stands.

The first review’s eight points are the checklist. I’ll read the current functions and the tests that claim to pin them.

The eight fixes hold for the inputs in the first review, except one paste-point case the new check still rejects, and two holes the new guards do not close. The `accepted` snapshot in `main` is wired correctly.

1. An edit that ends on the paste point, and does not pass it, stops a build `find_replace` would finish.
2. A destination that already holds the span with both ends changed is still spliced again.
3. A stale paste offset is not checked, and nothing stored would let a later check know which paragraph it was.
4. `put_span` drops edge and nobox marks for a span token and does not put them back.

## 1. Edit ending at the paste point

`check_move_edges` and `pieces_of` use `e0 <= at <= e1`. That is right for an insertion at `at`, an edit that starts at `at`, and an edit that crosses `at`: `find_replace` then keeps the cut and skips the paste. It is wrong for an edit wholly before the seam (`e0 < at == e1`).

```553:554:docs/jst/corrections/build_ledger.py
            if sid == mv["src"] and (e0 < a < e1 or e0 < b < e1 or e0 == a or e1 == b) \
                    or sid == mv["dst"] and e0 <= mv["at"] <= e1:
```

```161:163:docs/jst/review/tome_align.py
        for e in edits:
            if (e["sid"] == src and (e["o0"] < o0 < e["o1"] or e["o0"] < o1 < e["o1"] or e["o0"] == e["o1"] in (o0, o1))
                    or e["sid"] == dst and e["o0"] <= at <= e["o1"]):
```

Input: destination `"Ee ff."`, paste point `at = 6` (end of the section, and end of the last word), edit `(dst, 4, 6, "x")`. The same shape as the self-test at `build_ledger.py` 2069 and test 32b4. `find_replace`’s clash test is `x[0] < at and at < x[1]`, or `at < x[1]` for a zero-width paste (`build_ledger.py` 1568). Here `x[1] == at`, so there is no clash. The shift includes the edit (`x[1] <= at`), and the span is inserted at the new end. `corrected` does not widen a piece on `e1 == at`. Effect: `SystemExit` at the first `check_move_edges` (`build_ledger.py` 2318), before the round trip and before any file is written. A correction of the anchor’s last word, when that word ends at the paste offset, does this. The new asserts require the stop, so a green run does not show it.

## 2. Corrected span, both ends changed

One in-span edit is caught: the other of `head` and `tail` is still in the destination (`tome_align.py` 159–160). Tests 32e and 32e2 cover that.

Input that still double-splices: span longer than 120 characters, source unchanged, destination holds that span with one change inside the first 60 characters and one inside the last 60. `span.startswith(head)` and `span.endswith(tail)` pass. `head.strip() in d` and `tail.strip() in d` both fail. `pieces_of` splices the original span into a section that already has the near-copy.

## 3. Stale paste point

`pieces_of` rechecks the cut’s head, tail, and paragraph end (`tome_align.py` 153–158). It never rechecks `at`. `ledger-moves.json` stores `at` and not the anchor phrase (`build_ledger.py` 2373–2374).

Input: `at` is 6 and the destination was `"Ff gg."`. The file is now `"Ff gg. Hh ii."`, source head and tail unchanged, and the destination does not contain them. `pieces_of` splices at offset 6, which is now the space before `"Hh"`. `"X" + "Ff gg."` splices inside `"gg."`. A later `\n\n` check would still miss an inserted paragraph that leaves `at` on a different break, because the anchor text is not in the file.

## 4. Edge and nobox marks

Duplicate `toks` are fixed: every line, including a target, loses the span tokens, then each token is appended once (`build_ledger.py` 627–634, 653–657). The test at 2080–2083 pins that.

`edge_toks` and `nobox_toks` are cleared in that same loop and never restored. `map_lines` puts a token in those lists only if it is also in `toks` (484–488), so the clear does run. `compare_tome` builds `_prot` and `_nobox` from them (1008–1009).

Input: the line build has span token `k` on a target line in `toks` and in `edge_toks` (a hyphen half). After `put_span`, `k` is on that line’s `toks` only. `protected_loss` no longer sees it, so a difference that used to be held becomes a row. This ledger did not hit that case.

## The eight, and the wiring

| # | Result |
|---|---|
| 1 | Fixed. A second move that shares a section, or a move whose source is its target, raises in `pieces_of` (148–149). |
| 2 | Fixed for a stale cut: tail, and the paragraph end after `o1`. |
| 3 | Fixed for one in-span edit. Not fixed for the input in finding 2 above. |
| 4 | Fixed for a paste edit that starts at `at`, crosses `at`, or is an insertion there. Self-test runs before any write (`build_ledger.py` 2337–2344); the only writer before that call is none. The over-broad `e1 == at` case is finding 1. |
| 5 | Fixed. The “already holds `cut_from`” stop is the one that fires when the phrase is only in the target (2059). Crossing `o1` is asserted (2063, test 32a). `check_ruled_targets` stops on empty `move_toks` (567–571). The log uses the returned counts (2403–2404). |
| 6 | Fixed for a token listed twice in `toks`. Finding 4 is the side effect. |
| 7 | Fixed. See below. |
| 8 | Fixed. `stretches` returns pieces in splice order, and `align_column` widens only inside `pa`/`pb` (`column_page.py` 99–107). |

Item 7 is correct as written. `accepted = frozenset(ruled)` is at 2241, after accepts and `EXTRA` are stored and before `apply_hang` pops column feet (2250–2252) and excluded pages are deleted (2266–2270). `hand_fixes` is called with that frozenset (2316), and the wait is `n not in accepted` (1624). A later `ruled.pop` does not change it. A flag never enters `ruled`. The self-test checks the function argument, not this call site; the call site matches the comment.

Continue this thread: grok -c   (in /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn)
