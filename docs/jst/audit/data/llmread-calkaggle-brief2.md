# Re-review brief (findings only; do not edit tracked files)

Model: gpt-6.2-sol, effort medium. Repo: /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn (git worktree). Files (new, untracked; read in full): `docs/jst/review/llm_read.py` and `docs/jst/kaggle-cal/build_notebook.py`.

Your earlier review of these two files is `docs/jst/audit/code-review-codex-2026-12-12-llmread.md` (15 findings). Since then a Claude agent changed both files to fix findings 1-3, 5-9, 11, and 13-15, added a known-limits note for 4, 10, 12 (partly fixed), and the read_calamari.py part of 13, and added selftests: `uv run -q --with pillow python docs/jst/review/llm_read.py selftest` (22 cases) and `python3 -I docs/jst/kaggle-cal/build_notebook.py --selftest` (14 cases). You may run `python3 -I docs/jst/kaggle-cal/build_notebook.py --selftest`; the uv one may fail in your sandbox (say so; do not count it as passed).

For each of the 15 findings: is it fixed, partly fixed, or not, with file:line. Then any NEW defect the changes introduced, especially any way a line's text can end up under the wrong id, be dropped, or be read twice, and any way a batch could be sent twice. Check that each selftest case actually fails on the broken behaviour it names (a test that would pass on the old code proves nothing). Static read; no API, no Kaggle, no OCR.

Return a numbered list: finding number, status, evidence; then new findings with severity (bug / risk / nit). Say what you did not check.
