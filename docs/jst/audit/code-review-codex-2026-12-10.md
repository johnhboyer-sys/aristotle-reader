# JST correction ledger audit

The working TSV and JSON contain **2,244 rows**. `HEAD` contains the **2,243** in the brief. The only added edit is the known bad `reperiri → reperiru`, restored in both working exports despite the hand drop. Row numbers below refer to the working TSV. After row 2192, subtract one to locate the same row in `HEAD`.

I screened all 2,244 rows, including 510 with a `John` basis. The screen found 152 rows with a print-side alphabetic form absent from both Latin word lists, excluding Roman numerals and allowing no credit for recurrence in VN. Of these, 145 had such a form longer than three letters, and 27 of those 145 appeared in `row-gate.tsv`. I also checked eight exact two-to-one or longer word joins, five rows with heading or numeral tokens, six net losses of two or more word tokens, 169 net gains of two or more, and all 118 rows whose status starts `check:`. These are screening counts. The findings below distinguish defects the saved text proves from readings that need the ink.

## Findings, most harmful first

### 1. The ledger merges readings from different lines into edits that can duplicate or replace good text

- **What.** An edit can borrow unruled print text, reuse a print passage already claimed by another row, and still carry a John basis.
- **Where.** `docs/jst/corrections/build_ledger.py:792–895`, `compare_tome`; `:1018–1063`, `emit`; `:1215–1217`, `machine`; `:609–617`, `Ledger.overlaps` and `Ledger.take`.
- **Evidence.** Row **1453**, `t2-p0370-L-36` through `-39` and `-41` through `-42`, inserts a passage containing `vel e contra. In corporibus autem, etiamsi`. Row **1454**, `t2-p0370-L-40`, replaces `quod circumscriptive illas partes deberet locare` with `vel e contra. In corporibus autem, etiamsi`. Applying both puts the same print phrase in two places and removes the VN clause. The earlier audit identified the placement fault on this page. The current pair of edits shows the duplicate it now produces. On Page 4, row **1808**, `t2-p0543-R-04`, makes `possit ex sola motio`. The saved next lines read `possit ex sola | impressione principalis agentis in- | strumentaliter operari`. The insertion stops at a shared word and resumes VN’s different sentence. Row **1807**, `t2-p0543-R-01` and `-04`, also leaves VN’s comma in `causa principali, an vero`, where John’s saved reading has a semicolon.
- **Failure scenario.** John accepts one line beside an omission or a bad placement. The diff extends the edit through kraken’s lines and anchors on a word such as `sola`. An independent machine row can reuse the same print passage because overlap checks track VN positions only.
- **Count.** Two rows produce the p. 370 duplicate. Two rows produce the p. 543 mismatches. **55** current rows explicitly borrow unruled kraken text, of which **2** appear in the row gate. That count omits unruled halves of joined words because one ruled half makes the whole unit count as ruled at `:837–838`.
- **Fix.** Keep provenance for each print fragment, including each half of a split word and each boundary mark. Check both VN and print spans for collisions. Where a diff reaches unruled text on either side, put the full passage on one review card and confirm the join back to VN before exporting it.

### 2. The row gate misses flagged edits, and the self-test passes them

- **What.** The export treats `check:` as a note, while the row gate suppresses some of the same rows and its repeated-passage test cannot match.
- **Where.** `build_ledger.py:1035–1069`, `emit`; `:1233–1263`, `machine`; `:1478–1506`, `row_gate`; `:1567–1611`, `self_test`; `:1725–1753` and `:1774–1785`, `main`. The space-stripping fold is in `docs/jst/compare/compare_vn_ocr.py:26–30`.
- **Evidence.** There are **118** `check:` rows in the working export and **117** in `HEAD`. Only **29** appear in the 32-row gate. None of the **12** working rows with `check: print reading may be a misprint VN emended` appears there. Examples beyond the known `reperiru` include **399**, `t1-p0427-R-08`, `analogia → analogari`, and **1104**, `t2-p0121-L-28`, `tendentibus → tendentiis`. In the five-word test, the section becomes one string with no spaces, then the gate looks for a string with four spaces. A token-based check found one current match, row **1319**, from `t2-p0289-L-15` through `-18`. The shared words are part of a citation, so the match alone gives no reason to drop that row.
- **Failure scenario.** A doubtful reading gets a `misprint` status, which suppresses the unknown-word warning. Both exports receive the edit before the self-test runs. The test finds the target string once and counts the edit as applied. I ran `self_test()` in memory on the working exports. It passed **2,244 of 2,244**, including the known bad row **2192**.
- **Count.** **89** working `check:` rows are absent from the gate. I found no repo path that turns `row-gate.tsv` or the body ledger’s `check:` rows into a review queue. The status is visible in the TSV and JSON to anyone who opens them. Five existing cards were pruned as `ledger` on lines that now carry a `check:` row, including **1359** and **2021**. Three of the five now also have hand fixes.
- **Fix.** Give every unresolved `check:` row a review destination and keep it out of the applicable export until resolved. Match five-word runs as tokens. Validate the staged exports before publishing them together, including the expected effect of each active hand fix.

### 3. A transposition can become a one-sided insertion

- **What.** The ledger accepts an insertion even when the same word already sits nearby and the print has moved it.
- **Where.** `build_ledger.py:868–895`, `compare_tome`; `:1165–1204`, `machine`; `:1004–1017`, `emit`; `:1492–1497`, `row_gate`.
- **Evidence.** Row **925**, `t1-p0851-L-20`, `∅ → prudentiale`, changes `sed iudicium prudentiale` to `sed prudentiale iudicium prudentiale`. John’s saved reading and kraken both say `prudentiale iudicium ex speciali`, with one copy. The gate lists the rare form and gives no warning about the duplicate. Row **97**, `t1-p0179-R-16`, `∅ → ex hac parte`, leaves VN’s `non` in `non repugnat ex hac parte`, although both saved readers have `Unde repugnat ex hac parte`. That second case changes the sense and needs the ink to settle the reading.
- **Failure scenario.** The diff finds print text before a shared anchor and treats it as an insertion. Its matching deletion sits at the edge of a ruled span or comes from a machine verdict that describes only the added words. The insertion passes alone.
- **Count.** One additional transposition proved by the saved ruling. The nine earlier word-order hand fixes still apply. **220** current machine rows have empty `vn_reads`. At least three carry a live warning about a separate VN phrase the reader lacks, including rows **97**, **782**, and **1181**.
- **Fix.** Replay both sides of each candidate insertion over the full line and its neighbors. If the same word moved, make one edit that moves it. If the added phrase comes with a disputed deletion, send both to review together.

### 4. The ledger can write punctuation that the saved reading contradicts

- **What.** The editor often changes only the word span, leaving VN’s old punctuation or cutting the note at the wrong point.
- **Where.** `build_ledger.py:709–751`, `make_edit`; `:842–906`, `compare_tome`; `:1073–1096`, `emit_punct`; `:1233–1257`, `machine`; `:1298–1322`, `notes`.
- **Evidence.** Row **1019**, `t2-p0053-R-34`, `Philosoph → Philosopho`, writes `ex Philosopho., lect.`. Its saved source reads `ex Philosopho, lect.`. Row **146**, `t1-p0204-R-04`, `∅ → ergo etc.`, writes `totaliter. ergo etc.` despite John’s `totaliter; ergo`. In the notes, **1933**, `t2-p0677-L-n00`, `(III. → (111`, writes `(111. a 11)` where John and both saved Opus reads have `(111 a 11)`. Row **1252**, `t2-p0240-L-n00`, `ita … → si ... contineat.`, writes `si ... contineat …`. Row **172**, `t1-p0225-L-n02`, `et → et esse.`, writes `positivum et esse] esse.` even though its hand verdict explicitly says the note stops short and the print has `positivum et esse.`.
- **Failure scenario.** The reading gives new words and new punctuation. The edit slices between the first and last word units. A VN mark just outside that span survives, or a note-closing bracket stays between two copies of a word. The self-test checks the unique `find` string and passes the result.
- **Count.** Five direct mismatches above, plus row **1807** in finding 1. **12** machine rows report that punctuation also differs. Some keep legitimate VN note marks, so the status alone does not establish an error.
- **Fix.** Compare the actual replacement with the accepted passage, including its boundary punctuation. Preserve note anchors and formatting by explicit rule. Where a change touches a note boundary, test the full note and the words immediately outside it.

### 5. Word joins and section labels can pass as ordinary word changes

- **What.** A line break can supply enough evidence to fuse two words, and a one-for-one substitution can bypass the heading guard.
- **Where.** `compare_vn_ocr.py:244–251`, `ocr_tokens`; `build_ledger.py:482–514`, `print_units`; `:550–584`, `repair_splits`; `:971–995`, `emit`; `:1133–1164` and `:1223–1257`, `machine`; `docs/jst/review/prune_queue.py:85–95` and `:145–150`, `heading_broken` and `main`.
- **Evidence.** Row **1078**, `t2-p0108-L-25`, `ex parte → exparte`, cites an Opus line ending in `ex-`. The next saved line starts `parte actualitatis`. The hyphen at the line break provides no evidence that the phrase is one word. Row **368**, `t1-p0407-L-21`, `vi talis → vitalis`, produces `ex vitalis nominis`. A word-list hit for `vitalis` misses the spacing and grammar problem. Rows **429** and **663** also fuse pairs across a break, though `quaenam` and `utpote` are plausible readings. The heading scan found five current numeral or label candidates, all in footnotes. I found no second body `ARTICULUS`-style row in the current export. The existing heading hand fixes demonstrate two ways the rule can fail again, a label swap within one section and a heading attached to a mixed-case body replacement.
- **Failure scenario.** Kraken ends a line with a hyphen. The next listed line supplies a word, and the join passes downstream as a single unit even if a line intervenes or the break falls between words. Separately, `emit` tests for a section crossing or unequal token counts. A single label in place of a single VN word within one section passes both tests.
- **Count.** Eight exact joins in the working export. Three coincide with a whole-token move across a line boundary. The number of wrong joins needs the ink. The two known body-heading fixes still suppress their targets.
- **Fix.** Carry the original line-break evidence through to the row and require evidence for lexical joining. Detect standalone print labels before word alignment, using layout and VN section metadata. Keep mixed body-and-label edits out of the export until the label’s role is settled.

### 6. Pruning can leave a misplaced-word card in view or hide the only prompt to recheck a row

- **What.** Pruning tests a card against a projected edit and applies asymmetric checks to words moved across line boundaries.
- **Where.** `compare_vn_ocr.py:292–332`, `place_vn`; `prune_queue.py:41–65`, `split_only`; `:128–179`, `main`; `docs/jst/review/tall_crops.py:23–30` and `:48–65`, `tall_box` and `main`; `build_ledger.py:1629–1636`, `main`.
- **Evidence.** On Page 16, `t1-p0248-R-17` ends its VN card with `aut`. The reader ends at `v. g.`, and `R-18` opens `aut quolibet`, where VN opens `quolibet`. The two lines have the same words in the same order. The current card survives. Conversely, `split_only("est ratio", "et est ratio", "haberet", "", "", "haberetica")` returns true. The rule can mistake the end of a different word for the displaced `et`. Pages 9 and 10 show the other failure: `t2-p0325-L-16` and `t2-p0857-R-38` were pruned as `ledger` even though rows **1359** and **2021** still say the print reading may be a misprint. That pruning test checks whether applying the row makes the card agree with the reader, which can be the same reading the row came from.
- **Failure scenario.** A whole word moves from the end of one VN line to the start of the next print line. The tail tests require a hyphen so the first card survives. For an existing row, a matching first-occurrence substitution can remove the card even if the edit is doubtful. If a prune run refreshes VN text but drops zero cards, `--write` never saves the refreshed text. The ledger also discards the saved ruling `base`, so it cannot tell John ruled against a different set of VN words.
- **Count.** **31** current Page 16 cards match the adjacent-line test after folding words. That is a review count, since folding drops case and marks. One more match elsewhere is on the excluded diagram page. Of **12** saved `ledger` prunes, **5** intersect a current `check:` row. Five effective accept IDs with ledger rows have a token-level base change, covering six rows. Those moves need individual review before calling any of the six wrong. Page 6 also has an overlap sibling, `t3-p0400-R-35` and `-36`. The boxes overlap by 15 pixels, and the second card’s kraken line is `bpissp, aus, it. pregirt. fus ipst-.`.
- **Fix.** Check both neighboring lines as a pair with whole-word boundaries and preserve any independent punctuation or case difference. Route overlapping boxes to a passage card. Prune for an existing edit only when its resolved status, occurrence and input version agree. Save refreshed cards even when none drops, and check John’s saved base before applying a ruling to a changed placement.

### 7. Several coverage checks can skip work and still report success

- **What.** The pipeline tests whether some work ran, but it can silently lose an input verdict, an OCR prediction, or a needed continuation.
- **Where.** `build_ledger.py:1108–1113` and `:1166–1204`, `machine`; `:1686–1700`, `main`; `docs/jst/sweeps/read_unread.py:87–97` and `:121–141`, `main`; `docs/jst/sweeps/unread_adjudicate.py:153–188`, `decide`.
- **Evidence.** `machine` continues before incrementing its read count when an ID is absent. Its insertion check copies `r` at `:1131`, then tests `x is not r` against the original records at `:1200`. The current verdict can therefore count as another verdict. Any empty VN span can excuse an unrelated insertion through the empty-list equality at `:1198`. Separately, `main` labels a differing accepted line with no row as “placement” without testing the neighbor or the reason the edit was skipped. `read_unread` treats any saved record for a page as proof the whole page is done and uses `zip` without checking prediction count. `decide` skips missing Opus reads and writes verdict files before checking whether it examined anything.
- **Failure scenario.** An OCR call returns one prediction for a two-line page. `zip` saves one line, the retry skips the page, and the run prints `done`. A partial Opus batch can likewise publish fewer verdicts than it owes. A machine insertion with a second insertion elsewhere in the line can lose its warning because the verdict’s empty VN span appears to explain both.
- **Count.** I found **zero** missing primary reads or requested hyphen-continuation reads among the **117** saved unread flags. The saved unread input and read files each have **1,679** records. Current impact of the machine identity bug and missing-ID skip is unknown. It needs per-verdict accounting.
- **Fix.** Check coverage by stable input ID, validate complete output before publishing, and give every skipped verdict a reason and destination. Match sibling verdicts by their original identity and exact spans. Count an accepted line as placement-only only after a neighbor comparison establishes that.

### 8. Hand fixes mostly work, but they can preserve stale reasons and leave earlier conflicts in force

- **What.** The hand-fix pass changes rows after the main comparisons, so it cannot undo earlier skip decisions and does not recompute review status.
- **Where.** `build_ledger.py:1049–1070` and `:1215–1217`, `emit` and `machine`; `:1393–1472`, `hand_fixes`; `:1683–1685` and `:1715–1719`, `main`.
- **Evidence.** I checked all **38** entries against the saved outputs. **37** have their expected visible effect. The exception is `hand-fixes.tsv:45` in the working export only. Row **2192**, `t3-p0262-L-36` and `-37`, restores `reperiri → reperiru`. The read-only diff against `HEAD` shows the same added edit in both exports, so this is evidence of an export mismatch with the hand-fix rules. It does not show `hand_fixes()` failing to match. The p. 545 hand add, row **1811**, removes the old period, paragraph break and comma as intended. Row **1363** preserves `q. 1. § *Ex dictis*`. Row **95** keeps `Ita`, and **514** keeps `voce`. Four moves to or adds in the misprint list have no export edit. Some hand-corrected rows retain warnings about text they no longer write. Row **1350** is `clare → clarae`, but its status still warns about `QUÆSTIO XIV DE MOTU ET ACTIONE`.
- **Failure scenario.** An automatic row claims VN units and suppresses a competing verdict. A later hand drop removes the row, while the earlier verdict stays skipped. A respan can also leave its old status attached to the revised edit. A unique `should_read` plus a column prefix verifies that one row matched, with no check of its original VN reading or exact source IDs.
- **Count.** One working export exception and at least four inherited warnings whose cause the hand fix addressed, rows **1044**, **1350**, **1363**, and **560**. The number of valid verdicts blocked by a later hand drop is unknown. The hand fixes still cover recurring classes relevant to Pages 6–23, including moved words, OCR fragments, label bleed, and omitted text at a window edge.
- **Fix.** Verify hand fixes against both sides and exact source IDs. Apply exclusions before arbitration, or reconsider affected verdicts after a drop or respan. Recompute the review reason from the final edit and assert that each active hand fix has its intended effect in the published files.

## Suspect rows that need the page image

These are the readings I would put back against the page. Findings above already give the rows whose failure the saved text proves.

- Row **97**, `t1-p0179-R-16`, `∅ → ex hac parte` — needs the ink. Both saved readers omit VN’s `non`, which the insertion leaves in place.
- Row **110**, `t1-p0184-R-31`, `non-homo → nonhomo` — needs the ink. The sources split at `non- | homo`, so they do not establish word division.
- Row **150**, `t1-p0207-L-04`, `hypotheticae → hypotheticales` — needs the ink. The split reading supplies an unlisted form and never reaches the row gate.
- Row **151**, `t1-p0207-L-33`, `hypotheticae → hypotheticalis` — needs the ink. The accepted form is absent from both lists and the gate leaves it out.
- Row **174**, `t1-p0226-R-22`, `et extra omne genus distantur → quia dantur` — needs the ink. The edit drops three net words and depends on unruled `dantur` on `R-23`.
- Row **184**, `t1-p0248-L-33`, `Prioreos → Priorum eos` — needs the ink. John confirms `Priorum` and unruled kraken supplies `eos`.
- Row **212**, `t1-p0264-R-24`, `∅ → non` — needs the ink. It creates `ly non non est`. The saved readers also show the double, so it could be a real print reading.
- Row **361**, `t1-p0404-R-32`, `∅ → est` — needs the ink. It creates `id est communicabiliter est`.
- Row **368**, `t1-p0407-L-21`, `vi talis → vitalis` — needs the ink. The join makes `ex vitalis nominis`.
- Row **399**, `t1-p0427-R-08`, `analogia → analogari` — needs the ink. The split reading makes `aliqua analogari in ratione entis`.
- Row **429**, `t1-p0449-L-19` and `-20`, `quae nam → quaenam` — needs the ink. A whole word moves across the break and the join may simply reflect the break.
- Row **663**, `t1-p0644-L-34`, `ut pote → utpote` — needs the ink. The next line opens with `pote`, which VN parks on the previous line.
- Row **782**, `t1-p0725-L-06`, `∅ → ergo` — needs the ink. The resulting phrase keeps VN’s `quod eo`, which both saved readers lack.
- Row **1047**, `t2-p0092-L-02`, `illa existentia non convenit mediante forma; ergo potest existentia provenire ab alio quam a forma → divinitus suppletur per subsistentiam Verbi` — needs the ink. It removes ten net words and borrows `Verbi` from `L-03`.
- Row **1077**, `t2-p0105-R-34`, `eductio est productio quaedam actuum → actum` — needs the ink. It removes four net words of a quotation and leaves `quod actum extrahi`.
- Row **1078**, `t2-p0108-L-25`, `ex parte → exparte` — needs the ink. The saved `ex- | parte actualitatis` gives only a line break as evidence for the join.
- Row **1104**, `t2-p0121-L-28`, `tendentibus → tendentiis` — needs the ink. The unlisted ending gives `positivis tendentiis ad obiecta` and is absent from the row gate.
- Row **1123**, `t2-p0132-L-44+u1`, `substantialis → substantiali` — needs the ink. The saved readers give a different ending and note-mark placement. The edit keeps VN’s comma and note.
- Row **1181**, `t2-p0187-R-19`, `∅ → determinato` — needs the ink. Its own status says Opus lacks VN’s `fiunt`, which the insertion leaves in place.
- Row **1359**, `t2-p0325-L-16`, `dubia → dubiola` — needs the ink. The row still carries the misprint warning and the duplicate review card was pruned.
- Row **1671**, `t2-p0465-L-25`, `hora → horae` — needs the ink. The edit gives `v. g. horae, movebit`, and the saved source gives `horæ.`.
- Row **1798**, `t2-p0538-R-28`, `conclusionem supra dictam, quia motio simultanea → concursum simultaneum` — needs the ink. The row removes four net words across two lines and changes the structure after `per`.
- Row **1898**, `t2-p0647-R-33`, `speciei → specie` — needs the ink. The second half comes from a short line and the edit gives `primae specie`.
- Row **2021**, `t2-p0857-R-38`, `dissidentis → dissimilaris` — needs the ink. The row still carries the misprint warning and the duplicate review card was pruned.
- Row **2210**, `t3-p0326-L-n05`, `∅ → Pa VIII. 513` — needs the ink. Both saved reads give `Pa VIII. 513 b.` alone, but the edit makes `*Pa* VII. 157 Pa VIII. 513 b.`. Check whether the whole reference should be replaced.

## What I did not check

I inspected no page images and ran no rebuild or queue writer. I checked the saved effects of the hand fixes without regenerating their pre-fix rows. I did not verify every correction against its full print passage, audit OCR model accuracy, or test the browser review UI. The adjacent-line screen covered saved queues with usable line records. Its counts exclude cases that require reconciling larger shifts, gaps, or page breaks. I made no repository changes.

Codex session ID: 01a262ae-e682-7921-b206-1d8ca2b5755c
Resume in Codex: codex resume 01a262ae-e682-7921-b206-1d8ca2b5755c
