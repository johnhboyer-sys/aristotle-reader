# Haiku corpus run for level columns (2026-12-05)

`prep.py` cuts every public translation not yet aligned and writes v6 prompts; `../run_batch.py` with BATCH_MODEL=claude-haiku-5-5 BATCH_EFFORT=medium BATCH_MAXTOK=128000 BATCH_DIR=<this folder> submits and fetches; `anchors.py` builds the mock's Haiku-anchored NE Book I (`site-design/out/align-haiku.json`, open `reader.html?anchors=align-haiku.json#sync-g`). cuts/, prompts/ and out/ stay out of git (78, 147 and ~50 MB); the book files they come from are frozen in ~/Developer/word-hover-cuts/corpus/src-2026-12-05.

Cuts that failed (32 of 3,312 chapters; not submitted):

- DA-03-06-english
- DA-03-06-ross
- DM-01-06-english
- EE-01-03-english
- EE-03-05-english
- EE-05-01-english
- EE-05-02-english
- GA-02-01-english
- GA-03-05-english
- GA-03-07-english
- GA-05-01-english
- HA-08-05-english
- Isa-01-01-english /aristotle-reader/.claude/worktrees/word-hover-i3/docs/mockups/2026-11-18-word-hover/production/cut.py", line 87, in <module>
- Isa-01-02-english /aristotle-reader/.claude/worktrees/word-hover-i3/docs/mockups/2026-11-18-word-hover/production/cut.py", line 87, in <module>
- Isa-01-03-english /aristotle-reader/.claude/worktrees/word-hover-i3/docs/mockups/2026-11-18-word-hover/production/cut.py", line 87, in <module>
- Isa-01-04-english /aristotle-reader/.claude/worktrees/word-hover-i3/docs/mockups/2026-11-18-word-hover/production/cut.py", line 87, in <module>
- Isa-01-05-english /aristotle-reader/.claude/worktrees/word-hover-i3/docs/mockups/2026-11-18-word-hover/production/cut.py", line 87, in <module>
- Isa-01-06-english /aristotle-reader/.claude/worktrees/word-hover-i3/docs/mockups/2026-11-18-word-hover/production/cut.py", line 87, in <module>
- Isa-01-07-english /aristotle-reader/.claude/worktrees/word-hover-i3/docs/mockups/2026-11-18-word-hover/production/cut.py", line 87, in <module>
- Isa-01-08-english /aristotle-reader/.claude/worktrees/word-hover-i3/docs/mockups/2026-11-18-word-hover/production/cut.py", line 87, in <module>
- Isa-01-09-english /aristotle-reader/.claude/worktrees/word-hover-i3/docs/mockups/2026-11-18-word-hover/production/cut.py", line 87, in <module>
- Isa-01-10-english /aristotle-reader/.claude/worktrees/word-hover-i3/docs/mockups/2026-11-18-word-hover/production/cut.py", line 87, in <module>
- Isa-01-11-english /aristotle-reader/.claude/worktrees/word-hover-i3/docs/mockups/2026-11-18-word-hover/production/cut.py", line 87, in <module>
- Isa-01-12-english /aristotle-reader/.claude/worktrees/word-hover-i3/docs/mockups/2026-11-18-word-hover/production/cut.py", line 87, in <module>
- Isa-01-13-english /aristotle-reader/.claude/worktrees/word-hover-i3/docs/mockups/2026-11-18-word-hover/production/cut.py", line 87, in <module>
- Isa-01-14-english /aristotle-reader/.claude/worktrees/word-hover-i3/docs/mockups/2026-11-18-word-hover/production/cut.py", line 87, in <module>
- Isa-01-15-english /aristotle-reader/.claude/worktrees/word-hover-i3/docs/mockups/2026-11-18-word-hover/production/cut.py", line 87, in <module>
- Isa-01-16-english /aristotle-reader/.claude/worktrees/word-hover-i3/docs/mockups/2026-11-18-word-hover/production/cut.py", line 87, in <module>
- Isa-01-17-english /aristotle-reader/.claude/worktrees/word-hover-i3/docs/mockups/2026-11-18-word-hover/production/cut.py", line 87, in <module>
- Phys-03-05-english
- Phys-04-04-english
- Phys-05-03-english
