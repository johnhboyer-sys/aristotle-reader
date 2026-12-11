=== grok delegate result ===
mode:    write-capable
effort:  high
stop:    end_turn
session: 6bb68400-0ede-4a9e-b019-74f4786596bd

I'll review the alignment change from the source only: the page script, the card CSS, and how `card_html` builds the table and ink. No browser, server, or edits.

The wide-screen path lines the picture up with the first word, then only ever widens columns. That holds for a normal line whose cells are already narrower than the ink gaps. It fails when a cell cannot shrink, when the first word has no `data-x`, when the word row is scrolled, and when a folded card is resized. Load and resize also force a layout per word across every open card.

## Findings

**1. A word already to the right of its ink stays there.** `docs/jst/review/page.js:56-64`

`inkAlign` only writes a column width when `short > 0.5`. A column is at least its widest cell (`page.css:28` nowrap, `page.css:33` right padding). Three passes never reduce a width.

- Take a reader cell with `colspan > 1` (`line_review.py:92-97` and `:156-157`), or press that row’s key (`page.js:121-128`). `takeCell` writes the joined text into one `td.w` and sets the following tokens to `''`. `refresh` still paints those cells with the struck base words (`page.js:13`). The joined string and the struck words sit in separate columns, so every later text word starts late by about the width of those struck words. Those starts should still meet their ink.
- A second reader row (`line_review.py:161-162`) passes `wx` all `None`. An extra kraken word is appended to the previous cell (`line_review.py:94-97`), so that one column is wider than the VN word by about one word. On load, the next `td.w` is already past its ink and the loop leaves it there.
- Retype a word longer than the gap from its ink start to the next word’s ink start, then Enter (`page.js:72-76` → `refresh` → `inkAlign`). Later words stay right of their ink by the overflow.

A 1:1 reader word that still fits in the ink gap is fine. That matches the 1px check after taking a whole line.

**2. No `data-x` on the first word still shifts and scales the picture.** `page.js:42` and `:59-60`

`at(0)` turns a missing value into `0`, so the picture is moved by the whole header width and narrowed (`page.js:46-51`). The word loop skips every later token with no `data-x`.

- Gap cards and unread cards (`vn_x` all `None`): no column is widened. The picture shrinks by about the header (the “tesseract” / “kraken” `th`, on the order of 80px) and the words stay at text width. A later word’s glyphs move off the text by roughly `header × (how far along the line the word is)`. The picture should stay unshifted when nothing can be aligned.
- Foot-hang, trailing boxed-less words: the last word that has `data-x` is placed on its ink, and its column is not widened, because the next token is skipped. The hanging words start at the end of that word’s text, inside its ink, short of the ink end by the usual text-vs-ink slack (tens of px). They should start after that ink (`x1`), not on top of it.
- A missing `data-x` in the middle, with a later token that has one and a cell still narrower than the gap, is fine: the later word is placed by widening the skipped word’s column.

**3. Scrolling the word row detaches every word from the ink.** `page.css:27`, image outside that scroller (`line_review.py:177-192`)

The picture is a sibling of `.scroll`, and nothing listens to the row’s scroll. The aligned table is wider than the scrollport by about the last word: the picture is capped to the card (`page.js:51`), and the last cell hangs past it. Scroll that row by more than a few px (to read the end of the line) and every `td.w` moves by `scrollLeft` while the picture stays. Starts should stay under the ink, or the row should not need to scroll.

**4. Resizing a folded card jumps the crop.** `page.js:40-41`, reached from `:67-69`; fold is `page.js:217` and `:243`

Accept or flag an open, already-aligned card. `done` is set and `open` is removed, so `.scroll` is `display:none` (`page.css:10-12`), but `.inkwrap` keeps `marginLeft` and `maxWidth`. The crop stays indented by the header offset. Resize (still ≥ 900, or below). `inkAlign` clears those two properties, then returns because `offsetParent` is null. The crop jumps flush left and widens. A card that was already ruled on load never got a margin, so two folded cards on the same page disagree until that resize. The folded crop should stay still across resize.

**5. Load and resize lay out the whole page once per widened word.** `page.js:56-64` and `:67-69`

Each `style.width` write is followed by `offsetLeft` or `getBoundingClientRect` on the next word, which flushes document layout. A normal line is narrower than the ink, so the first pass writes most columns. `alignAll` does this for every open card, including cards off screen. On a full page that is about 160 cards × ~15 words forced layouts, and each layout is the whole page, so the cost grows like cards × words × cards. It runs synchronously on `load` (the scroll-to-first-unruled handler waits behind it) and again 150ms after every resize. One `refresh` (a take or a commit) pays the same per-word flushes for that card against the full page. I could not time it; the flush pattern is what makes a 160-card page hitch.

## No finding

- Below 900px the three inline styles are cleared before the return (`page.js:40-41`). A resize that ends under 900 does not leave column widths, `marginLeft`, or `maxWidth`. The empty `colgroup` is still inserted; I could not remeasure whether that alone changes the old layout.
- Reopen: `unfold` adds `open` before `inkAlign` (`page.js:148`), so the table is measurable. A saved row is applied by `takeRow` → `refresh` → `inkAlign` again, after the widths are cleared. The new text aligns when it still fits the gaps.
- Undo (`page.js:133`, key `u` at `:165-166`) clears `dataset.now` and realigns from the base line. A base line that fit before the edit fits again.
- After Enter, the `<input>` is removed before `inkAlign` (`page.js:75`). A committed word that still fits is measured as text. Typing does not realign until commit; that intermediate state does not stick.
- Tall crops: `line_h` only changes the drawn width (`line_review.py:178`). `data-x` is still a share of that crop, and the loop uses the rendered width, including a `max-width` shrink.
- `.ctx` is the previous sibling of `.inkwrap` (`line_review.py:184-185`). `inkAlign` never selects it.
- One-word lines, and lines whose cells are narrower than the ink gaps, match the column index in the comment at `page.js:61` (`cols[i]` is word `i-1`). The reported 1px Chrome check on pages 25–27 is consistent with that path.
- Well-formed cards do not throw: `img.ink` and `.inkwrap` are emitted together, the `col` count is `words + 1`, and a missing image (`naturalWidth === 0`) just keeps the old layout.

## Could not check

- Pixel error in a browser, Safari or Firefox `offsetLeft`, and the wall-clock time of finding 5.
- Real queues, so not how often pages 25–27 contain a colspan, a kraken join, a null `vn_x`, an `above` line, or a tall crop.
- Whether a nowrap `above`/`below` colspan (`line_review.py:180-182`) dumps its extra width into a column other than the last. If it does, that is another case of finding 1; if the extra all goes to the last column, word starts still match.

Continue this thread: grok -c   (in /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn)
