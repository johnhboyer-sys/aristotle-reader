=== grok delegate result ===
mode:    write-capable
effort:  high
stop:    end_turn
session: 003b1d20-06c5-46c7-b09c-cec92b0aea40

I'll review the follow-up commit against the previous findings, using only the diff, the source, and small probes that don't load the line or VN data.

The signature matcher and the four-line spacing change are the two places a line can change class. I'll read the diff, then probe both with typed inputs.

The new note test and the four-line spacing rule are the two changes. I'll run the selftests and probe both with typed lines.

Both selftests passed. `read_unread.py --selftest` does not import kraken. These are wrong results on typed inputs.

1. `docs/jst/sweeps/read_unread.py:89` — `speciem, — Io. A S. Thoma non sequitur` got True. Expected False. The match is `— Io. A S.` The first alternative does not look for `THOMA` or `Cursus`, and the period is the ordinary `S.` `negatur, — 10. A S. Thoma conceditur maior` got True on `— 10. A S.` Expected False. `10` is in the same class as `Io`.

2. `docs/jst/sweeps/read_unread.py:89` — `Ioannes A S. THOMA, Cursus Phil. I. p. 20` got True. Expected False. That is a page citation (`I. p. 20`), and the name is in the capitals kraken gives this signature. `A S. THOMA, Cursu Philosophico dicitur` got True. Expected False. `Cursu` matches `[CO]u\w{2,4}` as `Cu` plus `rsu`, and `Philosophico` supplies `Ph`.

3. `docs/jst/sweeps/read_unread.py:89` — `27. — IO. A S THOMA, Cursus Phil., II.` got False. Expected True. `35. — Io A S TnoMA. Curaus PhiI. III.` got False. Expected True. That is selftest string 3 with the period after `S` removed. Both alternatives require punctuation there (`[.,]` and `S\.`), so neither covers the line.

4. `docs/jst/sweeps/read_unread.py:89` — `27. — IO. A. S. THOMA, Cursus Phil., II.` got False. Expected True. `6. — 10. A. S. TROMA, Cursus Phu., 1.` got False. Expected True. That is selftest string 2 with a period after `A`. `A\s*S` does not allow it, and `A\s*S\.` does not either.

5. `docs/jst/sweeps/read_unread.py:89` — `A S. TROMA, Cuursus Phu.` got False. Expected True. That is the kraken fragment quoted for this signature, with one extra `u`. `Cursus`, `Curaus`, `Curgus`, and `Oursus` are all exactly four word characters after `Cu`/`Ou`, so `\w{2,4}` has no room for one more letter. The same words with `27. — IO.` in front are still a note, because the first alternative never reads `Cursus`.

6. `docs/jst/sweeps/find_unread.py:84` — four lines, height 20, tops 100, 160, 190, 250. The gaps are 60, 30, 60. Sorted, `steps[1]` is 60. The 30 is the gap between the second and third lines; `tome_step` is 30. blla boxes sit on the four lines, so the height test is on. Unread boxes `[100, 40, 400, 60]` and `[100, 310, 400, 330]` (60 above the first top, 60 below the last). Got y = 40 and y = 310. Expected neither. Two spacings of 30 end the foot: `1.3 × 30 = 39` and `1.45 × 30 = 43.5`. Step 60 makes those limits 78 and 87. The same call also returns a box at y = 70 and one at y = 280, one spacing of 30 away. Tops 100, 145, 175, 220 (gaps 45, 30, 45, step 45) return y = 50 and y = 280. Expected neither.

7. `docs/jst/sweeps/find_unread.py:84` — four lines, height 14, tops 100, 118, 136, 166. The gaps are 18, 18, 30, so step is 18. Unread boxes `[100, 70, 400, 84]` and `[100, 196, 400, 210]` (30 above the first top, 30 below the last). Got no box. Expected both. `1.3 × 18 = 23.4` and `1.45 × 18 = 26.1`; both distances are 30. `tome_step=30` keeps them (`1.3 × 30 = 39`, `1.45 × 30 = 43.5`). Boxes 18 away, y = 82 and y = 184, are kept.

No finding

- One odd gap leaves the median on the body leading. Tops 100, 160, 190, 220 (gaps 60, 30, 30) and tops 100, 130, 190, 220 (gaps 30, 60, 30) both use step 30. A box 60 above the first line and a box 60 below the last are absent. The line inside the 60px hole, y = 160, is kept.
- A two-line heading does not flip three gaps when the other two sit on either side of the body leading. Tops 100, 118, 168, 198 (gaps 18, 30, 50) use step 30 and keep a box 30 above and a box 30 below.
- The new selftest columns are even (gaps 50 and gaps 20). They return y = 50 and y = 300, and only y = 80. Both selftests print `selftest ok`.
- `Ioannes a S. Thoma, Cursus Phil. I. p. 20`, `— Ioannes a S. Thoma`, `— Io. a S. Thoma`, `quod non sequitur, — Io. a S. Thoma in Cursu Phil. negatur`, `speciem, — Sed contra`, `— Io. 1, 14`, `ut in Cursus Philosophico dicitur`, `a S. Thoma`, `A S. Thoma, Cursus Phil.`, `A S. Thomas, Cursus Philosophicus`, `A S. THOMAM, Cursus Phil.`, and `A S. THOMAE, Cursus Phil.` are all False.
- The nine selftest signatures, `27. — IO. A S. THOMA, Cursus Phil., II.`, `A S. TROMA, Cursus Phu.`, and `A S. TnoMA. Curaus PhiI.` are True. A hyphen, an en dash, or `Jo` in place of `Io` stays True on the full line, because the second alternative still matches `A S. THOMA, Cursus Ph`. `27. — IO. A S. THOMA, Cuursus Phil., II.` stays True. `35. — Io A S. TnoMA . Curaus PhiI. III.` stays True.
- The new asserts match those fixtures. The signature asserts all contain `— Io`/`10`/`I0` and `A S.` with a period, which is why a one-character edit of the same string is outside them.

Not checked

- Any run that loads line or VN data: `find_unread` main, `read_unread` main, `build_ledger.py`, `line_status.py`, `compare_vn_ocr.py`. The commit’s counts (135 read-ft2 lines, finder output byte-identical, the ledger numbers, the one hand-set note) were not checked against the corpus.

Continue this thread: grok -c   (in /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn)
