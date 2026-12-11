Adversarial code review, FINDINGS ONLY. Do not edit any tracked file. Do not run line_status.py, build_ledger.py, or anything that loads the VN JSON or line data (minutes, large files). You may run `python3 -I docs/jst/review/test_tome_align.py` (fast, synthetic) and small Python probes that import docs/jst/review/tome_align.py and call its functions on inputs you type.

Repo: /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn (branch claude/jst-vetera-novis). Under review: everything since commit 860241f444 in docs/jst/review/tome_align.py, line_status.py, test_tome_align.py. Full diff: docs/jst/audit/data/grok-tomealign2-2026-12-11.diff. Your earlier review of 860241f444 is docs/jst/audit/code-review-grok-2026-12-11-tomealign.md; its fixes are in this diff too (commit 12d2213328), check them.

Context. A Latin text (VN, with our corrections) is checked line by line against OCR of a printed two-column book. tome_align.place() sets our words on the printed lines; line_status.py gives each printed line a status (same, punct, differ, heading, empty). What the new code claims (docstrings in tome_align.py):
- reading_order(lines): columns read L then R, except a heading across both columns bands the page (upper L, upper R, lower L, lower R).
- edge_numbers(col, words, raw): restores a citation number the gutter stripper took ("lect. 2." at an L line's end after a stop/comma/paren or a CITE word; 1-2 digits at an R line's start).
- margin_only(words): a line holding only margin numbers.
- place(): hyphen joins, a reader-missed hyphen joins only when the halves make our word and are not both our words; a stop read as a hyphen does not join two words of ours; unfuse() drops a margin number fused after a line's hyphen ("defi-3o"); breaks= stops joins across a left-out page.
- glue_marks(words): a token of marks alone joins its word (opening marks « „ “ ‚ ‘ ( [ forward, others back), used before the punctuation compare in line_status.

Look for, each with a concrete input -> wrong output -> expected output:
1. Inputs where these functions give a wrong result: a real number dropped or a note mark restored as a number by edge_numbers; reading_order reordering a normal page or missing a spanning heading; glue_marks changing a line's letters or losing a token; unfuse eating a real word ending.
2. line_status: a line counted same when the text differs, or differ when only spacing of marks differs.
3. Tests that stay green for wrong behaviour.
Do not report style. Return a numbered list of findings (file:line, input, got, expected), then "No finding" items you checked, then "Not checked".
