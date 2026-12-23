# Aquinas on the Metaphysics: all 150 lectures placed against Aristotle's lines

2026-12-23. One file a lecture, `B-LL.json`, says where each passage that Aquinas opens begins in the Greek and in Ross's English, how Ross's English falls line by line, which lines each paragraph is about, and what he quotes. `BRIEF.md` has the form and the rules. Nobody but Claude has read these placements.

- `DOUBTS.md`: every place not marked high, with the words around it, and the readers' notes.
- `DIVISION.md`: what the placement shows about the draft division. `division-starts.json`: the start of each of its parts.
- `second-reader/`: 25 lectures placed again by a reader who did not see the first.
- `lecture-starts.json`: the first line of each lecture.

## Counts

<!-- place -->
| | all | high | medium | low |
|---|---|---|---|---|
| Greek lines, each with its piece of Ross | 6669 | 5493 | 1119 | 57 |
| Starts of passages | 1409 | 1373 | 36 | 0 |
| Paragraphs of Aquinas | 2670 | 2373 | 296 | 1 |

150 lectures. 2142 parts of the draft division have a start; 40 starts belong to no part. 7117 marked quotations. 500 references to other places, 453 of them found. 93 paragraphs go back to earlier lines. 1805 notes.
<!-- end -->

## How it was done

Each lecture was placed by one Claude agent from a worksheet: Aquinas's cues (“ibi …”, “cum dicit …”), then the Latin Aristotle, then the Greek; Ross by judgement, phrase by phrase. Three lectures of different kinds came first, each placed twice (III.4, V.7, and XII.7), and the rules on Ross's numbers and joining words were made plainer after them. I then read again every row, start, paragraph, and reference not marked high.

**The placement stands apart from the division.** A start hangs on Aquinas's own words and a Greek line. The names of the draft's parts sit beside it in `ids`, and `../tools/division.py` alone makes use of them. If the owner rules differently on the division, or on the plan of Books XI and XII, the headings change and the places do not.

## Two readers

<!-- agree -->
25 lectures of 150.

| | compared | exact | within one line | worse |
|---|---|---|---|---|
| Ross by line | 1241 | 1136 (92%) | 105 (8%) | 0 (0%) |
| Start of a part in the Greek | 364 | 361 (99%) | 3 (1%) | 0 (0%) |
| Start of a part in Ross | 364 | 357 (98%) | 5 (1%) | 2 (1%) |
| Lines of a paragraph that sets out a division | 12 | 10 (83%) | 0 (0%) | 2 (17%) |
| Lines of a paragraph | 514 | 475 (92%) | 10 (2%) | 29 (6%) |
<!-- end -->

For the De anima the figures were 91% exact for the lines, none worse than one, and 93% exact for the paragraphs. Both readers are Claude, so they may share mistakes.

Of the paragraphs that are more than one line apart, twenty are one digression, on fate and providence (VI.3, nn. 1203–1222). It expounds no line, and one reader hung it on the argument it answers, the other on the lecture's last lines. The rest are notes of Aquinas's own of the same sort, or three in VII.8, where one reader gave each of three modes its own line. The two starts in Ross are one place, 1038b8–9, where the readers applied the ruling on prefatory remarks differently.

## What was settled on rereading

- **Two cues for one part.** In five places Aquinas announces a part with one phrase and opens it with another (997a25, 1005a31, 1011b15, 1060b28, 1061a10). The second is followed, since he expounds from there.
- **A distinct prefatory remark** goes under the heading for the whole part, and “First argument” begins after it, as the owner has ruled. He confirmed on 23 December 2026 that it holds even where Aquinas himself takes the remark into his first member (“Dicit ergo primo …”); the case put to him was 1071b3–5. That settled 47 starts, which had no other doubt and are now marked high. It also moved four that a reader had kept with their parent for that reason: 1029a10, 1030b28, 1036b23, and 1049b19. These are marked medium, since whether the remark is distinct enough is a judgement. **John to double-check when he has time: prefatory remarks that Aquinas takes into his first member.** The 51 are listed at the top of `DOUBTS.md`, with where each would move, and carry `"review": "prefatory"` in the placement files. His other ruling, that no parts of our own are added, is the provisional one; the 40 passages with no part are listed in `DIVISION.md` and `DOUBTS.md`.
- **Digressions** are given the lines they answer or explain, marked `back` where that is earlier than the paragraph before. The De anima files do it otherwise: there a paragraph may not go back, and one digression has no lines. The page will want one rule for both.
- Nn. 1203–1222 were given one range, 1027a30 to 1027b14.
- Six lectures and the lectures after them put the break in Ross at different words. The later one was followed.

## For whoever builds the page

- A line that two lectures share belongs, for Ross, to the lecture it begins in; `ross_end` gives his first words for the line after the last.
- 1048b18–34 is not in the Latin Aristotle, and Aquinas has nothing on it. Nor is 1006a26–28, from ἔτι δὲ to ἔχοι. They are in `uncovered`.
- In VII.2 the Latin has 1029b1–2 before 1029b3–12; this Greek text has them after. Nn. 1300–1305 are marked `back` for that reason, and two parts of the division stand in the reverse of the Greek order.
- 993a29 is the heading of the next book; its piece of Ross is the last full stop of Book I.
- A row whose English is `=` has no English of its own.
