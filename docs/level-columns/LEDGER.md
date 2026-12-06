# Level columns — issues, fixes, scores

The running record for the overnight climb (John 2026-12-05 23:50: "Keep an issues and fixes and scores memory Md
that survives autocompaction. I want best of everything. Come up with new fixes. Get creative."). Read this first
after any compaction. Rewrite entries in place; keep it short. Detail and dates: OVERNIGHT.md.

Branch claude/level-columns (worktree .claude/worktrees/level-columns). Anchors are emitted by
docs/mockups/2026-11-18-word-hover/production/corpus/emit_level.py on claude/word-hover-i3-score, then copied to
pipeline/data/level/ and, for the dev server (port 4391, data for Cat EN Meta Pol Top only), build/dist/<Work>/level/.
Not pushed, not deployed: both wait for John's yes.

## Scores (how to rerun: docs/level-columns/tools/)

| Measure | Bar | Now |
|---|---|---|
| Worst frame-to-frame change in follower speed, 800 px/s, upright phone (score.ts) | ≤ 0.033 (a fling's own) | 0.03 (was 22) |
| Same, sideways / desktop | ≤ 0.033 | 0.05 / 0.12 (short desktop rows) |
| Frames over the bar, 2000 px/s 120 Hz, phone | — | 3% (was 46%) |
| Word distance at reading line, median/90th px (appmeasure.mjs) | — | Pol I desk 19/41 · EN I desk 23/58, phone 22/48 · Cat 18/55 |
| Cited line landing, levelled vs not (citechk.mjs) | ≤ 10 px | 0–9 px (was up to 4,222) |
| Frame pacing, 4× CPU slowdown (perf.mjs) | same as off | same |
| Tests: shared / app | all pass | 2031 / 252 (00:32) |
| Rebuild cost after a resize, CPU 4× slow (setupcost.mjs) | — | +250–500 ms over the browser's own relayout; ~70 ms unthrottled, mostly 1.5 extra layouts |

## Fixed
- Stutter on phone: script-driven slide → scroll-driven CSS animation (compositor thread).
- Kinks in the slide → smoothing spline with adaptive stiffening (levelCurve).
- Short opening rows clipped → readingPoint reaches the screen's top at page top, bottom at page end.
- Rebuild mid-scroll when phone bars slide → viewport = documentElement.clientHeight; skip same-size resizes.
- Citation jumps landing off → leadMark / citedJump in setupColumns.
- Anchors laid on another translation → MATCHED 0.6 gate per chapter.
- Desktop app had no off switch → site (`b`) only.
- Panels narrowing the reader → ResizeObserver rebuild.
- NE I.3–5 Ostwald unlevelled → Opus v6 anchors added.
- Hard clip cut English lines in half at a row's edge → a 2.6em fade at each edge, its opacity on the same scroll
  timeline (compositor), shown only while text is hidden past that edge (fadeAt/fadeKeyframes). Pacing unchanged.

- Lead switch jumped the other column → it glides 0.32 s from its old place (translate, compositor); the script's
  --lc-y stays under the animation, which removes a one-frame unslid flash in Chromium (glide.mjs).
- Grok review (reviews/grok-2026-12-06.md), checked one by one:
  1 short pages started the reading point partway down (400–800 px at scroll 0) → straight ramp below 1.4 screens;
    a page that cannot scroll is left unlevelled. 2 citedJump could yank the view after the reader took over →
    dropped on wheel/touch/key, never applied while the script drives. 3 setup's scrollBy could land mid-fling →
    setup waits for 150 ms without scrolling (flingchk.mjs: correction now lands after the gesture). 4 resize guard
    off when nothing levelled → sizes kept always. 6 returning to two columns reset the lead → same book not
    reloaded. 7 last keyframe could be 100.0000001% → ends written as 0 and 100.
  Not changed: 5 (matches 4–12 words off): none occur on five books (measured with a switch); the ±12 search is
  for drift between page and data. 8 (rows under 8 px): no such rows (a row is at least a line).

## Open / ideas
- Grok round 2 (fades, glide, round-1 fixes): reviews/grok-2026-12-06-round2.log when done.
- Codex (gpt-6.2-sol, medium) after its five-hour window reopens at 01:13: the whole branch.
- Morning report page: docs/level-columns/report/ (template.html + data → index.html); publish after the reviews.
- Rebuild cost: could skip clearLevel when rows and lead are unchanged (saves ~1 layout). Not done: risk > gain.
- Bekker ticks in the English as anchors where no alignment exists (every public translation already has a level file, so only gap-filling; not measured).

## Checked, nothing to change
- Opus over Haiku (John 23:50): already so. No chapter has both; Opus fills every chapter it covers (Organon 517
  merged with Codex, Ethics Ross+Peters 230, Ostwald, Topics/SE, Poetics); Haiku only the rest.

## Rejected (and why)
- Every anchor instead of every second (THIN=1): 0–3 px worse at the median, desktop and phone, scored on all
  anchors. The smoothing, not anchor spacing, sets the error.
- Looser bend bar near row ends: −2 px error, but 5–12% of frames over the bar.
- Base smoothing 400 / 1000 vs 700: no clear win.
- Time-based easing (inertia): needs script per frame — what stuttered.
