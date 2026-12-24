# R4: a line's opening words that the translator moved later

John, 2026-12-24. He was asked about this wording: "Put the number at the line's own first words. If that would leave much of the English on the wrong side of the number, go by the percentage." He answered: **"Basically yes."** Then: **"Best we have so far that is."** So it is provisional.

## What was done with the 266 numbers that waited on R4

| | Own first words | Percentage | Still waiting |
|---|---|---|---|
| John's ten answers | 6 | 4 | |
| By the measure | 130 | 30 | |
| Close calls, read one by one | 73 | 10 | 12 |
| GC 334b10, kept as a blind test | | | 1 |
| **All** | **209** | **44** | **13** |

`waiting.yaml` marks the 253 "R4, provisional" and keeps today's place and both words for each, so a better rule can be put in with one command (`R4: rule` or `R4: readers`, or number by number). `choices.json` has the score and the counts for every one.
Ethics 1139a10 (Rackham) joined them when VI.2 moved: score 1.83, the percentage. So the list has 254.
At two of the 44, Physics 196b30 and Freese 1419b30, the audit doesn't say which word is the rule's; the one taken is where the line's English begins.

## The measure

At the line's own first words, count the words on the wrong side within that English sentence: earlier lines' words after the number, and this line's own words before it. Divide by the number of the line's own words.

| | John | Score |
|---|---|---|
| Meteorology 340a5 | percentage | 1.44 |
| Meteorology 344a10 | percentage | 1.00 |
| Meteorology 341a20 | **own words** | 0.89 |
| Meteorology 343a5 | percentage | 0.73 |
| *GC 334b10* | *not asked yet* | *0.69: the measure says percentage, "so that there exist instead"* |
| GC 336b15 | percentage | 0.64 |
| Meteorology 349a5 | own words | 0.29 |
| Meteorology 357a25 | own words | 0.14 |
| De anima 417a15 (Wallace) | own words | 0.12 |
| GC 322a20 | own words | 0.08 |
| Meteorology 382b5 | own words | 0.00 |

- **It gets nine of the ten right.** It misses 341a20, as expected. The line was drawn after seeing his answers, so this shows a fit, not a test; GC 334b10 is the test.
- **0.64 and up is percentage, under 0.30 own words.** His answers leave the space between empty, so those were read.
- **It leaves out one part of the wording:** later lines' words standing before the number. With them counted, 349a5 (1.29) and 417a15 (1.12) come out as percentage, against his answers, and only seven of ten are right.
- **It looks only at the line's own words, not at both places.** Which place leaves fewer words on the wrong side doesn't predict him: he chose the percentage at 340a5, where it leaves about twice as many there.
  So at 26 of the 30 numbers the measure sent to the percentage, that place too has as many wrong-side words as the own words, or more. If he dislikes the examples below, this is the thing to change.

## Close calls

92 were read: 82 between the two limits, and ten where the measure could mislead (the literal wording disagrees, very short lines, or a readers' word that isn't the line's own). Three more had no links to count.
As a guide for these, the place with fewer words on the wrong side was taken, unless the English said otherwise.

**Left where they stand today, 12:** Topics 154b1 (Pickard); Politics 1263b20 and 1278b25 (Jowett), 1255b15, 1269a35 and 1287a5 (Ellis); Meteorology 356b10; Rhetoric 1356a35 (Freese); Parts of Animals 679a35 and 687b20; Problems 948b30; On Sense 448a15.

## Examples to check

| | Taken (**‹1›**) and not taken (‹2›) |
|---|---|
| *Own words* | |
| Metaphysics 1077a35 | for **‹1›** we have no experience of anything that can be put ‹2› together out of lines or planes or points |
| De caelo 293b25 | for **‹1›** in addition to the ‹2› earth each of these moving bodies can obstruct it |
| Mechanics 851a30 | except that, **‹1›** as we saw above, it ‹2› contributes nothing to the forward motion |
| Ethics 1126b35 (Ostwald) | **‹1›** he will not acquiesce in it but refuse, if his own opposition ‹2› to it will cause only a small amount of pain |
| *Percentage* | |
| Oeconomica 1351b35 | and ‹2› exacted the fine from those **‹1›** in whose houses he found any arms |
| Generation of Animals 753a1 | ‹2› The eggs of these quadrupeds **‹1›** are formed in the same way as those of birds |
| De caelo 287b30 | ‹2› It may seem evidence of excessive folly or excessive zeal to try **‹1›** to provide an explanation of some things |
| Rhetoric 1376b5 (Freese) | for ‹2› contracts are trustworthy according to the **‹1›** character of their signatories or depositaries |
| *Close, read* | |
| Rhetoric 1397b15 (Roberts), percentage | the argument that **‹1›** a man who strikes his father also ‹2› strikes his neighbours |
| Politics 1258a20 (Jowett), percentage | Whether the art of **‹1›** getting wealth is the business ‹2› of the manager of a household |
| Problems 874a10, own words | **‹1›** The same thing then happens to those who are drunk as when an object ‹2› appears double |
| Politics 1296a5 (Jowett), own words | **‹1›** but it is not so likely to arise ‹2› out of the middle constitutions |

## Not touched

R4 also placed 471 numbers at the percentage where no reader objected, so they never waited. For 305 of them the line's own words are within two words anyway. Of the rest, the measure would move 94 to the line's own words, leave 31, and call 35 close; six have no links. He was asked about the ones that waited, so these stay until he says.

## Files

`choices.json`, one entry a number; `measure.py`, the score, with his ten answers; `links.patch`, what the rule code writes out for it; `settle.py`, which puts the choices into `waiting.yaml`.
