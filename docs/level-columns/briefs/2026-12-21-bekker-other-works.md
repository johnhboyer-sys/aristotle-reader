# Brief: Bekker tick rules for the other works

**Goal:** bring the English Bekker tick rules (R1–R7, `docs/level-columns/bekker-tick-rules.md`) to the works they do
not yet reach, starting with a pilot John rules by tap. Done = a pilot page with his taps recorded and scored, and a
written yes or no from him on applying the rules to each pilot translation. Nothing applied to `sources/` before that.

**Read first:** `HANDOFF-BEKKER-PLACEMENT.md` and `docs/level-columns/bekker-placement-process.md` on branch
`claude/level-space` (worktree `.claude/worktrees/level-space`). Tools in `docs/level-columns/apply/`.

**Scope, in order:**
1. NE Ostwald Books II–X (today his printed marks): the links exist (`apply/rules.py` loads Book I through
   `collect2`); widen the loader, pilot one chapter per book range.
2. The works with Opus or Fable word links on `origin/claude/fable-hover-pilot`: natural philosophy, Metaphysics,
   Politics (Jowett), Rhetoric. They need a case loader like `rules.main_cases` / `other_cases`, then a pilot in
   fresh chapters (one per translation, about 6 ticks each, Right / Wrong + tap), built like `apply/r7check.py`.
3. Works with only Haiku links stay out: the links are too sparse (`haiku-pilot/`).

**Constraints:** branch from `claude/level-space` in a worktree of its own; touch only new files plus loader
additions in `apply/rules.py`. Never put Ackrill, Tredennick, Irwin, or gated Rackham (Pol to 2028, EE and AthPol to
2031) on a ruling page; NE Rackham is fine. Rulings come only from John's taps. No commit, push, or PR without his
yes. Builds one at a time. Pass `model:` on every agent.
