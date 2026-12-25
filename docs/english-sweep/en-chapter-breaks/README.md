# Ethics: chapter breaks moved to match the Greek

John, 2026-12-24. On starting VI.2 at 1139a17 for the whole site: **"Sure."** On the places where a translator's own break stands about a sentence from ours: **"But let's fix all those cases that are disagreements. Yeah."**

The openings of all 116 chapters in the four translations were compared with our Greek by the word links. VI.2 was the only chapter where the site disagreed with all four: Ostwald, Peters and Rackham open it at 1139a17, Ross one sentence before. (`docs/english-sweep/en-vi2-start/` on `claude/bekker-audit-ethics` has the evidence.)

**The Greek:** VI.2 now opens at 1139a17, Τρία δή ἐστιν, by `chapters.extra` in `manifests/EN.yaml`; it opened at 1138b35.

**The English:** five breaks moved in the source files. No word is changed, only the place of the chapter number.

| | The translator's own break stood before | It stands now before | Greek |
|---|---|---|---|
| Ross VI.2 | "The virtue of a thing is relative to its proper work." | "Now there are three things in the soul" | 1139a17 |
| Ross VII.3 | "Of some such kind are the difficulties that arise;" | "(1) We must consider first, then," | 1146b8 |
| Ross VII.12 | "These are pretty much the things that are said." | "That it does not follow from these grounds" | 1152b25 |
| Peters VII.4 | "So much, then, for the question whether the incontinent man knows or not," | "We next have to consider" | 1147b20 |
| Peters VIII.4 | "The friendship of which pleasure is the motive" | "This kind of friendship, then, is complete in respect of duration" | 1156b33 |

**Left alone:** Peters II.6. "We have thus found the genus to which virtue belongs; but we want to know, not only that it is a trained faculty…" covers both sides of the Greek break (1106a12-15), so it can't be cut. His heading stays before it; 1106a10 and 1106a15 stand on their own words on either side.

**To undo one:** move the chapter number back to the first column's place in `sources/ross/` or `sources/en-peters/`, build, and run `docs/bekker-rehearsal/level_check.py --write`.

**Bekker numbers:** those near each break were checked by eye against the Greek. One was wrong because its English had been across the break: Peters 1156b35, now on "as should be the case with friends".
**What reads the text by chapter:** the level columns' word links (`pipeline/data/level/EN`), carried across by `level_check.py`. The word links in `docs/mockups/2026-11-18-word-hover/` count words within the translators' own chapters and are kept as they were; the site doesn't read them.
