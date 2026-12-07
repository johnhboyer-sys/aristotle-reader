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

## Next

1. Fetch the Kaggle tarball; check every page has both hOCR files.
2. Draw the 30-page sample (6 per VN part, body pages only, fixed seed, written to a file) BEFORE looking at any flag.
3. Align VN to Tesseract per volume, normalise both, flag word disagreements; class each: Tesseract non-word vs both real Latin words (Diogenes Latin morphology).
4. Tap page for John: each flag on a sampled page against the crop; plus about 5 whole pages proofread for errors both readers share.
5. Lines where VN and Tesseract agree are usable ground truth whatever the overall rate.
