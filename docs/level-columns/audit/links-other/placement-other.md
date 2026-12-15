# Where do the interpolated English ticks belong? Word links, Topics/SE, NE, Poetics

Read-only audit, 2026-12-07. Nothing under `sources/`, no builds, no API calls. Scripts and outputs are stdlib Python in this folder.

## Method (same as the parent audit's `place.py`, so results compare)

I read `../place.py` (the Categories/De Interpretatione/Analytics agent's script) and copied its constants and logic: GAP 7, SNAP 3, the clause and sentence punctuation classes, the run weight, the bulk-clause start, and the same/near/differs classes. `placement-from-links.md` did not exist when I started, so I could not compare numbers with it.

For each Bekker line L that has a tick in a chapter cut:

1. Collect the English words in Literal links (Opus unit `lit`) whose unit holds a Greek token of L. A unit belongs to the line holding most of its tokens.
2. Split them into runs. A new run starts when two linked words lie more than 7 words apart or a `. ; : ? ! -` mark falls between them.
3. Weight each run by the Greek tokens of L that its words carry (a unit's tokens are shared out over its words). The heaviest run is the bulk. Ties go to the earlier run.
4. Start = first word of the bulk run. If the run's median word sits in a later clause (a `, ( " ` or stop precedes it), move to that clause start. Then back up at most 3 words to a clause start if the words passed are unlinked or linked only to L.
5. Current tick = first English word at or after the tick offset (taken from the cut's own tick list, which I replayed from `build/dist` to recover each tick's page).
6. Class: **same** if the two words lie within 2 words; **near** if within 6 words with no strong stop between; else **differs**. **Agree = same + near.** Strict "same clause" (no `, ; .` between) and "same sentence" are reported too.

Loose links were also run (`out/*-loose.json`). They move agreement by 0 to 3 points, so Literal is the headline.

Caveats. Opus only, no Codex cross-check (Top/SE, Ethics Ross and Peters, Poetics are all Opus-only). Butcher and Fyfe have about 15% empty units (the handoff suspects text differences for Butcher). One Opus run each; links are unverified by John.

## Do the cuts still match the current English?

Yes, all of them. I rebuilt every cut from `build/dist/<work>/book-NN.json` with the logic of `production/cut.py`, and compared words, Greek token ids, tick offsets and real flags with the stored cut: Top 83, SE 34, EN 114 (Peters), Poet 26 cuts for each translation, **0 mismatches** (`cut_vs_dist.json`). All 7 translations' Opus output files were present. The cut copies in `~/Developer/word-hover-cuts/` equal the worktree's cuts.

## Control: how far to trust link placement

Controls are gloss-aligned translations whose ticks are real. Line-1-of-page ticks are left out of the headline: the gloss pipeline pins them to the chunk start by construction, so they are not verified placements (see the column-start audit).

| Control | Ticks (non line-1) | Same | Near | Differ | Agree | Strict same clause | Same sentence |
|---|---|---|---|---|---|---|---|
| Top / Pickard-Cambridge (line-bulk batch) | 936 | 555 | 168 | 213 | **77.2%** | 66.8% | 87.3% |
| SE / Pickard-Cambridge (pre-bulk, Jun) | 309 | 148 | 56 | 105 | **66.0%** | 57.0% | 74.4% |
| Poet / Fyfe (pre-bulk, Jun) | 225 | 109 | 53 | 63 | **72.0%** | 61.3% | 79.6% |
| Pooled | 1470 | | | | **74.1%** | 63.9% | 83.4% |

Median distance between link proposal and verified tick: 1 word (Top), 3 words (Fyfe). The proposal falls later than the verified tick 494 times in 537 off-by-more-than-zero cases in Top: the link method leans late.

**Hand check of 12 control "differs" rows** (6 Top, 6 Fyfe; `handcheck_controls_dump.txt`). The verified anchor sits on the line's first words in most of them; the link proposal sits on the clause that holds more of the line's Greek.
- Link is right under the bulk rule or the anchor is a line off: 7 (Top 134b35, anchor a whole line early; Top 138b20 and 145a30, bulk in the later clause; Fyfe 1454a35, 1456b35, 1459a5, 1454b20).
- Two clauses of about equal weight, either defensible: 4 (Top 143a30, 160b10; Fyfe 1460b5, 1460a35).
- Link overshoots, verified is right: 1 (Top 135b30, link 8 words late).
- Verified clearly right and link clearly wrong: 0.
So the 74% figure understates link placement against the owner's rule, but it also shows the bulk-clause step can run a clause late when two clauses weigh about the same.

**Line-1 ticks in controls.** Agreement is only 21 to 30% (Top 21.4, SE 30.0, Fyfe 26.7). I hand-read 4 Top rows (153a1, 126a1, 162b1, 134a1): in all four the "verified" tick is at the chunk start, 9 to 26 words from where the Greek line begins, and the link proposal is right (within a few words). This is the column-start fault seen from the links side. An anchors file cannot move it, because the English is cut at the chunk start.

## Targets

"Examined" = ticks with a proposal and a Greek line in the cut. Skipped: no link at all, or the tick's line is not in the chapter's Greek (a tick at a chapter edge).

| Translation | Ticks | Examined | Skipped | Non line-1: agree / differ | Agree rate | Same sentence | Line-1: agree / examined |
|---|---|---|---|---|---|---|---|
| Top / Owen (`ross`) | 993 | 986 | 5 no links, 2 off-chapter | 279 / 584 (863) | 32.3% | 66.2% | 27 / 123 |
| SE / Owen (`ross`) | 307 | 301 | 3 no links, 3 off-chapter | 89 / 172 (261) | 34.1% | 62.5% | 11 / 40 |
| NE / Peters | 1218 | 1217 | 1 no links | 247 / 798 (1045) | 23.6% | 47.1% | 42 / 172 |
| Poet / Butcher | 224 | 224 | none | 59 / 135 (194) | 30.4% | 48.5% | 8 / 30 |

Where the proposal differs, the median gap is 10 words (Top Owen) and 13 words (Peters), against 1 to 3 in the controls. Peters is the worst: under half of its ticks even fall in the right sentence. Exact gaps by size are in `out/*.json` (`delta`). If interpolation were as good as the verified gloss ticks, agreement would sit near the control's 66 to 77%; it sits at 24 to 34%.

**Hand check, 5 "differs" per target** (`handcheck_dump.txt`; random non line-1 rows, seed 11). Verdict is link proposal against the Greek line, and against the current interpolated tick.

Top / Owen
- 150b20 `οὐδ' ἐπὶ τῶν συλλαβῶν· οὐδενὶ γὰρ τῶν στοιχείων`: link right ("for a syllable is synonymous with no one of the elements"); current tick is a line early.
- 162b25 `δῆλον ὅτι πρώτη μὲν ἐπίσκεψις λόγου καθ' αὑτὸν`: link right ("it is evident that the first consideration"); current is on the next line.
- 152a5 `Σκοπεῖν δὲ καὶ ὧν θάτερον μάλιστα λέγεται`: link right, 2 words late of "Examine also"; current is on the previous line's tail.
- 150b15 `τοῦ μὲν βελτίονος χεῖρον, τοῦ δὲ χείρονος βέλτιον`: link one clause late ("but is better than the worse"; the line starts at "worse than the better"); current is 28 words wrong.
- 156b35 `ἂν μὴ παντελῶς φανερὸν ᾖ τὸ συμβησόμενον`: link right ("if the result is not perfectly apparent"); current is on the next line.

SE / Owen
- 177b10 `Διαιρετέον οὖν τῷ ἀποκρινομένῳ`: link right ("The respondent therefore must make a distinction").
- 180a35 `τὸν αὐτὸν ἅμα εὐορκεῖν καὶ ἐπιορκεῖν`: link right ("the same person can at one and the same time take an oath"); current is the previous line.
- 178a10 `τε καὶ πεποιηκέναι· οὔ. ἀλλὰ μὴν ὁρᾶν γέ τι ἅμα καὶ`: **link wrong** (run caught only "and at the same time", weight 4 of 11); current tick is nearer.
- 179a5 `ὥσπερ Καλλίας, καὶ ὅπερ ἄνθρωπός ἐστιν`: link 4 words late ("and which man is"; line starts "that which Callias is"); current belongs to the previous line. Better, not good.
- 181a10 `ὡσαύτως; εἰδὼς δέ τις τὸν Κορίσκον`: link right (3 words late of "in like manner").

NE / Peters
- 1145b15 `καρτερικόν, τὸν δὲ τοιοῦτον οἳ μὲν πάντα σώφρονα`: link right ("but while some hold that ... the latter is always temperate").
- 1157b30 `πρὸς τὰ ἄψυχά ἐστιν, ἀντιφιλοῦσι δὲ μετὰ προαιρέσεως`: link right by the bulk rule ("but the love of friends for one another implies purpose": 5 of 8 tokens); current is in the next line.
- 1146b30 `ἧττον οἷς δοξάζουσιν ἢ ἕτεροι οἷς ἐπίστανται`: link about 6 words late ("opinions as others have"; line starts at "just as strong a belief"); current 36 words early.
- 1145b10 `τῶν φαύλων καὶ ψεκτῶν, καὶ ὁ αὐτὸς ἐγκρατὴς`: link right ("bad and blamable"); current is on the next line.
- 1151b30 `ἀλλὰ διὰ τὸ τὴν ἑτέραν ἐν ὀλίγοις καὶ ὀλιγάκις εἶναι`: link right ("since the other extreme is found but rarely").

Poet / Butcher
- 1460b10 `ἕν τι ἀεί, ἢ γὰρ οἷα ἦν ἢ ἔστιν`: link right ("one of three objects").
- 1460b30 `ἁμάρτημα, τῶν κατὰ τὴν τέχνην ἢ κατ' ἄλλο συμβεβηκός`: link about 6 words late (two halves of equal weight; it took "or some accident of it"); current 31 words late.
- 1462a5 `πρῶτον μὲν οὐ τῆς ποιητικῆς ἡ κατηγορία`: link right (3 words after "Now in the first place").
- 1453a10 `ἁμαρτίαν τινά, τῶν ἐν μεγάλῃ δόξῃ ὄντων καὶ εὐτυχίᾳ`: link right by the bulk rule ("He must be one who is highly renowned and prosperous": 7 of 9 tokens).
- 1453a5 `περὶ τὸν ὅμοιον, ἔλεος μὲν περὶ τὸν ἀνάξιον, φόβος δὲ`: link about 6 words late ("fear by the misfortune of a man like ourselves"); current 28 words early.

Tally of the 20: link right 14, link late within the sentence and still nearer than the current tick 5, link wrong 1. The current interpolated tick sat on a neighbouring line's text in 17 of 20.

## Files in this folder

- `placement-other.md`: this report.
- `anchors-Top-owen.yaml` (986 entries), `anchors-SE-owen.yaml` (301), `anchors-EN-peters.yaml` (1216; one proposal dropped for line order, 1165a36), `anchors-Poet-butcher.yaml` (224). Format of `sources/*/anchors.yaml`, parsed with `yaml_lite`. Page line-1 entries carry a `# col-first` comment line; an anchors file cannot move the chunk cut that sets those. Lines with no links are listed as comments and stay interpolated. Not in `sources/`, and no manifest declares an anchors file for these slots (Owen `ross`, Peters overlay, Butcher `ross`), so the pipeline would need a change to read them.
- `out/<key>.json`, `out/<key>-loose.json`: one row per tick (current phrase, proposed phrase, delta, class, run, weights). `summary_o.json`, `cut_vs_dist.json`.
- Scripts: `common_o.py`, `check_cuts_o.py`, `place_other.py`, `summarize_o.py`, `handcheck_o.py`, `handcheck_controls_o.py`, `gen_anchors_o.py`, `yaml_lite.py` (copy). Dumps: `handcheck_dump.txt`, `handcheck_controls_dump.txt`.

## Skipped or not done

- No Codex cross-check exists for these works; no Loose-only or Supplied-based placement.
- The column-edge (cross-chunk) branch of `place.py` is not used: chapter cuts hold the whole chapter's English, so only 5 lines (Top, SE) fall outside their chapter and are skipped.
- Ethics Ross (slot `ross`, NE) was aligned but is not a target here; the NE/Ross ticks were not examined.
- Parva and the other works have no v6 alignment.
- The anchors files were not applied or tested against the build; the `at:` phrases are 8 to 22 words, unique in their chapter.
