=== grok delegate result ===
mode:    write-capable
effort:  high
stop:    end_turn
session: 2062ff8b-be5b-4a39-812f-08b5576de392

I'll read `compare_vn_ocr.py` and the heading-index code it depends on, then check the new heading logic against the invariants in the brief.

The heading split keeps body ids stable, and a `+h` line gets the kraken read of that same leading caps line. The gutter join and the empty-column path do not.

### 1. Heading dropped when the column has no body id
`compare_vn_ocr.py:295`

Input: page `h=1200`, every line box 28 px tall. L: `y=30` caps `PHYSICA`; `y=90` caps `QUAESTIO PRIMA`; then one note `y=800`, `x_size` 18, text `1) nota`. R has a normal body so the page median stays 28. `top=30`, so `top+lh=58`. `QUAESTIO PRIMA` is a heading (`k=1`). The note is then popped (`287-288`), `ids` is empty, and `hs` is `[]`.

What happens: the heading is removed from the body and never emitted. It is not a line.

What should: it stays a heading line. The id scheme needs a body line 00, so a column that is only a heading, or a heading plus footnotes, loses it.

### 2. Gutter number joins two separate headings, then survives
`compare_vn_ocr.py:250` and `:301` (`strip_gutter_numbers` at `137-141`)

Input: `gx=500`, all boxes height 40 so `lh=40`, both headings `y=120` (full vertical overlap). L words `(DE, 100–160)`, `(ANIMA, 180–320)`, `(10, 460–495)`. R word `(QUAESTIO, 80–250)`.

Text gap is `80+500-320=260` (6.5 line heights). The gap the code uses is from the last L word, the line number: `80+500-495=85`, which is under `3*lh=120`, so they join. `85 > 0.25*lh`, so the words stay separate: `DE ANIMA 10 QUAESTIO` on one L line. Strip runs as side L and only rewrites `words[-1]`, so `10` is left in the middle.

What should: two headings, `DE ANIMA` and `QUAESTIO`, with `10` removed.

### 3. Shared boundary letter deleted when kraken did not read it twice
`compare_vn_ocr.py:254-258`

Input: `lh=40`, `gx=500`, both sides kraken, gap `5` (`5 <= 10`). L last word `LOGIA`, R first word `ARISTOTELIS`.

`A==A`, so the R word loses its first letter and they fuse to `LOGIARISTOTELIS`.

What should: `LOGIAARISTOTELIS` or `LOGIA ARISTOTELIS`. The two reads do not contain two copies of `A`.

### 4. Doubled cut-letter kept when the seam word is the gutter number
`compare_vn_ocr.py:250-258`

Input: same `lh` and `gx`, Tesseract L `(PA, 400–460)`, `(10, 470–500)`, R `(ARTEM, 0–120)`, `(SUMMULARUM, 140–400)`. Gap from the `10` is `0`, so the halves fuse. Kraken text is `PA 10` and `ARTEM SUMMULARUM` (the line box includes the number; `read_kraken.py` reads that box).

The fuse takes kraken’s last and first words, `10` and `ARTEM`. `0` is not a letter, so nothing is dropped. Result: `PA 10ARTEM SUMMULARUM`.

What should: `PARTEM SUMMULARUM`.

Same fuse with only one side from kraken, or with neither: Tesseract `PA` and `ARTEM`, gap `0`, flags not both true, result `PAARTEM`. The selftest’s Tesseract pair is `P,` and `iRTEM`, which do not share a letter, so this pass is never asserted.

### 5. Finder box on one half blocks the join
`compare_vn_ocr.py:242-243`, then the join at `244-263`

Input: the selftest title. L kraken `AD SECUNDAM PA`, box `[150, 120, 500, 150]`. R kraken `ARTEM SUMMULARUM`, box `[500, 120, 900, 150]`. Extra only on R: `+t1` box `[500, 120, 900, 150]`.

`over` drops the R heading before the join. The L line stays `AD SECUNDAM PA`. The R text stays on `+t1`.

What should: one L line `AD SECUNDAM PARTEM SUMMULARUM`, or no `+h` if the finder owns the whole title. A one-sided `+t` leaves the other half behind.

### 6. First L heading on the row takes the R half
`compare_vn_ocr.py:244-263`

Input: `lh=30`, `gx=500`, three headings at `y=120`. L `k=1` `INTRO` ends at `x=420`. L `k=2` `DUCTIO` ends at `x=495`. R `NEM` starts at `x=0`.

L `k=1` overlaps R and its gap is `80 < 90`, so it joins and `break`s. Result: `INTRONEM` plus a leftover `DUCTIO`. L `k=2`’s gap is `5`.

What should: `INTRO` kept, and `DUCTIO`+`NEM` joined (`DUCTIONEM`).

### 7. A new heading hyphen takes the next body word
`compare_vn_ocr.py:333-336`

Input: L heading last word `QUAESTIO-`, next token body `00` word `PRIMA`.

The heading token becomes `QUAESTIOPRIMA` and the body word is skipped (`i += 1`). `lines_out` for `…-L-00` still has `ocr` `PRIMA`, so an id/text/box diff of that record stays green. The token list the alignment uses has no `PRIMA` on that id.

Second input: L’s last body word is `phi-`, and R now starts with a heading `LOSOPHIA` instead of the old first body word. The body token joins `LOSOPHIA`.

What should: the body word stays on the body line. A heading hyphen should not consume it, and an existing end-of-L hyphen should keep its old partner.

### 8. Selftest does not lock what it claims
`compare_vn_ocr.py:595-606`

Hand trace of the fixture matches the asserts (running heads at `y=40` and `42` dropped; title joined; `DE FINE` / `QUID SIT` separate; `ADHUC` suppressed; `lbox` `[150, 120, 900, 150]`; upper line `-0.2`, nearer line `-0.1`). The asserts do not cover the claims:

- `595` checks that body ids exist and have no `kind`. It never checks body text or boxes. If `ADHUC TAMEN quo` were body line 00, `verbum0` would move to `01`, and `595-606` would still pass: `old_body` is only `00-04`, `heads` would be the same three lines, and `+t1` would still be there.
- `605` is `L-00+h2 < L-00 < R-00+h2`. Every L token is emitted before any R token, so the second comparison cannot fail. Nothing asserts `R-00+h2` before `R-00`, or `L-00+h1` before `L-00+h2` in the token list.
- The letter-drop case has no gutter number and no shared letter on the Tesseract path (`592`).

### No finding

- Body ids. `page_heads` (`209-214`) pops the same leading caps lines as the old loop. Surviving body id, `lines_out` text, box, and kind stay on that line. The hyphen case above changes the token list only.
- Running head kept. A caps line with `bbox[1] < top + lh` is counted as a running head and not returned (`211-213`). A line at exactly one line height is kept, which is the t3 title at 1.0 described in the commit. A page whose top line is the heading still loses that line; that matches this rule, and the commit already marks it open.
- Wrong kraken line. `k` counts every leading caps line, and `heading_lines` looks up `{pfx}-{side}-h{k:02d}` (`232-234`). That is the same enumerate as `read_kraken.py:43-54`. The running head keeps `h00`; the first heading below it gets `h01`.
- Id collision. Output ids are `{first body id}+h{k}` (`295`). `k` is unique per column. `+t` / `+u` use a different letter. The joined R heading is removed (`262`). `+h` and `+t` on line 00 share one `before` list, so their tenths do not collide.
- Order of `-0.1`, `-0.2`. `with_extra` (`172-181`) sorts by box top and gives the top line the more negative tenth. The upper heading is `-0.2`, the one nearer body 00 is `-0.1`. Sorted by `line`, that is print order. The selftest expects this (`599-602`).

### Not checked

The commit’s measurements (running heads ≤ 0.67 line heights, headings ≥ 1.75, the one title at 1.0, cut titles 0–2.4, separate headings ≥ 5.7) were not rerun. Whether real heading lines carry gutter numbers, and whether the stored kraken head text includes them, was not checked. The selftest was not executed. `build_ledger` and a later `find_unread` rerun are outside this diff.

Continue this thread: grok -c   (in /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn)
