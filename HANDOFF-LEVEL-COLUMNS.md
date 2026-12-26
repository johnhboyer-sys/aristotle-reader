# Handoff: Level columns (scrolling line lock), 2026-12-11

The Both view on the site has a **Level columns** mode. The English scrolls normally. The Greek is moved so that each
Bekker pair meets on the meeting line (the carets, a third of the way down the window). John wants it right "from
first open of page all the way to bottom of page".

The sister track, **where the English Bekker numbers sit**, has its own handoff: `HANDOFF-BEKKER-PLACEMENT.md` (this
folder). Most pairs the Greek still misses are English ticks placed lines off (column starts above all), so check
that file before blaming the motion code.

## 25 December: the pairs after the new Bekker numbers

Measured on the release build, 13 books at 402x714 and 1280x800, word links off (`docs/level-columns/tools/pairs.mjs`).

| | Pairs | Level | Within a line | Further off |
|---|---|---|---|---|
| Main before | 5,303 | 65% | 28% | 7% |
| Now | 5,370 | 67% | 29% | 4% (220) |

**The 220, by cause** (`pair-geometry.mjs`, then `miss-causes.mjs`; its model gives the page's own figure at every pair):

| | Pairs |
|---|---|
| The English really comes in another order, or runs ahead or behind for one number, and rule 3 below ("no up-down-up") leaves it | 185: 161 lone, 19 where the move costs more than it gains, 5 in reversed order |
| Out of reach: a chapter's top or end, or no room at the speed limits | 35 |
| Misplaced numbers | none found; 189 of the 212 different numbers were checked against the word links, and the ten doubtful ones read |

- After the big ones the columns are level again at the next number or the one after: Poetics 1456a10 (32 lines, a line Fyfe moved), 1458b15, Posterior
  Analytics 79b30, Parts of Animals 641b5, On the Soul 409b30.
- **Nothing in the motion was changed.** Closing these needs more turns, or a sharper start at a chapter's top; both are John's to feel (below).
- **Scrolling** (`scroll-check.mjs`, Ethics VI, Metaphysics VII, Poetics I, On the Soul II, both screens): never backward, never over 2.2x, no jolts.
- **WebKit on Linux** (2.52) keeps them as level as Chromium or better, and the same without scroll-driven animation.
- **No level columns at all,** on the live site either, for want of data in `pipeline/data/level`: AthPol, MM, Plant, Prob, RhetAl, Spir.
- **Fixed: a chapter's opening printed twice** (`pieceCont` in Reader.svelte) at Ethics 1144b in Ross, Ostwald and Peters and 1158a in Ross and
  Peters. Every book of the Ethics and the Rhetoric, in each translation, now prints the data's words exactly once.
- **An older fault, left alone:** in a phone-width window with a mouse, pressing one of a page's first Greek words can scroll the page 30 to 85 px under
  the pointer (`revealFocus`), so the click misses. A tap isn't affected in Chromium's phone emulation.

## The goal John confirmed (12-08, "great. you understand.")

1. The Greek is locked to the page most of the time. It adjusts only in short waits or catch-ups.
2. Every move pays off: it ends with a pair exactly level as its number reaches the carets, and nothing moves after
   until the next approach.
3. Within a line, hold. No up-down-up.
4. Never backward, never over 3×, no jolts.
5. Chapters start together: the first line of each chapter is a pair, one Greek block per chapter, no blank space at
   a chapter's start.
6. The page opens level and ends level.

One call in the build is mine, not his: **a lone number that disagrees with its neighbours is taken as misplaced and
not chased**. He has not felt it yet. `?lcswing=1` on the dev server flips it (the Greek moves out and back for a lone
pair), so he can judge both on the phone.

## Where the work is

- **Live since 12-12:** the notice under Aa (PR #255, until 6 January 2027).
- **Live since 12-11:** PR #252, merged at `873337be6d` and deployed the same day (DEPLOY-STATUS.md). What is live
  is the stop-and-wait design below. The even glide is a dev-only flag and is not live.
- Worktree `/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space`, branch `claude/level-space`,
  level with main after the merge. Start the next change on a new branch off main.
- Code: `shared/lib/level-columns.ts`, `shared/lib/level-layout.ts`, `shared/lib/row-groups.ts`,
  `shared/components/Reader.svelte`, `shared/styles/b.css`, `shared/styles/global.css`.
- Tests changed: `shared/__tests__/components.test.ts`, `level-columns.test.ts`, `level-columns-smooth.test.ts`,
  `row-groups.test.ts`; new `level-layout.test.ts` and fixtures `shared/__tests__/fixtures/level-bekker/`,
  `level-cat-phone-bekker.json`.
- The issue list with every ruling and its time: `docs/level-columns/ISSUES-2026-12-07.md` (issues 1–17). Older
  history: `docs/level-columns/LEDGER.md`, `OVERNIGHT.md`.
- Old Codex briefs (rounds 1–9, tolerance) are in `docs/level-columns/briefs/`. Untracked scratch; don't
  commit them.

## How it works now

- **Meeting line:** `READ = 1/3` of the viewport (`readingPoint` in `level-columns.ts`). Ruled 12-07 (issue 15).
  `?lcline=middle` is a dev-only switch.
- **Which pairs the Greek meets (rewritten 12-08, Fable):** `chooseLocks` in `level-columns.ts` is a cheapest path
  over the row's pairs. A path is a list of locks; between two locks the Greek makes one move that starts and ends
  at page speed (`transition`). The prices: a move 1, each pixel moved 0.0015, a move against the one before it 1
  (`TURN`), a pair more than a line off as it crosses 2.5 (`MISS`), a pair within a line 0.1 a line (`HELD`). Pairs
  still on screen at the page's end count double. So: a lone pair off by more than a line is missed (2.8) rather
  than swung for (3 or more); two pairs that agree are followed out and back; a steady climb is taken in few moves.
  The old chooser (`tolerate`, `delayTopLocks`, `bestPath`, pass-through speeds, the `lctol` switch) is gone.
- **Motion:** speed 0–3×, jolt cap 0.35 per frame, never backward. A wait starts as late as it can. A catch-up now
  ends at the lock too, at a quarter above page speed when the span has room (`CATCH_UP`), and spreads over the span
  only when a row's visible edge forces it.
- **No lock is passed at speed.** The old build met close pairs "in passing" at 0.5× or 2×; now every lock is level
  with the Greek moving at the page's speed, or it is not a lock.
- **No late meets.** A pair the Greek cannot reach while the chapter's top is on screen is left unmet (the old build
  moved for it after its number had passed). Categories ch. 3, 1b:15 on a phone is the case to look at.
- **First line of a chapter is a pair** (issue 11): `firstLinePair`. **One Greek per chapter** (issue 13):
  `rowGroups(..., wholeChapters)`. **Chapter's first line carries its number in both columns** (issue 12):
  `chapterOpen` in Reader.svelte. **No blank space at a chapter's start** (issue 6).
- **Page open and end:** a pair above the line at scroll 0, or below it at the last scroll, is judged there
  (`placeLock`). `pageEndRoom` adds scroll room so the last locks can be met.
- **Carets** (issue 17): two small red marks in the outer margins at the meeting line. Screenshots in
  `docs/level-columns/carets-shots/`.

## Measured (browser, 12-08; old build → new)

Tools: `node docs/level-columns/tools/trace.mjs <base> <Work/book> <WxH> "" out.json` reads the curve the page plays
and checks each pair in the DOM (19 s a page); `node docs/level-columns/tools/report.mjs out.json [chapter] [--brief]`
prints each pair at its crossing (level, held within a line, or MISS) and the Greek's moves. The old `lockgate.mjs`
tested the middle line and demanded every pair exact; it is removed. Dev server: `npx astro dev --port 4395` in
`app/` with Node 22.

| Page, screen | Pairs | Over a line off | Turns | Level only in passing | Over 2× |
|---|---|---|---|---|---|
| Cat 1, desktop | 244 | 16 → 15 | 23 → 0 | 14 → 0 | 7 → 0 |
| Cat 1, phone upright | 244 | 9 → 37 | 80 → 22 | 7 → 0 | 13 → 5 |
| Cat 1, phone sideways | 244 | 12 → 30 | 71 → 23 | 1 → 0 | 14 → 5 |
| EN 1, desktop | 141 | 0 → 1 | 2 → 0 | 1 → 0 | 0 → 0 |
| Meta 1, desktop | 189 | 20 → 15 | 17 → 1 | 7 → 0 | 7 → 0 |
| Poet 1, desktop | 257 | 18 → 10 | 10 → 1 | 6 → 0 | 3 → 0 |
| Pol 1, desktop | 158 | 13 → 9 | 6 → 3 | 2 → 0 | 1 → 0 |
| DA 2, desktop | 190 | 5 → 6 | 5 → 1 | 2 → 0 | 1 → 0 |

- All 18 pages were traced (six works, three screens); the other phone rows follow the Categories pattern. The
  report's "level only in passing" still counts a pair that is not a lock and happens to be level mid-move (one
  each on four phone pages).
- The desktop is better on nearly every count. **The phone is a trade:** two thirds fewer turns, and more pairs left over a
  line off (Categories upright: 235 of 244 within a line before, 207 now). I read the Categories phone misses one by
  one. They are column starts (5b:1, 6a:1, 8a:1, 8b:1, 10a:1: the known late-tick fault), ticks with uneven English
  gaps beside even Greek gaps (3b:5, 6a:30, 13a:35), and pairs at a chapter's top the Greek cannot rise to (1a:20,
  1b:15, 4b:30, 11b:5). The placement track should clear most of the first two kinds.
- **Categories ch. 3 on a phone is the case John will see first.** 1b:15 is a real pair, rightly placed (I read both
  texts), and it crosses the carets five lines apart, under either rule. Once the chapter's top has left the screen
  the Greek has 190 px to rise 153 px, and the acceleration cap for a long span (0.15 a frame) does not allow it.
  The old build rose for it after the number had passed. Meeting it needs one of: the sharper cap (0.35) there, a
  late meet, or blank space at the chapter's start (ruled out, issue 6).
- With `?lcswing=1` the phone is back near the old pair count and the old turn count.
- On a phone the ticks are about 600 px apart and a wait is a dead stop of 100–330 px. That is what lock-and-wait
  means there; John has not judged it.
- **Every phone number above was measured in Chrome, and John's phone is Safari.** Safari lays the phone's English
  out about 15% longer (Categories page 138,184 px against 119,910): `text-wrap: pretty` on
  `.b-ec .overlay-prose` (`b.css`, the 700 px block) reshapes every line in Safari and only a paragraph's last lines
  in Chrome. Measure phones with `ENGINE=webkit node trace.mjs …`. Categories at his screen (402x714), Safari:
  187 level, 41 held, 16 missed, 171 moves, 101 dead stops, 9 turns, Greek travel 30,061 px. The same with the rule
  off: 142, 69, 33, 124 moves, 48 dead stops, 21 turns, 15,406 px (close to Chrome). The longer English makes the
  Greek fall behind steadily: fewer turns and misses, twice the stopping.
- John's first phone finding (12-09): Categories ch. 5, 2a:25 sits 19.5 px low at the carets. It is a held pair
  (2a:20 is met, and 25 needs 19.5 px less), so the rule worked as written and he read it as not lining up. The
  tolerance (one Greek line with its padding, 31 px) is looser than his eye.
- John's second phone finding (12-09): text is briefly absent in a column, then appears (his picture: the Greek
  blank below 2b:1 in Categories ch. 5 while the English runs on). Not reproduced: headless engines paint in full.
  The reader draws nothing lazily, so this is Safari painting late. My guess, unproven: each chapter's Greek is one
  tall layer (19,498 px in ch. 5) that a scroll timeline moves, and Safari paints such a layer in strips near where
  it expects it. Main animates the same way, so the mechanism is not new. Asked John to untick Level columns under
  Aa and scroll the same stretch: if the blanks go, it is the moving layer (try smaller layers, one change at a
  time, on his phone); if they stay, it is Safari on a 138,000 px page.
- He restated the goal on 12-09: the English scrolls as normal and the Greek always matches, smoothly, without
  zigzag or bounce. I told him the three ways to spend the height difference: in bursts (this build), evenly (the
  Greek glides at its own pace between numbers: every pair exact, no stops, never locked to the page; not built), or
  in the layout (equal heights by spacing; not built). The even one fits his words best; build it behind a flag
  after his test so he can flip between the two.

## Pilot, 12-09: the even glide (dev flag) and a pair at every line (dropped)

John asked for a quick pilot. An Opus agent built it; I changed the every-line points afterwards. Without a flag
nothing changes (the no-flag trace is knot for knot the same).

- `?lcglide=<px>` (`glide()` in `level-columns.ts`, wired through `rowLocks`): between a row's first and last lock
  the Greek follows the taut string through a window of ±px at every pair. Slope stays in [−2, 1], so it never moves
  backward and never passes 3×; a pair out of reach is missed. No corner rounding yet. A row whose clip limits
  cannot be kept falls back to today's curve (none did on Categories).
- `?lclines=1` put a point at every Greek line from the word anchors. **John dropped the idea on 12-10 and the
  code is removed**; the finding below is why.
- Measured in Safari's engine, Categories, 402x714 (level / within a line / missed of 244 visible numbers):
  no flag 187 / 41 / 16 with 101 dead stops; `lcglide=0` 237 / 6 / 1, no stops, pace 0.46–1.19× for the middle
  90%, 102 pace changes over 0.25×, largest 2.65×; `lcglide=13` 33 / 210 / 1 (all within 13 px), 83 pace changes;
  `lclines=1&lcglide=0` 24 / 129 / 91, 608 pace changes; `lclines=1&lcglide=27` 20 / 125 / 99, 155 pace changes.
- **The glide on the Bekker numbers does what John asked for, short of rounding its corners.** Its faults are
  the data's: a misplaced tick becomes a sprint (ch. 6, 5b:1 → 5b:5 runs at 3× for 135 px).
- **Every-line pairing from the word anchors does not work.** The file holds one to three anchors a line, and a
  word pair sits up to three rows from where the line's number sits (2a:25: its first word pairs three rows above
  the tick, because the translator moved the verb). The stray is as large as a line's own advance, so exact
  pairing zigzags, and a window wide enough to be smooth is no finer than the five-line numbers. The word points
  also leave about 100 of the 244 visible numbers over a line apart. Ch. 4's refs fail the `MATCHED` test (not
  looked into).
- Scratch: `/private/tmp/claude-501/s/156057244666/scratchpad/pilot/` (traces, `pace.mjs`, `cmp.mjs`).
- John on his phone, 12-10 (chat, not a ruling): he does not like `lcglide=13`. His read of `lcglide=0` is not in yet.
- **Test sheet for John (12-10):** https://claude.ai/artifact/Wyqq9tUwYeCEqasBfSuuT9 (slug
  `f2c8c3d4-38fb-4de2-a265-40f1a9be862c`, db collection `answers`, doc = question id `q01`–`q15`,
  `{q, choice, label, at}`). Fifteen cards, each a deep link (`?loc=2a:25&lcglide=0`) and one-tap answers. His taps
  there are his rulings; read them with `db_list`. Since the 12-11 deploy its plain links open the live site. The glide links
  still bake in the Mac's address (10.163.24.63:4395 on 12-11): on a new Wi-Fi, start the dev server, change `BASE`
  in `docs/level-columns/glide-test/index.html`, and republish.
- Next if John likes the glide on his phone: round the corners, decide the window, then rule it against the
  burst design from his own use; the placement track's better ticks help both.

## Tests

- `level-columns.test.ts` (46), `level-columns-smooth.test.ts` (75), `level-layout.test.ts` (34), `row-groups.test.ts`
  (9), `components.test.ts` (93) pass, and `npm run check` in `shared/` is clean. Run one file at a time
  (`npx vitest run __tests__/<file>` in `shared/`, Node 22); the full suite and builds go to CI.
- Run `npm ci` in `shared/` first in an old worktree. On 12-11 a stale install (happy-dom 20) passed a test that
  CI's happy-dom 21 failed.
- The fixture gate in `level-columns-smooth.test.ts` asserts, on all 18 pages: every lock level within a pixel with
  the Greek at page speed, waits late, speed and jolt caps, clip edges clear, first lines level, and a budget for
  missed pairs and turns by screen. The budgets are a ratchet set just above today's numbers.
- The `level-bekker` fixtures date from 12-06, before one Greek per chapter. They still exercise the chooser, but they
  are not today's layout, and no exporter for them is in the repo. Measure them again (levelling off, the fields
  `trace.mjs` reads) when the placement track lands.

## Open, not ruled

- The lone-number rule above (`?lcswing=1` to compare).
- Blank space at a chapter's END (`followerBottomRoom`, issue 6).
- The column letter on every Bekker number (issue 8). Show options as pictures first.
- Phone tolerance is one phone line (31 px). A Bekker line wraps to about three phone lines.
- Issues 7, 10, and 14 were mostly data. Re-check after the placement track lands.

- From the Grok review of #252 (`docs/level-columns/reviews/grok-2026-12-11-pr252.md`), left open: setting the
  keyframe sheet takes about 0.2 s in WebKit on the Mac (the sheet's size is not the cause); the meeting line can sit
  under the bar in a window under about 200 px tall; `REACH` caps a span at 96 pairs; a rewrap that keeps every
  column's height is not seen. Its two real bugs are fixed (a dropped tick in a joined chapter, a cited line under
  the controls).

- **One-line gaps on live (John, 12-11): measured, not changed.** Record:
  `docs/level-columns/HANDOFF-2026-12-12-one-line-gaps.md`. Categories, WebKit 402x714: 41 of 244 pairs held, 20 of
  them 20-31 px off, nearly all lone. The English numbers are not the cause (line start would move only 3 of the 20).
  No setting of stop-and-wait closes them without three to four times the direction changes; the glide (6 held) is
  the other way. John's pick between them is the test sheet's last card.

## Next steps

1. John keeps refining. Read his taps on the test sheet (its last card picks the design). If he picks the glide,
   soften its corners first; it then needs a way to be on outside the dev server.
2. The glide can only be tried on the dev server, which must listen on his Wi-Fi ("new wifi" is his yes; stop it
   after). An option to put to him: let `?lcglide=` work on the live site, so he can test anywhere.
3. Fix what he finds. Screenshots for any look change, one change per picture (the `text-wrap: pretty` question on
   phones is the first).
4. Each further PR and deploy needs his yes. Codex reviews once at the PR when it has budget; Grok when it does not.

## Rules that bind this track

- No commit, push, or deploy without John's explicit yes. His 12-11 yes covered #252 and its deploy, not later ones.
- His rulings come from taps in an artifact; chat is discussion. He won't rule from text: show options as pictures.
- No explainer text in the reader. He reads on a phone, often sideways, with impaired vision: never shrink type or
  tap targets.
- Pass `model:` on every agent and put the model in its label. Opus runs at effort high.
- Implementation and review are never the same model family.
