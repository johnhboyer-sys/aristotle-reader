# Second reading: natural philosophy, Topics, Sophistical Refutations, Poetics

**Stopped 2026-12-24 by the account's weekly limit, for Opus and Fable alike; it resets 2026-12-29 03:00 UTC.** No translation is finished yet.

| | Done and valid | Left |
|---|---|---|
| Opus | 196 of 701 prompts | 505: Physics 16, De caelo 107, GC 61, Meteorology 124, and 197 in the other works |
| Fable | 131 of 1,625 prompts | 1,494: De caelo 14, GC 32, Meteorology 8, and all of the works after De anima |

`LEFT.txt` names every prompt left. Nearest to done: the Physics (16 Opus prompts, all in book VIII) and De anima in Wallace (5 Opus prompts). Fable has finished its share of both.

## The cuts

All 910 chapters were cut twice with `cut.py`: from the repaired text (built from the rehearsal branch, `src-new.sha256`) and from the text the first readings used. The live host still served that text: all 58 book files matched `fable/src-2026-12-11.sha256`. For Topics, SE and Poetics the first readings used files frozen on 3 and 4 December on John's machine. Those can't be seen from here, but the repository shows no change to these texts between then and 11 December.

- **807 chapters: the first reading stands.** All 1,722 of its outputs fit the new cuts exactly (every Greek word once, English numbers in range).
- **103 chapters (302 prompts): both models read again.** `compare.json` lists each under `"first_reading": "again"`, with what differs.
- **A choice of mine, for John or the managing session to overrule.** In 231 chapters some words differ only in spelling marks: ς put right to σ inside a word, a capital, or a quotation mark at a word's edge. I counted those as the same words, because the numbering and the sense are unchanged. Counted strictly, 331 chapters (912 prompts) would be read again, not 103. The changes are under `respelled` in `compare.json`.

## The repeated token ids

The cause is two printed lines carrying one Bekker number: DA 430b20; Physics 205a25, 205b1, 226b23, 226b27, 227a10. `cut.py` gave both lines the same ids and kept only the second line's text, so the prompt also lost a line of Greek. `prep.py` now marks the second such line `_2` before cutting (`205a25_2.0`). Every id is then unique and both lines are in the prompt. `cut.py` is unchanged. Physics III.5, V.3 and DA III.6 (Wallace) are read again by both models. The fourth cut is Smith's DA III.6, which is the other session's: it has the same fault, and needs the same ids if the two are to match.

## Counts so far (whole chapters with both readings; not final)

| | Chapters | Greek words | Literal words dropped | Greek words with no English | Same Literal | Same everything |
|---|---|---|---|---|---|---|
| De anima, Wallace | 26 of 30 | 17,584 | 827 (4.9%) | 9.2% (Opus alone 8.3%) | 81.0% | 69.8% |
| Physics | 66 of 71 | 48,425 | 2,562 (5.1%) | 8.9% (Opus alone 7.7%) | 87.6% | 79.3% |

"Same" is the share of Greek words to which both models give the same English words. The Ethics and Organon ran 3 to 12% dropped.

## Not done

- The 40 disagreements read against the Greek, which wait for a finished translation.
- The score against John's judgments. In the repository he has judged one passage of these works, Topics I.17 in Pickard-Cambridge (`production/sample/pickard-snap-2.json`); Fable has not read it yet.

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

A worker reads 6 to 9 prompts in 6 to 8 minutes (Opus) or 8 to 12 (Fable). At eight at a time, what is left is about 1 hour for Opus and 4.5 hours for Fable.
