# Second reading by Fable: Metaphysics (done) and Politics (begun)

24 December 2026. Branch `claude/hover-second-meta-pol`. The rule is John's of 23 November: a word counts as Literal only when two models give it.

**The Metaphysics in Ross is finished:** both readings, all 142 chapters, merged. **The Politics is not.** John's word that day, passed on by the managing session, was "Don't burn 90%. Other work to do!", so no more was started once the Metaphysics was read.

| | Fable has read | Opus has read again | Chapters merged |
|---|---|---|---|
| Metaphysics, Ross | 306 of 306 prompts | 91 of 91 | 142 of 142 |
| Politics, Jowett | 57 of 249 | 0 of 140 | 13 of 103 |
| Politics, Ellis | 0 of 249 | 0 of 121 | 0 of 103 |

All 454 new outputs pass `validate.py`.

## Results

| | Metaphysics, Ross | Politics, Jowett (13 chapters only) |
|---|---|---|
| Greek words | 78,944 | 6,040 |
| Units | 62,352 | 4,727 |
| Opus's Literal words dropped, because Fable does not give them | 2,726 of 84,997 (3.2%) | 299 of 5,288 (5.7%) |
| Greek words with no English after the merge | 5,582 (7.1%) | 801 (13.3%) |
| The same before the merge: Opus, Fable | 6.3%, 5.9% | 11.8%, 11.1% |
| Units where both give the same Literal words | 89.8% | 82.4% |
| Greek words where all three lists are the same | 81.8% | 68.8% |

The 13 Jowett chapters are those from Books I and II whose text did not change, so they are not a fair sample.

## Thirty disagreements in the Metaphysics

Drawn at random from 6,373 (`python3 -I disagree.py Meta-english 30 1` prints them) and read against the Greek and the v6 rules. **One reader judged them, an Opus, so the count may lean to Opus.** John has ruled on none.

| Better reading | How many | Numbers in the draw |
|---|---|---|
| Opus | 13 | 1, 2, 3, 6, 7, 13, 18, 21, 25, 27, 28, 29, 30 |
| Fable | 10 | 4, 9, 10, 12, 16, 19, 20, 22, 23, 26 |
| Either will do, or only the units differ | 7 | 5, 8, 11, 14, 15, 17, 24 |

**What went wrong in Fable's reading**
- It calls a reworded or added word Literal: "existing" in "capable of existing apart" (χωριστόν, 1064a29); "in virtue of" for ᾗ (1014b19); "positive" for ὑποκείμενον (1067b18); "part" for a bare τὸ μέν (1043b31).
- It gives a word to a neighbour: "things" to ἄττα instead of ὑγιεινά (997b31); "consequences" to συμβαίνει as well as "follow" (1011b14); the second "a" of "a being-itself and a unity-itself" to τι (1001a30); "be" to τῶν ἀναγκαίων instead of ζητῆσαι (995b13).
- Twice it calls Loose what is plain Literal: "first" in "first principle" for ἀρχή (1091b1); "together" for τὸ σύνολον (1027b19).
- It splits τῷ ἔχειν πώς, one idiom, in two (1019a32).

**What went wrong in Opus's reading**
- It calls an added word Literal: "spatial" in "spatial magnitude" (μέγεθος, 990a12); "a" of the supplied "a casket" (1049a24); "to" of the supplied "to judge" (981a10); "there" in "there must" (ἀνάγκη, 1081b31).
- It calls Loose what is Literal: "used" for λέγεται (1034b32); "are related" for ἔχει πρός (1091a30). It gives "with" to εἶναι, though it renders the genitive τοῦ (1046b11).
- It leaves apart what the rules join: τε καί (985a31); ἡ καθ' ἕκαστα (1070a12). It gives "they" to αὐτοί, not to the verb (1086a14).

**What this does to the merge**
- In none of the 30 does a wrong word stay Literal. That is what the rule is for.
- The price: in 15 of the 30 the disputed word is left with no Greek at all. Some should be dark, such as "spatial" as a Literal word. Others should not, such as "first" in "first principle".
- Over the whole Metaphysics 2,659 English words (2.4%) that Opus had linked go dark. **For 2,047 of them both models tie the word to the same Greek, and differ only on whether it is Literal.** `merge.py` drops such a word altogether. It could keep it as Loose instead: the word would still light, and Literal would still need two models. That changes the ruled method, so it is John's to decide. Nothing was changed.

## The text

- The cuts come from book files built on this branch (it starts from `claude/bekker-rehearsal` at b6a9fbf6), with the pending Greek and English repairs and the new Bekker numbers in them. Their sums are in `src-2026-12-24.sha256`.
- The live data host still served the text of 11 December; all 22 files matched `../../fable/src-2026-12-11.sha256`. All 804 old Opus outputs still validate against cuts made from it.
- **220 of 348 chapters have the same words, and the old Opus output stands. 128 differ** and are listed with each difference in `changed.json`: 37 in the Metaphysics, 91 in the Politics (47 Jowett, 44 Ellis). Most differ by a word or two, a quotation mark, or a final sigma. In the Politics some lines also moved between V.10 and 11, VI.4 and 5, and VIII.6 and 7.
- The changed chapters of the Metaphysics: I 1, 4, 6, 9; III 2, 4, 5; IV 5, 8; V 12, 18, 24, 28; VI 2; VII 1, 5, 7, 14, 16, 17; VIII 1, 4; IX 1, 3, 5, 10; X 1, 3; XI 2, 3, 6, 11; XII 8, 9; XIII 1, 2; XIV 2.
- **The handoff had the Politics slots wrong.** It said `english` is Rackham and `ross` is Jowett. The files are the public ones: `english` is Jowett and `ross` is Ellis. No gated text was used, in December or now. `HANDOFF-WORDHOVER.md` is corrected.

## How it was read

- Prompt v6, unchanged. Fable under `WORKER.md` (the December brief with the folder changed), six to nine prompts a worker, at its default effort: none is on record from December. Opus under `WORKER-opus.md` at high effort.
- The new Opus readings come from a newer Opus than December's. In the changed chapters 3.5% of its Literal words were dropped, against 3.1% for the old one in the others.
- Every worker's commands were searched for code that makes or fills in an alignment, or opens the other model's output. None was found. Their scripts write out a decided list and check it for gaps.
- Fable's weekly limit ran out once, at 298 outputs. John reset it. The stopped workers went on, and one half-corrected output (XIII.8, part 3) was finished by the same Fable worker.

## What is left

`left.txt` names every prompt: 441 for Fable (Jowett 192, from II.11 on; Ellis 249) and 261 for Opus (Jowett 140, Ellis 121).

To take it up:

1. Build the book files. In `pipeline/`, with `DIOGENES_DATA` set: `uv run python -m aristotle_pipeline all --work Meta --public`, then the same for `Pol`. **One after the other:** run together they read each other's work files. Copy `build/dist/<Work>/book-NN.json` to one folder as `<Work>-NN.json`.
2. `python3 -I prep.py <that folder>` rebuilds the cuts and prompts, and stops if the text is not the one read here.
3. `python3 -I briefs.py fable` and `python3 -I briefs.py opus` deal what is left into worker lists. Give each worker its brief, its list and a scratch folder. `commit.sh` pushes what validates.
4. `python3 -I merge_all.py`, then `disagree.py`.
