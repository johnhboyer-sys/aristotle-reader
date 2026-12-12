=== grok delegate result ===
mode:    write-capable
effort:  high
stop:    end_turn
session: 21b90049-da18-4a76-a0a0-2b0cbb548118

I'll read the card builder and the code that defines line ids, and stay off the data files.

The default dropped-line path still calls `lid()` with the fractional line number, so an unread line with no note never becomes a card.

**`dropped_cards.py:68` (and `lid` at line 35).** Input: `IDS.json` is `["t1-p0496-R-39+u1"]` (a list, so no note), and `--lines` is not set. The kraken record is in `cmp-kraken/lines.jsonl` with `"line": 39.4` and `"vn": []`, and that id is not in `cmp/lines.jsonl`. `with_extra` stores that line number as a float (`compare_vn_ocr.py:183`: tenths or hundredths, such as `39.4` or `-0.1`).

The new missing-check lets the id through because it contains `+`. `vn` is empty, so line 59 does not stop. The id is not in `notes` and this is not `--lines`, so line 68 runs `lid(r, 39.4 - 1)`, that is `lid(r, 38.4)`. The `:02d` format raises `ValueError: Unknown format code 'd' for object of type 'float'`. Nothing is appended, and `queue.json` is not written. The same call crashes a `+t` line (`"line": -0.1` or `3.9`) and a `+h` heading (`"line": -0.1`) on this path.

A supplied note, or `--lines`, does not call `lid()`. Those are the only paths that actually emit the card.

The other cases do not produce a bad card. An id with `+` that is not in the kraken file is still rejected (`i not in kr`). Heading ids (`+hN`) are written into both line files, so `ts.get` still fills the Tesseract row. `ts.get` substitutes `[]` only when that id is absent. The only ids the kraken build has and the Tesseract build does not are `+uN` and `+tN`, which is the empty row this change is for. The docstring at lines 6–7 still says row 1 is Tesseract’s; for an unread id that does get a card, that row is `[]`, which is what the new comment at line 46 describes.

Continue this thread: grok -c   (in /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn)
