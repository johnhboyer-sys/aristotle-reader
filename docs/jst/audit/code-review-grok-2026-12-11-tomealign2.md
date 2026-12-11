=== grok delegate result ===
mode:    write-capable
effort:  high
stop:    end_turn
session: f2980497-9732-4603-855d-9d045e46ea66

I'll review the alignment changes since `860241f444` for wrong outputs only, starting from the new functions, the prior review's fixes, and the tests.

The new helpers and the status comparison are in place. Next I’ll check the earlier fixes against the helpers they depend on, then probe the cases the tests don’t pin down.

The earlier review’s fixes are in the diff. I’ll run the synthetic tests and probe the new helpers on small inputs, without loading the tome.

The synthetic tests pass (`selftest ok`). The new behavior was checked by calling `place`, `edge_numbers`, `unfuse`, `glue_marks`, and `reading_order` on small inputs. Line status below is the comparison in `line_status.py` (word keys, then `glue_marks` and punctuation).

## Findings

1. `tome_align.py:68` — a second line-end hyphen never joins. After the first join the stored line is the first line and the cut is set, so both guards fail. The same one-cut record drops a third `¬` piece (`key` strips `¬`, but `componi` is not a whole word, and `endswith("-")` is false).
   - Input: `alphabetagamma sed` against `["alpha-", "beta-", "gamma sed"]`. Got `{0: ["alphabetagamma"], 2: ["sed"]}`. Expected `{0: ["alpha-"], 1: ["beta-"], 2: ["gamma", "sed"]}`.
   - Input: `componitur sed` against `["com¬", "poni¬", "tur sed"]`. Got `{0: ["componitur"], 2: ["sed"]}`. Expected `{0: ["com-"], 1: ["poni-"], 2: ["tur", "sed"]}`.
   - This is prior finding 5, still present. Two-part `com¬` / `ponit` does split, via the missed-hyphen rule.

2. `tome_align.py:71` — a hyphen still joins two of our words when the fusion is also one of our words. The guard blocks the join only when the fusion is not in the vocab. With `etiam` in the vocab (as in the tome), `et-` + `iam` joins.
   - Input: `et iam etiam sed` against `["et-", "iam etiam sed"]`. Got `{0: ["et", "iam"], 1: ["etiam", "sed"]}`. Expected `{0: ["et"], 1: ["iam", "etiam", "sed"]}`.
   - Same hole: `a b ab sed` against `["a-", "b ab sed"]`. Got `{0: ["a", "b"], 1: ["ab", "sed"]}`. Expected `{0: ["a"], 1: ["b", "ab", "sed"]}`.
   - Without `etiam` in the vocab, `et-` + `iam` correctly does not join.

3. `tome_align.py:71` — a line-end hyphen joins the next line’s first token even when that token is a number, so the real continuation is a spare print word and our word is not split. `edge_numbers` puts a restored right-column number in that first slot (`tome_align.py:181`).
   - Input: `componit sed` against `["com-", "23. ponit sed"]`. The join builds `com23.`. Got `{0: ["componit"], 1: ["sed"]}`. Expected `{0: ["com-"], 1: ["23.", "ponit", "sed"]}`.
   - Same for a bare `3`.

4. `tome_align.py:200` then `tome_align.py:71` — `unfuse` treats a final letter `o` or a real digit as a margin number. `place` then hyphen-joins that stem to the next line’s first word, so both of our words land on the first line.
   - `unfuse(["foli-o"])` is `["foli-"]`. Input: `folio est` against `["foli-o", "est"]`. Got `{0: ["folio", "est"]}`. Expected `{0: ["folio"], 1: ["est"]}` (keys of `folio` and `foli-o` already match, so both lines would be `same`).
   - `de-o` / `est` for `deo est` does the same (`deest` on line 0).
   - `unfuse(["n-1"])` is `["n-"]`. Input: `n-1 est` against `["n-1", "est"]`. Got `{0: ["n-1", "est"]}`. Expected `{0: ["n-1"], 1: ["est"]}`.

5. `tome_align.py:91` — a mark-only token is not hyphen-joined, but it is still a replace partner, so our next word is placed on the speck line. Prior finding 3 is only half fixed.
   - Input: `hello EXTRA world` against `["hello-", ".", "world"]`. Got `{0: ["hello"], 1: ["EXTRA"], 2: ["world"]}`. Expected `{0: ["hello", "EXTRA"], 2: ["world"]}`. Line 1 is then `differ` (`EXTRA` against `.`); it should be `empty`.
   - Input: `componit EXTRA sed` against `["com-", ".", "ponit sed"]`. Got `{0: ["componit"], 1: ["EXTRA"], 2: ["sed"]}`.
   - `test_tome_align.py:122` stays green for that: it requires line 0 to be only `componit`, line 2 to end with `sed`, and no inserted hyphen. It never checks which line `EXTRA` is on.

6. `tome_align.py:179` — a missing previous word is treated as a stop, because `"" in ".,)"` is true. A one-token raw line whose line-build word list is empty gets the number back, with no citation context.
   - Input: `edge_numbers("L", [], ["1."])`. Got `["1."]`. Expected `[]`.
   - Same for `["95."]`. A bare `["10"]` stays out, because it has no period.

7. `tome_align.py:179` and `tome_align.py:181` — a note mark read as `1.` is restored.
   - Input: `edge_numbers("L", ["dixit."], ["dixit.", "1."])`. Got `["dixit.", "1."]`. Expected `["dixit."]`. The comment’s example stays out only when the period is gone (`dicetur` + `1.`). With the period kept, every full stop looks like `q. 95.`. Status goes from `same` to `differ`.
   - Same for `dicetur.` + `1.`, `est.` + `2.`, and `(vide)` + `1.` (the `)` test).
   - Right column has no note check. Input: `edge_numbers("R", ["dicetur"], ["1.", "dicetur"])`. Got `["1.", "dicetur"]`. Expected `["dicetur"]`. `10.` before `Poster.` is restored the same way; bare `10` stays out.

8. `tome_align.py:179` and `tome_align.py:181` — a real citation number is left stripped.
   - Input: `edge_numbers("L", ["quaestio"], ["quaestio", "5."])`. Got `["quaestio"]`. Expected `["quaestio", "5."]`. Same for `lectio` + `2.`, `caput` + `3.`, `articulus` + `2.` (`lect` / `cap` / `art` are in `CITE`; the spelled forms are not, and they have no period).
   - Input: `edge_numbers("L", ["q;"], ["q;", "95."])`. Got `["q;"]`. Expected `["q;", "95."]` (`;` and `:` are not treated as stops).
   - Input: `edge_numbers("L", ["com-"], ["com-", "2."])`. Got `["com-"]`. Expected `["com-", "2."]` if `2.` is the gutter citation beside a line-end hyphen. A hyphen is not a stop, so the number stays stripped and the hyphen remains last.
   - Right column drops 3 or more digits. Input: `edge_numbers("R", ["q."], ["100.", "q."])`. Got `["q."]`. Expected `["100.", "q."]`. Same for `186.` (left column restores both `100.` and `1000.`). `99.` on the right is restored. The `401.` comment is why 3-digit tokens are refused; `100.` and `186.` fall with them.

9. `tome_align.py:151` — a normal page is reordered when both columns have a blank-line gap at the same height. Median line spacing 30, one gap of 60 (just over 1.8×) between the line at y=190 and the line at y=250, ten lines a column, no heading.
   - Got: L0–L3, R0–R3, L4–L9, R4–R9. Expected: L0–L9, then R0–R9.
   - A gap of 54 does not band; 55 and 60 do. The same gap in the left column only does not band.

10. `tome_align.py:150`, `tome_align.py:151`, `tome_align.py:157` — a spanning heading is not banded.
    - Four lines, y = 100, 130, 400, 430 on the left and 100, 130, 401, 430 on the right. `len(sp)` is 3, so the gap is ignored. Got: all L, then all R. Expected: L0 L1, R0 R1, L2 L3, R2 R3.
    - Five lines, left y = 100, 130, 160, 310, 340 and the same right column shifted +20. The heading lines are 20px apart; the tolerance is `0.5 × 30 = 15`. Got: all L, then all R. Expected: L0–L2, R0–R2, L3 L4, R3 R4. A +10 shift does band.
    - Five lines, both columns at y = 0, 30, 120, 150, 240 (two gaps of 90). Median gap is 60, so 1.8× is 108 and neither gap counts. Got: all L, then all R. Expected: three bands. The same two gaps on a 12-line column do band, because the median stays 30.

11. `tome_align.py:215` — while an opening mark is pending, a following mark is glued to the previous word, and the opening mark is appended after it.
    - Input: `["homo", "«", "»", ","]`. Got `["homo»,«"]`. Expected `["homo«»,"]`.
    - `line_status.py:95`: ours `["homo«»,"]` against that print is `punct` (punctuation `'""'` vs `'","'`). Expected `same`. The usual `« homo »,` pattern does glue in order and stays `same`.

12. `line_status.py:87` — word keys are compared before `glue_marks`. `_` is a word character, so a spaced underscore is a different word list. `glue_marks` would join it, and punctuation ignores `_`, but that code is not reached.
    - Input: ours `["est_"]`, print `["est", "_"]`. Got status `differ`. Expected `same`. `glue_marks` of the print is `["est_"]`.
    - A superscript does not do this: `est` against `est¹` is `same`.

## No finding

- Prior finding 1 (cut inside `æ`): `præter` against `pra-` / `eter` is `{0: ["præ-"], 1: ["ter", "vadit"]}`.
- Prior finding 2: `alpha . beta gamma` against `alpha` / `beta` / `.` / `gamma` is `{0: ["alpha", "."], 1: ["beta"], 3: ["gamma"]}`.
- Prior finding 4: `ex-professo` against `ex-` / `professo` splits to `ex-` and `professo`.
- Prior finding 7: `12345` against `123-` / `45` splits.
- Prior finding 8’s run anchor: `præter` plus six words against `pra-` / `eter sed` anchors the run on line 1.
- Prior finding 9: `breaks={1}` stops `com-` from joining `An`. An empty line still keeps `componit.` whole on the head line (test 3 is now an exact compare).
- `Caietani-` / `Omnes` does not join when `caietaniomnes` is not a word. Two-part `com¬` / `ponit` does split.
- `edge_numbers`: `q.` + `95.` restored on the left; bare `10` stays out; `dicetur` + `1.` stays out; `401.` on the right stays out; left-side `100.` and `1000.` are restored.
- Even 30px columns stay left-then-right, including when the input is right column first. A gap in only one column does not band. A five-line heading at equal height, or 10px apart, does band.
- `glue_marks` on `«` / `Homo` / `est` / `»` keeps every letter and digit. No probed `place()` input dropped or duplicated one of our words (a split is a hyphenated head plus a tail).
- No probed line was `same` when the letters differed. A star, dagger, or superscript alone stays `same`. An internal hyphen (`deo` vs `de-o`, `non-ens` vs `nonens`) is also `same` until `unfuse` runs; that comparison is older than this diff.

## Not checked

- Tome 1 itself: no `line_status.py`, `build_ledger.py`, or load of the VN JSON or line files. Not checked against real kraken lines, real gutter tokens, or real `_y` values (including pdf p. 793).
- Whether the print actually contains a three-line hyphen, `¬`, `foli-o`, `de-o`, `n-1`, or a right-column line that starts with `1.` or `100.`.
- `ours_of` / `column_page.words`.
- Full-width `F` lines mixed with `L`/`R` on one page (`load_lines` replaces those pages with `F` lines only).

Continue this thread: grok -c   (in /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn)
