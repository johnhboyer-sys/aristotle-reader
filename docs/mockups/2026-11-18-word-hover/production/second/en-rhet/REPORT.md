# Second reading of the Ethics and the Rhetoric by Fable

24 December 2026. **Ross's Ethics is finished: read twice and merged.** Rackham's is a third done, through IV.3. Peters and the Rhetoric have no Fable reading yet. The run was stopped at 297 of 982 prompts to keep the week's usage for other work.

| Translation | Fable | Chapters whose words changed | Read anew by Opus |
|---|---|---|---|
| Ethics, Ross | 220 of 220 | 13 | all (29 prompts) |
| Ethics, Rackham | 77 of 220 | 4 | all (7 prompts) |
| Ethics, Peters | 0 of 220 | 0 | none needed |
| Rhetoric, Roberts | 0 of 161 | 17 | 29 of 64 prompts |
| Rhetoric, Freese | 0 of 161 | 2 | 0 of 6 prompts |

`LEFT.md` names every prompt still to read. Every output here passes `validate.py`.

## Ross, merged

Literal is what both give a unit. Loose, Supplied and the units come from Opus. 115 chapters, 56,596 Greek words (`merged/`, `stats.json`).

- **Dropped:** 2,480 of Opus's Literal words (3.9%), because Fable did not give them. 837 Greek words have no Literal left because of it, and 382 of those now show no English at all.
- **No English at all:** 3,941 Greek words (7.0%). Opus alone leaves 3,559 (6.3%), Fable alone 3,329 (5.9%).
- **Agreement:** the same Literal words in 86.5% of units, and all three lists the same in 81.5%. They join Greek words into the same unit for 96.3% of words.

**Rackham so far** (I.1 to IV.3, 37 chapters, 19,870 Greek words): 966 Literal words dropped (5.1%); no English for 1,641 Greek words (8.3%); the same Literal in 80.0% of units, all three lists in 74.1%. The two readings part more often on Rackham than on Ross.

## Against John's rulings

Units with Literal exactly right / a wrong word lit / a Literal word missing.

| | Opus | Fable | Merge |
|---|---|---|---|
| Ross, Ethics VI.6 (77 units) | 99 / 0 / 1 | 84 / 10 / 8 | 92 / 0 / 8 |
| Rackham, Ethics I.2 (150 units) | 81 / 5 / 13 | 86 / 5 / 9 | 83 / 1 / 15 |

- **Ross VI.6 favours Opus.** John's page started from Opus's reading, and a word he left alone counts as Opus's being right. So 99 is too high, and Fable's 84 is probably too low.
- **What it does show:** Fable lit a wrong word in 8 units, and the merge in none. The price is a missing word in 6 units instead of 1.
- **Rackham I.2 is the fairer test between the two,** since that page started from neither of these readings. There Fable did a little better than Opus: 129 units exact against 122. The merge cut units with a wrong word from 8 to 2, and units missing a word rose from 20 to 23. It is one chapter, and the prompt's rules were partly written from it.
- **Peters:** no rulings of John's are in the repository.

## Thirty disagreements in Ross

Drawn at random from the 5,339 units where the Literal differs (`sample.py ross`), read against the Greek and the prompt's rules. I am an Opus model and could see which reading was whose, so this is not a blind judgment.

**Opus was better in 20, Fable in 7, and 3 could go either way.** In the 27 clear ones the merge is right in 20, misses a word in 7, and lights a wrong word in none.

**Fable's fault is nearly always the same: it calls too much Literal.**

- The translator's frame counted as Literal, 8 times: the "forms of" in "forms of incontinence" (1146b4), "sense of" with αἰσχύνη (1128b22), "prone to the feeling of" with αἰδήμονας (1128b17), "concerned" for περί (1108a31), "action" with σωφρονεῖν (1172b25), "too" with πολύ (1106b1), "the" of "the order of" (1112b19), "of" with τὸ τοιοῦτο (1158a12).
- An added word counted as Literal, 3 times: "a thing" as object of ἐμβλέποντες (1175a8), "point" with βέλτιστον (1126a15), "property" with ἀλλοτρίων (1121b29).
- A different or recast verb counted as Literal, 3 times: "use" for λέγομεν (1146b31), "applied" for λέγεται (1132a10), "leave" for the passive ἀφείσθω (1096a10).
- The "that" of the next clause given to φασιν (1152b7), and "both" given to a single καί (1155a16).
- Too little, 4 times: σαφηνείας ἕνεκα split in two (1108a18), "a" left off χρόνος (1098a20), "these" for the person of εἰσί called Supplied (1108b1), "to" and "our" called Loose with πρὸς ἡδονήν (1173b34).

**Opus's faults are smaller and mixed.**

- Too strict, twice: "statement" for εἰρημένον (1138b33) and "analogy" for ὁμοιότητα (1149a3) called Loose.
- Too free, 3 times: "or" for καί called Literal, against John's ruling of 23 November (1116a12); "that" given to καί (1163b1); "he" called Literal with the participle εἰπών (1179a10).
- "That" given to ἐβούλετο and "have" missed (1166b24); "as a result" left out under διά τι (1110b27).

**Either way:** "prospect" for μελλήσειε (1105b11), "ones" with φαύλοις (1170a10), "by" with ἐμμένουσιν (1151b17).

## The text it was cut from

- **New text:** the book files built from this branch, which has all the pending Greek and English repairs, the new Rhetoric book starts among them (sums in `src-2026-12-24.sha256`).
- **Old text:** for Rackham and the Rhetoric, the live files, still byte for byte those of 11 December. The four Rhetoric chapters read again on 23 December come from `claude/rhetoric-book-starts`. For Ross and Peters the frozen files are not in the repository, so the live files stood in: neither translation's source changed between 10 November and 12 December, and all 440 old outputs fit.
- **36 chapters changed** (`changed.json`). Most differ by a word or two. The large ones are Rackham V.1 and VIII.1, which gain 26 opening words each, and Rhetoric II.2 and II.3, where 34 Greek words move from one to the other.
- **54 more chapters** differ only in the shape of a sigma inside a word (ς for σ). I counted those as the same words, so their old readings stand. The prompt asked for a new reading only where words differ.
- **Ethics VI.2** opens at 1139a17 on this branch, which John has not yet approved. It matters only for Rackham VI.1 and VI.2. If he says no, the two chapters' word numbers can be shifted over; nobody needs to read them again. Ross and Peters are cut with VI.1 and VI.2 together.
- The Opus readings of changed chapters come from a newer Opus than the old ones.

## To go on

1. The cuts and prompts are not in git, because they hold the text. Build `EN` and `Rhet` from this branch (`python -m aristotle_pipeline all --work EN --public`), and `Rhet` from 85eb26f3; fetch the live files; copy each set to a folder as `EN-01.json`, and run `python3 -I prep.py <new> <live> <85eb26f3>`. Check the new set against `src-2026-12-24.sha256` first.
2. `SCRATCH=<folder> ./claim.sh fable f200` prints a worker's message with the next stems; `./claim.sh opus o200` does the same for the changed chapters. `./commit.sh` commits and pushes what validates.
3. The Opus prompts left are those of changed chapters in the Rhetoric. A merge of Roberts or Freese needs them.
4. `merge.py`, `score.py` and `sample.py <ross|english|peters|rhet-ross|rhet-english>` when a translation is done.

A worker read seven to nine prompts in 7 to 14 minutes. Ross's 220 prompts took about half an hour with ten workers at once.
