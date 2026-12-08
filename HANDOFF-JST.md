# Handoff: John of St. Thomas (Vetera Novis Latin as kraken ground truth)

Branch `claude/jst-vetera-novis`, worktree `.claude/worktrees/jst-vn`. Started 2026-12-07.

## Goal (John, 12-07)

Judge whether Vetera Novis's Latin of the Cursus Philosophicus is good enough to serve as ground truth for training a kraken model on Reiser's print. John doubts it: it is all VLM output. The kraken training runs on Jetstream2 (connection notes: `~/Developer/bonitz-text/BONITZ_HANDOFF.md`, "Jetstream2 how-to").

## Done

- Vendored the five parts from VN's export: `sources/john-of-st-thomas-vetera-novis/` (README there: counts, rights, refetch). Not in any git repo; `julioalonzom/vetera-novis-diplomatic` lacks JST.
- Reiser scans: Lyceum Institute zip, unpacked to `sources/john-of-st-thomas-vetera-novis/scan/` (gitignored): tome I 882 pp at 200 dpi, II 914 pp at 135 dpi, III 637 pp at 122 dpi. Image only, no text layer. Two columns, printed line numbers every 5 in the gutter, footnotes at the foot.
- Tesseract 5 with tessdata_best `lat` probed on p. 200 of each tome: good on single columns; reads across columns under `--psm 3` on tome I (split at the gutter first); misreads æ as z, g, or `:`, e as c, t as f.

## Decided (John, 12-07)

- Error rate first: machine flags over the whole corpus, then John judges a random sample of about 30 pages against the page images. A find-and-fix sweep only if the rate calls for it.
- Witness: Tesseract on Reiser. Vivès 1883 (archive.org, own OCR) is another edition; not used as the anchor.

## Found

- VN's Latin is a normalised text, not a diplomatic one: æ printed as ae, line-end hyphens joined, footnotes moved inline and renumbered through the volume (print's 1) → VN 467.), gutter line numbers dropped. Ground truth for kraken needs the print's lines. Either rebuild them (re-hyphenate from Tesseract's line boxes, ae→æ where Reiser prints æ), or ask Julio for JST's diplomatic page files: his README calls the diplomatic layer the source of truth that the normalised text is derived from.
- Tome III p. 184 (VN section with notes 467–468) checked by eye against the print: no VN error found; Tesseract's "à" for print "a" was Tesseract's.

- Kaggle (John 12-07). Uploading the scans from the Mac ran at ~20 KB/s, so the notebook fetches the Lyceum zip itself and checks sha256: `docs/jst/kaggle-tesseract/` (`build_notebook.py OUT && kaggle kernels push -p OUT`), kernel `johnhboyer/jst-tesseract`, pushed 12-07 14:45. Output: one `jst-tesseract.tar.gz`.
- `docs/jst/compare/compare_vn_ocr.py`: anchors on 4-grams unique in both, difflib between; classes vn-only, ocr-only, both-words, vn-nonword, ocr-nonword, neither (Diogenes `latin-analyses.txt` as lexicon), plus `ocr_slip` when Tesseract's usual confusions explain the pair.
- Probe of p. 200 in each tome (12-07), each candidate judged on the image: t2 p. 200 has two VN errors, *videlicet* for print *scilicet* (a real word swapped in) and *NIHILMINUS* for *NIHILOMINUS*. VN right on *enuntiativae*, *perfectae* (print æ). Known bug: a hyphen at a column's foot is joined to the wrong word (t2 p. 200 L "ma-").

- Brian Kemple (Lyceum Institute; published the Reiser PDFs in 2025-08) told John in 2026-10 he was OCRing JST, with John's Bonitz workflow (John, 12-07). Not in `kempleb/lyceum-library` (all branches) or `kempleb/roman-reader` (main), by file names and commit messages, checked 12-07; Brian's only public repo is lyceum-library. Ask him where it lives. Whether VN's "Lyceum Institute Reiser transcription" (tome I) is his is unknown. Questions for him: progress and which volumes; higher-resolution originals; whether his text fed VN's tome I; sharing our flags with his adjudication queue.
- Julio's pipeline (exscriptor) transcribes with Gemini Flash; no Qwen or DeepSeek in its code. The JST export names no model; tome I's Latin is partly credited to a "Lyceum Institute Reiser transcription".

- Kaggle run finished 12-07: all 2,433 pages, every image page has both hOCR files (tesseract 5.3.4, MANIFEST.json in the tarball). Unpacked to `sources/john-of-st-thomas-vetera-novis/scan/work/out/` (gitignored). Image-less pages: t1 1-5, t2 1 and 550, t3 1 and 8. Blank leaves (no lines read): t1 20, 126, 246, 291; t2 20, 551, 553, 914; t3 6, 14, 442, 444.
- Full comparison (`scan/work/cmp/`): Tesseract words that match VN: t1 85.5%, t2 87.8%, t3 63.6%. The low pages are front matter and Reiser's indices, which VN does not have (t3 445-637 is all index). Part spans by matched words, `scan/work/part-spans.json`: logic I t1 43-289, logic II t1 292-882, nat. I t2 21-549, nat. II (VN secunda = Reiser Tertia Pars) t2 554-913, nat. III t3 17-441.
- John's probe (p. 200 of each tome, 280 printed lines, 56 lines ruled, `docs/jst/rulings/probe-p200.json`): three VN errors, all on t2 p. 200 (videlicet for scilicet, NIHILMINUS, intrinsice for intrinsece); none on t1 or t3 p. 200. His other corrections were my line placement: word fragments at line and page starts, a footnote mark, and VN's markdown headings, which the comparison had dropped (fixed: heading words now kept). Still wrong after the fixes: a hyphenated word's second half at a column top gets the whole word (t1 L-00 "consistit" for "sistit", t3 R-44 "parative" missing).
- Review page taps failed on iPhone: Safari swallows a tap whose hover handler shows or hides anything. Touch screens now light a word on press.

- Ground truth by three readers (12-07, evening). Lines where VN and Tesseract agree letter for letter are drawn (`docs/jst/review/draw_gt.py`, 500 a batch, a third per tome, body pages, at most 5 a page); an Opus agent reads each line image cold, never seeing VN (`scan/work/opus-read/<batch>/chunk-N.jsonl`); `compare_opus.py` compares exactly (NFC, spacing inside quotation marks ignored); `split_opus.py` writes lines where Opus = VN to `docs/jst/rulings/machine-agreed-<batch>.json` (verdict "machine: opus+vn+tesseract", never John's) and the rest to a queue for John with Opus as the second reader. About 96% of lines agree.
- Plain agreement excluded every æ (Tesseract reads æ as z, g, c), so `draw_gt.py --ae` draws lines whose only differences are Tesseract's slips; Opus decides those. æ batches agree about 93%.
- Trust check: on the 67 sample lines John had ruled, Opus = VN was never wrong against the ink; twice John's "accept as is" let an error through (Prædicamentorum, a mis-split "edicatum"). A ruling that differs from the agreement goes back to John's queue.
- Queue-builder fixes found by the Opus comparison: note numbers counted over the whole page (`--ids`), Reiser's small capitals (where Tesseract read capitals), a line-opening number moved off the line before, a space inside « », note number before a comma, æ never split at a break, and the break placed by alignment (Tesseract's one-letter æ had shifted it).
- Known left for John: a one-letter word opening a line ("a corde") that Tesseract missed lands on the line before; VN's ae kept where Tesseract read ae but the print has æ.
- Footnotes (12-07): `draw_notes.py` takes foot-of-column lines whose Tesseract letters stand whole in one of VN's notes for that tome (519 such; t3 has only 43), draws 377, crops them; Opus reads cold; `split_notes.py` keeps a line when Opus is sure and its letters and digits equal Tesseract's: 232 lines, `docs/jst/rulings/machine-agreed-notes-1.json` (queue dir `scan/work/notes`). Punctuation in these rests on Opus alone. Tesseract's note-line boxes often stop inside the last or first letter; those lines fall out as unsure or differing. The "+" after "Lu" is printed as a plus (the apparatus sign), not a dagger.

- Kraken (12-08, Jetstream2). CATMuS-Print Large fine-tuned on 4,691 lines (`ketos train -f path -i catmus --resize union -u NFC -B 16 -r 1e-4 --warmup 200 -q early --lag 10 -p 0.9 --augment`, 37 passes, 17 s each on the A100): 99.77% characters, 99.02% words on the 590 held-out sample lines (CATMuS untouched: 92.44%, 68.88%). Model and logs: `scan/work/js2-models/` (gitignored, 75 MB).
- Gutter numbers: Tesseract's line box takes in the gutter number on about one line in 20. `trim_gutter.py` recut 128 crops (the ground truth decides gutter number from citation; no real number cut) and put 50 fused cases in `bad-crops.txt`. JST prints citation and division numbers in running text, so position alone cannot tell them apart.
- Calamari: five-fold ensemble from scratch (line height 64): 99.34% characters, 96.77% words on the same held-out lines. Models in `js2-models/cal-best`.
- Full read: `read_kraken.py` read all 234,363 Tesseract line boxes (`scan/work/read-ft2/`). `compare_vn_ocr.py --kraken` puts kraken's text in Tesseract's place: inside VN's parts 6,951 of 190,076 non-training body lines differ from VN (3.66%; Tesseract: 20.0%). On the held-out sample kraken flagged every line where VN's text differs from the print (72 of 72, line slips of the queue builder included) and 10 of its 82 flags were its own errors; it never repeated a VN error. Calamari read the 7,081 flagged lines (`read-cal-flagged/`, plus a partial full read `read-cal/`, 77,713 lines): 3,648 kraken = Calamari ≠ VN, 1,557 Calamari = VN ≠ kraken, 1,876 all differ. Per-line counts are rough: VN's words are placed on lines by alignment, and front matter and headings misplace them; split by flag span, not line, before acting.

- Span triage (12-08): of 7,349 kraken flags inside VN's parts, the engines share blind spots that come from how the ground truth was drawn (Tesseract agreement left almost no ii, ff, or œ in it): ii read as i (potentiis, aliis, seen in the ink), ff as f, œ as æ, m as n. 445 flags whose only difference is one of these were set aside by rule, VN standing; 2,744 where Calamari = VN were set aside as kraken slips. Queue and triage: `scan/work/adj-queue/`.
- Opus third reader (12-08): 4,043 flagged lines plus 826 following lines (a word split by a hyphen is read whole) read cold in 50 agents, 100 lines each (`scan/work/opus-read/adj/`), about 2% of the weekly Opus quota for the 50. `docs/jst/review/adjudicate_vn.py` decides each flag (`scan/work/adj-out/`): vn-wrong 1,645 (Opus has the engines' words and not VN's), vn-right 758, split 169 (the engines read half of a hyphenated word VN gives whole: no error), john 1,588 (VN additions, which may sit on the next line; Opus unsure; merged two-line crops; Opus agreeing with neither). The vn-wrong set mixes real slips (diversae for diversas, necessitat for necessitatur, dropped words) with VN's silent spelling changes (intrinsica for intrinseca); some may be the print's own misprints, kept as printed. Not yet checked by John.
- John's spot check (12-08): 100 random vn-wrong lines, 102 flags, ruled against the ink (`docs/jst/rulings/spot-vn-wrong-100.json`, page `scan/work/spot-100/`). 101 confirmed VN wrong; 1 was VN right (t1 p. 410 "communius", which Opus and both engines read "communis"). 31 of the 101 are words broken at the line's end, scored with Opus's reading of the next line joined on, since the page showed one line. So the vn-wrong set is about 99% right.

## Next

1. Review pages for `adj-out/john.jsonl` (1,588), sorted so likely VN errors come first.
2. Footnote lines: kraken read them (`kind: note`) but the comparison covers body text only.
3. Ground truth for the blind spots (lines with ii, ff, œ), and retrain, if the set-aside 445 matter.
4. House style for the final text (John, 12-08): no space between a word and a quotation mark, colon, or semicolon; applied after the text is settled, never in ground truth.
