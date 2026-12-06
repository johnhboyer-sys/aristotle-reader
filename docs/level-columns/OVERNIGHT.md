# Level columns: overnight hill climb (started 2026-12-05 23:00)

John, 22:59: "This needs to be buttery smooth. Hill climb it. ... Both mobile and desktop. Also consider scrolling
speeds. Variable rates for variable scrolling speeds. ... I want this to feel like normal scrolling. So smooth the
user doesn't even notice it. ... update whatever node thing you need to. ... Run this overnight."
His recording (22:41, before the scroll-driven fix): upright phone, Claude app, the Politics I test artifact.

Standing limits: no push, no deploy without John's yes (the push was refused by the session's permission check at
22:57); no API spend beyond the approved Haiku run.

## Work list
1. Node: install a Node 22 that Astro accepts (>= 22.23.4).
2. Smoothness harness: frame-by-frame capture of the follower's screen position during compositor-driven scrolls
   (CDP Input.synthesizeScrollGesture) at speeds slow / reading / fast / fling, desktop 1280x800 and phone
   390x844 + 844x390 (mobile emulation). Metrics: follower velocity relative to page velocity per frame; jerk
   (second difference of follower position per frame); largest per-frame rate change; plus the levelling error at
   the reading line (median / 90th), which must not get much worse. WebKit too if it can be installed.
3. Climb: the slide t(S) is piecewise linear, so the follower's speed jumps at every anchor. Candidates: smooth
   t(S) (monotone smoothing spline / Gaussian smoothing over a scroll scale), bound the rate (1 - t'(S)) and its
   change per pixel so that a fling's rate change spans enough time, soften the end-of-row ramp (its slope jumps
   to 2), and check layer cost (huge transformed layers, keyframe counts) on mobile.
4. Codex review findings (review-mxbddurh-yavglh, verdict needs-attention):
   a. [high] short opening rows: follower start stays clipped (level-columns.ts:55-59).
   b. [high] desktop app (b false) has no off switch (Reader.svelte:2376-2378).
   c. [high] citation jump lands wrong after anchors load (Reader.svelte:1634-1669).
   d. [med] side panels change width without a rebuild (Reader.svelte:700-704): use a ResizeObserver.
   e. [med] anchors fetched even when off / not eligible; unbounded cache.
   f. [med] copy_level keyed by work only: bind anchors to translation id (Meta english = Ross public, Tredennick
      private). Leave rows with no verified pairs in normal flow.
5. Mirror the final curve into the mock (site-design/reader.js) and republish the Politics I artifact for John.

## Log

### 23:00–23:35 — the slide made smooth (commit after this entry)
- Cause of the lurch: the slide was piecewise linear, so at every anchor the English column's speed relative to the
  page changed in one frame — by up to 40× the page's own speed (steep anchor pairs), 1.3–3× at the 99th
  percentile. Plus an end-of-row ramp that doubled the relative speed and then stopped dead.
- Scorer (`tools/score.ts`, geometry from `tools/export.mjs`, 5 books × 3 viewports in `tools/geo/`): simulates
  scrolling at 200/800 px/s (60 Hz), 2000 px/s (120 Hz), 4000 px/s (60 Hz) and iOS flings (120 Hz), and measures
  J, the change in the English column's speed relative to the page between frames, as a fraction of page speed.
  Bar: 0.033, the per-frame slowing of an iOS fling (0.998/ms).
- New slide (`levelCurve` in shared/lib/level-columns.ts): a smoothing spline of the exact level target over scroll
  position, stiffened round by round only where it bends faster than BEND (3% per frame at 1000 px/s), offsets
  fixed outside the row (0 before the reading point reaches it, height − followerHeight after), the reading point
  pulled to the top/bottom of the screen at the page's ends (Codex finding a). Keyframes within 0.05 px.
- Climb (upright phone 390×844, J max at 800 px/s; level error at the reading line median/90th):
  base 22 / 0/47 → uniform L=1000: 0.29 / 17/45 → uniform 1400: 0.15 / 21/53 → adaptive (bad active set): kinks
  up to 1.3 → adaptive, ends fixed, exact elimination: 0.03 / 17/54 → gentler stiffening (×≤4 per round, ±32 px,
  20 rounds): 0.03 / 14/42. Phone sideways 0.05 / 10/30; desktop 0.12 / 11/32 (short rows force a bend).
- Browser: Chromium 149 and WebKit 26.5 draw the curve within 0.005 px (verify.mjs, 11k–22k samples per page).
  Levelling measured on words (appmeasure.mjs), off → before → now, median/90th: Pol desktop 68/302 → 21/67 →
  19/41; EN Ostwald 208/732 → 32/131 → 24/58; Cat 268/713 → 23/101 → 18/55; Pol upright phone 86/275 → 8/56 → 14/68.
  Frame pacing with the CPU at ¼ speed: identical off and on (perf.mjs). Clicks keep their place within 1 px.
- Phone toolbar: the viewport is the root's client height (small viewport, stable), and a resize that changes
  neither width nor that height no longer rebuilds the slide mid-scroll.
- Node 22.23.5 installed (Astro wants ≥ 22.23.4). Playwright's WebKit install deleted chromium_headless_shell-1255
  (used by the npx playwright-mcp); reinstalled it.

### 23:35–23:45 — Codex's review findings (review-mxbddurh-yavglh)
- a (short opening rows clipped): the reading point now reaches the top of the screen at the top of the page and
  the bottom at the end, and the offset is 0 until the reading point reaches a row (previous commit).
- b (desktop app has no off switch): levelling runs on the site layout only (`b`); the desktop app is untouched.
  Follow-up if wanted: a setting in its sidebar.
- c (citation lands wrong): setup now keeps the topmost on-screen lead line where it was, and a smooth jump to a
  `?loc=` line still in flight is landed on its line. Before the fix (Chromium), cited lines ended 457–4,222 px
  off; after, within 0–9 px of where they land unlevelled, Chromium and WebKit (tools/citechk.mjs).
- d (panels narrow the reader without a window resize): a ResizeObserver on the reader body rebuilds (rochk.mjs).
- e (anchors fetched when off/ineligible, unbounded cache): fetched only in the site's two-column view; the cache
  keeps the last three books. (Still fetched when the setting is off, so the setting can show; ~100 kB a book.)
- f (anchors laid on another translation's text): each chapter's anchors are used only if 60% of their words sit
  within three words of their index. Right translation 95–100%, wrong one 12–20% (tools/trcheck.mjs, five
  books). Rows with no verified pair stay in the normal flow. Word matching folds ’ to '.

### 23:45–00:15
- Tried a looser bend bar within 500 px of a row's ends (×2, ×3): reading-line error 14/42 → 14/40, but frames over
  the fling bar rose from under 1% to 5–12%. Rejected. Base smoothing 400/1000 against 700: 400 halves no error
  and adds keyframes; 1000 trims over-bar frames a little (3.0 → 1.3% at 2000 px/s) and costs 4 px of median error.
  Kept 700.
- Test on three real layouts (shared/__tests__/level-columns-smooth.test.ts, fixtures in fixtures/level-geo).
- NE I.3–5 (Ostwald) had no anchors: the hand-checked chapters never went through the merge. Added from the Opus v6
  runs (emit_level.py on claude/word-hover-i3-score); all 13 rows of NE I level, 23/58 px desktop, 22/48 phone.
- Grok 4.7 adversarial review of cbc455b39a..a7b6b91226 running (reviews/grok-2026-12-06.log when done).
