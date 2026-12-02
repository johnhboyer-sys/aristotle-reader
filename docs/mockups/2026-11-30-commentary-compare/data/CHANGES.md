# Data changes

Every edit to commentary.json. No commentary wording is changed or added.

## 2026-11-30, round 7

- them-1 (part 1): paragraph break after "ὑποκειμένων πραγμάτων·" (orig) and "h of the things it deals with." (en).
- them-1 (part 1): paragraph break after "χρῆται ἐπὶ πολλῶν." (orig) and "makes do with approximation." (en).
- them-1 part 2: paragraph break after "πρὸς σύμπασαν τὴν ἀλήθειαν." (orig) and "vision for the whole of truth." (en).
- phil-1: paragraph break after "ἀποτρέπειν δὲ διὰ τοῦ λοιποῦ." (orig) and "turning away by the other." (en).
- phil-2: paragraph break after "ἢ τῷ τὴν γνῶσιν ἀκριβεστέραν·" (orig) and "e the cognition is more exact." (en).
- simp-1: paragraph break after "ἰδίως τῆς ψυχικῆς ἐκφαῖνον." (orig) and "and of soul in particular." (en).
- simp-1: paragraph break after "κατὰ δὲ δόξαν τὸ οἴεσθαι." (orig) and "by opinion we only suppose." (en).
- aq-1: paragraph break after "ia in hoc superexcellit aliam." (orig) and "nce surpasses another in this." (en).
- aq-1: paragraph break after "et quod anima vivificet." (orig) and "and that the soul gives life." (en).
- phil-1 quotes[De an. 402a10]: added `orig` and `en` (the quoted words, exact substrings of the note) and `aristotle` (the quoted words in each line of 402a10–11, exact substrings of those lines).

- 2026-11-30 (orchestrator): phil-2: restored Philoponus 22,—: the sentence that astronomy is also more exact than medicine (ἀλλὰ καὶ ἀκριβεστέρα … τῆς γνώσεως), Greek from CAG XV via OGL, English drafted to match; replaced the cut "…" that hid it. Lens ἀκρίβεια, Philoponus: excerpt now that sentence, so the exactness claim is no longer joined to an example of the other cause (critique-14).

- 2026-11-30 (orchestrator): aq-1: added n. 4–5 sentences on object versus certainty (Corpus Thomisticum, as in docs/aquinas-commentary/mockup/aquinas-data.js; English from that mockup's working draft), so the lens row on ἀκρίβεια quotes held text (critique-16 D1). Lens ἀκρίβεια, Aquinas: excerpt matches. Lens ἀκρίβεια, Themistius: excerpt and summary now include "exactness of demonstrations".

## 2026-11-30, round 9

- phil-1 quotes[De an. 402a10]: `aristotle` now marks only the words Philoponus takes over as Aristotle has them (πάντῃ δὲ πάντως in 402a10; λαβεῖν τινα πίστιν περὶ αὐτῆς in 402a11), no longer ἐστὶ τῶν χαλεπωτάτων. Added `variants`: [{his: "χαλεπώτατόν ἐστι" (exact substring of the quote's `orig`), text: "ἐστὶ τῶν χαλεπωτάτων" (Aristotle's words, 402a10–11)}]. No commentary wording changed.

## 2026-11-30, round 10

- phil-1 quotes[De an. 402a10]: removed `en` from each `aristotle` span. Philoponus quotes Aristotle's Greek, not Smith's English, so no English words are marked as his.

- 2026-11-30 (orchestrator): aq-1: restored ", in hoc tractatu" at the end of the last sentence (Corpus Thomisticum; the English already translated it). critique-20 H1.

- 2026-11-30 (orchestrator): phil-1: restored a silent cut in Philoponus's report of Alexander: the words Alexander calls elliptical (τῶν γὰρ καλῶν καὶ τιμίων τὴν εἴδησιν ὑπολαμβάνοντες) and Philoponus's φησίν, per CAG XV 21 (OGL text); English redrafted to match. Found by checking every Greek excerpt against the CAG source.
- 2026-11-30 (orchestrator): OCR corrections made silently in earlier rounds, now recorded: them-1 πᾶσαι → πᾶσαν; phil-1 οὗν → οὖν, κλῶν → καλῶν (lemma), εἴσησιν → εἴδησιν; simp-1 θεωρίς → θεωρίας, and the doubled "φέρει· φέρει·" reduced to "διαφέρει·" (not shown); simp-1 τῶνκαλῶν → τῶν καλῶν (lemma); simp-2 ἤ → ἢ, Μαλλὸν → Μᾶλλον. Every other Greek segment matches the CAG text verbatim (25 segments checked).


## 2026-11-30, round 11 (Aquinas lecture by lecture)

- aristotle.lines: added 41 lines, 402a14–403a2, Greek and Smith's English from docs/aquinas-commentary/mockup/aristotle.json (straight apostrophes set as ’, as in 402a1–13). aristotle.sentences unchanged.
- lectures.aquinas: dropped the stray space between a closing lemma mark and the punctuation after it (12 places, e.g. "notitiam</q> , idest"); no words changed.
- lectures.aquinas: added. Book I lectiones (all 14; held: true only for lectio 1), lectio 1 paragraphs n. 1–15 (Latin and English as in the source, with their <q data-t> lemma marks and Bekker ranges), the divisio tree, Moerbeke's sentences with spans, and the lemma targets (Greek words and Bekker lines; elision set as ’ to match the lines).
- notes: Aquinas's units now follow the divisio leaves and hold the full paragraphs (markup removed, words unchanged): aq-1 n. 3–6 (402a1–4, was an excerpt), aq-2 n. 7 (402a4–7, was lemma-only), aq-3 n. 8 (402a7–10), aq-4 n. 9–10 (402a10–22), aq-5 n. 11–13 (402a23–b8), aq-6 n. 14 (402b9–16), aq-7 n. 15 (402b16–403a2). Each has lectio, para (first paragraph) and paras. n. 1 and n. 2 are in the lecture only. n. 10 goes with aq-4 because its range, 402a19–22, lies in the leaf "Quantum ad modum definiendi".

## 2026-11-30, translation switch

- aristotle.translations: added, Smith (J. A. Smith, Oxford 1931; the English already in `lines`) and Wallace (Edwin Wallace, Cambridge 1882), the two English versions of De anima the site holds (manifests/DA.yaml).
- aristotle.wallace: added, Wallace's English for 402a1–403a2 as 18 sentences, copied from the live site data (DA/book-01.json, key `ross`, columns 402a and 402b), each with `loc` and `f`: the Bekker line and the fraction of that Greek line where the Greek it renders begins. The site marks Wallace only every 5 lines and its estimate between marks put four sentences on the wrong line (one into lectio 2), so each was placed by hand against the Greek; the table is in sitedata/wallace.py, which fails if a sentence is left unplaced. Text unchanged except a space added at the 402a/402b join, where the site's column text has none.
- aristotle.chapters: added, the five chapters of De anima I with their Bekker ranges, from the live site data (DA/book-01.json, `chapterStarts`). Only chapter 1 is held in the mockup.

- 2026-12-01: lectures.aquinas divisio `en` labels rewritten as short English headings, which now name the parts everywhere (owner: the division should be English headings for the key divisions, not Latin words pulled out). Was → now: dign1: “Its dignity: certain, and of noble things” → “Its certainty and noble subject”; subst: “In knowing the soul’s substance” → “In knowing what the soul is”; intr: “What enters the definition” → “What its definition needs”; gen: “Its genus, act or potency, species” → “Its genus, potency or act, species”; adj: “The help its accidents give” → “How its attributes help”. `la` unchanged.
- 2026-12-01: divisio labels corrected (owner): in n. 2 the preface does three things, and the first (dignity and usefulness) is not itself “dignity”. dign: “The dignity of this science” → “Why the science is worth studying”; dign1: “Its certainty and noble subject” → “Its dignity”.
- 2026-12-01: the preface's three parts named for the three things n. 2 says every preface does (to make the hearer benevolum, docilem, attentum), each with `how` (by dignity and usefulness; by the order; by the difficulty): dign: “Why the science is worth studying” → “Making the hearer well disposed”; ord: “The order of the treatise” → “Making the hearer teachable”; diff: “The difficulty of the inquiry” → “Making the hearer attentive”.
- 2026-12-01, divisio checked against n. 2, 9 and 10 (owner: get the divisio right). n. 10 ("Secunda difficultas est de his quae ponuntur in definitione", on 402a19–22) belongs to the second difficulty, what enters the definition, not to the way of defining: `mod` now 402a10–19 (n. 9), was 402a10–22; `intr` now 402a19–403a2 with go [10], was 402a23–403a2 with go [10, 11] (n. 9's own pointer, ibi «primum autem fortassis», is 402a23; n. 10 already expounds 402a19–22). Unit aq-4 split: aq-4 = n. 9 (402a10–19), new aq-4b = n. 10 (402a19–22, Moerbeke «Si autem manifestum sit»); text unchanged. Labels follow Aquinas's words: subst: “In knowing what the soul is” → “In knowing the soul’s substance”; mod: “How to define it” → “The way of defining it”; intr: “What its definition needs” → “What enters the definition”; gen: “Its genus, potency or act, species” → “About its substance”; part: “Its parts and powers” → “About its parts”; adj: “How its attributes help” → “The help its accidents give”; accid: “In knowing its attributes” → “In knowing its accidents”.

## 2026-12-01, a line shared by two sections shows once

- lectures.aquinas divisio: each part now has `start`, the first Greek words of its section in its first line, and `smith`, the line and first words of Smith's English for it (`{loc, at}`). "The text this lecture treats" cuts a line shared by two sections at those words, so 402a4, 402a7, 402a10, 402a19, 402b16 and their English no longer show in both sections. The Greek starts follow Aquinas's pointers and Moerbeke's sentences: «videtur autem» δοκεῖ δὲ καὶ (402a4), «inquirimus autem» ἐπιζητοῦμεν δὲ (402a7), «omnino autem» πάντῃ δὲ πάντως (402a10), «Si autem manifestum sit» ἐὰν δὲ φανερὸν (402a19), «primum autem fortassis» πρῶτον δ’ ἴσως (402a23), «amplius autem» ἔτι δέ (402b9), «videtur autem» ἔοικε δ’ (402b16). Smith's English for the parts at 402b9 begins in 402b8 ("Further, if what exists"). Wallace was already placed by sentence and is unchanged.
- aristotle.lines 402a26: added the space missing after Smith's "of the greatest importance." (the page read "importance.We must").
- 2026-12-01, lens data (`lens.json`, `lens.js`) rebuilt by `tools/build_lens.py` from the live site data; the rebuild before any change matched the committed files byte for byte. The site's lemma map holds only forms Aristotle uses, so a commentator's form of one of Aristotle's words that Aristotle never uses was missed: the lens on εἴδησις lacked Philoponus's "ἡ δὲ εἴδησις λέγεται τριχῶς" and Simplicius's εἰδήσεως. Now matched: a form that is itself the headword (εἴδησις), and two forms placed by hand from Morpheus (εἰδήσεως, gen. sg. of εἴδησις; θαυμασίῳ, dat. sg. of θαυμάσιος). Forms 313 → 316; 43 left unmatched, none of them a form of a word in 402a1–403a2 the lens opens on (the rest are other words or elided little words).
- 2026-12-01, lectures.aquinas paragraphs: each has `cuts`, the first Latin and English words of each piece after the first (owner: on phones, Aquinas's Latin and English in pieces, side by side by default, or one after the other). Every cut falls where a Latin and an English sentence end together; 41 cuts in n. 1–15, pieces of 16 to 69 Latin words. Text unchanged. A cut before a quotation (n. 6, «In primis» / "Among the first", the first of the two) takes the quotation's mark with it. Foster–Humphries will need its own English cuts.
- 2026-12-02, new file `pirotta-leonine.tsv`: Marietti/Pirotta paragraph numbers (n. 1–874) to Leonine book, chapter, and lines, from the concordance in the Dumb Ox reissue of Foster–Humphries (owner's photos). Not read by the pages yet. The print's slips are kept as printed and noted per row; the file's head says how it was checked.
- 2026-12-02, Aquinas's division at 402a19–23 (owner's ruling: 402a23 goes with n. 11, so the second difficulty, "what enters the definition", begins where n. 10 does, at 402a20; explainer at https://claude.ai/artifact/HVFq3gJxifa77M8g43atMP). "The way of defining it" is now 402a10–20 and "What enters the definition" begins at 402a20, `start` ἔτι πολλὰς, `smith` "difficulties and hesitations" (was 402a19, ἐὰν δὲ φανερὸν, "If to this there be"). Its three parts still begin at 402a23. Paragraph lines: n. 9 now 402a10–20 (was a10–19), since it expounds the list of methods at a19–20; n. 10 now 402a20–22 (was a19–22). Moerbeke's sentence at 402a19–22 is split at «adhuc multas», the break the Leonine-looking text has, so each part's Latin stays with its Greek; the words are unchanged.
