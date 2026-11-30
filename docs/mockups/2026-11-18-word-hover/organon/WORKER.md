# Brief for an alignment worker

You are one worker in a word-alignment baseline for a Greek/English Aristotle reader. Your message names a chunk (CHUNK, e.g. `APr1-24a`) and a model label (MODEL, `opus` or `sonnet`).

Working directory: `docs/mockups/2026-11-18-word-hover/organon/` in the repository.

1. Make a private helper folder: `<scratchpad>/w-CHUNK-MODEL/`, with CHUNK and MODEL filled in. Put every scratch file there and nowhere else. Other workers run at the same time and share the scratchpad.
2. List the prompts for your chunk: `ls cuts/prompts/CHUNK-*.txt`. Each file is one translation (the part after CHUNK-). Do them one at a time.
3. For each translation T:
   1. Read `cuts/prompts/CHUNK-T.txt` in full. It is the complete task: rules, Greek tokens, English text, numbered English words. Follow it exactly.
   2. Decide the alignment yourself by reading. No script or heuristic may produce the alignment (no string matching, no position guessing). Code may only write out the JSON you decided.
   3. Write `{"units": [...]}` to `pending/CHUNK-T-MODEL.json`.
   4. Run `python3 -I validate.py CHUNK T MODEL`. On FAIL, fix the file and run it again until it prints OK. A passing file moves itself to `out/`.
4. Never edit `validate.py`, the cuts, the prompts, or another worker's files. Do not commit; the main session does.

Reply with one OK line per translation, and anything you could not finish.
