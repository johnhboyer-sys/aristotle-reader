# Level columns: the one-line gaps, 12-11 to 12-12

A dated record, not a rolling handoff: don't rewrite it. The track's rolling handoff is `HANDOFF-LEVEL-COLUMNS.md` at
the root; it points here.

## What shipped before this

- PR #252 (stop-and-wait) merged at `873337be6d` and deployed on 12-11: Worker version `12ab9bb4`, tag
  `deploy/2026-12-11`. The live trace in WebKit matched the branch: 187 level, 41 held, 16 missed on Categories.
- Fixes from the Grok review went in with it: a joined chapter's next column keeps its own tick for the same line
  (`openFlow` in `Reader.svelte`); an added tick names the opening column even when that column has no English
  there; `centreTarget` never puts a cited line under the controls. Review and dispositions:
  `docs/level-columns/reviews/grok-2026-12-11-pr252*.md`.
- PR #253 put the deploy record and the track handoff on main.

## John's report (12-11)

"There's still a lot of place (on live site) where there's a one line gap between numbers at the carets."

## What I measured

Categories, Playwright WebKit at 402x714 (his phone), 244 pairs.

- 41 pairs are held (left up to a line off), 20 of them 20 to 31 px off. Nearly all are lone: both neighbours meet
  level.
- I first told him the English numbers were likely misplaced. That was wrong. Line start (the placement track's rule)
  would move only 3 of the 20: 4a20 and 9b25 by 8 words, 8a20 by 3. The other 17 already sit at line start.
- The cause is the texts: between two numbers, English and Greek don't run at the same rate, so a pair in the middle
  lands up to a line off while its neighbours meet.

Settings tried, through temporary query switches that weighted `HELD` and `TURN` in `chooseLocks`
(`shared/lib/level-columns.ts`). The switches are removed; the code is as live.

| Setting | Level | Held | Missed | Direction changes |
|---|---|---|---|---|
| Live | 187 | 41 | 16 | 9 |
| Held x3 | 194 | 41 | 9 | 23 |
| Held x10 | 204 | 37 | 3 | 35 |
| Held x15 | 212 | 29 | 3 | 35 |
| Held x20, turn x2 | 213 | 28 | 3 | 35 |
| Held x30 | 217 | 24 | 3 | 37 |
| `?lcswing=1` | 203 | 38 | 3 | 35 |
| Held x20, turn x10 | 187 | 33 | 24 | 1 |

- Of 17 lone held pairs that could be checked, 6 could be met by a move one way; 11 need a move out and back.
- Most of the extra direction changes come from meeting the missed pairs, not the held ones.

## Conclusion

Stop-and-wait cannot close these gaps without bounce. Closing them costs three to four times the direction changes;
forbidding turns instead raises misses from 16 to 24. The glide (`?lcglide=<px>`, dev only) holds 6 on the same page,
at the cost of uneven speed. So the choice is today's held gaps against the glide, and it is John's.

## Open

- The last card on the glide test sheet decides it: artifact "Glide scroll test", slug
  `f2c8c3d4-38fb-4de2-a265-40f1a9be862c` (source `docs/level-columns/glide-test/index.html`). No taps yet. Its glide
  links need the dev server on his Wi-Fi ("new wifi" is his yes).
- If he picks the glide: soften its corners, then make it work outside the dev server. That is a PR and a deploy, each
  needing his yes.
- If he keeps stop-and-wait: the 3 misplaced numbers above go to the placement track (`HANDOFF-BEKKER-PLACEMENT.md`).

## How to measure again

From the repo root, with the dev server up on port 4395 (or `https://aristotle.johnhboyer.com` as the base to trace
live):

```
ENGINE=webkit node docs/level-columns/tools/trace.mjs http://localhost:4395 Cat/1 402x714 "?query" out.json
node docs/level-columns/tools/report.mjs out.json --brief
```

The query needs its leading `?` (without it the trace finds 0 pairs). Run one browser job at a time.

## Tidy state at the end (12-12)

- No server running for this track; `app/dist` in the deploy worktree (`.claude/worktrees/deploy-2026-12-06`) is
  deleted, the worktree kept for the next deploy.
- Codex was benched for the week at 99%; it reset to 16% on 12-12 (its five-hour window was full that evening).
