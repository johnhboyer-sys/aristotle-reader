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

## Next

1. Full Tesseract run, column-split, hOCR kept for line boxes: Jetstream2 or Kaggle, not the Mac.
2. Draw the 30-page sample (6 per VN part, body pages only, fixed seed, written to a file) BEFORE looking at any flag.
3. Align VN to Tesseract per volume, normalise both, flag word disagreements; class each: Tesseract non-word vs both real Latin words (Diogenes Latin morphology).
4. Tap page for John: each flag on a sampled page against the crop; plus about 5 whole pages proofread for errors both readers share.
5. Lines where VN and Tesseract agree are usable ground truth whatever the overall rate.
