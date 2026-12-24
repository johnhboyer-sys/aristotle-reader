# Smith's De anima, word links redone by three models (24 December 2026)

The links between the Greek and J. A. Smith's English were made on 11 December from the old text. His text has since been corrected (#260), so the old word numbers no longer fit. Opus, Fable and Sonnet have each aligned the whole of it again, each on its own. Nothing is on the site.

- **All 240 parts are done and valid**: 80 for each model, 30 chapters, 20,982 Greek words, 32,439 English words.
- **The three give exactly the same answer in 65% of places** (10,667 of 16,419). In 27% one model stands alone, and in 8% all three differ.
- **Sonnet stands alone most often**: 2,056 places, against 1,169 for Fable and 1,164 for Opus.
- **There is no answer key.** John has not checked any word links in Smith, so these figures show agreement, not accuracy.
- **A merged set is in `merged/`, as a proposal.** John has not ruled on the rule behind it.

## For John to rule on

1. **The merge rule.** A word is Literal where at least two of the three give it. Your standing rule, for two models, is that both must.
2. **τε and καί.** The prompt joins τε … καί "both … and". It does not say what to do when Smith has only "and". Fable joined them 38 times, Opus 12, Sonnet 9.
3. **One checked passage.** A page or two of Smith corrected by you would show which model is nearest to you, and whether two of three is a good rule for him.

## The text that was cut

- **Built from main (d0f8647) with 24b3f294 of `claude/greek-final-sigma` merged in locally.** That commit respells three De anima words: εἰσαῦθις (417b28), ὥσπερ (421b3) and ὡσαύτως (431a18). It changes no word count in any line. The merge itself is not on this branch.
- **Nothing outside the repository was needed.** `build_books.py` calls the pipeline's own `emit_books`. The dictionary stages, which need the Morpheus table and the LSJ, were not run; the book files don't use them.
- **The English was checked three ways before anything was aligned.** `docs/english-sweep/da-smith/check.py` found 105 cards with words, 489 numbers, 240 italics and 0 problems. The `test_da_smith_print.py` and `test_sigma_forms.py` tests passed (90). A separate comparison with `sources/da-smith` found no difference beyond page furniture, "Part N" lines and spacing at two dashes.
- **The 30 cuts together hold every Greek and English word of the book files, in order.** `prep.py`, `cut.py`, `prompt.py` and `validate.py` were used unchanged (`prep.py` and `validate.py` are copies, so that they write here).

**DA III.6.** The Greek prints line 430b20 in two halves, round the supplement 20a–20b, and both halves are numbered 20. That gave four ids twice. `cut_input.py` letters the second half "c" in the cutter's input, so ἡ δὲ στιγμὴ καὶ πᾶσα διαίρεσις, καὶ is now `430b20c.0` to `430b20c.6`. All 20,982 ids are now unique. **Whatever puts these links on the site must read `430b20c` as the second line numbered 430b20.**

**Wallace's III.6 names the same line differently.** The natural-philosophy session (`claude/hover-second-natphil`) had the same fault and calls the second line `430b20_2`. Only the name differs: `430b20c.0` to `430b20c.6` here are `430b20_2.0` to `430b20_2.6` there, the same seven words in the same order, and every other id in the chapter is the same. Ours was settled and aligned before that was known, so nothing was run again. To match the two, replace `430b20c.` with `430b20_2.` in `out/` and `merged/`.

## How the models were run

- Same brief for all (`../fable/WORKER.md` with the model's name and folder changed), same v6 prompts, effort high, four to seven prompts to a worker, a fresh worker for each batch.
- Versions, from the workers' own transcripts: Opus 5.6, Fable 5.2, Sonnet 5.6.
- Each model had its own folder, without the others' outputs or the old links. A search of every worker's commands found none that reached another model's folder or this repository. The code they wrote that I read only turned hand-written links into JSON and listed unused words.
- Fable met its weekly limit with one part left (III.5). The same Fable worker finished it after the word to go on. No model stood in for another.

## The three compared

| | Opus | Fable | Sonnet |
|---|---|---|---|
| Valid parts | 80 of 80 | 80 of 80 | 80 of 80 |
| Greek words left with no English | 2,454 (11.7%) | 2,112 (10.1%) | 2,299 (11.0%) |
| English words left out | 3 | 22 | 14 |
| Literal links | 19,320 | 19,544 | 20,384 |
| Loose links | 8,873 | 9,009 | 6,773 |
| Supplied links | 4,880 | 4,661 | 5,624 |
| Places where it stands alone | 1,164 | 1,169 | 2,056 |

Most of the Greek left empty is particles and conjunctions, which the prompt says to leave empty where Smith does not render them. Other words left empty: Opus 632, Fable 434, Sonnet 520.

| Agreement | Literal: same words | Literal: shared links | Loose: same words | Loose: shared links |
|---|---|---|---|---|
| Opus and Fable | 84.1% | 93.6% | 49.9% | 76.9% |
| Opus and Sonnet | 79.1% | 91.3% | 33.6% | 64.7% |
| Fable and Sonnet | 79.9% | 91.6% | 34.6% | 66.0% |

"Same words" is the share of Greek words, among those where either model gives English of that kind, for which both give exactly the same English. "Shared links" counts single links, one Greek word to one English word, so a near miss counts in part. Supplied, and the grouping of Greek words (94–96% the same), are in `comparison.json`.

**Has John checked any of Smith?** No. The one page that asked about his Smith (III.1, in the six-chapter Fable and Opus comparison) has no verdicts saved. His ten answers on Smith's Bekker numbers settle where a line begins, not which words match.

## What kinds of mistake each makes

I read 42 places where they differ, against the Greek: one from each chapter and a second from twelve (`places-read.txt`, drawn by a fixed seed). In 16, the prompt's rules or the Greek settle it. The other 26 could go either way. **I am an Opus model, and an Opus judge has sided with Opus in this project before (NE I.5, November), so take the counts below with care.**

| | Clear mistakes in the 16 |
|---|---|
| Opus | 1 |
| Fable | 4 |
| Sonnet | 13 |

(In two places Fable and Sonnet make the same mistake.)

**Sonnet calls Loose English Literal, and sometimes puts words under a neighbour.**
- πρώτως "for the first time" (413b2), οὖν "If so" (410a17) and τοιόσδε "intended" (434a19) are Literal in Sonnet; the other two have them Loose.
- Across the whole text it gives Literal 1,027 times where the other two agree on Loose. Opus does this 232 times, Fable 209.
- It puts "if it were" under γάρ (426b16), where it belongs with ἀνάγκη ἂν ἦν. At 431b21 it puts Smith's repeated "in a way" under the first πώς, not the one it repeats.
- It also joins more Greek words than the others do: ἕν τι τῶν ἀδυνάτων, ὡς κινουμένης.

**Fable's mistakes are fewer and mostly of label, with one real misplacement.**
- At 434b9 "a body" goes under ἔχει, and τὸ σῶμα gets only "it".
- "objects" is Literal under ἴδια (418a17), where the rules make it Supplied.
- "its" goes under τοῦτο, not τοὔνομα (435a17), as in Sonnet.

**Opus's habit runs the other way: it calls Literal English Loose.**
- Its one clear mistake is small: "a" in "a fresh starting-point" is Loose under ἀρχήν (413a20).
- Across the text it gives Loose 599 times where the other two agree on Literal (Fable 397, Sonnet 369).

## The merged set (a proposal)

`merge_three.py` writes one file per chapter to `merged/`. All three models count the same.

- **Grouping:** two Greek words are one unit where at least two models put them together. Every unit that came out is one that some model gave.
- **Which words are kept:** an English word stays with a unit where at least two models link it there, under any label.
- **Literal:** at least two give it as Literal.
- **Supplied:** at least two give it as Supplied.
- **Loose:** everything else that is kept. That includes 523 words that two or three models link but label differently.

It has 16,419 units: 19,619 Literal links, 8,630 Loose and 4,711 Supplied. 2,338 Greek words have no English, and 124 English words have no Greek. Dropped because only one model gave them: 1,086 Literal links, 1,809 Loose and 1,338 Supplied.

Of the 16 settled places, the merge comes out right in 14. The two it gets wrong are those where Fable and Sonnet make the same mistake.

## Files

| | |
|---|---|
| `out/<part>-{opus,fable,sonnet}.json` | the three raw sets |
| `merged/<chapter>.json` | the proposal |
| `comparison.json`, `habits.json` | all the counts (`compare.py`, `habits.py`) |
| `places-read.txt` | the 42 places |
| `batches.txt`, `make_work.sh`, `msg.sh`, `collect.sh` | how the work was handed out and collected |
| `cuts.sha256` | checksums of the cuts, which are not tracked |

The word numbers mean nothing without the cuts. To make them again, on main once `claude/greek-final-sigma` is in it:

```bash
cd pipeline && for s in stage1 stage2 stage3; do uv run python -m aristotle_pipeline $s --work DA --public; done
uv run python ../docs/mockups/2026-11-18-word-hover/production/smith-redo/build_books.py /tmp/da-books
cd ../docs/mockups/2026-11-18-word-hover/production/smith-redo
python3 -I cut_input.py /tmp/da-books /tmp/da-src && python3 -I prep.py /tmp/da-src && sha256sum -c cuts.sha256
```

Run on 24 December in a fresh folder, this gave all 30 cuts and all 80 prompts again, byte for byte. If a checksum fails, the text has moved and these links no longer fit it.
