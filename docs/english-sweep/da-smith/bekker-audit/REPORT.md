# The Bekker numbers of Smith's De anima: audit, 2026-12-23

All 489 numbers were placed by at least two readers working apart, by R1-R7 (`docs/level-columns/bekker-tick-rules.md` on
`claude/level-space`), blind to the present place, the script's place and the print. **All readers are one model family.** The
result is in `sources/da-smith/anchors.yaml` by `apply_audit.py`, with John's picks from `johns-answers.json`. `anchors-proposed.yaml` is the
audit's own answer before his picks.

## Result

| Proposed place against | same word | 1-2 words | 3-5 | 6-11 | over 11 | furthest |
|---|---|---|---|---|---|---|
| this branch (from the print, and older anchors) | 242 | 108 | 57 | 53 | 29 | 35 |
| the live site | 234 | 98 | 47 | 53 | 57 | 60 |
| the script (R1-R7 on the Fable word links) | 379 | 67 | 20 | 18 | 5 | 33 |

- 139 numbers move by more than two words from this branch, 40 of the 67 column starts among them.
- None is unsettled. On ten, the rules' word is plain but the readers think another is better. The file has the rules' word. John's page
  asks about these ten: https://claude.ai/artifact/4VWTnJCA8wWrGFaubb6d9p (answers in its db, `answers/`).
- End check: 50 settled numbers at random, a fresh reader, no options shown. 44 on the same word, 49 within two, **1 apart (2%)**: 412a3.
  The deciding reader had already called the fresh reader's word better, so it was changed after the check (`LATER` in `settle.py`).

## Does the print follow Smith's reordering?

No. `order.py`, on the 429 numbers with a printed line and neighbours on both sides:

- Nothing reordered (279): the line's opening words stand on the printed line, or within the usual window of it, in 172; even spacing in 143.
  Where the two are over a line apart and only one fits, the opening fits 19 times and even spacing 6. So the print follows the content.
- Reordered, opening words and main part over a line apart (31): the print is on the opening words 3 times, on the main part 18, on even
  spacing 12. Where only one of opening and spacing fits: 0 to 8.
- Main part against even spacing, where only one fits: 5 to 5. That is too thin to say which of these two the print follows.

Clear cases: 405b15, 413a30, 415b15, 421a25, 424a25, 428b5. So the print stayed a rough check. The deciding readers saw it, and gave a reason where they
left it by over a line at a reordered number (16 numbers). Three came back with no reason (418a5, 418a10, 427a5); checked
afterwards, the line's opening words are at the chosen place in each, and the print stands by the line's end. 209 of the 466 proposed places are on the printed line and 433 within a line (11 words).
Smith's own notes on his Greek are in `smith-notes.json`. One is a real change of order: at 428b20-24 he moves ἃ συμβέβηκε τοῖς αἰσθητοῖς up.

How close the print is, measured from the proposed places: of 466 numbers, the Greek line starts on the printed line in 209, on the line before in
215, earlier in 32 and later in 10. It starts at the printed line's first word in 51. The usual window is from 7 words before that word to 3 after.

## By rule: how often the script was overturned (over two words)

| R1 | R3 | R4 | R5 | R6 | R7 | all |
|---|---|---|---|---|---|---|
| 23 of 305 | 2 of 67 | 8 of 21 | 0 of 7 | 3 of 37 | 7 of 52 | 43 of 489 |

- **R4 misfires most.** The script calls a line reordered when one of its first words comes late; the readers mostly found the line
  opening in its place (414b30, 416a20, 422a30, 421a30, 423b5) or an R5 line (419a35, 423b20).
- **R3 is applied right, and gives a poor word on six column starts**: 407b1, 421a1, 422a1, 427b1, 432b1, 435a1. The fraction falls inside a phrase, or
  in the next line's English. On John's page.
- **R1** goes wrong through single links: a small word linked to the wrong line, or the main verb missed (412b10, 420a25, 423b10, 434b25).

## R7: the first reading was wrong, and why

At least one of the first two readers turned down R7 on 42 of the 52 numbers where the script used it. The fault was in the brief (`BRIEF.md`, `THIRD.md`), which took the rule's
wording more narrowly than John's own taps do. The wording leaves two things open:

1. *Mostly* is measured up to the last earlier word, not to the end of the sentence (NE 1172b5, 1125b10, 1099a25: John chose the later place).
2. *That sentence* is the one the number would then stand in, so a new sentence counts (NE 1110a15, 1163b25).

The rule code already does both. The 53 numbers this touches were read again by two fresh readers with John's taps as examples (`R7.md`), and a third
for the six where they differed or could not settle it. The script then stood on 45 of 52. The rule's text would be clearer if it said these two things. It has not been changed.

## John's word on the ten (2026-12-23)

Answered on https://claude.ai/artifact/4VWTnJCA8wWrGFaubb6d9p, and in `johns-answers.json`.

| Number | Rule | The rules' word | The readers' word | John |
|---|---|---|---|---|
| 407b1 | R3 | **with blessedness** | and enforced is | the rules' (asked again, kept) |
| 421a1 | R3 | windpipe is used | **in voice the breath** | the readers' |
| 422a1 | R3 | hard-eyed animals | **is like the eye** | the readers' |
| 427b1 | R3 | and the soul continues | **to have accounted for error** | the readers' |
| 432b1 | R3 | is very hard to say | **which is in its being** | the readers' |
| 435a1 | R3 | case of alteration | **or media for there** | the readers' |
| 417b10 | R4 | **knowing or understanding** | What in the case | the rules' |
| 408a20 | R5 | parts of the body | is the soul identical | his own: **a ratio between the elements** |
| 418b30 | R1 | not of course when | **when it is potentially** | the readers' |
| 433b20 | R1 | within the province | **the examination of it** | the readers' |

**R3 (a column's first line, placed by its share of the sentence).** On these six column starts John took the readers' word over R3's on five. The six were
on the page because the readers doubted R3 there, so this does not say how often R3 is wrong. R3 is unchanged.

## A slip in the rule code

`END` in `rules3.py` looks for `·` (U+00B7) and ASCII `;`. The corpus writes U+0387 and U+037E, so only a full stop ends a Greek
sentence. John's cards were made that way. Counting the others would change 45 numbers here, 16 by over two words. The readers counted to
full stops, as the code does, so their answers say nothing on which is better. It is not on John's page: he is being asked about it apart, against cards he
has already ruled on. Until he rules, the script stays as it is.
It has since been tested on his 212 cards for the other translations: `raised-dot/README.md`.

**What a ruling would change here.** Of the 16, ten already stand off the script's word, by the readers or by John: 405b15, 406a20, 414b30, 419a35, 419b1, 423b5,
427b1, 432b1, 432b10 (by two words), 435a1. A ruling leaves those alone unless they are read again. Counting every stop lands nearer the settled word on eight
of the ten, John's three among them, further on 419a35, and as near on 432b10. The other six stand on the script's word, all R3, and would move by 3 to 6
words: 411a1, 411b1, 420b1, 421b1, 425b1, 426b1.

| Number | Now | With every stop |
|---|---|---|
| 411a1 | of animal for not | of certain classes of |
| 411b1 | is with the whole | whole i e whether |
| 420b1 | There seems to be | of parallelism between what |
| 421b1 | to smells only metaphorically | for example 'sweet' is |
| 425b1 | directed at one and | the same moment to |
| 426b1 | the case of colours | sense of taste and |

## Checks

- 489 numbers, none missing or double; order never runs back; each in its chapter; every phrase found once and at its place (`settle.py`).
- A De anima built with the proposed file: all 489 stand on the proposed word, and the text is the same 32,439 words.
- Level columns on, median distance in that build: I.3 64 px on a phone and 33 on a desktop, II.8 89 and 33, III.1 52 and 39. With this branch's
  numbers I.3 was 66 and 34, and II.8 84 and 33.

## Faults in the briefs, kept as sent

`BRIEF.md` says `·` ends a sentence while its counts run to full stops. Its sample answer shows 405a25, which went to a third reader. For R7 see above.

## Files

`prep.py` (places and links), `packets.py`, `compare.py`, `third.py`, `again.py`, `sample.py` (the readers' packets), `order.py` (the print), `r7.py`, `settle.py`
(result and checks), `page.py` with `page.html` (first version of John's page; the live one was
remade in the format of the other Bekker review pages, so do not republish from here), `result.json` (every number: place, rule, reason, readers, distances), `data/` (all answers).
