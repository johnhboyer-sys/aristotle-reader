# The new Bekker numbers

`claude/bekker-rehearsal`, from main at f2b5ca73, 2026-12-24. The rehearsal that came before, with its merge steps, is this file at b6a9fbf6.

**This is the full version:** all 59 translations, with `claude/ross-moved-lines` (e4124e05) in, and with 76 chapter breaks put right first, as John asked on 24 December: `docs/english-sweep/chapter-breaks/APPLIED.md`.

**What the branch puts on the site:** 34,028 numbers in 59 translations. 22,378 move, 17,285 of them by more than two words; 159 are new. 156 of them wait for John and stay at today's place, but for six.

| | |
|---|---|
| Placed by John's ruling on R4, provisional | 244 |
| Placed by John himself, line by line, on 24 December (48) and 26 December (1) | 49 |
| Settled by the first steps on R5, provisional | 54 |
| Still waiting on R4; on R5 | 12; 113 |

**It needs no other branch merged first,** and it brings `claude/ross-moved-lines` with it. If that branch is merged before this one, merge main in here and build again.
**Merge by squash:** the history holds several versions of the same work. An ordinary merge gives the same files, but brings all of them along. A smaller version, 42 translations without `ross-moved-lines` and without these chapter breaks, is commit 5da5370a16. Don't merge that one in the ordinary way: Git would think `ross-moved-lines` is in when it isn't.

## The numbers that wait for John

`waiting.yaml` has them all, each with `today`, `rule` and `readers`: the first words at today's place, at the rule's word, and at the readers'. `stands` is the one in use.

| Waits on | Numbers | Stand |
|---|---|---|
| R4 | 12 | at today's place |
| R5 | 113 | at today's place; 3 can't |
| Open, from the audit's `LIST.md` (34, with 3 in Taylor's Categories) | 31 | at today's place; 3 can't |

- **John's own places** are in `johns-places.yaml`, and outrank every rule: 46 lines he tapped, two chapter openings, and one from his page of twenty places (below). Of the first 48, 22 stood there already and 26 moved. Of them 32 were on this list and are off it.
- **Twenty new places outside the Ethics,** one from each of twenty works, on a page he answered on 25-26 December: nineteen "New is right", one "Now was better". That one is De caelo 295b15 in Stocks: it stays at "to move in contrary directions" (εἰς τὸ ἐναντίον ποιεῖσθαι τὴν κίνησιν), where the site has it. R7 had moved it eleven words on, to "so it must needs remain still".
- **Where a Meteorology chapter opens with words that aren't in its first Greek line,** the number goes on the chapter's first word (John). That moved 354b1 and 388a10. Every other chapter of the work had its number there already.
- **R4 is settled for now.** John ruled on it on 2026-12-24, with the words "Basically yes" and "Best we have so far that is". 254 numbers went in by it, marked "R4, provisional"; the wording, the measure and the close calls are in `r4/README.md`. Ten of them are among his own places now. The 12 couldn't be settled.
- **R5 is partly settled, provisionally.** John, the same day: "I don't know on this. It depends doesn't it"; that evening he let the managing session go ahead from his taps. Where the English divides cleanly the number is at the break, and where it is wholly reordered at the percentage: 25 moved, 29 stood there already. The step for the rest failed its test and isn't applied, so 113 wait: `r5/README.md`.
- **Three newer rules, "based on clear cases"**, were tested on his taps. The first and third are now used for R5 only; the second does worse than the present rules and is dropped. R4 keeps its own measure: `r4/clear-cases/README.md`.
- *Waiting* means that the rule's word and the readers' differ. Where both agree the number is in, whatever its rule.
- The few that can't stay would stand at or past a neighbour that moves (`why_not_today`). They take whichever of their two words is nearer.
- Five records don't say which word is the rule's (`unclear`): Physics 196b30, Parts of Animals 679a35, Meteorology 389a10, Freese 1356a35 and 1419b30.
- R6's 26 pairs are listed too, but not held back.
- **Taylor's Categories** is left out whole (`wait: true`): John placed those numbers by hand.
- **Ethics VI.2 opens at 1139a17** since 24 December ("Sure"), and five of Ross's and Peters's chapter breaks moved to match the Greek: `docs/english-sweep/en-chapter-breaks/README.md`. The sixteen numbers at 1139a1-15 go in with the rest of the Ethics.

**To apply a ruling**, write it down and run one command. It needs only this repository, not the audit branches:

```
rules:   { R4: rule, R5: readers }                              # rule, readers or today
works:   { Phys: { R5: rule }, pol-ellis: { R4: readers } }     # a work or one translation; wins over rules
numbers: { "meta-ross 994b25": readers, "cat-owen 6a10": { at: "the words he tapped" } }      # wins over both

uv run --project pipeline python docs/bekker-rehearsal/apply.py --waiting-only --rulings FILE      # 40 s
```

Each run starts from `stands`, so keep all rulings in one file. A word that would meet or pass a neighbour's is not taken, and is listed as KEPT.
`R4: …` also moves the 244 provisional ones, so a better rule takes one line. Tried on all 59 before his own places went in (`test/`): everything to the rule's word moves 381; everything to the readers' word 211, with Ellis's Politics 1316a1 kept back. Then run `level_check.py`, and build.

## The check in `stage1_archive.py`

It is restored: a column's first number must open its column, or the build stops. Three entries are excused by name, with `inside: true` in their anchors file:
Movement of Animals 698a1, Jowett's Politics 1287a1 and Soph. Ref. 175a1. There the translator opens a chapter with a later line's words ("Elsewhere we have investigated in detail | the movement of animals").

- **What it lets through:** for those three, a number anywhere in the part of the chapter that stands in its column. If one of them were given a wrong phrase in that part, this check would not notice.
- It still stops if the phrase is in another column or chapter, or if a chapter doesn't open the column; and every number is still checked against its own phrase.
- To do without it, John would have to accept those three on the chapter's first word, as he did in the Meteorology.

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

Run on 2026-12-25 (UTC), with John's own places and the steps on R5 in:

| | |
|---|---|
| Site build | 7,564 pages, 0 broken links |
| Tests: pipeline; scripts; app; shared; type check | 5,182; 321; 271; 2,244; pass |
| `landed.py`: numbers off their word, missing, doubled or out of order | 0 |
| Held numbers that left today's place | 0 |
| Level-column words that slipped, after `--write` | 0 |
| The five data gates (`make-bundle.mjs`) | pass |
| 176 page views, Chromium, phone and desktop: numbers printed over each other, sideways scroll, errors | 0 |

The level columns' own page test (pairs given up) was not run on this version. Before the chapter breaks moved it gave 8 on desktop and 66 on a phone, against 38 and 108 on the site.

Not done: Safari and Firefox (not installed here), `check-redesign`, and timing.

`unproposed.tsv` lists every number that changes though nobody proposed it.

## Undo

Revert the squashed commit. After a deploy: check out the newest `deploy/` tag from before, build it in full, and deploy it.

## Still open

- **On Plants** is only a fair guess: Forster's English often leaves this Greek.
- **A misprint in our Greek:** Parts of Animals 688b1 reads λέγων where the sense needs λέων, "the lion". Check it against the edition; not touched here.
- The audits are read at the commits in `files.yaml`. Keep their branches until this is merged.
