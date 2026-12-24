# The new Bekker numbers

> **This commit is the right-hand column below:** all 59 translations, with `claude/ross-moved-lines` in. The next commit takes that branch out. "This commit" below is this one.

`claude/bekker-rehearsal`, from main at f2b5ca73, 2026-12-24. The rehearsal that came before, with its merge steps, is this file at b6a9fbf6.

**What the branch puts on the site:** 20,677 numbers in 42 translations. 11,236 move, 7,794 of them by more than two words; 67 are new. 145 of them wait for John and stay at today's place, but for three.
Seventeen translations wait for `claude/ross-moved-lines`, and stay exactly as they are today.

| | This branch | With `claude/ross-moved-lines` as well (this commit) |
|---|---|---|
| Translations | 42 | 59 |
| Numbers placed | 20,677 | 34,043 |
| Move; by more than two words | 11,236; 7,794 | 22,353; 17,263 |
| New | 67 | 159 |
| Placed by John's ruling on R4, provisional | 173 | 254 |
| Still waiting on R4; on R5 | 9; 131 | 13; 186 |

## Why seventeen translations wait

Main can break a page's columns at given words only for a work's first translation, and not where that text comes from Perseus. `claude/ross-moved-lines` taught it the rest. Put on main without it, some 4,000 numbers fall off their words. So these wait:

- **Ethics, all four** (Ross, Ostwald, Peters, Rackham); **Rhetoric, both** (Roberts, Freese); Politics (Ellis); De anima (Wallace);
- the new audit's second translations: Owen's six, Taylor's *On Interpretation*, Bouchier, and Butcher's Poetics.

In the 42, 46 numbers wait for it too (`needs_moved_lines` in `files.yaml`), most at moved lines such as Metaphysics 1029b. They stand as today, but for a few letters in the Problems, and one: **Poetics 1456a10** has no number today and gets one about 80 words late.

**To add them**, once that branch is on main as it is now (e4124e05): set `moved_lines_in: true` in `files.yaml`, then

```
git checkout <this commit> -- pipeline shared/__tests__            # tests and level columns, already carried along
uv run --project pipeline python docs/bekker-rehearsal/apply.py
```

and run the checks below. This commit was built and tested in full; it is the parent of the commit that takes `ross-moved-lines` out.
**Merge this branch by squash.** Its history contains `ross-moved-lines`, so after an ordinary merge Git would think that branch is in already, and a later merge of it would bring nothing.

## The numbers that wait for John

`waiting.yaml` has them all, each with `today`, `rule` and `readers`: the first words at today's place, at the rule's word, and at the readers'. `stands` is the one in use.

| Waits on | In the 59 | Of them in the 42 | Stand |
|---|---|---|---|
| R4 | 13 | 9 | at today's place |
| R5 | 186 | 131 | at today's place; 3 can't (3 in the 42) |
| Open, from the audit's `LIST.md` (34, with 3 in Taylor's Categories) | 31 | 5 | at today's place; 3 can't (none in the 42) |

- **R4 is settled for now.** John ruled on it on 2026-12-24, with the words "Basically yes" and "Best we have so far that is". 254 numbers went in by it, marked "R4, provisional"; the wording, the measure and the close calls are in `r4/README.md`. The 13 are twelve that couldn't be settled and GC 334b10, kept as a blind test.
- **R5 is open.** John, the same day: "I don't know on this. It depends doesn't it". Its numbers don't move.
- **Three newer rules, "based on clear cases"**, are to replace both. They were tested on his taps and not applied, because one of them does worse than the present rules: `r4/clear-cases/README.md`.
- *Waiting* means that the rule's word and the readers' differ. Where both agree the number is in, whatever its rule.
- The few that can't stay would stand at or past a neighbour that moves (`why_not_today`). They take whichever of their two words is nearer.
- Five records don't say which word is the rule's (`unclear`): Physics 196b30, Parts of Animals 679a35, Meteorology 389a10, Freese 1356a35 and 1419b30.
- R6's 28 pairs are listed too, but not held back.
- **Taylor's Categories** is left out whole (`wait: true`): John placed those numbers by hand.
- **Ethics VI.2 opens at 1139a17** since 24 December ("Sure"), and five of Ross's and Peters's chapter breaks moved to match the Greek: `docs/english-sweep/en-chapter-breaks/README.md`. Both are in this branch and in the other version; the sixteen numbers at 1139a1-15 go in with the rest of the Ethics.

**To apply a ruling**, write it down and run one command. It needs only this repository, not the audit branches:

```
rules:   { R4: rule, R5: readers }                              # rule, readers or today
works:   { Phys: { R5: rule }, pol-ellis: { R4: readers } }     # a work or one translation; wins over rules
numbers: { "meta-ross 994b25": readers, "cat-owen 6a10": { at: "the words he tapped" } }      # wins over both

uv run --project pipeline python docs/bekker-rehearsal/apply.py --waiting-only --rulings FILE      # 40 s
```

Each run starts from `stands`, so keep all rulings in one file. A word that would meet or pass a neighbour's is not taken, and is listed as KEPT.
`R4: …` also moves the 254 provisional ones, so a better rule takes one line. Tried on all 59 (`test/`): everything to the rule's word moves 381; everything to the readers' word 211, with Ellis's Politics 1316a1 kept back. Then run `level_check.py`, and build.

## The check in `stage1_archive.py`

It is restored: a column's first number must open its column, or the build stops. Four entries are excused by name, with `inside: true` in their anchors file:
Movement of Animals 698a1, Meteorology 354b1, Jowett's Politics 1287a1 and Soph. Ref. 175a1. There the translator opens a chapter with a later line's words ("Elsewhere we have investigated in detail | the movement of animals").

- **What it lets through:** for those four, a number anywhere in the part of the chapter that stands in its column. If one of them were given a wrong phrase in that part, this check would not notice.
- It still stops if the phrase is in another column or chapter, or if a chapter doesn't open the column; and every number is still checked against its own phrase.
- To do without it, John would have to accept those four on the chapter's first word, against his ruling that column starts are like any other line.

## Column starts: R3 is withdrawn

On 2026-12-24 John was asked "Shall I drop the special rule for column starts and treat them like every other line?" and answered: **"Yeah column starts are just like any other bekker line."**
A column's first line now follows R1, R2 and R4 to R7. `column-starts/bekker-tick-rules.md` is the rules document so corrected; the original is on `claude/level-space`, which this branch can't push to.

All 3,717 column starts of the 49 translations were taken again. 797 move, 531 of them by more than two words.

| Settled by | Column starts | Move | Over two words |
|---|---|---|---|
| The readers' word and the script's, without R3, within two words: the readers' word | 2,954 | 230 | 114 |
| Two blind readings, one of each model, within two words | 632 | 491 | 357 |
| A third reading, where those two differed | 87 | 74 | 58 |
| John's own taps (15 of them on 24 December) | 37 | 2 | 2 |
| No English for the line: left alone | 4 | 0 | 0 |
| Left for John | 3 | 0 | 0 |

- **For John, four numbers.**
  - *On Youth 474b1.* He tapped "which", but that word already carries 474a30, and it renders the line before (474a31). The number stands at "The region in question", where script and readers have it.
  - *Politics 1264a1 (Ellis)* and *Prior Analytics 47a1.* The rules' word lies at or before the neighbour's (1263b40, 46b40), because the English turns the lines round. Both stay.
  - *Politics 1280b1 (Jowett).* Three readings, three places: "there are no magistrates", "who will enforce", "their engagements". It stays between them, at "parties".
- **R4 and R5** fix 176 column starts (119 and 57), marked `fixed_by` in `column-starts/settled.json`. 40 of them have a second word; those wait with the rest and stand at today's place.
- **Fresh check.** 60 drawn at random were read again blind by the second model: 58 within two words, the others 3 and 4 off (Metaphysics 1051a1, De anima 433a1).
- **55b1 (Prior Analytics)** stays one word from its readings: there the column break would cut the phrase that places 55a40, and the build would misplace that number.

- **Tools**, in order: `column-starts/table.py`, `sort.py`, `settle.py`; `sort.py --sample 60` draws the fresh check. To put the numbers in, only `places.yaml` is needed.

## Checks

```
npm run build:public                                    # 9 min; "broken: 0"
(cd pipeline && uv run --with pytest pytest -q); npm run test:scripts; (cd app && npm test); (cd shared && npm test && npm run check)
uv run --project pipeline python docs/bekker-rehearsal/landed.py ../dist-main build/dist --out docs/bekker-rehearsal/unproposed.tsv       # "0 faults"
uv run --project pipeline python docs/bekker-rehearsal/level_check.py build/dist ../dist-main                                             # "0 that stood right before do not now"; else --write, and build again
python3 -m http.server 4401 -d app/dist &   NODE_PATH=$(npm root -g) node docs/bekker-rehearsal/pages.mjs http://127.0.0.1:4401 /tmp/pages
```

`try-text.sh` runs the text stage alone, in a minute. One full build at a time: three at once run out of memory. On Linux, `mkdir -p /private/tmp` first.

Run on 2026-12-24, on both versions:

| | This branch | With `ross-moved-lines` |
|---|---|---|
| Site build | 7,564 pages, 0 broken links | the same |
| Tests: pipeline; scripts; app; shared; type check | 5,100; 321; 270; 2,210; pass | 5,182; 321; 271; 2,244; pass |
| `landed.py`: numbers off their word, missing, doubled or out of order | 0 | 0 |
| Held numbers that left today's place | 0 | 0 |
| Level-column words that slipped, after `--write` | 0 | 0 |
| The five data gates (`make-bundle.mjs`) | pass | pass |
| 120 page views, Chromium: numbers printed over each other | 266 (299 on the site before the repairs) | 0 |
| Level columns, pairs given up, desktop (38 before) | 11 | 8 |
| Level columns, pairs given up, phone (108 before) | 69 | 66 |

Numbers print over each other on today's site too, where two fall on one line; the mend is in `ross-moved-lines`. For the same reason `pages.mjs` reports faults on this branch: compare it with main, not with 0.
Twelve more views look for numbers that this branch doesn't have yet (DA 424b1 in Wallace, GA 755b1, Physics 243a15).
Not done: Safari and Firefox (not installed here), `check-redesign`, and timing.

`unproposed.tsv` lists every number that changes though nobody proposed it.

## Undo

Revert the squashed commit. After a deploy: check out the newest `deploy/` tag from before, build it in full, and deploy it.

## Still open

- **On Plants** is only a fair guess: Forster's English often leaves this Greek.
- **A misprint in our Greek:** Parts of Animals 688b1 reads λέγων where the sense needs λέων, "the lion". Check it against the edition; not touched here.
- The audits are read at the commits in `files.yaml`. Keep their branches until the 59 are in.
