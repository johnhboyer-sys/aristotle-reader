# Handoff: Aquinas's divisions of his other eleven commentaries

Written 2026-12-22. Branch `claude/gifted-hawking-miqo0s`, taken from `claude/charming-pasteur-j0kmh9`; never main, and main is not merged into it. The wider commentary track is `HANDOFF-COMMENTARY.md`. This file covers only the provisional divisions of Int, APo, Phys, Cael, GC, Mete, Sens, Mem, Meta, EN, and Pol. The De anima division is done and lives in `sources/aquinas-da/division/berquist/`. Everything here is in `sources/aquinas-divisions/`, whose README says what each file is.

## Where it stands

- **Nothing is applied.** The eleven outlines are still the drafts: 9,977 parts, `check.py` passes on all eleven, `fixes/applied.json` is empty.
- **All 432 findings are read against the Latin and sorted** (`fixes/findings.json`, with a reason and the exact steps for each):
  - 57 are settled by a general question: 40 by question 1, 6 by question 2, 10 by question 3, and 1 by question 4.
  - 354 are plainly right. In 25 findings I changed the reviewer's fix; these are marked `amended`.
  - 19 are doubtful. I would accept 16 and reject 3 (`Meta-3#1`, `EN-2#18`, `EN-4#14`).
  - 2 are wrong (`SensMem-Sens#13`, `Meta-3#13`).
- **The mechanism for changes of structure is written and tested** (`fixes/structure.py`, `fixes/test_structure.py`).
- **The exact steps of every answer are written** (`fixes/questions.json`). Every combination of answers was tried with all the findings at once, and every finding alone under each answer. All pass the checks.
- **The rulings page is up:** https://claude.ai/artifact/XCPQpnreyv1RqKtjhrRfTL (slug `f4892703-0a4d-45cc-b699-94f26d6ece1f`). It has the five questions and 375 cards. The older questions page (slug `b2b7cdf0-5558-478a-983d-bce9bd028d17`) held no answers; it now points to the new one and saves nothing.

## What waits on John

He can answer in the chat ("1A 2B 3A 4B, statement") or on the page. Rulings come only from him.

| Question | Answer | Parts touched |
|---|---|---|
| 1. A counted argument Aquinas divides further | A: listed, with its parts beneath (recommended) | 244 |
| | B: ordinary parts, headed by place and matter | 184 |
| | C: listed, its parts dropped | 617, of which 431 dropped |
| 2. Parts announced where another hand finished | A: left out | 0 |
| | B: shown, pointing to the continuator (recommended) | 23, of which 22 added |
| | C: shown, marked "not reached by Aquinas" | 23, of which 22 added |
| 3. A closing summary he does not announce | A: not a part (recommended) | 8 dropped |
| | B: a part, last of its stretch | 136, of which 135 added |
| 4. The plan of Metaphysics XI–XII | A: Book XII's plan | 1 |
| | B: Book XI's plan (recommended; the reviewer leaned to A) | 7 |
| 5. "Enunciation" in the Peri hermeneias | A: statement (recommended) | 59 |
| | B: enunciative speech | 51 |
| | C: enunciation, as drafted | 0 |

Then the 375 cards. The page offers the 354 plainly right ones work by work, singly or all together with one confirmed tap.

## Next, in order

1. **Read the rulings.** `db_list` on slug `f4892703…`, collections `rulings`, `findings`, and `bulk`. Put them in one JSON file as `fixes/take.py` describes, and run it with the date, first without `--write`. For an answer given in the chat, write the entry in `fixes/applied.json` by hand, and say where he gave it.
2. **Apply:** `python3 -I assemble.py`. It refuses, and writes nothing, if a ruling no longer fits.
3. **Check and show:** `python3 -I fixes/test_structure.py`, then `python3 -I page.py`, and republish the drafts page (slug `22f3c2a1-15a0-4995-b282-ee7191323ae0`). Its line "Not yet read" will then need changing. John's comment "Enunciation??" there (thread `a89239dc`) is still open; answer it once question 5 is ruled.
4. **A model of another family must check the applied changes** (Grok or Codex) before they are called done. The drafter, the reviewer, and the sorter of the findings are all Claude models.

## Choices made in the steps, which John has not ruled on

- **Question 1 leaves out three named divisions**, because Aquinas names their members and does not count arguments: the particles of time (Physics IV, lect. 17), the kinds of courage (Ethics III, lect. 16), and the particles of friendship (Ethics VIII, lect. 2). The comets in Meteora I, cap. 11 are left to finding `Mete#5`.
- **Under every answer to question 1** the probable opinions in Ethics VII are numbered on to the fourth, fifth, and sixth.
- **Question 2 adds parts no finding mentioned:** four in De caelo, which Peter of Auvergne continued from Book III, chapter 4, and one in the Metaphysics (12.5.1, on Book XIII). Nobody continued that one, so it reads "not reached by Aquinas" under B as well as C.
- **Question 3, answer A, keeps** the closings he counts in a division, and Metaphysics 1.9.12, which he does not count but divides himself.
- **Some findings change with an answer** (`when` in `findings.json`). `Phys-1#10` and `Mete#9` fall away under 1A or 1C, and 23 more fall away or shrink under 1C.

## What was tested, and what was not

- The mechanism: 8 good cases applied, 30 bad ones refused, each for the reason expected, with no file written.
- The rulings page: in the real viewer's code, a tap on an answer and on a card was saved and was there after a reload. The page's own database took a write and gave it back; those test entries are deleted. A tap in the Claude app itself, by John, has not been seen. If he says he tapped and nothing is there, ask what the page showed.

## Facts worth knowing

- **Missing cues:** `prep.py`'s `.txt` digest cut some cues off, so the drafter set `ibi` to null. Most null cues are first members, which need none.
- **The De sensu review is lighter:** that reviewer read the dividing paragraphs whole and found the rest by script.
- **The continuators' own parts are not divided.** Their Latin is in `sources/aquinas-latin/continuations/`.
- **Bekker references are approximate:** each is the start of the Moerbeke passage that holds the cue. Many APo cues are not found, because Aquinas quotes a different Latin version.

## Standing rules for this track

- Pass `model:` explicitly on every spawn, at effort high. At most five agents run at once, and each agent's label names its model.
- Cross-family verification is required.
- Use the Oxford comma.
- Follow John's rules in `BRIEF.md`. Findings are applied only as he accepts them.
- In-copyright English stays in `~/Developer/aquinas-private/`.
