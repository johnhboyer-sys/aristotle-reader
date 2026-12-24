# Rhetoric: where books II and III begin

Book II begins at **1377b16** (Ἐκ τίνων μὲν οὖν δεῖ καὶ προτρέπειν) and book III at
**1403b6** (Ἐπειδὴ τρία ἐστὶν ἃ δεῖ πραγματευθῆναι). From June to December 2026 the
manifest had 1378a16 and 1404a6.

**Why it was wrong.** The boundaries were read from the Greek TEI's book divisions. Both
open mid-column, so the TEI gives the line there and no page; the first page milestone
inside each division is the next column's. The leftover pieces failed the alignment
check, and four of them were put on an allow-list as a difference between Freese and the
Greek. There was none.

**What it cost.** The Greek of 1377b16-1378a15 stood at the end of I.15 and that of
1403b6-1404a5 at the end of II.26. Freese's English for 1377b16-32 (227 words) and
1403b6-36 (382 words) had no Greek beside it and was dropped. Roberts lost nothing, but
the ends of his I.15 and II.26 were stretched over the Greek of the next book.

**What holds it.** `pipeline/tests/test_rhet_book_starts.py` compares the built books with
both sources word for word, and rebuilds the old boundaries to see that it notices. The
allow-list is gone, so stage 2 fails on any unpaired column.

**The level columns.** `level.py` (run once, safe to run again) moved Freese's anchors in
II.1 by 511 words and III.1 by 452, and added 61-76 anchors for the reopened lines in each
translation, read by hand and not by a model run. The other chapters did not move. A fresh
reader who had not seen them read 80 at random (20 a chapter and translation): 73 the same
word, 4 within two words, 3 further off (two in Freese II.1, one in Roberts II.1). All 281
were then held against the new word links below: 9 were over two words off, 4 of them fair
readings of the same phrase. In all, two anchors were moved and five taken out.

**Old links.** `/Rhet/book/1?loc=1377b:20` and `/Rhet/book/1#1378a5` go on to book II
(`app/src/lib/moved-line.ts`). Only the Rhetoric's pages carry the check, and the rest
of the code loads only when the linked line is not on the page. The desktop app does not do this.

**Word hover.** The site does not read these links yet. The chapters whose Greek changed
were aligned again on 2026-12-23 by the same prompt (v6) and method, 14 prompts:
`Rhet-01-15-*-p5`, `Rhet-02-01-*`, `Rhet-02-26-*`, `Rhet-03-01-*` in
`docs/mockups/2026-11-18-word-hover/production/fable/out/`. I.15 has five parts now, not
six, and II.26 one, not two; parts 1-4 of I.15 did not change. Cut and prompt from the book
files of this branch, not the ones listed in `src-2026-12-11.sha256`.

## The other works, checked the same way (2026-12-23, read only)

47 works, on a build of main (`d0f8647`) whose Rhetoric files equal the live ones.

- **Book starts.** Every book of the 17 other multi-book works that have a Greek TEI opens
  with the words its TEI book division opens with, bar spelling, the Problemata's printed
  titles, and the Prior Analytics (its TEI file also holds the Posterior, so its two
  openings, 24a10 and 52b38, were read by eye). The Magna Moralia (1181a24, 1198b24) and
  De Plantis (815a10, 822a12) have no TEI and were read by eye. None is wrong.
- **English.** Each of the 61 other public translations was compared with its source file
  by runs of five words, down to single words. All that is missing is the source page's own
  furniture: site menus, title lines, "Part 12", "THE END", the text description of two of
  Ostwald's diagrams. Notes were left out for the Perseus Ethics.
- **One stray line.** Metaphysics I ends, at 993a29, with "Α ΕΛΑΤΤΟΝ", the printed title of
  the next book. Its text ends at 993a27. Not fixed.
- **A list to clear.** `manifests/Pol.yaml` still allows eight unpaired columns that the
  build does not have; the public manifest has no such list. It would hide this same fault.
