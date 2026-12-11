=== grok delegate result ===
mode:    write-capable
effort:  high
stop:    end_turn
session: 4ccf20bd-3924-4e93-8f48-35cf86d31006

I'll review the follow-up against the original findings, reading the whole module and the prior review without running anything.

The separate-token gutter number, the unequal-gap nearest-heading case, the empty-column id, and the two selftest mutations the commit names all do what it says. These do not.

### 1. Boxes that meet drop a boundary letter neither reader doubled
`compare_vn_ocr.py:270`

Input: every line box 30 px tall, so `lh = 30`, `gx = 500`. No kraken. L heading `("LOGIA", 400, 500)`, R `("ARISTOTELIS", 0, 200)`. Gap `0`.

`0 <= 7.5`, so the words fuse, and `gap <= 0` drops the A. The line is `LOGIARISTOTELIS`. Kraken reading the same two strings does the same: `fold` lengths match, so `more` is false, and the touch test alone drops the letter.

What should: `LOGIAARISTOTELIS`. Each read has one A on each side. Nothing in the two strings is an extra copy. The same test is what drops the real cut at t2 p. 308 (`PHYSI` | `ICORUM`, gap 0). It cannot tell that cut from two words that meet at the gutter.

### 2. "Kraken read more" is the whole word's folded length, so a non-seam extra letter drops the boundary letter
`compare_vn_ocr.py:269-271`

Input: `lh = 30`, `gx = 500`. L Tesseract `("LOGIA", 400, 494)`, kraken `LOGICA`. R both readers `("ANIMA", 0, 120)`. Gap `6` (`6 <= 7.5`).

`fold("LOGICA")` is 6, `fold("LOGIA")` is 5, so `more` is true. Both edges are `A`, so the R word loses its A. The line is `LOGICNIMA`.

What should: `LOGICAANIMA`. The extra letter is the `C`. The two A's are the end of `LOGICA` and the start of `ANIMA`.

Same rule, fold only: L Tesseract `CESA`, kraken `CÆSA`, R `ANIMA`, same boxes. `fold("CÆSA")` is `caesa` (5) and `fold("CESA")` is `cesa` (4), so `more` is true and the A drops. Result `CÆSNIMA`. The extra folded letter is the ligature, not a second A.

### 3. A doubled letter is kept when the boxes do not meet and the folded lengths match
`compare_vn_ocr.py:269-271`

Input: the selftest's second f3 geometry, with kraken equal to Tesseract. L `("PHYSI", 380, 494)`, R `("ICORUM", 0, 120)`, kraken `PHYSI` and `ICORUM`. Gap `6`.

Lengths match and `6 > 0`, so nothing is dropped. The line is `PHYSIICORUM`. No kraken at all gives the same line. The selftest drops this geometry only because kraken is `PHYSIC` | `CORUM`, one letter longer.

What should: `PHYSICORUM`. Both reads have the I on both halves, which is the cut the gap-0 branch is there to drop.

Same keep when the two reads of one cut letter differ by a fold the drop does not use. No kraken, L `("PHYSI", 400, 500)`, R `("JORUM", 0, 150)`, gap `0`. `I` and `J` fail the `lower()` test, so the line is `PHYSIJORUM`. `fold` maps `j` to `i`. `U` against `V` does the same.

### 4. A gutter number fused to the seam word is removed from the text and left in the gap
`compare_vn_ocr.py:242-247` and `strip_gutter_numbers` at `140-141`

Input: every line box 40 px tall, so `lh = 40`, `gx = 500`. L `("DE", 100, 160)`, `("ANIMA10", 180, 495)`. R `("QUAESTIO", 80, 250)`. The separate-token form of this input (the `10` its own word at `460-495`) now stays two headings.

`strip_gutter_numbers` turns `ANIMA10` into `ANIMA` and keeps the box that ends at `495`. Gap `80 + 500 - 495 = 85`, and `85 < 120`, so they join. `85 > 10`, so the words stay separate. One L heading, `DE ANIMA QUAESTIO`.

What should: `DE ANIMA` and `QUAESTIO`, as with the number in its own word.

That gap is also what the nearest-L guard compares (`259-261`). L1 `("INTRO10", 300, 500)` at `y = 120` (gap `0` after the digits are stripped), L2 `("DUCTIO", 430, 495)` at `y = 122` (gap `5`), R `("NEM", 0, 100)`, `lh = 30`. L1's gap is smaller, so L2 is skipped and L1 takes NEM: `INTRONEM`, with `DUCTIO` left over. What should: `INTRO` and `DUCTIONEM`.

### 5. The nearest L heading does not take the R half when the finder already holds it
`compare_vn_ocr.py:250-251`, then the guard at `260`

Input: the f6 fixture. L `INTRO` ends at `420` (`y = 120`), `DUCTIO` ends at `495` (`y = 122`), R `NEM` starts at `0` (`y = 120`), `lh = 30`. Extra on L, box `[430, 122, 495, 152]`, text `DUCTIO`, id `…-L-00+t1`.

`over` drops `DUCTIO` before the guard runs. The guard only looks at `out["L"]`. `INTRO`'s gap is `80 < 90`, so it joins `NEM`. `80 > 7.5`, so the words stay separate. The L heading is `INTRO NEM`. The finder line stays `DUCTIO`.

What should: `NEM` stays off `INTRO`. The piece at the gutter is `DUCTIO`.

### 6. A body hyphen with a heading between it and its old body partner joins nothing
`compare_vn_ocr.py:355-356`

Input: `h = 1200`, `lh = 30`, running heads at `y = 40` and `y = 42` (`top + lh = 70`). L's only body line, `y = 160`: `verbum` `phi-`. R heading `y = 120`: `QUAESTIO`. R body `y = 160`: `losophia est`.

`phi-` is a body token and the next token is the heading, so the new guard does not join. `phi-`, `QUAESTIO`, and `losophia` all stay. A body hyphen whose next token is a body word still joins, including L's last line when R has no heading.

What should: `philosophia` on the L line, and `QUAESTIO` left on the heading. Before heading lines were tokens, `QUAESTIO` was not in the token list, and `phi-` joined `losophia`. The parent of this commit joined `phi-` to `QUAESTIO` instead. This commit stops that join and does not take up `losophia`. The same split happens at a page boundary: R's last body word ends in a hyphen, and the next page opens with a heading and then the partner word.

### No finding

- Finding 1's input (heading, then only `1) nota`, ids empty). The heading is emitted as `…-L-00+h1`, line `-0.1`. The synthetic `…-00` row is dropped (`315`), so `…-00` is not a line. A heading plus a real body line still uses that body line's id.
- Those `-00+hN` ids do not collide with a body id (`…-00`), an unread id (`+t` / `+u`), a kraken key (`…-L-h01`), or a note id (`…-n00`). `k` is still one per leading caps line. The joined R heading is still removed before ids are assigned (`276`).
- Finding 2's input with `10` as its own last L word. `seam` pops it and measures from `ANIMA` (`260`). They stay two headings, and `10` is gone. The same for a separate R number popped off the front.
- Finding 4's input (`PA` at `400-460`, separate `10`, kraken `PA 10`). Gap from `PA` is `40`, which is over `0.25 * lh`, so the line is `PA ARTEM SUMMULARUM`. No kraken, `PA` ending at `500` and `ARTEM` at `0`: gap `0`, the A drops, `PARTEM SUMMULARUM`. One side kraken-only drops the same way. The old "both kraken flags" requirement is gone.
- Finding 6's input (`INTRO` gap `80`, `DUCTIO` gap `5`, `lh = 30`). The nearer heading wins, `INTRO` and `DUCTIONEM`. Order in `out["L"]` does not matter. A tie does not join twice: each L heading builds its R list after earlier joins have removed the R heading.
- 7b. A heading token ending in a hyphen still joins the next token. The f7 fixture (`con-` / `ditionalibus`) becomes `conditionalibus` on `…-L-00+h1`, second lk `…-L-00`. A heading hyphen whose next token is another heading still joins that heading; that is unchanged from the parent.
- Finding 5 as left. A finder box on the R half still leaves the L half as its own heading.
- One character of a multi-letter seam double still drops. `ACA` | `CADEMIA` stays `ACACADEMIA`. That matches the open note.
- The title fixture's new asserts. A body line `00` whose text is `ADHUC TAMEN quo` (that line at `y = 240`, so it is no longer a heading) fails the `verbum0 et` check (`634-639`). An R heading emitted after `R-00` fails the `seen` list (`647-649`). `dict.fromkeys` does not catch a line id repeated after its first run.

### Not checked

The selftest was not run. Neither were the commit's measurements: 65 joins, 0 cases in the data, 224,953 unchanged ids, t1 line status, the ledger. Real pages were not searched for fused gutter numbers, gap-0 words that are not cut letters, or equal-length doubles with a gap of a few pixels. The three t3 hyphen pages were not opened, so this review does not say whether `losophia` in finding 6 is the partner on pp. 54, 117, and 208.

Continue this thread: grok -c   (in /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn)
