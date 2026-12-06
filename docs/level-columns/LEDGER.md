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

- Grok round 2 (reviews/grok-2026-12-06-round2.md): 3 reduced motion froze the slide (the site's `.dir-b *
  {animation:none!important}`): English stuck at 0 and clipped (rmchk.mjs: 0 0 0 → −328 −519 −906) → slide exempt.
  2 fade opacity interpolated only between slide knots (full fade late on long straight pieces) → keyframes where
  the hidden length crosses 0 and 32 px. 4 reading point switched rules at 1.4 screens (up to 80 px jump on a 1 px
  height change) → blended over 1.2–1.6. 5 a failed fetch stuck for the book → neither cached nor remembered.
  Not changed: 1 (fade vs compare label): three-column rows exist only in compare, which never levels.

- Codex verify pass (reviews/codex-2026-12-06-verify.md): 4 of 8 fixes yes, 4 partly; 7 new. Fixed: baseline taken
  at setup, not first report; the body watched too (sidenotes); a queued rebuild dropped when setup measures afresh;
  reading line kept when stale rows are cleared; scroll keys end the pin, and stamp lastScrollAt; focus reveal only
  for :focus-visible; each glide owns its cleanup. Left: a native scrollbar press may not reach window (no event
  exists for it; the 1.5 s jump window is short).

- Codex verify 2 (reviews/codex-2026-12-06-verify2.md): 4 yes, 3 partly; 3 defects in the fixes. Fixed: Space
  opening the word panel cancelled its own pin — the word jumped 2,400 px (spacechk.mjs: 362 → 2761, now 362 → 362);
  the stale-row correction could stop a fling (skipped while scrolling or a pin/jump owns the scroll); a late
  transitioncancel from a replaced glide cut the new one short. Left: two timers can each run one idle rebuild
  (~70 ms, harmless); always-visible focus rings; a mark hidden by a view change.

- John 12-06 06:47 ruled: push + PR yes; deploy after merge; reduced motion starts OFF; desktop app gets a switch.
  Done: default = !prefers-reduced-motion, only a differing choice stored ('1'/'0'), Reset returns to the default;
  the b gate removed so the desktop layout levels (deskchk.mjs: Pol I 28/28 rows in Chromium and WebKit; reduce →
  0 rows, switch unticked); a Level columns switch in the desktop settings sidebar; fades fall back to --page-bg;
  print rules cover both layouts.

- Gated-text check before the PR (tools/levelsrc.py, against the live public book files): every slot of all 117
  level files (181 slots) — 100% of its long anchor words are in its own public field; other translations of the
  same book score 0.57–0.91. No Rackham/Tredennick/Ackrill/Irwin words in the level files.

- Codex desktop review (reviews/codex-2026-12-06-desktop.md) of 9a6e00bd33. Fixed: 3 leadMark keeps the first line
  below the controls, not the window top; 4 closing the panel checks the word against the controls and its clip,
  and the fallback takes the leading column; 7 the system motion setting is followed live while nothing is saved,
  and when storage throws. Tested: 1 desktop saved places with the level file 1.5 s late land within 1 px of
  levelling off (deskjump.mjs) — does not occur. Accepted: 6 (a Reset within 150 ms of a scroll skips the place
  correction, as it does to spare a fling). Follow-ups, pre-existing desktop gaps: 2 the desktop's 1.1 s jump
  verifier ignores a reader who scrolled away and counts lines under the toolbar as visible; 5 the desktop has no
  keyboard word lookup, so a keyboard reader cannot hand the lead back to the Greek.

- Firefox 151 (Playwright), 12-06 07:0x: no scroll timelines, so the script path. Rows levelled as in Chromium
  (Pol 15/15, EN 13/13 and 12/12, Cat 18/19, Meta 15/15, Top 18/18); citations land 383–384 px as with levelling off;
  clicks keep place (appinter); glide runs; Space keeps the word (362 → 363). Wheel scroll, 3,390 px: every painted
  frame's slide equals its place at rest, 0.0 px (fflag.mjs, sampled after the reader's own frame callback; an
  earlier sampler that ran before it showed one-frame misses of up to 30 px, which were the sampler's, not the
  page's). Not measurable headless: whether Firefox's compositor scrolls ahead of the script in a fast scroll.

## 12-06 morning: the taller column leads (branch claude/level-columns-longer-leads, after #249 shipped)
John, on the deployed site: English cut off at a row's bottom on an upright phone, and a gap where the Greek ended
early. Fix:
- The taller column of each row leads; the shorter one slides. No text is ever outside the page; clicks no longer
  change the lead (setLevelLead, the glide, revealFocus removed).
- The shorter column's box covers its row's part on screen (inView): no avoidable gap, no text cut off at an edge on
  screen. The control bar counts where it stays put (not on a sideways phone, where it slides away).
- In each row the reading line runs from the row's top to its bottom, as on the page (ROW_RAMP), so the follower
  meets its box's ends as they show; then a box-constrained spline (active set, KEEP 1000 px) fits the curve to
  the bounds. Tried and dropped: hard clamp (jerks near 1), target push-back (never settles: the spline smooths
  out anything under ~700 px), sticky pins (alignment 90th up to 270), smoothing passes near the bounds.
- Citations into a sliding column: scrollToPlace solves the scroll from the curve and the applied transform;
  #hash jumps land again once the rows level (Cat #11a20 had landed at 1,205 px).
Scores (browser, variants measurement): gaps over 20 px 0 and text cut off 0 in 11 page × screen runs (Cat, EN
Ostwald, Pol; 390×844, 844×390, 1280×800); facing words median 20–34 px, 90th 53–97 (EN desktop 140: short rows).
Curve on the fixtures (re-exported under the new lead): worst speed change 0.026 sideways phone; 0.37 at one tight
row upright (a follower shorter than the screen must hold still); desktop rows of 1.5 screens and more 0.2, shorter
ones ~0.3, which no gap-free curve beats. Citations land 0–8 px from the unlevelled place (citechk). spacechk,
growchk, flingchk, deskchk, deskjump, fflag (0.0 px), rmchk (with levelling on) pass. cmpsmooth's compositor runs
measured nothing (the wheel did not scroll the page headless).
Codex review (gpt-6.2-sol, medium; reviews/codex-2026-12-06-longer-leads.md): fixed 1 scrollToPlace takes the
crossing nearest the scroll on each straight piece of the curve; 2 keepInView's cap 60 → 400 rounds (fixtures need
at most 183, 6–34 ms a page, insets 0/44/60); 3 a cited line stays pending until the rows level (10 s at most, or the
reader scrolls, or the book has no anchors): lands at 383 px with the anchors 3 s late; 5 keyboard focus on text a
slide carried off screen brings it into view; 6 export.mjs and verify.mjs call setupLevel as the reader does; 7 the
click test now clicks the shorter Greek. Not changed: 4 on a sideways phone the curve takes the screen whole, as the
bar is away while reading down; when it comes back (scrolling up), a row whose shorter column cannot fill the screen
shows up to 44 px more gap below, and no one curve suits both bar positions there.

## Open / ideas
- Codex (gpt-6.2-sol, medium) after its five-hour window reopens at 01:13: the whole branch.
- Morning report page: docs/level-columns/report/ (template.html + data → index.html); publish after the reviews.
- Rebuild cost: could skip clearLevel when rows and lead are unchanged (saves ~1 layout). Not done: risk > gain.

## Checked, nothing to change
- Opus over Haiku (John 23:50): already so. No chapter has both; Opus fills every chapter it covers (Organon 517
  merged with Codex, Ethics Ross+Peters 230, Ostwald, Topics/SE, Poetics); Haiku only the rest.

## Rejected (and why)
- Bekker ticks as extra anchors: anchors already sit a median 50 px apart (90th 81–106, upright phone, five books), no gap over a screen.
- Every anchor instead of every second (THIN=1): 0–3 px worse at the median, desktop and phone, scored on all
  anchors. The smoothing, not anchor spacing, sets the error.
- Looser bend bar near row ends: −2 px error, but 5–12% of frames over the bar.
- Base smoothing 400 / 1000 vs 700: no clear win.
- Time-based easing (inertia): needs script per frame — what stuttered.
