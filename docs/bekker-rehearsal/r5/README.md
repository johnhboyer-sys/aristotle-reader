# R5: a line that begins with the end of a sentence

24 December 2026. **Provisional.** John told the managing session that evening it could go ahead if it had enough of a sense from his answers. It drew these steps from his taps; he hasn't approved the wording.

## The steps, in order

1. His own place stands, if he gave one (`../johns-places.yaml`).
2. **Clean:** two words or fewer on the wrong side. The number goes to the break.
3. **Wholly reordered:** seven or more words on the wrong side at the best place, the sentence's closing words left out. The percentage.
4. Otherwise by share, the letters before the line's first stop over all its letters: up to 0.25 the next sentence; 0.45 or more the percentage; between, unclear. **Not applied: it failed its test.**

Every number that moved was read, Greek beside English.

## What they did with the 167 still waiting

| | Moved | There already | Left alone |
|---|---|---|---|
| Step 2 | 23 | 29 | 1 |
| Step 3 | 2 | 0 | 3 |
| Step 4 | not applied | | 109 |

The 109 would be 39 to the percentage, 10 to the next sentence, and 60 unclear. With the four left alone, 113 still wait. All stand at today's place, but for three that can't.

**Left alone after reading,** because the new place is plainly worse:

| | Why |
|---|---|
| Soph. Ref. 171a35 (Pickard) | the break would cut a question after its first word, "'Are"; the number stands on the line's own first word |
| Ethics 1181b5 (Ostwald) | the percentage falls on the line before's words, after this line's own |
| History of Animals 564a30, Physiognomonics 805b25 | the percentage falls inside the line before's words; both stand on this line's next sentence |

Two of the 29, Ethics 1147a25 (Ostwald) and History of Animals 618b20, have two equally clean places four words apart, and stand on one of them.

## The test of step 4

**The evidence for it** is 25 taps on such lines. Always taking the next sentence, the old rule 2, matched 10. By share: at 0.25 or less he chose the next sentence 4 times of 4; at 0.45 or more he stayed inside the sentence 10 times of 11; between, 5 and 5. The cut-offs were chosen after seeing these taps.

**On fresh taps.** Of the 239 older taps, eight more are lines like these; one falls between the cut-offs, and step 4 places seven, all by the percentage:

| | Share | Step 4 is off by | The present rules are off by |
|---|---|---|---|
| Ethics 1098b20 (Ross) | 0.50 | 2 | 0 |
| Poetics 1458a30 (Butcher) | 0.64 | 4 | 0 |
| Topics 135b35 (Owen) | 0.66 | 5 | 0 |
| On Interpretation 21b5 | 0.79 | 7 | 0 |
| Poetics 1452b30 (Butcher) | 0.80 | 11 | 41 |
| Categories 2b30 (Taylor) | 0.84 | 4 | 7 |
| Categories 8a35 | 0.91 | 9 | 9 |
| **Within two words** | | **1 of 7** | **4 of 7** |
| **Within five** | | **4 of 7** | **4 of 7** |

It was to be applied only if it matched about two thirds, so it wasn't.

- **It does tell the side:** at six of the seven he stayed inside the sentence, as step 4 says. It's the percentage that misses the word.
- **All seven have five closing words or more.** The numbers that wait have four or fewer, and every old tap of that kind is among the 25. So step 4 is untested on the very lines it is for, and the "next sentence" half has no fresh tap at all.
- Two more of his taps that evening, De anima 404a15 and 416a25 (Wallace; shares 0.84 and 0.53), are outside the 25 too: the percentage is off by 11 and 7.

## Files

`steps.py` works out the steps and prints the test; `choices.json` has the result for each number; `settle.py` writes it into `../waiting.yaml`, marked "R5, provisional".
To undo it, use a rulings file with `rules: { R5: today }` (`../README.md`).
