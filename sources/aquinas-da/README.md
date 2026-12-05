# Aquinas, Sentencia libri De anima, whole: Latin and Foster–Humphries

Saved 2026-12-03 (owner: "Get all of aquinas's de anima commentary").

- `ct/can1.html`–`can3.html`: the Latin, Corpus Thomisticum (corpusthomisticum.org/can1–3.html), books I–III. Taken word for word, as ruled 2026-11-04/05 (its notice claims rights only "quoad hanc editionem"; see docs/commentary-layer-plan.md). CT numbers paragraphs within each lectio, on Pirotta's (Marietti's) lectiones: 14, 24, and 18.
- `en/DeAnima.htm`: Foster and Humphries (Yale 1951; cleared 2026-11-05, docs/translation-base-texts.md), English alone, from isidore.co/aquinas (Joseph Kenny's HTML). `la-en/DeAnima.htm`: the same page with the Latin beside it (not read by the build).
- `aquinas-de-anima.json` (built by `python3 -I build.py`): 874 paragraphs, `{n, book, lectio, ct_id, ct_n, la, en}`, n being Pirotta's continuous number (as in data/pirotta-leonine.tsv in the mockup folder). The English holds Isidore's paragraph breaks as blank lines; it carries Foster–Humphries' quotation marks and bracketed references as printed.

How the two were matched, and what was mended:
- CT's paragraphs agree with Pirotta's count lecture by lecture but for book I lectio 13, where CT runs n. 193 and 194 together; the build splits at "Alia dubitatio est", where Foster–Humphries' 194 begins ("Again, one might ask"). Every other English paragraph sits beside a Latin one of like length (median English/Latin 1.02; the one outlier, n. 132, is Foster–Humphries leaving out Aquinas's closing division sentence).
- The Latin of lectio 1 (n. 1–15) equals the text the mockup already holds, word for word, once CT's space before punctuation where a lemma's markup ends is dropped (the build drops it everywhere).
- Kenny's numbering slips, taken in sequence by `fh_parse.py` and logged when it runs: "135." for 35 (inside 34), "54" for 514, "50" for 516, "64" for 614, 583 and 600 each printed twice (the second is 584, 601), numbers without the § sign or its stop (61, 664, 691), and "§. 470.", "§.223.". After n. 874 the page runs on into FINIS and Ivo Thomas's note on III, 744–5; the build cuts n. 874 at "Let this suffice for the present concerning the soul."
- Each section of Aristotle in Kenny's page opens with a block reading "TEXT", then its lines and title. Up to 2026-12-05 these heads ran on into the paragraph before them, the last of 53 lectures; `fh_parse.py` now treats "TEXT" as the start of Aristotle's text. Only those 53 tails changed.
- Isidore's typing slips in the English (e.g. "in studying" for "In studying" at n. 1, "aud" for "and" at n. 12) are kept here as Isidore has them. The mockup's lectio 1 corrects the ones found so far (data/CHANGES.md, 2026-12-02); the rest want a check against the print, as with Rowan.
