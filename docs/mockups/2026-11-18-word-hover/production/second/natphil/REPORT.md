# Second reading: natural philosophy, Topics, Sophistical Refutations, Poetics

**State, 2026-12-24: the Physics (Hardie and Gaye) and De anima in Wallace are finished and merged. The rest waits.** The run hit the weekly limit, John applied the banked reset, and then said "Don't burn 90%. Other work to do!" So only these two were finished. The week stood at 5% used (8% on the meter Fable counts against) when the last worker stopped.

| | Done and valid | Left |
|---|---|---|
| Opus | 227 of 701 prompts | 474: De caelo 97, GC 61, Meteorology 124, and 192 in the other works, where both models read the changed chapters again |
| Fable | 146 of 1,625 prompts | 1,479: De caelo 9, GC 22, Meteorology 8, PA 145, GA 183, Parva Naturalia 103, MA and IA 42, HA 403, Topics and SE 476, Poetics 88 |

`LEFT.txt` names every prompt left. In De caelo, GC and Meteorology Fable has little to do and Opus has 282 prompts: they are the next whole translations to be had.

## The cuts

All 910 chapters were cut twice with `cut.py`: from the repaired text (built from the rehearsal branch, `src-new.sha256`) and from the text the first readings used. The live host still served that text: all 58 book files matched `fable/src-2026-12-11.sha256`. For Topics, SE and Poetics the first readings used files frozen on 3 and 4 December on John's machine. Those can't be seen from here, but the repository shows no change to these texts between then and 11 December.

- **807 chapters: the first reading stands.** All 1,722 of its outputs fit the new cuts exactly (every Greek word once, English numbers in range).
- **103 chapters (302 prompts): both models read again.** `compare.json` lists each under `"first_reading": "again"`, with what differs.
- **A choice of mine, for John or the managing session to overrule.** (The managing session has since agreed.) In 231 chapters some words differ only in spelling marks: ς put right to σ inside a word, a capital, or a quotation mark at a word's edge. I counted those as the same words, because the numbering and the sense are unchanged. Counted strictly, 331 chapters (912 prompts) would be read again, not 103. The changes are under `respelled` in `compare.json`.

## The repeated token ids

The cause is two printed lines carrying one Bekker number: DA 430b20; Physics 205a25, 205b1, 226b23, 226b27, 227a10. `cut.py` gave both lines the same ids and kept only the second line's text, so the prompt also lost a line of Greek. `prep.py` now marks the second such line `_2` before cutting (`205a25_2.0`). Every id is then unique and both lines are in the prompt. `cut.py` is unchanged. Physics III.5, V.3 and DA III.6 (Wallace) are read again by both models. The fourth cut is Smith's DA III.6, which is the other session's: it has the same fault, and needs the same ids if the two are to match.

## The two finished translations

Merged by `production/merge.py`, unchanged: Literal is what both give; Loose, Supplied and the units are Opus's. Files in `merged/`, counts in `stats.json`.

| | De anima, Wallace | Physics |
|---|---|---|
| Chapters, Greek words | 30, 20,982 | 71, 55,523 |
| Opus's Literal words dropped | 1,004 of 20,415 (4.9%) | 2,935 of 58,562 (5.0%) |
| Units that lose a word | 757 of 16,575 (4.6%) | 2,209 of 42,940 (5.1%) |
| Greek words with no English: merged | 1,911 (9.1%) | 4,795 (8.6%) |
| ... Opus alone, Fable alone | 8.2%, 7.4% | 7.5%, 7.3% |
| Greek words with the same Literal English in both | 81.1% | 87.1% |
| ... with the same English under all three marks | 69.9% | 78.8% |

**A dropped word goes dark.** `merge.py` takes it out of Literal and puts it nowhere, so 998 English words in De anima and 2,818 in the Physics now light under nothing. For most of them the two models agree on the Greek word and differ only on the mark: Fable calls the word Loose or Supplied in 732 of the 1,004 and 2,358 of the 2,935. Showing those as Loose would keep them lit without calling them Literal. That changes John's rule, so I have not done it.

## Forty disagreements read against the Greek

`differ.py` drew 20 from each at random (seeded; run it to see them again: `differ.py DA ross 20`, `differ.py Phys english 20`). I judged them by the prompt's rules and John's recorded rulings. I am the same model as one of the two readers and could see which was which, so take the split between them with care.

| | De anima | Physics | Both |
|---|---|---|---|
| Fable's reading better | 7 | 7 | 14 |
| Opus's reading better | 8 | 3 | 11 |
| Either will do | 3 | 4 | 7 |
| Only the grouping differs (οὐδεμιᾶς against οὐδεμιᾶς ἧττον) | 2 | 6 | 8 |

**What went wrong with Opus** (14): ten times it called too much Literal.
- A lone auxiliary cut out of a loose phrase: "be" in "comes to be used" (λέγεται, 417b19), "have" in "we have dealt" (εἴρηται, Phys. 242b41), "shall" (ἔσται, 231a8).
- A word the Greek word does not carry: "the" for τριῶν (260a26), "of" for the object τοὔνομα (213b30), "them to" (λαμβάνουσι, 413a27).
- A loose rendering called Literal: "partly" for τὰ (188b20).
- The noun an English translator names for a pronoun: "the soul" for δι' ἐκείνην (402a9), which is Supplied.
- The wrong word: at 402a1 τῶν καλῶν got "something" as Literal and "high" as Loose. At 184a10 "When" for Ἐπειδὴ is Loose at best.
- Four times it called too little Literal: "maintains" (λέγει, 426b26), "by" for a dative (416a22), "with reference to" (περί, 406a11), "that" with an infinitive (265a4).

**What went wrong with Fable** (11): nine times it called too much Literal.
- One plain misreading: ταὐτά, "the same", taken as ταῦτα, "these" (431b27).
- Loose renderings called Literal: "similar" (τὸ αὐτό, 427a25), "decide" (θείη, 257a30), "either ... or" (τε καί, 227a8), "or" (καί, 218b12; John has ruled this one Loose), "substratum" (ὕλη, 430a10), "a character" (τοιούτου, 414a28), "and" (οὕτω, 427b29), "of" (τὸ λέγειν, 411a14).
- Twice too little: "previously" (προτέρων, 403b21) and "single" (ἁπλοῦν, 417b2).

**What the merge did with them.** In none of the 40 did a wrong word stay Literal. In 19 it threw out one reader's mistake. The price: in six it also took "Literal" from a word that should have had it (426b26, 416a22, 403b21, 406a11, 417b2, Phys. 265a4), and "previously" and "single" went dark.

## John's own judgments

There is nothing to score yet. The one passage of these works he has judged in the repository is Topics I.17 in Pickard-Cambridge (`production/sample/pickard-snap-2.json`), which Fable has not read. The six chapters in `fable/opus-check/` (two of the Physics among them) have no verdicts in the repository.

## To go on

```
# 1. Book files, from claude/bekker-rehearsal's text (about 2 minutes, one work at a time: the stages share folders)
(cd pipeline && uv run python -m aristotle_pipeline.inputs fetch --dir "$DIOGENES_DATA" && uv run python -m aristotle_pipeline all --work Phys --public)   # each work in prep.py's WORKS
#    copy build/dist/<Work>/book-NN.json to <new>/<Work>-NN.json; check against src-new.sha256
#    <old>: https://aristotle-data.johnhboyer.com/<Work>/book-NN.json, while it matches src-old.sha256; after a deploy, build it from main at d0f86473
# 2. In this folder
python3 -I prep.py <old> <new>          # cuts, prompts, compare.json (2 minutes; compare.json must not change)
python3 -I claim.py reset; python3 -I claim.py opus 100; python3 -I claim.py fable 250     # skips finished prompts
#    one Agent per scratch/claims/<tag>.txt: "Read <that file> and follow it exactly." model opus (effort high) or fable, eight at a time each
./commit.sh                             # after every batch; prints what is left
python3 -I merge_all.py                 # merges what has both readings, and counts
```

A worker reads 6 to 9 prompts in 6 to 8 minutes (Opus) or 8 to 12 (Fable). At eight at a time, what is left is about 1 hour for Opus and 4.5 hours for Fable. Opus workers use some 210,000 to 340,000 tokens each, Fable workers 200,000 to 250,000.
