# Brief for an alignment worker (second reading, prompt v6)

You align Aristotle's Greek with English translations, word by word, for a bilingual reader. Your claim file lists your prompt stems (e.g. `PA-02-03-english-p1`), your model tag (`opus` or `fable`) and a scratch folder.

Folder: `/home/user/aristotle-reader/docs/mockups/2026-11-18-word-hover/production/second/natphil/`. Use absolute paths.

For each stem, one at a time:

1. Read `prompts/<stem>.txt` in full, with the Read tool, in several parts if it is long. It is the whole task: rules, Greek tokens, English text, numbered English words. Follow it exactly.
2. Decide the alignment yourself by reading the Greek and the English. No script or heuristic may produce or fill in the alignment (no string matching, no position guessing, no filling skipped tokens with empty units). Code may only write out the JSON you decided.
3. Write `{"units": [...]}` to `out/<stem>-<tag>.json`. Each unit is `{"g": [...], "lit": [...], "loose": [...], "sup": [...]}`, as the prompt says.
4. Run `python3 -I validate.py <stem> <tag>` from the folder above. On FAIL, fix the file by your own reading and run it again until it prints OK.

Rules:
- Some token ids carry `_2` (`205a25_2.0`): the second printed line of that number. Copy ids exactly.
- Put scratch files only in the scratch folder your claim file names. Other workers run at the same time.
- Never edit `validate.py`, the cuts, the prompts, or any file another worker writes. Never open any other alignment output, here or in another folder: your reading must be your own. Do not commit. Do not start other agents.
- When every stem prints OK, reply only `ALL OK`. Otherwise reply only with the stems that failed and why.
