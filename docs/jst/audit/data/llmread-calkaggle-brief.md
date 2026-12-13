# Review brief (findings only; do not edit tracked files)

Model: gpt-6.2-sol, effort medium. Repo: /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn (a git worktree). Both files below are new and untracked; read them in full.

1. `docs/jst/review/llm_read.py` — cuts column images from the Reiser scan PDF (tome 1), numbers every Tesseract/kraken line box in the image margin, sends the images to the Anthropic Message Batches API (Claude Opus 5.5, structured JSON output `{"lines":[{"n","text"}]}`), fetches results, keys each returned line number back to line ids, and flags lines. A production run already read t1 pdf pp. 252-882 (1,890 requests, 61,163 rows). Running heads and page-wide footnotes go to a separate full-width "F" image per page; a printed line Tesseract split into L and R boxes becomes one numbered row carrying both ids.
2. `docs/jst/kaggle-cal/build_notebook.py` — writes a Kaggle notebook that installs Calamari 2.3.1 / TF 2.15.1 in a Python 3.11 venv, fetches the scan PDFs and checks sha256, checks a dataset MANIFEST, runs a smoke read that must match an older read, then reads 61,920 line boxes with docs/jst/review/read_calamari.py and asserts one output row per input id.

What matters (in order): any way a line's text can end up under the WRONG line id, or a line be silently dropped, doubled, or read from the wrong image region (off-by-one numbering, rows spanning two boxes, the F-image moves of note lines, the `+` line matching, missing/duplicate numbers not flagged, results keyed by position instead of custom_id); any way a batch could be sent twice or spend past the cap; any way the Calamari notebook could pass its gates while reading the wrong pages, a truncated file, or the wrong model. Also: flags that can never fire, checks that compare a thing to itself, exceptions swallowed.

You cannot call the API or Kaggle; do not try. Static read only; you may run `python3 -I -c` snippets that import nothing from the network. Data files are under sources/john-of-st-thomas-vetera-novis/scan/work/ (large; do not load whole files beyond a few MB).

Return: a numbered findings list, each with file:line, the concrete failure (inputs -> wrong result), and severity (bug / risk / nit). Say "no findings" for an area you checked and found clean, and name what you did not check.
