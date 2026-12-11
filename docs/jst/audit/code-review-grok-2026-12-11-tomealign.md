=== grok delegate result ===
mode:    write-capable
effort:  high
stop:    end_turn
session: 8a8ed2c2-d98f-4f1e-a188-2adf8e69922c

I'll review the alignment change from the diff and the current sources, then probe `place()` with small synthetic inputs. No ledger or line-data scripts.

The status script on disk may not match the commit I just read. I'll re-read the current sources and compare them to `860241f444`.

The commit's `place()` is what I'll probe. The working tree has moved on, so I'll load that function from `860241f444` and run the edge cases against it.

Findings are from commit `860241f444`. `place()` was loaded from that commit and called on the inputs below. The synthetic test file passes (`selftest ok`).

## Findings

1. `tome_align.py:47` — `split_at` gives up when a ligature’s two letters straddle the cut, so the whole word stays on the head line. Input: `præter vadit` against `["pra-", "eter vadit"]` (cut 3; `æ` counts as 2, so the count jumps 2→4). Returns `{0: ["præter"], 1: ["vadit"]}`. Should return `{0: ["præ-"], 1: ["ter", "vadit"]}`. Same for `cœpit` against `["co-", "epit opus"]` (cut 2): returns `{0: ["cœpit"], 1: ["opus"]}` instead of `{0: ["cœ-"], 1: ["pit", "opus"]}`, and for `æther` against `["a-", "ether est"]`.

2. `tome_align.py:34` — a punctuation-only word’s key is `""`, so it equal-matches any other punctuation-only print word and the real word between them is carried onto that line. Input: `alpha . beta gamma` against `["alpha", "beta", ".", "gamma"]`. Opcodes are equal `alpha`, insert print `beta`, equal `.` to `.`, delete `beta`. Returns `{0: ["alpha"], 2: [".", "beta"], 3: ["gamma"]}`. Should return `{0: ["alpha"], 1: ["beta"], 2: ["."], 3: ["gamma"]}`.

3. `tome_align.py:58` — a continuation with no letters is still joined, and the one-for-one replace at line 77 then copies that cut onto our word. Input: `componit EXTRA sed` against `["com-", ".", "ponit sed"]`. The join makes `com.` (cut 3, rest on the period’s line); opcodes replace `(componit, EXTRA)` with `(com, ponit)`. Returns `{0: ["com-"], 1: ["ponit"], 2: ["EXTRA", "sed"]}`. Should treat the period line like an empty line and return `{0: ["componit"], 2: ["EXTRA", "sed"]}`.

4. `tome_align.py:93` — the inserted hyphen is added even when our word already has a hyphen at the cut, so the tail keeps it. Input: `ex-professo sed` against `["ex-", "professo sed"]`. Returns `{0: ["ex-"], 1: ["-professo", "sed"]}`. Should return `{0: ["ex-"], 1: ["professo", "sed"]}`.

5. `tome_align.py:58` — a second line-end hyphen is not joined: after the first join the token still ends in `-`, but its stored line is the first line and its cut is set, so both guards fail. Input: `alphabetagamma sed` against `["alpha-", "beta-", "gamma sed"]`. The print word becomes `alphabeta` plus a separate `gamma`; a 1-for-2 replace parks the whole word on line 0. Returns `{0: ["alphabetagamma"], 2: ["sed"]}`. Should return `{0: ["alpha-"], 1: ["beta-"], 2: ["gamma", "sed"]}`.

6. `tome_align.py:58` — `endswith("-")` does not treat `¬` as a hyphen, so the word is not joined and the 1-for-2 replace leaves it on the head line. Input: `componit sed` against `["com¬", "ponit sed"]`. Returns `{0: ["componit"], 1: ["sed"]}`. Should return `{0: ["com-"], 1: ["ponit", "sed"]}`.

7. `tome_align.py:58` — `letters(h)` is 0 for a digit-only head, so the same 1-for-2 miss happens. Input: `12345 sed` against `["123-", "45 sed"]`. Returns `{0: ["12345"], 1: ["sed"]}`. Should return `{0: ["123-"], 1: ["45", "sed"]}`. A head that has a letter works: `3abc` against `["3a-", "bc sed"]` splits correctly.

8. `tome_align.py:83` — when `split_at` returns None the cut is still treated as a split, so the next unmatched word is carried to the rest line. Input: `hello EXTRA world` against `["hello-", ".", "world"]` (`split_at("hello", 5)` is None; the tail is only `.`). Returns `{0: ["hello"], 1: ["EXTRA"], 2: ["world"]}`. Should return `{0: ["hello", "EXTRA"], 2: ["world"]}`. The run anchor at line 88 uses the same test. Input: `præter one two three four five six sed` against `["pra-", "eter sed"]` (the ligature case, word wholly on line 0). Returns a run after line 1, and line 1 is `["sed"]`. Should anchor the run after line 0.

9. `line_status.py:60` — excluded pages are dropped from `keep` before `place()`, so a hyphen at the end of the previous page joins the next kept page’s first word. Input that `place()` then sees: `sed componit one two three four five six An vero` against `["sed com-", "An vero"]`. The join makes `comAn`; the replace is 8 our words against 1, so the whole block is a run, including `An`. Returns `{0: ["sed"], 1: ["vero"]}` and a run after line 0 of `componit one two three four five six An`. Should leave `An` on line 1: `{0: ["sed"], 1: ["An", "vero"]}`, with `An` not in the run.

10. `line_status.py:66` — `keep` is line-build order (column by column), and a heading that spans both columns is read upper L, upper R, then lower L, lower R. Input in that file order: `alpha beta gamma delta epsilon zeta eta theta` against `["alpha beta", "epsilon zeta", "gamma delta", "eta theta"]`. Returns `{0: ["alpha", "beta"], 2: ["gamma", "delta", "epsilon", "zeta"], 3: ["eta", "theta"]}` (line 1 empty). The same words in reading order return `{0: ["alpha", "beta"], 1: ["gamma", "delta"], 2: ["epsilon", "zeta"], 3: ["eta", "theta"]}`. Commit `0bb1695049` adds `reading_order` after this one.

11. `test_tome_align.py:37` — the empty-line check only requires `got.get(0)[-1] == "componit."` and line 2 equal to `An vero`, so it stays green if `sed` and `propositionem` are dropped from line 0. Line 41 only checks line 1, so it stays green if `dicit quod` is dropped. Lines 64–65 only require the run’s first word to be `one` and one run, so the check stays green if `two` through `seven` are missing from the run and from the lines.

## No finding

- No input word was lost or duplicated. For every probed input, each word appears once, or as two pieces `p` and `q` with `p` ending in `-` and `p[:-1] + q` equal to the word, and nothing left over. Edit state is copied onto both halves (`componit` / `ok` → `com-` and `ponit`, both `ok`).
- A normal two-line join, an empty line blocking a join, a one-for-one misread split (`con-` / `ponit` → `com-` / `ponit`), proportional replace (`W1 W2` on the first print word’s line, `W3` on the next), and the run threshold (5 pile onto the line before, 6 go apart, including a 7-vs-1 replace) all match the docstring.
- A run that starts at our first word is anchored at `-1`. `line_status.py:95` writes `after: null` for that. A run immediately after a split that did happen is anchored on the rest line (`componit` + six words + `sed` against `com-` / `ponit sed` → run after line 1). That line also holds `sed`, which follows the run; the anchor cannot name a point in the middle of the line.
- `by_idx` keys are the same indexes as `keep`. A split’s two halves use those indexes (`com-` on 0, `ponit` on 1). `has_ours` / `no_ours` follow those keys: a column with any placed word is kept, and its empty lines still get a status; a column with none goes to `-cols` and is skipped. `-runs` and `-cols` are `out.stem + "-runs" + out.suffix` via `with_name` (`OUT.jsonl` → `OUT-runs.jsonl`, `a.b.jsonl` → `a.b-runs.jsonl`).
- `dropped_cards.py:61-63`: a dict note is used as the note. With `--lines` the label is `Accept: the print reads so`; without it, `Accept: VN dropped this line`. A list still builds the `‖` note, or `VN on this line:` when `--lines` is set.
- An extra `23.` after a matched `dist.` goes to that line. That is the extra-word rule, given a print line that does not contain `23.`.
- `letters(whole)` matched the per-character sum for `æ`, `œ`, `Æ`, superscripts, and hyphens. `Æ-` / `ther` splits correctly.

## Not checked

- Tome 1 itself: `build_ledger.py`, `line_status.py`, `dropped_cards.py`, and any load of the VN JSON or line files.
- Whether kraken’s stored words actually contain `¬`, a third hyphen on one word, or a hyphen at the edge of excluded pages `p0093` and `p0265`.
- `ours_of` / `column_page.words`, and `reading_order` in `0bb1695049` (only that it is absent from `860241f444`).
- The uncommitted `edge_numbers` edit on the working tree.

Continue this thread: grok -c   (in /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn)
