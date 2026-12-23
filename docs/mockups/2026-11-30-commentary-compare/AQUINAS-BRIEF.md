# Aquinas in the book view (D), lecture by lecture

The owner, 2026-11-30: "for aquinas, I want you to figure out how to present him lecture by lecture with the divisio textus outline we worked on but using the basic design of D — uniformity!"

Earlier, the owner weighed lemma division (good for comparison) against Aquinas's own form: "aquinas's read as a continuous comment on the passage the lecture addresses." So: Aquinas is read as a continuous lecture, in his own numbered paragraphs, never cut at lemmata. The divisio textus is his own map of the passage and becomes his contents. Bekker numbers are addresses (margin marks), not divisions.

## Uniformity: what stays exactly as in D

Same page, same code, same header, Aristotle strip, language control, contents sheet on the phone, "Also on", lens, Compare, Back, URL scheme, type, colours, spacing, 44px targets, keyboard and screen-reader behaviour. A reader moving from Philoponus to Aquinas should feel they are in the same reader, with only the contents and the units changed to fit how Aquinas wrote. No new visual vocabulary unless Aquinas's structure needs it, and then built from D's existing parts.

## What changes for Aquinas

1. **Unit = the lectio, read continuously.** The body shows one lectio: a head (Lectio 1, Parma's heading in Latin and English, the Bekker range 402a1–403a2), then Marietti paragraphs n. 1–15 in order, each as one row of Latin and English side by side (stacked on phones), exactly as D sets Greek and English paragraph by paragraph. The paragraph number sits in the margin where D puts Bekker numbers.
2. **Contents = Book I's lectiones, and under the current lectio the divisio textus outline.** Book I has 14 lectiones (LECTIONES in the source): list all, with Parma's heading and Moerbeke incipit; only lectio 1 is held, so the others say plainly they are not in this reader yet (no dead links). Under lectio 1, the divisio tree (DIV in the source) as an indented, collapsible outline: each node shows Aquinas's Latin label, a short English label, and its Bekker range; choosing a node scrolls to the first paragraph that expounds it (`go`). Where Aquinas states the division (`said`, e.g. n. 2, 9, 10), the node says "divided in n. 2". The node for 403a3–403b24 (`lectio: 2`) says it is treated in lectio 2.
3. **Where you are.** As the reader scrolls, the divisio path of the paragraph in view shows above the body, the way D shows the current lemma: e.g. "Prooemium › Difficultas › Circa substantiam › Quantum ad modum definiendi" (Latin, with English on hover-free second line or in the outline). The Aristotle strip shows the lines of that node; the header shows its Bekker range.
4. **Bekker marks in the margin.** Each lemma Aquinas quotes from Moerbeke (`<q data-t="...">` in the source; TGT maps each key to Greek words and Bekker lines) is marked as a quotation, with the same mark D uses for quoted words, and its Bekker line appears in the margin beside it. These marks are how comparison and links find a place inside the continuous lecture.
5. **Aristotle above, in Moerbeke too.** Aquinas comments on Moerbeke's Latin. The strip's Aristotle setting gains Moerbeke: the options become Greek, Moerbeke's Latin, English (and Both as now, meaning Greek and English); Moerbeke sentences carry Bekker spans (MOER in the source). No English of Moerbeke (decided earlier).
5a. **Two ways to show Aristotle (owner, 2026-11-30):** "insofar as he divides Aristotle up with the divisio textus, let's have two ways: full passage of the lecture at start or have the Aristotle sections each note comments on change as user scrolls."
   - **Whole passage first.** The lecture opens with the full Aristotle passage it treats (402a1–403a2), set out in the divisio's sections: each section headed by its divisio label and Bekker range, with a plain link down to the paragraphs that expound it. Then the lecture follows. While reading below, the strip stays folded to one line naming the section in view (as D's strip folds now).
   - **Section by section.** No passage at the start; the strip shows the Aristotle lines of the divisio section that the paragraph in view comments on, and changes as the reader scrolls (this is item 3).
   - One plain control switches between them (two segmented buttons, "Whole passage" / "Section in view", in the same place and style as D's other text settings), remembered like the language choice and kept in the URL. Default: whole passage first, since a lecture begins by reading the text it treats. Both modes use the same strip, so nothing else changes.
6. **"Also on"** for the node in view lists the Greek commentators' notes on those lines, as now.
7. **Compare** opens the comparison view on the passage of the paragraph in view, with Aquinas included and the note id of the unit holding that paragraph.

## Data (D builder owns `data/commentary.json`; log every change in `data/CHANGES.md`)

Source: `/home/user/aristotle-reader/docs/aquinas-commentary/mockup/aquinas-data.js` (AQ paragraphs n. 1–15 with `r` ranges, Latin from Corpus Thomisticum word for word, English a working draft, deleted 2026-12-23; MOER; TGT; DIV; LECTIONES; BOOKS) and `aristotle.json` (Greek lines and Smith's English to 403a12). Copy text exactly; add no words.

- Extend `aristotle.lines` to 403a2 (Greek and English per line). Leave `aristotle.sentences` as it is (the comparison view's passages).
- Add an Aquinas lecture structure: lectiones (all 14, with held: true only for 1), lectio 1's paragraphs (n, range or null, la, en, lemma quotations with their Bekker lines), the divisio tree, and Moerbeke's sentences with spans.
- Aquinas's units in `notes` follow the divisio leaves, so the comparison view keeps working: keep `aq-1` = n. 3–6 (402a1–4) and `aq-2` = n. 7 (402a4–7, now with its full text, no longer lemma-only); add `aq-3` = n. 8 (402a7–10), `aq-4` = n. 9 (402a10–22), and further units for n. 10–15 as the divisio leaves give them. n. 1 (no lines) and n. 2 (states the division of the whole preface) appear in the lecture but are not comparison units. Units point into the lecture (lectio and first paragraph), so a link to a unit opens the continuous lecture there.

## Checks

`node accept2.js r11` and `node accept.js r11` must still pass for everything that is not about Aquinas's old lemma-only aq-2. Where a check assumed aq-2 is lemma-only, note it in r11/D/NOTES.md for the test editor instead of bending the page.
