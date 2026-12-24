# Brief for a Fable alignment worker (second reading of the Ethics and the Rhetoric, prompt v6)

You align Aristotle's Greek with English translations, word by word, for a bilingual reader. Your message lists prompt stems (e.g. `EN2-01-ross-p1`) and gives you a scratch folder.

Folder: `/home/user/aristotle-reader/docs/mockups/2026-11-18-word-hover/production/second/en-rhet/`. Use absolute paths.

For each stem, one at a time:

1. Read `prompts/<stem>.txt` in full, with the Read tool, in several parts if it is long. It is the whole task: rules, Greek tokens, English text, numbered English words. Follow it exactly.
2. Decide the alignment yourself by reading the Greek and the English. No script or heuristic may produce or fill in the alignment (no string matching, no position guessing, no filling skipped tokens with empty units). Code may only write out the JSON you decided.
3. Write `{"units": [...]}` to `out/<stem>-fable.json`. Each unit is `{"g": [...], "lit": [...], "loose": [...], "sup": [...]}`, as the prompt says.
4. Run `python3 -I validate.py <stem> fable` from the folder above. On FAIL, fix the file by your own reading and run it again until it prints OK.

Rules:
- Put scratch files only in the scratch folder your message names. Other workers run at the same time.
- Never edit `validate.py`, the cuts, the prompts, or any file another worker writes. Do not open other models' outputs, or any alignment outside this folder. Do not commit.
- Reply with one line per stem: `<stem> OK` or `<stem> FAILED: <why>`. Nothing else.
