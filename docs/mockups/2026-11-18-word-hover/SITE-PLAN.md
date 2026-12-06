# Word hover on the site: plan (2026-11-23)

Goal: on the reader page, pointing at a Greek word lights the English that renders it, and pointing at an English word lights its Greek. First scope: Nicomachean Ethics Book I in Ostwald (merged production alignments for I.1, I.2, I.6–I.13; John's reviewed golds for I.3–I.5), then the Categories in Edghill if his test passes.

Nothing here is built. The reader lives in `shared/components/Reader.svelte`; book data is `https://aristotle-data.johnhboyer.com/<work>/book-NN.json`, written by `pipeline/aristotle_pipeline/stage7_emit.py`. Build from origin/main (the local main checkout is behind it: Cloudflare move).

## 1. Data: one alignment file per book, loaded only when needed

- New file next to the book: `<work>/align-NN-<translation>.json` (for example `EN/align-01-ostwald.json`). It is fetched only when that translation is on screen, so book files and other readers don't grow.
- Each entry is a Greek unit and its English, as positions in the text the reader already has:
  - Greek: `[segment, line, token index]` for each token of the unit.
  - English: `[segment, piece, start, end, word]` for each word, with a kind (Literal, Loose, Supplied). `piece` is the index of the chapter piece in `segment.third` (Ostwald) or the segment's own `english` text (Edghill). `start`/`end` are character offsets in that raw text, footnote markers included, so they match what the reader renders. `word` is the word itself.
- The reader checks `word` against the text at `start:end` and skips any link that doesn't match. A later correction to the English then loses only the links it touches, never shows a wrong one.
- Production rule in the file (decided 2026-11-23): Literal = what Opus and Codex both give; Loose and Supplied from Opus. John's golds are used as they are where they exist.

## 2. Pipeline: a converter, run with the corpus build

- A new step turns the alignments (cut word numbers) into the file above. The cutter already knows where each cut word sits in the raw text; the converter re-walks the same pieces to map word number → `(segment, piece, start, end)`.
- If the English has changed since the cut (the English-corrections track edits Ostwald), the converter lines up the old cut's words with the current text word by word and moves each link; words that changed are dropped and counted.
- Gates, written failing case first (CLAUDE.md: a gate that compares a thing to itself is green forever):
  - every emitted word matches the text at its offsets;
  - every Greek token in the file exists in the book;
  - the report says how many links were checked, dropped, and moved, and fails when it checked none.
- Alignment sources (cuts, model outputs, golds) stay off git where they hold translation text, as now. The emitted file holds offsets and single words only. Ostwald is already public on the site, so this leaks nothing new; a gated translation (Ackrill) would never get a file.

## 3. Reader: what changes

- Greek tokens get a small data attribute (segment, line, token index), so a token can be found from the file.
- In the aligned translation only, English is wrapped word by word (`<span>` per word), keeping footnote buttons and Bekker ticks where they are. Other translations render exactly as now.
- Behaviour, as already decided for the mock-ups: hovering a Greek word marks its Greek sentence and the matching English sentence, fills the matched words, and dims the rest; the reverse from an English word. No labels or explanations on the page.
- Phone (tap, no hover): a tap on a Greek word already opens the dictionary popup. The tap would also light the English, with the popup open; tapping elsewhere clears both. In landscape the English column stays visible beside the Greek.
- Only where a file exists, and only when the aligned translation is visible (Both view, or English view; in Compare, the column that shows it).
- Desktop app: it shares `shared/`; follow-ups only, as for the redesign (desktop parity is low priority).

## 4. Order of work

1. Mock-up of the marking on the real reader page (fill / underline / sentence dim; Loose and Supplied shown or not; phone landscape), for John to choose from pictures.
2. Converter + gates, producing `EN/align-01-ostwald.json` from what exists; report.
3. Reader changes on a branch from origin/main; checked in the browser on Book I, phone and desktop.
4. Cross-family review (Codex) of the converter and reader changes; John's look; then the normal deploy (data to R2 with the book files).
5. Later: more books and works, each translator with its own test chapter first; port to the Plato and Homer readers (shared/ is copied there per hunk).

## 5. Decisions for John

- Marking: which of the mock-up options, and whether Loose and Supplied English show at all (Literal only is the plainest).
- Phone: is lighting the English together with the dictionary popup right, or should the hover be its own mode?
- Scope of the first release: Book I alone, or wait for more books.

## 6. Placement, ruled by John 2026-12-05

From his taps on https://claude.ai/artifact/2yaHmevziZ1sqkAEeDRtYF (snapshot `production/site-design/rulings-1.json`; options built by `production/site-design/build.py`):

- **Switch:** in the Aa panel, an On/Off row under the reading view. **Off by default** on every device (John, 19:41, superseding the page's "on by default"). No control in the head bar.
- **"Experimental" label:** in the translation menu only, a line under each translation that has links. Nothing in the book heading.
- **Work page:** a note beside that translation in "Open Greek and English with".
- **English lit:** all three kinds (Literal filled, Loose underlined, Supplied dashed).
- **Phone (tap):** the first tap on a Greek word lights the English; tapping the same word again opens the dictionary. This supersedes §3's "tap lights the English with the popup open": in landscape the panel covers the whole English column. **With the switch Off, one tap opens the dictionary, as now** (John, 19:41).
- **Name:** open. "Words linked" was the page's placeholder; John doubts it. His leaning (19:41): "words aligned" or "word by word alignment"; "experimental" shown wherever the name is.
- **Off-screen arrow** (John 19:46, "that's good, put it in"): when every lit partner word is off screen, a button at that column's edge ("↓ separate") shows the direction; a tap scrolls there. In NE Book I at 1152×663, 441 of 4,404 units have their English over 700px from the Greek.
- **Video** (John 19:44): a short video for the release and the X post, after the feature is built (Screen Studio, or `~/Developer/promo-video-recorder/`); screenshots stand in on the explainer until then.
- **Round 2 on the page (2026-12-05 19:52):** name (word links / word to word / word by word / linked words), announcement (none / dot on Aa / one-time note at Aa / note under the title), the arrow, the explainer draft (`production/site-design/about-body.html`; screenshots by `shots.mjs`), and the work-page note as a link to it. John: no "aligned" in the name.
- **Desktop clicks** (John, chat 20:04–20:05): not "a click lights and opens the dictionary" (a reader who wants only the light would have to close the dictionary each time). His proposal: click a word once and it lights; click it a second time and the dictionary opens. Not settled: he will test it first (20:06). It is option B on the Desktop clicks tab (`dk-two`): pointing lights, the first click holds the light, a second click on the held word opens the dictionary, another word moves the hold, empty space or Esc releases it; with the feature off, one click opens the dictionary. The same rule as the phone.
- **Explainer copy is a draft** (John 20:12): he will rewrite the wording, the "most chapters have not been checked by hand" paragraph above all; layout first, copy later. Review shots (20:12): Opus's links, his, and the correcting bar, from the Pickard page.
- **Work-page note** (John 20:13): not on a line below the translator's name; now beside it, and it opens the explainer. It must look clickable (20:22: the boxed note did not): it takes the site's link underline, 2px red as under the translator's name. No "experimental" on the work page (20:23).
- **Level columns** (John 20:27–20:28: "now that we have alignment, we should be able to have the greek and english always line up and scroll independently at different rates"; "rather than having an arrow, why not just have the English scroll to match?"). Built in the mock, Scroll tab (`sync-g` Greek leads, `sync-e` English leads; `syncSetup`/`syncUpdate` in reader.js). The live page aligns the columns only at each chapter's start (one `.seg-row` per chapter). Now one column scrolls with the page and the other, clipped to its height, slides so that at a reading line 36% down the screen the words facing each other are partners; anchors are each unit's first token against its first Literal word, kept on the longest run increasing in both, ends pinned; over a chapter's last screen the reading line slides to the end so the follower finishes on screen. Measured over NE Book I at 1152×663, distance from a Greek word near the reading line to its partner: now median 214px, 90th 858px; Greek leads 34/101; English leads 34/112. A clicked word holds its place when the dictionary opens in both (secant steps for the sliding column). Which column leads (John 20:40): the language clicked; Greek to start (`sync-click`, and the desktop-click options). On a switch the clicked word holds its place and the other column levels around it. Not settled: whether the arrow stays, and whether level columns need the switch on (anchors could come from sentence alignment for translations without word links).
- **How good must the anchors be?** (2026-12-05 20:45, John: "enough to justify alignment for everything even if the reviews take forever"; "like haiku?"). Tested in the mock with `reader.html?every=n` (keep one unit in n), `?noise=p` (send a share p of anchors to a random English word), Greek leading, NE Book I at 1152×663, distance from a Greek word at the reading line to its Literal partner, median / 90th percentile, 724 samples:
  - as now (no levelling): 214 / 858px
  - chapter ends only, plain proportion (`every=1000000`): 67 / 144 (English leading 49 / 158)
  - every unit (production links): 34 / 101
  - one unit in 5: 33 / 105; in 20: 34 / 105; in 50: 38 / 115; in 100: 40 / 117
  - 20% random: 34 / 101; 40%: 34 / 101 (1,343 of the units faked; the increasing-run filter drops them); 60%: 34 / 104; one in 10 and 40% random: 34 / 107
  So most of the gain needs no links at all (proportional sliding within each chapter, 214 → 67); links halve what is left (→ 34), and a few anchors per chapter, even messy ones, get nearly all of it. A cheap model (Haiku) would do for scrolling. The `?sent` test was void: `gsent`/`esent` number each language's sentences separately, so pairing by number paired the wrong sentences; no sentence-alignment result yet.
- **Cost of the rest of the corpus** (John 20:51, "how much for api batch of haiku for whole corpus every trans not yet run?"). Counts from the live data host, 2026-12-05 (`production/corpus-counts-2026-12-05.json`, Greek words per work and translation, the 41 works with a manifest): 1,332,143 Greek-word × translation pairs; run so far (Ethics Ostwald/Ross/Peters, Organon, Topics, SE, Poetics) 498,926; left 833,217 in 37 work-translations (largest: HA 90k, Meta 79k, Pol ×2 66k each, EN Rackham 57k, Phys 56k, GA 50k). Measured Opus Batch rate, v6 prompt: $49 for NE II–X's 50,946 Greek words = $0.00096 a word (Metaphysics at that rate $76, matching the earlier $75 quote). Opus for the rest ≈ $800. Haiku 5.5 is 1/40 of Opus 5.5 per token ($0.10/$0.50 against $4/$20 per million, both halved in Batch): ≈ $20 at Opus's token use; Haiku used about 3.5× its estimate on the Bekker test, so plan for $20–80. Haiku's alignment quality under v6 is untested (it hit max_tokens on v2 and left the benchmark): a small paid pilot on a scored chapter comes first. Plain-proportion levelling costs nothing.
- **Haiku pilot, 2026-12-05** (John 20:56: "yes run the haiku pilot … run haiku on sub"): Haiku 5.5 as a subagent (subscription, no API spend) on the v6 prompt for NE I.4 and I.5, both chapters John corrected word by word; outputs `test-i4/out6-i4-claude-haiku-5-5.json`, `test-i5/out6-i5-claude-haiku-5-5.json`, added to `score_i4.py` / `score_i5.py`. Exact units / Literal P / Literal R: I.4 Haiku 146/232, 0.89, 0.80 (GPT-6.1 Sol 181, 0.93, 0.94; Sonnet 183, 0.97, 0.91; Opus is that page's base); I.5 Haiku 110/195, 0.92, 0.74 (Opus 150, 0.90, 0.92; GPT-6.1 Sol 147, 0.89, 0.91; Sonnet is that page's base). Loose precision 0.50 / 0.45 against 0.66–0.77. Verdict: good enough to anchor level columns, not for the word lights. Tokens from the run logs: 99k and 119k output (mostly thinking) for 264 and 306 Greek words; priced at Haiku API rates $0.07 and $0.09 as subagent runs. A Batch request sends the prompt once, so its cost is about the output: ≈ $0.0001 a Greek word in Batch, ≈ $80 for the 833k left (Opus ≈ $800). Haiku is 1/40 of Opus per token but thinks about 4× as much per word.
- **Haiku corpus run, submitted 2026-12-05 21:50** (John 21:32 "Do it"; 21:33 "check the results work for scrolling before the big run"). Test batches first: NE Book I (22 requests) and On Memory, Virtues and Vices, On Winds (19): all 41 succeeded, none cut short, $0.60 in all, $0.00006 a Greek word. Scroll check: the mock's NE Book I with level columns anchored by Haiku's links (`reader.html?anchors=align-haiku.json#sync-g`), measured against the page's reviewed and Opus links: median 34 px, 90th 101 at the reading line, the same as Opus's own anchors (proportion alone: 67 / 141). The anchors file did load: 875 of Haiku's anchor pairs differ from Opus's. Full run: 3,271 requests, 808k Greek words, four batches (`production/corpus/batches/haiku-1..4.json`), ≈ $49 at the test rate. 32 chapters failed to cut and were not sent (`production/corpus/README.md`): the Isagoge's 17, and 15 in DA, DM, EE, GA, HA, and Phys.
- **Haiku corpus run, results (2026-12-05 21:57).** All 3,271 requests succeeded at the API; cost from the returned usage ≈ $47.80 (input 67.2M, output 177.8M tokens, Batch rates). Seven parts unusable: six hit the 128k output cap (HA-08-02 p6, HA-09-40 p9, Mete-02-08 p7, PA-04-05 p9, Phys-08-10 p4, Aud-01-01 p11) and one was refused (Mirab-01-141 p1); rerun at effort low as batch `haiku-retry`, the failures kept in `corpus/out-bad/`. `corpus/check.py` over the 1,510 chapters (808,362 Greek tokens): 1,429 whole, 99.37% of tokens in a unit, 3 English numbers out of range; besides the failed parts, Haiku dropped 1,677 tokens in 74 chapters (most in one chapter: 269, Pol II.6 Ross). Level columns interpolate across a dropped stretch.
- **Word links can hide where the links are poor, levelling stays** (John 20:46): show the lights only for translations that pass a bar (a reviewed sample, or the two models' agreement); level columns for every translation.
- **Bekker ticks** (John 20:46, "should help tighten bekker"): the English ticks could sit on the English partners of each Greek line's words, by John's line-bulk rule ([[bekker-tick-pegs-to-line-bulk]]), instead of being estimated.
- **Under discussion (19:41):** the work-page note links to an explainer page (what it does, the three kinds, the method, screenshots of the review pages, worded so it never implies every chapter was human-checked); a way to tell returning readers once (dot on Aa, a one-time note at Aa, or at the book title).
