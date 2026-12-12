# Moving text in the JST ledger: design (12-11, read-only study)

Worktree `.claude/worktrees/jst-vn`, branch `claude/jst-vetera-novis`. Nothing tracked was edited. Prototype
`/private/tmp/claude-501/s/089447823467/scratchpad/moves/proto.py` (outputs in `.../moves/out/`).

## 0. Where the data contradicts the brief

1. **Section 11000 holds only chapters 1-9.** Paragraphs 0-5 are the book's preface, 6-19 the Summa of
   cap. 1-4 (antepraedicamenta), and 20-44 the Summa of cap. 5-9 (praedicamenta). The intro and cap. 1-4
   already sit where the print has them: pp. 516-518 are "same" line by line. **Only cap. 5-9 must move**,
   one span. The four p. 518 R runs (18 + 39 + 731 + 54 = 842 words) are that one span. VN's other
   copies of the print's headings got smeared onto the heading lines of p. 518 R.
2. **p. 681 is not a move.** Cap. 10-15 are in their own VN section, 11042 ("TEXTUS POST PRAEDICAMENTORUM",
   type `textus`). It sits between q. 21 (11041) and q. 22 (11043), which is the print's order. The five
   p. 681 runs (L-26 7, L-26+u2 84, R-22 13, R-22+u5 7, R-22+u7 17) are column-foot lines missing from
   `cmp-kraken/lines.jsonl`. Kraken read them (`read-ft2/t1.jsonl` has t1-p0681-L-27..43, the whole of
   SUMMA CAP. 11, and R-23..36, the Habere list, QUAESTIO XX, and "Omissa oppositione ..."), but the line
   build stops at L-26+u2 and R-22+u7. This is work for the column-foot track (hand-boxes.json), not for moves.
3. **The Isagoge summaries (pp. 419-420, 4 columns, ~180 lines) are not in VN at all**: no run, and no VN
   section has "Isagoges, id est". That is a missing-text case (an add), not a move.
4. Someone else is working in this worktree. Since this study began, HANDOFF-JST.md and
   compare_vn_ocr.py were modified and commit 00923a9f48 landed. I touched neither.

## 1. Moves: representation and application

**Spec file, new:** `docs/jst/corrections/moves.tsv`. This is not a hand-fixes action: a hand fix must
match one ledger row, and a move matches none. All keys are VN phrases (VN's vendored text is fixed) and
body line ids, so a move survives rebuilds. The build stops if a phrase is not unique in its tome.

| column | Categories value |
|---|---|
| id | `cat-summa-5-9` |
| tome | t1 |
| cut_from | `## SUMMA TEXTUS ARISTOTELIS DE PRAEDICAMENTIS` (11000, offset 8993; the cut takes the `\n\n` before it, from 8991) |
| cut_to | `Quando, ut esse in tali vel tali tempore.` (11000, ends at 15218 = section end) |
| paste_after | `quae ex dictis manet probata.` (11012 = q. 14 art. 5, ends at 9013 = section end) |
| after_line | `t1-p0564-R-09` ("probata.") |
| target_lines | `t1-p0564-L-10..L-45 t1-p0564-R-10..R-43 t1-p0565-L-00..L-52 t1-p0565-R-00..R-53` |
| why | John 12-11 (plan page, step 6): the summaries follow the print's order |

The cut is 6,227 characters and 865 VN words. The next VN text after it, 11014 "SUBSTANTIA in praesenti",
starts at t1-p0566-L-04, after the q. 15 heading lines.

The build stops unless:
- the cut starts at a paragraph start and ends at a paragraph end or the section's end, so that a
  `##`/`###` heading still begins a line;
- the paste point is a paragraph end or the section's end;
- the paste text is not already in the target section (guard against applying a move twice);
- `after_line` exists, and `map_lines`, working from lines.jsonl's own VN placement and independent of
  moves.tsv, puts the target section's last word on it.

**Ledger, four places:**

a. **Placement (`map_lines` tail, `place_moves`).** Every caller then gets it: build_ledger,
   column_page, and column_runs. The span's VN tokens are taken off every line outside `target_lines`
   (p. 518 R-12 "DE", R-16 "et de illis") and aligned with the target lines' print words
   (`C.opcodes`): equal words go to their line, and a run of VN-only words goes to the line before it.
   This step changes no text. It exists so that John's rulings on p. 564-565 lines make rows:
   compare_tome finds VN words there only through `ln["toks"]`, and today those lines have `vn: []`.
   The report counts the tokens taken off and the target lines that now hold VN words.

b. **Rows inside the span** are made as now, as edits at 11000's original offsets. Today there are none
   (the nearest 11000 edits are at 6642 and 8027, both before the cut). Rows that sit on the span's
   edge are held, with review "check: at a move's edge". An edge row is one whose edit starts at the
   cut start, ends at the cut end, or is an insertion at either end or at the paste point: make_edit
   would put such an insertion on the wrong side of the seam (in 11000 before `## SUMMA`, i.e. back on
   p. 518). The build stops on any edit that crosses the cut boundary.

c. **The move itself is two rows**, kind `moved text`, numbered after every other row:
   - the cut, (11000, 8991, 15218, "");
   - the paste, (11012, 9013, 9013, text).
   `find_replace` makes them last. The cut's find string is the span *as corrected by then*, with o0 and
   o1 shifted by the earlier edits in 11000; edits wholly inside the span count as carried, not as
   clashes. The paste's replace string is that same text. The TSV shows `vn_reads` as "first 6 words …
   last 6 words"; the JSON holds the full find/replace, which VN needs in order to apply it.
   `round_trip` skips both rows, with a stat ("move rows: checked by the move check and the line
   check"): a window of three words says nothing about an 865-word block. `row_gate` lists them under
   "move".

d. **Outputs.** The move is kept out of `ledger-edits.json`: there a deletion edit over [8991, 15218)
   would blank p. 564-565 on column pages. A new file, `scan/work/ledger-moves.json`, holds
   `[{id, tome, src, o0, o1, dst, at}]` at VN's original offsets. `tome_align.ours_of` splices: the
   source section is emitted as corrected(0..o0) + corrected(o1..end), and the target section as
   corrected(0..at) + corrected(src, o0..o1) + corrected(at..end). The edit tags inside the span (green
   or amber) survive. line_status, column_page, and column_runs need no change.

**Site structure.** The paste puts `## SUMMA TEXTUS ...` inside article 11012. VN itself gives cap.
10-15 a section of their own (11042, type `textus`). The find/replace export cannot create a section,
so the text and the line check are identical either way. Whether the site wants a separate section is
a layout question for John later. It does not block this work.

## 2. "VN adds words here" cards (pp. 713, 717) and p. 204

Two **hand-fixes extensions**, each small:
- a new optional column `needs`: line ids that must carry an accept ruling (from any rulings file,
  keyed by the line id, so the ruling belongs to the site). If they do not, the build makes no row and
  counts "hand fix waiting for John's ruling".
- an `add` with an empty `should_read` (a deletion) takes the space *before* the words when no space
  follows them. Without this, p. 713 keeps "suppositis \n\n".
- `line` may list several ids, so that the round trip reads all of the row's lines.

**p. 713 L 14** (after John accepts):
`add  t1-p0713-L-14  match "Et illis suppositis loquimur de dependentia rei ab aliquo extrinseco in specificatione sua."  vn_reads "loquimur de dependentia rei ab aliquo extrinseco in specificatione sua."  should ""  needs t1-p0713-L-14`
(The phrase is unique in t1, in section 11185 at offset 92. Do not key on "loquimur ... sua" alone:
it is also at offset 1523.)

**p. 717 L 45:**
`add  t1-p0717-L-45  match "cum non sit in aliqua re afficiendo ipsam, dicitur subiectum"  vn_reads "in aliqua re afficiendo ipsam, dicitur"  should ""  needs t1-p0717-L-45`
(The bare words also occur at 11185:16173, so the match carries the neighbours.)

In both cases the round trip then confirms the neighbours on the print: "suppositis | SIT" across
L-14/L-15, and "sit | subiectum" across L-45/L-46. It also confirms that the print does not read as
VN did.

**p. 204.** Do not use the move machinery here, and do not trust the rows the rulings make on their own:
- On L-00, compare_tome would likely replace the 18-word run with "ubi". That deletes VN's footnote,
  which sits on the *second* "cap. 6.^[Summa tot. Log. Arist. ...]". Losing it would renumber the
  notes after it in section 9807 that the note rulings key on.
- On L-06..08, emit's "VN has the inserted words nearby" rule would most likely skip the insertion.
- Case-only differences are skipped, so "In" would never become "in".

Follow the t2-p0545-L precedent instead. Once John rules page 28, rebuild and read the rows, skips
(`_vn_has`), and held-unread entries on L-00 and L-06..08. Then write:
- `drop` entries for any row the rulings made there;
- `add t1-p0204-L-00`, all in section 9807, vn_reads `Enuntiat. cap. 6. In sententia S. Thomae clare constat, quod haec divisio sit essentialis et univoca. Tract. de Enuntiat. cap. 6.^[Summa tot. Log. Arist. tr. 6. c. 6. (Pa XVII. 87 a).] postquam` → `Enuntiat. cap. 6.^[Summa tot. Log. Arist. tr. 6. c. 6. (Pa XVII. 87 a).], ubi postquam`. This keeps the note, drops the doubled citation, and adds ", ubi".
- `add t1-p0204-L-06 L-07 L-08`, vn_reads `quid».` → `quid». Igitur in sententia S. Thomae clare constat, quod haec divisio sit essentialis et univoca.` The stop and quotation marks follow John's ruled text.
- Put `needs t1-p0204-L-00 t1-p0204-L-06 t1-p0204-L-07 t1-p0204-L-08` on both adds, so that half a
  transposition can never ship.
- Change `row_gate`'s "five-word runs of the insertion" test to read the section *after all rows are
  applied*. Otherwise it flags this pair forever and still misses a real duplication.

## 3. Prototype run (scratch only: the move spliced into ours_of, then line_status t1)

| | before | with the move |
|---|---|---|
| runs | 14 (2,006 words) | 10 (1,164 words); the four p. 518 R runs are gone, no new run |
| differ, kraken | 1,769 | 1,710 |
| same, kraken | 74,585 | 74,749 |

- p. 564: 60 lines go from differ to same, and 2 from heading to same.
- p. 565: was not compared (no VN words; listed in -cols). Now 102 same, 4 differ, and 1 empty (margin "40").
- p. 518 R-10..19: heading or empty, with none of our words.
- No line outside pp. 518, 564, and 565 changed status.

**Reading differences left for cards:**
- 564 L-17: VN QUOAD PRIMUM, print QUANTUM AD PRIMUM
- 564 L-38: parantur / parentur
- 565 L-46: difficilis / difficile
- 565 L-50: difficile / dificile
- 564 R-33, 565 R-29, R-48: kraken's stray margin letters ("o", "so")
- 564 R-36/37: kraken ran "sciperemagisnecminus" together
- 564 L-11: the split heading ("ESUMMA TEXTUS ARISTOTI" / "TELIS DE PREDICAMENTIS 1") puts our
  "SUMMA TEXTUS ARISTOTELIS DE PRAEDICAMENTIS" on L-11, status heading

## 4. Success criteria (machine-checkable)

**build_ledger.py**
- exit 0; "edits applied cleanly: N of N", with N = the current count + 2 move rows + the hand rows added.
- held for review: the count does not rise.
- Row gate: no new entry except the move rows (listed under "move").
- A new report line: `moves: 1; cat-summa-5-9 cut 11000[8991:15218] 865 words -> end of 11012; anchor
  t1-p0564-R-09 confirmed by lines.jsonl; span tokens taken off K lines outside the target; target
  lines holding VN words: M of 177; ruled target lines with none: 0`.
- **The build fails** if a ruled line in a target range has no VN words, or if any edit touches a move's edge.
- Self-test, after all rows are applied to the copy: the span's first and last 8 words occur exactly
  once in the tome, in 11012, and not in 11000. The tome's word count changes by exactly the non-move
  rows' word delta.
- Hand fixes waiting for a ruling are reported, never silent.
- Determinism: a second build leaves `git status` unchanged.

**line_status t1**
- The runs after t1-p0518-R-12, R-13, R-16 (both), t1-p0204-L-00, t1-p0713-L-14, and t1-p0717-L-45 are
  gone: 14 → 7 runs. The set of `after` ids is a subset of the old set.
- Every line of p. 564 L-11..45, R-11..43, and p. 565 L and R has a status, and none is empty with
  print words. At least 160 are same (prototype: 164 of 177) and at most 10 differ. 565 L and 565 R are gone from -cols.
- p. 204 L-00 and L-06..08 are same or punct; p. 713 L-14 and p. 717 L-45 stay same.
- Per-id status diff: only ids on pp. 204, 518, 564, 565, 713, and 717 change.

## 5. Risks: green while wrong

1. **Comparing a thing to itself.** Any "the paste equals the cut" check is true by construction. The
   independent checks are the line check against the print (the runs vanish, p. 564-565 read same)
   and the after_line anchor taken from lines.jsonl's own placement.
2. **A move applied twice.** If the export rows, ledger-moves.json, and a later VN JSON that already
   holds the move all apply, the text is doubled. Guards:
   - ours_of and the build assert that the cut phrase is in the source and not in the target before
     splicing;
   - the move never goes in ledger-edits.json.
3. **Text lost or misplaced at a seam.** Cases:
   - an insertion at the cut start lands in 11000, on p. 518;
   - an edit that crosses the cut makes corrected() widen it into both pieces, so its text appears twice;
   - the `\n\n` is dropped and a heading fuses with "probata.".

   Guards: the stops in §1b and the paragraph-boundary rule.
4. **Silent skips of John's rulings.** "ruled lines with no VN words near them" and "skip: difference at
   the window's edge" are stats only. In a target range, or within two lines of a seam, they must fail
   or be listed. compare_tome's 120-token window filter does keep 11012 and 11000 words out of one
   window, but it would drop the print words of the seam's other side.
5. **Notes.** Footnote rulings key on [section, note, word] in VN's original text, so the moved
   heading's note ("Categ. c. 5. (2 a 11 – 11 b 14).") keeps its key. But notes_lines.py may look for
   that note's printed footnote on p. 518 instead of p. 564. Check before ruling notes there.
6. **tome_align.py has a closed review gate**: the handoff says its next change needs its own review.
   This splice is that change.

## 6. Files that change

- `docs/jst/corrections/build_ledger.py`:
  - load_moves, place_moves (in map_lines), the move rows;
  - find_replace handles the cut and paste;
  - round_trip skip with a stat;
  - edge guards;
  - self-test move checks;
  - writes ledger-moves.json;
  - hand_fixes: `needs`, several line ids, deletion spacing;
  - row_gate on corrected text;
  - about 150 lines.
- `docs/jst/corrections/moves.tsv`: new, 1 row.
- `docs/jst/corrections/hand-fixes.tsv`: +2 now (pp. 713 and 717, gated); p. 204's drops and 2 adds
  after page 28 is ruled.
- `docs/jst/review/tome_align.py`: ours_of splice, about 20 lines. Plus a case in
  `docs/jst/review/test_tome_align.py`, written to fail first: a span cut from section A and pasted at
  the end of section B, with an edit inside it.
- Not changed: lines.jsonl (no line-build rerun), line_status.py, column_page.py, column_runs.py.
- Regenerated outputs: vn-corrections.{tsv,json}, held-review.tsv, row-gate.tsv,
  scan/work/ledger-edits.json, ledger-moves.json (new), and line-status-t1*.jsonl.
