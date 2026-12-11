=== grok delegate result ===
mode:    write-capable
effort:  high
stop:    end_turn
session: 3a0cb0d9-cf8e-4618-b144-1f2f613927cb

I'll review the second-round fixes against the earlier findings, reading the review, the diff, and the commit note before the functions they change.

The commit settles the seven earlier findings. Next I’ll read the changed functions in full and probe the cases the note names.

The guards are in place. I’ll run them on small inputs I type, and check the neighbour search, the match keys, glue, regap, and the padding counts.

The new guards still write a wrong edit in three places. A correct deletion is held when the same phrase occurs again later, and a note beside the edit blocks a punctuation fix that should have gone through.

1. **A note between two marks is rewritten on a guess when the print has a different number of marks, and the quote or stop moves across the note.** `place` in `regap`, `docs/jst/corrections/build_ledger.py:1578`. Equal counts take VN's slots one for one. Any other count falls through to the old placement, which puts every print mark at the first slot and drops the rest. Input: `regap(".^[n]» ", '"')` returns `»^[n] `. The same path ships: text `xx homo.^[*]» animal`, edit `(3, 7, "vir")`, print `xx vir" animal` becomes `xx vir»^[*] animal` (`punct_fixed`, no review). The quote stood after the note. Input: text `xx homo.^[*]; animal`, same edit, print `xx vir, animal` becomes `xx vir,^[*] animal`. The semicolon stood after the note. Fix: if a note or markup sits between two slots and `len(slots) != len(marks)`, return `None`.

2. **A longer match supplies a mark the other match never recorded, and that mark is written.** `matches` in `round_trip`, `docs/jst/corrections/build_ledger.py:1674`. Two candidates disagree only on a shared key. A key the shorter one dropped, because it is the last pair at the end of the excerpt, does not count. `max(..., key=len)` then keeps the longer map. Input: text `homo, est animal`, edit `(6, 9, "sit")`, print `homo, sit. animal xxx homo, sit`. Candidates `{0: ',', 1: '.'}` and `{0: ','}`. Shipped edit `(4, 10, ', sit. ')`, text `homo, sit. animal`. The period is only on the earlier copy. Fix: if the candidates are not the same map, return `None`.

3. **A deletion passes while the print still has the deleted word between the same neighbours.** `round_trip`, `docs/jst/corrections/build_ledger.py:1678`, because `matches` at `1674` turns two old hits into no hit. Input: text `homo est animal`, edit `(5, 9, "")`, print `homo est animal sed homo est. animal homo animal`. Old candidates `{0: '', 1: ''}` and `{0: '', 1: '.'}` disagree, so the guard does not fire. Review stays empty and the deletion stands (`homo animal`). Fix: hold when the old window has any candidate, including when those candidates disagree.

4. **A deletion passes while the deleted word is still the next word after the left neighbour.** `round_trip`, `docs/jst/corrections/build_ledger.py:1678`. The guard requires the whole old window, so a different word on the right hides it, and the deleted pair later in the excerpt is enough to pass. Input: text `homo est animal`, edit `(5, 9, "")`, print `homo est bonus sed homo animal`. Output: no review, deletion kept. Fix: hold when the deleted word occurs next to the left neighbour, not only when both neighbours match.

5. **A correct deletion is held because the phrase occurs again later in the excerpt.** `round_trip`, `docs/jst/corrections/build_ledger.py:1678`. Input: text `homo est animal et homo est animal`, edit `(5, 9, "")` (the first `est`), print `homo animal et homo est animal`. Output: review `the print also reads as VN did here: homo est animal`. The deletion at this place is right. The second sentence is what trips the guard. Fix: hold only when an old-window hit overlaps the new window's hit. A later copy should not count.

6. **A note with words between the edit and its neighbour blocks a punctuation fix, and the row is held.** The mask in `round_trip`, `docs/jst/corrections/build_ledger.py:1695`, then `mid` at `1702`. Neighbours are taken from the masked text. `mid` is cut from the original, so the note's words are units and `len(gaps) != len(w) - 1`. Input: text `xx ^[De anima 2] homo, animal`, edit `(17, 21, "vir")`, print `xx vir animal`. The words match. The comma should go and the note should stay. Output: review set, text still `xx ^[De anima 2] vir, animal`. An edit in the middle of a note does rewrite (`^[1. homo sit. animal]`). Fix: find the units of `mid` with the same note mask, so the note stays in the gap string and `regap` keeps it.

7. **The first word of a numbered note is held when only the punctuation differs.** Same widen, `docs/jst/corrections/build_ledger.py:1697`. The window drops the note number. The widen still sees it, so `prev` is `1` and the gap count is one higher than the window. Input: text `xx ^[1. homo est animal] yy`, edit `(8, 12, "vir")`, print `vir, est animal`. `mid` is `. vir ` (two gaps, the window needs one). Output: review set, shipped `xx ^[1. vir est animal] yy`. Fix: do not take a note number as the word before. The span should be the window's own neighbours.

## No finding

- **Glue on both sides, and glue at a section edge.** `window_after_edit`, `build_ledger.py:1518`. `aa prehomoque bb` with `homo` to `vir` is `[aa, previrque, bb]`, edit word `{1}`. `previrque zz` is held. `previrque bb` passes. At the end, `est homoque` keeps `virque` as the edit word. A wrong suffix (`est vir`) is held. A one-word `prehomoque` is the whole edit word.
- **Padding when the column is one section.** `ours_of` in `align_column`, `column_page.py:122`. `pad_first` drops the left extension and keeps the right. `pad_last` does the opposite. `zeta alpha beta eta` drops both pads. A left cut through `^[hello world]` keeps `beta`. A right extension that finishes a note does not drop the real word (`alpha†`, `beta†`).
- **Equal slot counts.** `regap(".^[n]; ", ",;")` is `,^[n]; `. A mark between two spaces (` - `, and `. ^[n]; `) returns `None`.
- **An edit in the middle of a note, and an insertion right after `]`.** The note stays, and a comma inside the note is taken (`^[1. homo sit. animal]`). `xx ^[canis latrat]homo` plus ` non ` ships `xx ^[canis latrat] non homo`.
- **A full match that agrees is held when another place differs on a shared key.** Text `homo est canis latrat`, `canis` to `felis`, print `felis. latrat bene xxx est felis latrat`. Candidates `{0: '', 1: ''}` and `{1: '.'}`. That is the G2 rule.
- **A deletion of the first or last word is held even when the print matches.** `est animal sed` to `animal sed` is held (`sides` is `(False, True)`). The commit states that rule.
- **The tests.** G2 is a real disagreement. G4's chance pair is held with `also reads as VN`. G5 checks the word after `que`. G1 is held because the note blocks the widen, which is what that assertion accepts. G6 keeps `beta`.

## Not checked

Did not run `build_ledger.py`, `test_round_trip.py`, `column_page.py`, or any `main()`, and did not load VN JSON, line data, or the ledger. Did not review `find_replace`, `print_units`, the machine-row branch (`seen`), or a column that spans two sections. The calls above were `window_after_edit`, `regap`, `round_trip`, and `align_column` on inputs typed in the probe.

Continue this thread: grok -c   (in /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn)
