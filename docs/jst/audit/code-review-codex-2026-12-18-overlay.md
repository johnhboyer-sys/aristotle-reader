# Codex's review of the later overlay code (2026-12-18, static read)

GPT-6.2-Sol, medium effort, findings only, nothing run. Scope: commits 940b1ab01b..f1014f34a3 in `docs/jst/overlay/` (`type_fit.py` style trials, `page.py` pictures, `measure.py`, `ground_truth.py`).

## What was done with each (checked against the code the same day)

- **1 fixed.** A passed style trial named every letter of the word in the new style, and a later fit dropped a letter whose name the type lacks. `_try` now names only the letters the type has in that style. Test in `page.py --selftest`. Still true and older than this change: in a word the first look takes for italic, a letter with no italic sort (`j`, `z`, `œ`, most capitals) is not drawn; its ink shows blue, but an extra such letter in our text would not show.
- **2 not settled.** No case found by reading. But the planted-error test sets a planted line with the styles found on the true text, so it never passes a planted line through a style trial. Owed: plant before the trials and count again (a heavy run).
- **3 no change.** Only ink more than 20 pixels under the baseline and away from our letters goes grey: the tip of a descender. The body of a missing letter stays blue.
- **4 fixed.** A quick-check page's rows count as ruled only if its queue file is older than John's check; otherwise the page is named on stderr and skipped. All ten checked pages pass.
- **5 fixed.** kraken's reading is taken from `print` only where the line's source is kraken; a line read again by another reader can no longer be `agreed`. All 690 rows of the seven pages have source kraken or john.
- **6 fixed.** A word's green now stops half way to the word beside it (`page.bands`, with a test).
- **7 fixed.** `cut` leaves a box alone when the cut would pass its other side (test added). The committed file had no such box.
- **8 fixed.** Words are matched by letters only, so a note's number or mark on a word does not move or lose its italic span (tests added).
- **9 no change.** Positions left by a dropped bold trial are set again by the two fitting turns that follow.
- **10 no change.** The order of bold trials can lose a bold run; that misses a style, and hides no letter.
- **11 not a defect.** The brief was loose: the gain is meant to be measured against the one letter that changes.
- **12 fixed.** The eight-letter rule for bold now counts a joined `ffi` as three letters (`letters_in`, with a test).
- **13 fixed.** A page given twice is refused.
- **14 fixed.** A line in a column other than L or R is listed among the lines left out. None on the seven pages.
- **15 fixed.** A style list of the wrong length is refused before anything else, an empty one too.

After the fixes the seven-page file was made again and is the same, byte for byte. The style-trial fixes (1, 6, 12) change what a page built from now on may show; p78 was built before them. The full planted-error test has not been run since.

## The review as returned

1. docs/jst/overlay/type_fit.py:190 · A successful style trial can make an extra letter disappear from the overlay · If our text has `aptxum` over printed `aptum` and the type has roman `x` but no italic `x`, an accepted italic trial adds the italic suffix to `x` anyway, so a later `chain` fit can select the lower-error rendering that omits the extra letter · certain
2. docs/jst/overlay/type_fit.py:188 · A style trial can turn a wrong letter green based on its shape alone · If our text has `l` where the print has `I`, an adjacent italic word makes `l` eligible for trial, and an italic `l` bitmap that matches the printed `I` can pass the gain threshold and show the wrong letter in green · likely
3. docs/jst/overlay/page.py:130 · The overlay can fade scan-only ink from a missing letter to pale grey · If our text omits a final `p` whose descender reaches 22 pixels below the baseline and lies more than three pixels from rendered ink, that part of the descender loses its blue color · certain
4. docs/jst/overlay/ground_truth.py:60 · A quick-check ruling can certify text John never saw · If John checks a row showing `est` and the queue later changes that same ID to `esse`, an export of `esse` passes the text check and receives `john` · certain
5. docs/jst/overlay/ground_truth.py:149 · The agreement check can use a substitute reading in place of missing Kraken OCR · With empty `r["ocr"]`, `s["src"] = "opus"`, and `s["print"]`, Opus, and exported text all equal to `est`, the row receives `agreed` without a Kraken reading · certain
6. docs/jst/overlay/page.py:138 · A green band can color part of a neighboring word · If a styled word’s last sort is centered at x=100 and the next word’s overlapping scan and type strokes start at x=111, the first word’s band reaches those strokes and colors them green · certain
7. docs/jst/overlay/ground_truth.py:82 · `cut()` can remove real ink and return an inverted box · With box `[2,0,8,10]`, left edge 14, and ink only in columns 2 through 5, the empty run starting at 6 moves x0 to 18 while x1 stays at 8 · certain
8. docs/jst/overlay/ground_truth.py:101 · Italic matching can transfer a mark to the wrong occurrence of a word · With `ours="Haec haec"`, styles `["italic",""]`, and print text `"12)Hæc Hæc-"`, the attached note number blocks the first match and the span marks the second word · certain
9. docs/jst/overlay/type_fit.py:239 · Discarding a short bold run leaves the trial’s shifts in the line · If bolding `Veritas` moves a sort three pixels and the adjacent heavy `lex` fails its trial, the seven-letter run loses its bold sorts but keeps the trial’s changed positions and vertical offsets · certain
10. docs/jst/overlay/type_fit.py:236 · Earlier bold trials can make later trials fail by taking credit for the same placement gain · With misfit 100 before either trial, 90 after either alone, 88 after both, and a gain threshold of 3, whichever word goes first passes and the other fails · certain
11. docs/jst/overlay/type_fit.py:213 · The full-size initial test measures its required gain against a patch around the first sort instead of the word’s ink · If the patch has squared ink mass 100, the word has 1,000, and the trial gains 20, the code accepts a change that explains only 2% of the word’s ink · certain
12. docs/jst/overlay/type_fit.py:235 · The bold gate counts a ligature as one letter and can skip an eligible word · A heavy `officium` at line end has eight letters but only six sorts when `ffi` stays joined, so the code never tries it in bold · certain
13. docs/jst/overlay/ground_truth.py:189 · A repeated page argument repeats that page’s line numbers · Passing `82 82` emits two sets of page 82 rows, each starting at line 1 on both sides · certain
14. docs/jst/overlay/ground_truth.py:130 · A record with an unexpected column label disappears without an omission report · If a page has ordinary L and R records plus one printed line labeled `l`, neither column loop emits that line or adds it to `left` · certain
15. docs/jst/overlay/ground_truth.py:94 · An empty style list bypasses the word-count check · `spans("a b", "a b", [])` returns no spans before checking that the two words have zero style entries · certain

5(a) Examined the agreement and style checks. The agreement check can reuse Opus through `s["print"]`, and an empty style list bypasses validation.
5(b) Examined missing and empty readings. Empty export text cannot receive `agreed`, but missing Kraken OCR can receive it through the substitute reading.
5(c) Examined both ruling sources and the text comparison. A checked quick-check row can inherit changed queue text.
5(d) Examined numbering and page arguments. Each column pass numbers its output consecutively, but a repeated page argument repeats the sequence.
5(e) Examined both edge cuts. A cut can remove real ink and invert the box.
5(f) Examined span offsets and matching after print-form changes. Offsets come from the final text, but an attached note number can send a span to the wrong repeated word.
5(g) Examined row filters and omission reporting. An unexpected column label can silently drop a row.
6. Checked 690 rows across 7 pages and 14 page-side groups, including 690 boxes and 45 italic spans in 33 rows. Found zero invalid boxes, invalid spans, numbering gaps or repeats, or invalid statuses. Status counts were 676 agreed, 10 john, and 4 neither.
Not examined: none within the requested file and function scope.

Codex session ID: 01a289dd-c602-7c21-8810-e30f3a03af5e
Resume in Codex: codex resume 01a289dd-c602-7c21-8810-e30f3a03af5e
