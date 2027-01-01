# Deploy Status

Live site: https://aristotle.johnhboyer.com/, on Cloudflare since 2026-11-19: the app on the Worker `aristotle-reader`, the corpus data on the R2 bucket `aristotle-reader-data` at https://aristotle-data.johnhboyer.com. GitHub Pages is unpublished; https://johnhboyer-sys.github.io/aristotle-reader/ answers 404. The `gh-pages` branch stays as the record of the last GitHub deploy.
Deploy recipe: `cd app && PUBLIC_SHOW_PRIVATE=0 PUBLIC_DATA_ROOT=https://aristotle-data.johnhboyer.com npm run build`, then `npm run deploy:cloudflare:dry` and `npm run deploy:cloudflare` at the root. Details, costs and the open question on in-place data uploads: `docs/cloudflare.md`.

**Retired 2026-11-19:** the GitHub Pages recipe below (`npm run deploy`, `scripts/deploy-gh-pages.mjs`). Pushing to `gh-pages` no longer reaches readers. It stays here as history.

**The recipe is now `npm run deploy` (`scripts/deploy-gh-pages.mjs`); rehearse with `npm run deploy:dry`.**
It refuses a missing dist or a `dist/bonitz`, runs the link gate, shallow-clones `gh-pages`, reports rsync's deletions BY CATEGORY, and restores every deletion under `data/` that is a file at the live HEAD — a live-only file until proven otherwise — unless `--allow-data-deletions=<prefix>[,<prefix>]` names it (bare `--allow-data-deletions` means all of `data/`).
The leak check runs in Node (no shell glob) with the "Aristotle" positive control; it commits naming the source commit, pushes, and prints the live URLs to verify (`--verify` polls them).
Flags: `--dry-run --remote=<url> --dist=<path> --allow-data-deletions[=<prefix>,…] --verify --skip-link-check`. Removing a work's data from live is an explicit `--allow-data-deletions=data/<Work>`; a new benign leak hit goes into `KNOWN_BENIGN` at the top of the script, with the reason.
`npm run test:scripts` covers its pure functions.

The env var is `PUBLIC_SHOW_PRIVATE` (unset or `0` = private translations hidden); `PUBLIC_HIDE_PRIVATE` is a stale name that appears in older entries below and sets nothing. `app/src/pages/bonitz.astro` was removed on 2026-09-03, so the build no longer emits `app/dist/bonitz` or `_astro/bonitz.*.css`; entries below that say "bonitz.astro moved aside" describe the old ritual. `/bonitz/` stays a 404 on live and the post-deploy check still asserts it.

**Before committing an app-only deploy, restore every live file the local `build/dist` does not have.** `rsync --delete` stages them for deletion and the count alone will not tell you: read the deletions BY CATEGORY. Two are known — `data/reports` (76 of 88 files, pipeline output, untracked, caught 2026-08-19) and `data/Meta/quotations.json` (generated in the quirky-sanderson worktree on 2026-08-22 and never landed in the main checkout, caught 2026-08-30). Both are restored with `git checkout HEAD -- <path>` inside the gh-pages clone. Expect a third: anything a past deploy built in a worktree lives only on the live site.

## 2026-12-29 — DEPLOYED to Cloudflare: main at bda5d624bf (#267)

John: "Update and deploy". Deployed from the laptop, on John's word; the cloud session that wrote this could not reach the laptop, so it
gives what it checked from outside, and the Worker version is not recorded here. Tag `deploy/2026-12-29` at bda5d624bf.

**What shipped:** #267. The passage beside a search hit is found by the word; the Greek follows the translator chosen; seven line numbers
that stand twice in their column have links of their own; *Prior Analytics* 68a and 70a in each translation's own order. The rest is in
`docs/reviews/2026-12-27-left-over.md`.

**Rehearsal (in the cloud session, same commit):** pages 7,562 in the build against 7,561 in the live sitemap; link integrity 0 broken (429,505
links); all eight data gates ok. Data: 86 files to upload (0 new); the 24 keys in the bucket and not the build are kept. The data is
the same as CI's `aristotle-bundle` for the commit (run 52456265140), all 9,885 files.

**Live-verified (31 December):** all 9,885 data files match the build by MD5. In Chromium at 390 and 1440, light and dark: ἐνθύμημα and
*enthymeme* in the *Prior Analytics* find the definition at 70a10 in both translations, with no script errors; at 390, *two syllogisms*
stands beside 68a11. `/`, `/EN/book/6/`, `/updates/` and `/search/` answer; `/bonitz/` and `/word-links/` 404. Pages were not compared
one by one, and Safari was not checked.

## 2026-12-26, second deploy — DEPLOYED to Cloudflare: main at 4b7b262a00

John: "Fix that shit", then "Yes" to the push and the deploy. App-only build in the same worktree, with the same data (the joint hash
again `6e6e9ce7…dd0170`). The commits went straight to `main`, without a PR; CI passed on 4b7b262a00 (run 52034968679) before the deploy.

**What shipped:** a link to a Greek line that ends one chapter and begins the next (`?loc=1139a:17`, `#1139a17`) opens at the chapter
that begins there; it went to the end of the chapter before. 201 chapters begin partway through a line. Search links still go to the
line they name, and the *Athenian Constitution*'s links still go by section. Codex (gpt-6.2-sol) reviewed it: two findings fixed, and
the tests made stricter.

**Gates (the script's):** pages 7,562 in the build against 7,561 in the live sitemap; link integrity 0 broken; all eight data gates ok.
Data: 0 to upload; the 24 keys in the bucket and not the build are kept. Worker version `437f7a91`. Tag `deploy/2026-12-26.2` at
4b7b262a00, pushed by the script.

**Live-verified:** all 9,885 data files, 252 pages, and all 30 `_astro` files match the build. `/EN/book/6/?loc=1139a:17` opens at VI.2
at 402x714 and 1280x800; the dictionary and its LSJ entry, `/search/?l=nous` (119 chapters, 270 hits), and Rhetoric 1377b20 going to
book II all work.

**Swept:** on a local copy of the same build, in Chromium at 1280x800, all 201 split-line links land on the right line on screen, and all
162 book pages draw their Greek, with no script errors seen. Not checked in WebKit.

## 2026-12-26 — DEPLOYED to Cloudflare: main at fc81720775 (#266)

John: "Yes", after the rehearsal's result. App-only build in the worktree `.claude/worktrees/deploy-2026-12-26`, on Node 22.23.5.
`build/dist` is the `data/` of CI's `aristotle-bundle` for the same commit (run 52025701822): 9,885 files, whose joint hash in
`app/dist/data` is the one the release was tested with (`6e6e9ce7…dd0170`).

**What shipped:** #266, new Bekker numbers for 59 translations, with chapter breaks put right (*Ethics* VI.2 now begins at 1139a17);
the Updates page and the home page's line for the newest post; phone and search fixes. Word links are held back.

**Gates (the script's):** pages 7,562 in the build against 7,560 in the live sitemap; link integrity 0 broken (7,565 pages,
429,505 links); file names, leak check, gated slots, public translations, held works, search indexes, search shards, and word links
all ok. Data: 4,091 files uploaded and read back (0 new), with no 429; the 24 keys in the bucket and not the build are kept.
App: 7,593 files uploaded, Worker version `17a4a4d6`. Tag `deploy/2026-12-26` at fc81720775, pushed by the script.

**Live-verified:** all 9,885 data files match the build by MD5; 252 pages (every page outside the lexicon, and a sample of lexicon
entries) and all 30 `_astro` files match it too, leaving out Cloudflare's beacon script. `/word-links/`, `/bonitz/`, and
`EN/word-links/ostwald-01.json` on the data address 404. In the app's built-in browser (Chromium) at 1280x800 and 402x714:
`/updates/` has seven posts and nine pictures; the home page has its line; Jowett's 1277a1 stands at "the virtue of the citizen and
of the good man"; `/search?e=entanglement&w=Poet` gives one result, marked; a low Greek word tapped at phone size stays above the
dictionary; no sign of word links. Not checked in WebKit.

**To know:** `/EN/book/6/?loc=1139a:17` landed on the end of VI.1. The second deploy of the day, above, fixed it.

## 2026-12-24 — DEPLOYED to Cloudflare: main at f2b5ca7393 (#260, #261, #262, #263)

John: "Make a new build from the newest main (f2b5ca7) … Run the deploy rehearsal and the check for in-copyright text. If both
pass, deploy it from my laptop." The full build ran in a cloud session. The laptop took the corpus data from CI's
`aristotle-bundle` for the same commit (all 9,885 files identical to the cloud build) and ran the app-only build, on Node 22.23.5,
in a worktree since removed.

**What shipped:** #260, Smith's *De anima* as printed, with our own Bekker numbers; #261, no final sigma inside a Greek word, and
bracketed words that can be tapped; #262, 590 English repairs; #263, *Rhetoric* II and III begun at 1377b16 and 1403b6.

**Gates (the script's):** link integrity 0 broken (7,564 pages, 422,055 links); leak check, gated slots, held works, search indexes,
and search shards all ok. Data: 1,504 files uploaded and read back (0 new); the 24 keys in the bucket and not the build are kept.
Each work serves the same translation slots as before. Worker version `d03df6ae`. Tag `deploy/2026-12-24` at f2b5ca7393, pushed by
the script.

**Live-verified:** all 9,885 data files match the build by MD5. 216 pages (every work and book page, and seven others) match the
rehearsed build, leaving out Cloudflare's beacon script and three generated names; `/bonitz/` 404; `/Rhet/book/1?loc=1377b:20` goes
to Book II; no page errors in Chromium on five book pages.

**To know:** builds of one commit in two folders differ in some `svelte-…` class names, `astro-island` uids, and the hashed names of a
few `_astro` files, because these come from the folder's path. Set those aside before comparing two builds.

## 2026-12-23 — DEPLOYED to Cloudflare: main at 13fffe1b70 (#258)

John: "Do it all", then "Great" to putting it on all the sites. App-only build in the worktree `.claude/worktrees/ai-visibility`, with `build/dist` a clone of the
main checkout's 9,887 data files, each MD5 checked against live's ETag. #254, #256, and #257 change no site file.

**What shipped:** #258, search titles that name the author, "(Free)" on work pages, an author record on the home page,
and `/about/` with its footer link.

**Gates (the script's):** pages 7561 in the build against 7559 in the live sitemap; link integrity 0 broken; leak check,
gated slots, held works, search indexes, and search shards all ok. Data: 0 to upload; the 22 keys in the bucket and
not the build are kept. Worker version `6e72dcd6`. Tag `deploy/2026-12-23` at 13fffe1b70, pushed by the script.

**Live-verified:** 88 pages byte-identical to the build (every work page, 30 lexicon entries, and the rest of the top
level); `/bonitz/` 404; a word click on `/EN/book/1/` opens its entry, with no console errors in Chrome.

## 2026-12-12 — DEPLOYED to Cloudflare: main at 2c5eada3bf (#255)

On John's "okay you can do pr, review it, merge, deplly". App-only build in the worktree
`.claude/worktrees/deploy-2026-12-06`, built from the PR head fc8005348c before the merge; main's `app/` and
`shared/` trees after the merge are the same objects, so the build is main's. #255 touches no data.

**What shipped:** #255, a notice under Aa, "New in Aa: Level columns", on book pages in Both view until the reader
dismisses it or opens Aa, and for no one from 6 January 2027. Grok reviewed it (six findings, all real, all fixed
with tests), then checked the fixes twice (`docs/level-columns/reviews/grok-2026-12-12-pr255.md`).

**Gates (the script's):** link check passed; leak check, gated slots, held works, search indexes, and search shards
all ok. Data: 0 to upload (0 new, 0 changed). App: 7,562 assets, Worker version `92d19052`. Tag `deploy/2026-12-12`
at 2c5eada3bf, pushed by the script.

**Live-verified:** `/`, `/Cat/book/1/`, `/EN/book/1/`, `/Pol/book/1/`, `/search/` 200; `/bonitz` 404.
`/Cat/book/1/` names `_astro/Reader.S-PTvg5Q.js`, byte-identical to the build's. In WebKit at 402x714 and 714x402,
the notice shows under Aa with its arrow on the bar's edge.

## 2026-12-11 — DEPLOYED to Cloudflare: main at 873337be6d (#252)

On John's "get everything fixed then merge when green then deploy". App-only build (`PUBLIC_SHOW_PRIVATE=0
PUBLIC_DATA_ROOT=https://aristotle-data.johnhboyer.com npm run build`, Node 22.23.5) in the worktree
`.claude/worktrees/deploy-2026-12-06`, moved to 873337be6d. Its `build/dist` is the 9,887 data files of the
12-06 deploys; #252 touches no pipeline, corpus, or manifest file, and John said no full pipeline build was needed.

**What shipped:** #252, Level columns rebuilt after John's phone tests. The Greek meets each Bekker pair at carets a
third of the way down the window, one Greek block per chapter, each chapter's first line numbered in both columns.
Before the merge, CI caught a test mock that happy-dom 21 refuses (a stale local install had passed it), and a Grok
review found a dropped English tick in a chapter that runs over two columns; both are fixed in the PR
(`docs/level-columns/reviews/grok-2026-12-11-pr252.md`). Codex was at 99% of its week, so Grok did the
cross-family read.

**Gates (the script's):** pages 7,560 in the build against 7,559 in the live sitemap; link integrity 0 broken
(7,563 pages, 414,629 links); leak check, gated slots, held works, search indexes, and search shards all ok. Data:
0 to upload (0 new, 0 changed); the 22 keys in the bucket and not the build are kept. App: 7,562 assets, Worker
version `12ab9bb4`. Tag `deploy/2026-12-11` at 873337be6d, pushed by the script.

**Live-verified:** `/`, `/Cat/book/1/`, `/EN/book/1/`, `/Pol/book/1/`, `/search/` 200; `/bonitz/` 404.
`/Cat/book/1/` names `_astro/Reader.CAEJebXI.js`, byte-identical to the build's. In WebKit at 402x714 (John's
phone), live `/Cat/book/1/` traces the same as the branch did: 15 rows, carets at 238 px, 244 pairs of which 187
level, 41 held, and 16 missed (`docs/level-columns/tools/trace.mjs` with `ENGINE=webkit`).

**Missing from this file:** the deploy of #251 (the taller column leads), tagged `deploy/2026-12-06.2` at
a69f8c7f16, has no entry. That was what this deploy replaced.

## 2026-12-06 — DEPLOYED to Cloudflare: main at 0bb9866605 (#249)

On John's "Let's go". App-only build (`PUBLIC_SHOW_PRIVATE=0
PUBLIC_DATA_ROOT=https://aristotle-data.johnhboyer.com npm run build`, **Node 22.23.5**: the dependency
update 16955501f7 raised Astro's floor to 22.23.4, and 22.23.1 now refuses) in a fresh worktree on
0bb9866605. `build/dist` is the `data/` of CI's `aristotle-bundle` artifact for that commit (run
47657947041, the `site` job's full `build:public`), 9,887 files.

**What shipped:** #249, level columns. In the two-column view the follower column slides so the words
at the reading line face their translations (scroll-driven animation, script fallback in Firefox).
There's a setting in Aa and in the desktop sidebar; it starts off under reduce motion. Data:
`<Work>/level/book-NN.json`, 117 files over 41 works, copied by `stage7_emit.copy_level`. Before the
PR, `docs/level-columns/tools/levelsrc.py` showed every slot's anchor words come from its public
translation (no gated translation's words).

**Gates (the script's):** pages 7,560 in the build against 7,559 in the live sitemap; link integrity 0
broken (7,563 pages, 414,629 links); leak check, gated slots, held works, search indexes, and search
shards all ok. Data: 117 files uploaded and read back, all new (the level files), none changed; bucket
record 9,792 → 9,909 keys; the 22 keys in the bucket and not the build are kept. App: Worker version
`b3411d88`. Tag `deploy/2026-12-06` at 0bb9866605, pushed by the script.

**Live-verified:** `/`, `/Pol/book/1/`, `/EN/book/1/`, `/Cat/book/1/`, `/search/` 200; `/bonitz/` 404.
`Pol/level/book-01.json`, `EN/level/book-01.json`, and `Top/level/book-08.json` on R2 are byte-identical
to the build; `/Pol/book/1/` names `_astro/Reader.CHOXkDlW.js`, byte-identical to the build's. In
Chromium, WebKit, and Firefox, live `/Pol/book/1/?loc=1256b:20` levels 15 of 15 rows at 1280×800 and
844×390, and the cited line lands at the reading line (383 px; 164–165 sideways); under reduce motion,
0 of 15.

## 2026-12-04 — DEPLOYED to Cloudflare: main at 7118bc172c (#245–#247)

On John's "Just do it yourself then", after he asked for a redeploy. App-only build
(`PUBLIC_SHOW_PRIVATE=0 PUBLIC_DATA_ROOT=https://aristotle-data.johnhboyer.com npm run build`, Node 22.23.1)
in a fresh worktree on origin/main. `build/dist` is the `data/` of CI's `aristotle-bundle` artifact for
that same commit (run 47442409984, the `site` job's full `build:public` on Linux), so the corpus was built
off the Mac. Its 9,770 data files differ from R2 in exactly the 100 the script uploaded.

**What shipped:** #245, two print-checked English fixes in the Prior Analytics (65b Owen "incommensurate",
69a Jenkinson "AC"); #246, Taylor's Categories 14a, where the Archytas passage is back whole in note 42 and out
of the text; #247, running Greek (a quotation siglum sits on its word's line, and the gap between two
run-together lines cites the line it ends). #237 and #240–#244 are docs.

**Gates (the script's):** pages 7,560 in the build against 7,559 in the live sitemap; link integrity 0 broken
(7,563 pages, 421,968 links); leak check, gated slots, held works, search indexes, and search shards all ok.
Data: 100 files uploaded and read back, all changed, none new: `APr/` book 2, rows and English search;
`Cat/` book 1, footnotes, rows, and English search; 92 English search shards. Before the upload, all 344
English shards were compared with live as JSON: the 90 that differ differ only in the `APr/secondary` and
`Cat/secondary` postings. The 22 keys in the bucket and not the build (20 stale English shards) are kept.
App: 7,567 assets, Worker version `ad8d38ea`. Tag `deploy/2026-12-04` at 7118bc172c, pushed by the script.

**Live-verified:** `/`, `/APr/book/2/`, `/Cat/book/1/`, `/EN/book/1/`, `/search/`, `/lemma/chorion/` 200;
`/bonitz/` 404. `APr/book-02.json`, `Cat/book-01.json`, `Cat/footnotes.json`, and `search-shards/english/ab.json`
on R2 are byte-identical to the build; live `APr/book-02.json` reads "incommensurate with its side" and
"than AC, we have" (the old readings 0 times); live `Cat/footnotes.json` carries the end of the Archytas
passage. `/EN/book/1/` names `_astro/Reader.BJaO_9EQ.js`, byte-identical to the build's (the first fetch,
seconds after the deploy, still named the old bundle).

## 2026-11-23 — DEPLOYED to Cloudflare: main at c5084cdb7f (#238, #239)

On John's "Let's go". App-only build (`PUBLIC_SHOW_PRIVATE=0
PUBLIC_DATA_ROOT=https://aristotle-data.johnhboyer.com npm run build`, Node 22) in a fresh worktree,
with `build/dist` fetched from R2 by the bucket record (9,744 keys; `lemma-accents.json` and each
work's `rows.json` left out, since the build makes them).

**What shipped:** #239, the lexicon index's A–Ω / By count switch (`?sort=count`); #238, review fixes
to #218 (`greekFold` reads ᾽ as an elision, `formKey` groups it with ’, and a lemma index without
`meta.json` fails the build).

**Gates (the script's):** link integrity 0 broken (7,563 pages); leak check, gated slots, held works,
search indexes, and search shards all ok. Data: 0 files to upload (the rebuilt `lemma-accents.json`
matches R2: no printed word in this corpus uses ᾽); bucket record 9,792 keys, none outside the build.
App: Worker version `27972513`. Tag `deploy/2026-11-23` at c5084cdb7f, pushed by the script's own
`tagDeploy` after the run (the run itself skipped it: two log files sat untracked in the worktree).

**Live-verified:** `/`, `/EN/book/1/`, `/search/`, `/lemma/`, `/lemma/chorion/` 200; `/bonitz/` 404;
`/lemma/` carries the A–Ω and By count buttons; `_astro/Search.Bd-jFeL5.js` and `_astro/data.Bh9tSbIb.js`
on live are byte-identical to the build.

## 2026-11-20 — DEPLOYED to Cloudflare: main at 85d51d2a89 (#224–#229)

On John's "Merge deploy". App-only build (`PUBLIC_SHOW_PRIVATE=0
PUBLIC_DATA_ROOT=https://aristotle-data.johnhboyer.com npm run build`, Node 22) in the `og-card-address`
worktree, with `build/dist` cloned from the `portability` worktree. All 9,770 of its data files matched
R2 by MD5, so the pages are built from the corpus live serves.

**What shipped:** #229, share cards whose address carries the picture's hash (`og-default.png?v=7686a2df`,
`og/<Work>.jpg?v=<hash>`; `app/src/lib/og.ts`). The site card was redrawn in #205 under its old address,
and X, iMessage, and Slack kept the old picture. #225–#227 are the Cloudflare config and deploy-script
fixes; no earlier entry records them. #224 is docs.

**Gates (the script's):** link integrity 0 broken (7,563 pages); leak check, gated slots, held works, search
indexes, and search shards all ok. Data: 0 files to upload; bucket record 9,792 keys, 22 of them in the
bucket and not in this build (the 20 the script lists are English search shards), kept. App: Worker version `94a49ca7`.

**Live-verified:** `/`, `/search/`, and an unknown page carry `og-default.png?v=7686a2df` in `og:image`;
`/Cat/` carries `og/Cat.jpg?v=ac6ea81e` and `/EN/book/1/` `og/EN.jpg?v=6ee58030`; both images answer 200
with the sha256 their address names. `/`, `/EN/book/1/`, `/search/`, `/lemma/chorion/` 200; `/bonitz/` 404.
The Support page keeps its own card at a fixed address (`og-support.png`), outside the record.

**Not checked:** how soon each app drops its cached card. A link an app already holds may show the old
picture until that app's own cache runs out.

## 2026-11-19 (later) — DEPLOYED to Cloudflare: main at a7fd28e90b (#216–#223)

The first deploy through `npm run deploy:cloudflare`, on John's "i want everything deployed". App-only build
(`PUBLIC_SHOW_PRIVATE=0 PUBLIC_DATA_ROOT=https://aristotle-data.johnhboyer.com npm run build`, Node 22) in a
fresh worktree, with `build/dist` from gh-pages `2b7c15a0`'s `data/` (the same corpus R2 holds).

**What shipped:** #218 (a typed word's accents choose its headword: new `data/lemma-accents.json`, made at
site build) and the search code from #217; #219 changes only a pipeline tool; #216, #220, #221 and #223 are
docs; #222 is the Cloudflare move itself.

**Gates (the script's):** link integrity 0 broken (7,563 pages); leak check, gated slots, held works, search
indexes and search shards all ok; bucket record 9,791 keys, none kept outside the build. Data: 1 file
uploaded (`lemma-accents.json`, new) and read back; the record is now 9,792 keys. App: 225 changed assets,
Worker version `61735d14`.

**Live-verified:** `/`, `/EN/book/1/`, `/search/`, `/lemma/chorion/` 200 and `/bonitz/` 404 from
`server: cloudflare`; the live home bundle is byte-identical to the build; `/search/?l=nous` reads
"119 chapters · 270 hits" with all data from aristotle-data.johnhboyer.com; no console errors.

## 2026-11-19 — MOVED TO CLOUDFLARE (PR #222; cutover by John)

The site moved off GitHub Pages, where `gh-pages` had reached 17,636 files and 889 MB, near GitHub's 1 GB limit. John's go ("go"), PR #222 merged as `9f793ca205`.

**What runs:**
- the app: the Worker `aristotle-reader`, static assets only, 7,845 files;
- the data: the R2 bucket `aristotle-reader-data`, 9,791 objects, 458 MB, uploaded from gh-pages `2b7c15a0`'s own `data/`;
- the build: `61cd5630af` (the source live served) plus the data-root change, with `PUBLIC_DATA_ROOT=https://aristotle-data.johnhboyer.com`, Worker version `0dd8700f`. So readers see the same content as before; #216–#219 are merged but not yet deployed.

**Cutover (John, in the dashboards):** R2 custom domain `aristotle-data.johnhboyer.com`; deleted the DNS-only CNAME `aristotle → johnhboyer-sys.github.io`; attached `aristotle.johnhboyer.com` to the Worker; removed the custom domain in GitHub Settings → Pages and unpublished.

**Verified:**
- before the switch, `scripts/compare-live.mjs` over all 17,634 gh-pages files: 17,403 byte-identical, 214 pages equal with build hashes masked, 16 renamed bundles all served, `sw.js` by design; 0 missing, 0 errors; 40/40 live samples matched;
- after it, on aristotle.johnhboyer.com (`server: cloudflare`): `/`, a book page, a lemma page and `/search/` answer 200; `/bonitz/` and unknown pages 404; `sw.js` names the data address; CORS allows the site; in a browser, the word popup and LSJ load, `/search/?l=nous` reads "119 chapters · 270 hits", all data from the data address, no console errors.

**Gates:** shared vitest 1,993; app vitest 255; scripts 106; svelte-check 0 errors; link integrity 0 broken (7,563 pages); `deploy:cloudflare:dry` passed every data gate with 0 files to upload. Codex (gpt-6.1-sol, medium) reviewed the branch; findings 2–7 fixed, finding 1 (no atomic data swap) left open in `docs/cloudflare.md`.

**Cost:** free. R2 holds about 1.1 GB of the 10 GB allowance.

## 2026-11-18 — DEPLOYED: search lemma fixes (#214), LSJ Greek in Gentium (#215)

`gh-pages 85ec93f0 → 2b7c15a0`, source `61cd5630af` (`origin/main`, the #215 merge), on John's "Deploy all
four" (and, for #215, "this will deploy aristotle reader PR 215 as well, right? I want that"). App-only build
(`PUBLIC_SHOW_PRIVATE=0 npm run build`, Node 22) in the `search-lemma-fixes` worktree, with `build/dist`
pointing at a copy of live's `data/` (gh-pages `85ec93f0`; corpus unchanged since); `npm run deploy:dry`,
then `npm run deploy -- --verify`.

**What shipped:**
- **#214:** a lemma key in a URL that is a fold, not a headword key (`l=nous`), resolves to its headwords;
  a typed accented headword narrows a lemma phrase (τί μήν no longer pulls in μείς and μής); a URL load
  overtaken by a newer search drops its result. Same patch on Plato, Homer, and the plays.
- **#215:** LSJ entries draw Greek in the web Gentium, not an installed Cardo (R-R27).

**Gates:** link integrity 0 broken (7,563 pages); leak check at baseline (Rackham 2, the known EN files);
held works none; dangling bundle references 0. Deploy diff 7,591 files: 12 A / 7,560 M / 14 D / 5 R, all
`_astro` bundles and the pages naming them; no data changes, nothing under `data/` to restore (the live
`data/` was the build's corpus, so the 22 stale English shards did not arise). `--verify`: all live URLs
as expected.

**Live-verified** (Playwright, service workers blocked): `/search/?l=nous` reads "119 chapters · 270 hits"
(it found nothing before #214).

## 2026-11-17 (later) — DEPLOYED: the "and/or" and "or" counts (#212), Lemma's form choice (#210), the icons (#211)

`gh-pages 538a60f2 → 85ec93f0`, source `a2c5545d6a` (`origin/main`, the #212 merge), on John's "Yes, deploy"
(18:12), in the order the redesign session set (Aristotle first, then the plays). App-only build
(`PUBLIC_SHOW_PRIVATE=0 npm run build`, Node 22; corpus data unchanged), `npm run deploy:dry`, then
`npm run deploy -- --verify`.

**What shipped:**
- **#212:** "and/or" and "or" count Greek plus English hits where one translation answers (chosen, or a
  work's only one), and chapters alone over several, never "0 hits" (John, 17 Nov). "and" and proximity
  keep the Greek count.
- **#210:** with Lemma on, the Greek form choice is hidden.
- **#211** (favicon-alpha, another session's): new `favicon.svg`, `icon-192/512.png`, and
  `manifest.webmanifest`, plus `Pwa.astro` in every page's head.

**Gates:** link integrity 0 broken (7,563 pages); leak check at baseline (Rackham 2, the known EN files);
dangling bundle references 0. Deploy diff 7,566 files: 1 A and 1 D (the Search bundle), 7,564 M (every page,
through `Pwa.astro`, and the four icon files); no data changes. The 22 stale English shards were restored
from live as before.

**Live-verified** (Chrome, cache off):

| Search | Result |
|---|---|
| ἀρετή + virtue (page 1) | 7 books, 2.2 MB gzip; "229 chapters · 940 hits", 23 pages, 40 rows |
| ἀρετή or virtue | "209 chapters", no hit figure, no "0 hits" heading |
| ἀρετή and/or virtue | "438 chapters", no hit figure |
| and/or over the Physics | "31 chapters · 67 hits"; its heading reads 55 on page 1 and 12 on page 2 |
| or, with Ross chosen | "242 chapters · 796 hits" |

## 2026-11-17 — DEPLOYED: search page 1 reads only its own books (PR #208)

`gh-pages 02d10eba → 538a60f2`, source `c61eee5b40` (`origin/main`, the #208 merge), on John's "Yes, deploy".
App-only build (`PUBLIC_SHOW_PRIVATE=0 npm run build`, Node 22; corpus data unchanged), `npm run deploy:dry`,
then `npm run deploy -- --verify`.

**What shipped:** `data/<Work>/rows.json` for all 47 works, made at site build
(`app/src/pages/data/[work]/rows.json.ts`, 338 KB gzip in all), and the search code that counts each book's
rows from it, so page 1 and the page total come from the table and only the page's own books load. The phrase
list's words load when the list is opened. Design and proof: `HANDOFF-SEARCH-PORT.md`, "The row table".

**Gates:** link integrity 0 broken (7,563 pages); leak check at baseline (Rackham 2, the known EN files);
dangling bundle references 0. Deploy diff 271 files: 48 A (47 `rows.json`, one bundle), 213 M (pages naming
the new bundles), 1 D and 9 R (bundles); the 22 stale English shards restored from live as before. rsync's
"change 17559" counts timestamps only; git saw the 271.

**Live-verified** (Chrome, cache off, service workers blocked), page 1 against the deploy before:

| Search | Books | Data (gzip) | Pages |
|---|---|---|---|
| ἀρετή + virtue | 98 → 7 | 14.1 MB → 2.1 MB | 23 |
| ἀρετή | → 11 | → 2.4 MB | 17 |
| virtue | → 5 | → 1.8 MB | 27 |

Page counts and the status lines match the local build.

## 2026-11-16 (later) — DEPLOYED: share cards, one per work (PR #205)

`gh-pages 6d05a6d4 → 02d10eba`, source `9135a8804b` (`origin/main`, the #205 merge), on John's "Cards now"
after he saw the drafts ("Those look great"). App-only build (`PUBLIC_SHOW_PRIVATE=0 npm run build`; the
corpus data is unchanged from the deploy below), `npm run deploy:dry`, then `npm run deploy -- --verify`.

**What shipped:** `og/<Work>.jpg` for all 47 works (the work's plate, title, Greek title, and reading line),
named by each work's landing and book pages (209 pages); `og-default.png` redrawn to match the home as
built (black title, red Greek line). Drawn by `app/scripts/make-og-cards.mjs`; `og-cards.test.ts` checks
each card against its record (`app/src/data/og-cards.json`), its work's titles, and its page's translator.
Two Codex reviews (gpt-6.1-sol, medium); all findings fixed.

**Gates:** link integrity 0 broken (7,563 pages); leak check at baseline (Rackham 2, the known EN files);
held works none. Deploy diff 257 files: 47 A (`og/`), 210 M (the 209 pages and `og-default.png`), 0 D;
the 22 stale English shards restored from live as before.

**Live-verified** once Pages caught up (a few minutes after the push): all 47 `og/<Work>.jpg` and
`og-default.png` match the repo byte for byte; `/EN/` names `og/EN.jpg`, `/Phys/book/1/` names
`og/Phys.jpg`, the home names `og-default.png`.

**Also on 16 Nov, outside this repo:** the johnhboyer.com homepage card was retaken from the live home
(`~/personal-website/assets/aristotle-shot.png`, 1280×860; the old one in `backup-2026-11-16/`) and
deployed with the staged card colour (`--stock-aristotle: #b42419`) by `npx wrangler deploy`, on John's
"Cards now".

## 2026-11-16 — DEPLOYED: the redesign and the new search (PRs #194–#203)

`gh-pages 1d3c1859 → 6d05a6d4`, source `47444b1f5c` (`origin/main`, the #203 merge). John said "Let's
build and deploy" after the search PRs merged. Run from the search-counting worktree with
`npm run build:public`, `npm run deploy:dry`, then `npm run deploy -- --verify`, on Node 22.23.1.

**What shipped:**
- The site redesign, direction B (#195; brief #193). `HANDOFF-REDESIGN-BUILD.md` has the record.
- Search: the accent filter fixes (#194), counting by chapters and the empty page 67 (#197),
  **and | and/or | or** with chapters split by language (#198), Back to a blank search unfolds the
  form (#199), works with their translations nested under them (#200), exactly N rows a page that
  fill as books load and the 100 page as citations and summaries (#201), and the English phrase list,
  Exclude only (#202). `HANDOFF-SEARCH-FOLLOWUPS.md` has the record.
- A new per-work index file, `data/<Work>/search/eng-chapters.json` (47 works), so English hits find
  their chapter.

**Build:** `npm run build:public` at `47444b1f5c`:
- 47 works, stage 2 PASS for all; preflight ok; shared LSJ 15,538 entries, 76,345 referenced keys
  across 47 works, all resolved;
- stage 9: lemma 1,220,013 / form 995,731 / English 2,166,935 postings (as on 7 Nov);
- lemma pages 7,339, 0 new slugs; 7,560 pages.

**Gates:**
- Link integrity: **0 broken** (7,563 pages / 414,408 links / 65,656 anchors; fewer links than on
  7 Nov because the redesign's pages carry fewer).
- Before the deploy, on the same code: check-redesign stage 5, 79 gates, none failed (R-H8 failed
  under parallel load and passed alone); `--prove R-S7` caught 25 of 25 cases; CI green on every PR.
- Leak check at baseline: Rackham 2, `EN/footnotes.json` and `EN/manifest.json`; Ackrill, Tredennick
  and Irwin 0; positive control 1,633 files.
- Held works: none. Shards against indexes: 157 indexes, 4,382,679 postings.
- Dangling references to removed bundles: 0, with 28/28 positive controls.

**Deploy diff:** 8,391 files, 316 A / 8049 M / 24 D / 2 R. rsync staged 48 deletions: 26 rotated
`_astro` bundles and the 22 stale `data/search-shards/english` files, which were restored from live as
on 7 Nov (`--allow-data-deletions=data/search-shards/english` still awaits John). Additions: 26
`_astro` bundles and each work's `search/eng-chapters.json` with its data.

**Live-verified:**
- the script's URL set, after GitHub Pages caught up (the old bundles answered 200 for a few polls);
- `/`, `/search/`, `/EN/book/1/`, `/lemma/chorion/`, and `/data/EN/search/eng-chapters.json` answer
  200; `/bonitz/` is 404;
- gate R-S7 run against the live site passes (examined 54): ἀρετή + virtue reads 229 chapters ·
  940 hits, 23 pages of 40 rows, the 100 page 9 pages; English virtue's nested list and phrase list
  read as built ("in virtue of" 335; with it excluded, "virtue of the" 60).

**Left for John:** the homepage card retake on `~/personal-website` (its deploy only on his yes) and
the Daily Nous pitch, both noted in `HANDOFF-REDESIGN-BUILD.md`.

## 2026-11-07 — DEPLOYED: the new works, stable lemma addresses (PR #191)

`gh-pages 669a81af → 1d3c1859`, source `5d06d2a32d` (the PR #191 branch tip; `origin/main` `5d4bc1089e`, the #191 merge, has the same tree). John said "Yes, merge and deploy". The orchestrator session merged #191 and ran `npm run deploy -- --verify` on the integration worktree's build.

**What shipped:** nine branches joined in #191:
- Problemata (`Prob`), De Spiritu (`Spir`), Magna Moralia (`MM`), De Plantis (`Plant`), Rhetorica ad Alexandrum (`RhetAl`), Athenian Constitution (`AthPol`, cited by chapter.section);
- the Genie OCR correction pass over the vol. VI works, De Mundo (with its verse set line by line), VV and Oec;
- Mirabilibus and On Dreams back in their printed Latin;
- Taylor's 1812 Categories and On Interpretation in place of the modernised text, with John's tick review (`5731500a67`);
- the Barnes 1984 labels (Prob, Oec, MM dubious), and the home division retitled "Doubtful and Spurious Works".

De Spiritu ships: its hold was lifted on 2026-11-06 (`db348d1f6b`; Dobson 1914 is public domain).

**Lemma addresses:** `/lemma/<slug>` slugs no longer move. `sources/lemma-slugs.json` records every slug ever issued, seeded from the live `_index.json` (6,418 keys); `build-lemmata.mjs` keeps a recorded slug, never reissues one, and appends new keys. The deploy refuses while the record has uncommitted changes. Without the record, this build would have moved 8 live slugs: chorion, antiphon and eneimi swapped in pairs; agonia and helos taken by another word. With it, 0 moved and 921 new slugs were appended (7,339 pages).

**Merge rulings:** two clashes between branches were settled by the orchestrator. Notes are in `docs/spurious-works/integration-2026-11-07.md`.
- A column opening below line 1 is cut only at an anchors entry marked `cut: true` (Rhet. Al.'s rule; De Plantis 815b10 now carries the mark).
- The keraia keys as `#`, so a damaged fragment such as `φ[αʹ` stays a token. Stage 3 prints a per-work count of such tokens: AthPol 6, every other work 0.

**Build:** `npm run build:public` at `5d06d2a32d` (Node 22.23.1):
- 47 works, stage 2 PASS for all; preflight ok; shared LSJ 15,538 entries, 76,345 referenced keys across 47 works, all resolved;
- stage 9: lemma 1,220,013 / form 995,731 / English 2,166,935 postings;
- 7,558 pages.

**Gates:**
- Link integrity: **0 broken** (7,561 pages / 690,648 links / 536,100 anchors).
- Tests: pipeline pytest 4,109; shared 690; desktop vitest 487 (21 skipped; Rust tests not run); app 97; scripts 99.
- Taylor: Int 136 ticks, all anchored, none stacked; Cat 236 anchored, with one known stack (12b1/12b40).
- Leak check at baseline: Rackham 2, `EN/footnotes.json` and `EN/manifest.json`; Ackrill, Tredennick and Irwin 0; positive control 1,633 files.
- Held works: none. Shards against indexes: 157 indexes, 4,382,679 postings.
- Dangling references to removed bundles: 0, with 16/16 positive controls.
- Codex (gpt-6.1-sol) reviewed the merge resolutions and the slug fix: no findings.

**Deploy diff:** 14,045 files, 2039 A / 11990 M / 11 D / 5 R. rsync staged 38 deletions: 16 rotated `_astro` bundles and 22 `data/search-shards/english` files. All 22 data deletions were restored from live, the known stale English shards; `--allow-data-deletions=data/search-shards/english` still awaits John. Additions:
- the six works' data and pages (Prob 49 data files / 39 pages);
- 921 lemma pages with their data;
- 12 `data/reports` files and 7 search shards.

**Live-verified:**
- the script's URL set;
- the six new works' book pages and manifests answer 200;
- `/lemma/chorion` and `/lemma/antiphon` answer 200 (the build kept every live key on its live slug: 0 of 6,418 moved);
- `/bonitz/` is 404;
- the home page shows "Doubtful and Spurious Works";
- live Int reads "as universals", with no "univerversals".

## De Spiritu — BUILT 2026-11-06, DEPLOYED 2026-11-07 (PR #191, entry above)

De Spiritu (`Spir`, Bekker 481a–486b, spurious): Jaeger's Greek (TLG 0086.043; chapters from First1KGreek) beside J. F. Dobson's Oxford translation, with Dobson's 80 printed margin numbers as real ticks.
Public domain: Dobson's De Spiritu came out on its own in 1914 (Toronto's copy of Works vol. III binds it with its 1914 title page; the DLI copy, a 1968 reprint of the 1931 volume, keeps "First edition 1914"). An earlier note here and in `docs/dubious-works.md` gave 2027-01-01, which is the 1931 collected volume plus 95 years. John, 2026-11-06: treat it as public domain. It shipped on 2026-11-07 (PR #191).

Dobson's 66 footnotes ride along as popups (`sources/spir-dobson/footnotes.json`; text in `pipeline/tools/spir_dobson_notes.json`, read from the page images by Opus and Grok and settled on the image where they differed). About 36 give the Greek Dobson or W. D. Ross read where it differs from Jaeger's text beside it. One misprinted citation is corrected at build (463 n.2, *de Caelo* 239b 30 → 293b 30).

**Also changes the Isagoge.** The archive parser (`stage1_ross._ENDS_SENT`) did not count a line ending `.[^N]` as the end of a sentence, so a paragraph ending in a note mark ran into the next. The fix restores 9 of Owen's paragraph breaks (17 → 26), and De Spiritu keeps all 72 of Dobson's. The next deploy will carry `Isa/` data for that.

The branch also adds a general hold for any future work: a top-level `deploy_hold:` line in a manifest makes `build:public` skip the work, preflight expect it unbuilt, stage 8 leave out its cached phrases, and `npm run deploy` refuse any file of it or citing it. No manifest carries one now.

## 2026-11-04 — DEPLOYED: Sens chapter 7, review follow-ups (PRs #182, #186)

`gh-pages ca680c55 → 669a81af`, source `origin/main` `6388eb22b3` (the #186 merge). John asked whether
last night's sessions had redeployed (only the 18:33 deploy above had), then said "sure" to a rebuild
and deploy. `npm run deploy:dry`, then `npm run deploy -- --verify`.

**What shipped:** #186, Sens chapter 7 starts at 447a12, not 448a28 (re-pinned with skip/extra, 15
piled anchors dropped; 447a15–448a25 have no anchors now and need a re-alignment or Beare's margins).
#182, the review follow-ups listed in the entry below: the paragraph loader checks `at` on whole
words and an empty one matches nothing, the corrections test no longer skips its "old text gone"
check when `find` sits inside `replace`, Pol's manifests
say Book V has 12 chapters, and the palette takes a bare column with a dot (`1094a.`). #183–#185
are desktop and docs only; #181 was the record below.

**Build:** full `build:public` from main `6388eb22b3` (Node 22.23.1): 41 works, stage 2 PASS
throughout; Sens anchors 1 unresolved (442b30), as #186 predicted; 6,586 pages. Pipeline tests not
rerun here; both PRs merged on green CI.

**Gates:** link integrity **0 broken** (6,589 / 565,831 / 434,070). Leak check at baseline (Rackham 2,
`EN/footnotes.json`, `EN/manifest.json`; positive control 1,621; 29 gated book files clean). Shard
gate: 139 indexes, 3,842,957 postings. Dangling-reference gate: 1 removed bundle, 0 referenced.

**Deploy diff:** 943 files — 1 A / 941 M / 1 D / 0 R; the A and D are the `CommandPalette` bundle.
Data: `Sens/` (book, chapters, two search files), 299 lemmata, 144 search shards, 36 ngrams. The
lemma changes are the Sens chapter 7 range (`adiairetos.json`, checked: `448a28–449b4` →
`447a12–449b4`). The 21 stale `data/search-shards/english/` files were again restored, not removed;
`--allow-data-deletions=data/search-shards/english` still awaits John's go. 0 deletions under `data/`.

**Live-verified:** the script's URL set (old `CommandPalette.Cnl4rbOH.js` 404 after about two
minutes of cache, `/bonitz/` 404). Fetched from live: `data/Sens/chapters.json` gives ch. 6
445b3–447a11 and ch. 7 447a12–449b4; the home page names `CommandPalette.uwPDmCnC.js`, whose
bare-column pattern is `(\d{1,4})([ab])\.?$`.

## 2026-11-03 — DEPLOYED: English corrections, paragraph breaks, anchor placement (PRs #176–#178, #123, #180)

`gh-pages 17ab83bd → ca680c55`, source `origin/main` `0cf1bdc400` (the #180 merge). John said "deploy",
then "codex hasn't run on these. do reviews first", then "Fix ticks first", then "Merge and deploy".
`npm run deploy:dry`, then `npm run deploy -- --verify`.

**What shipped:** #176 service-worker cache writes tied to the fetch event; #177 paragraph breaks from
the editions' positions for Cat, Int, Poet, Mech, EE, SE; #123 desktop lettered lines (its shared
palette and `data.ts` parts reach the site); #178 English corrections, the first full build of them:
3,008 print-checked fixes across 52 translations, five cut archive pages restored (De Caelo I,
Meteorology II, Politics II, V and VII), Politics V.12 its own chapter (Book V now 12 English
chapters), Owen's Categories 15 chapters, five edition labels; #180 anchor placement, below.

**Reviews:** Codex GPT-6.1-Sol (medium) on each of #176, #177, #123, #178 after they merged, none
blocking (`~/.claude/reviews/deploy-2026-11-03/`). Not yet fixed, each for its own PR: #177's
paragraph loader accepts a phrase starting inside a word and an empty `at`; #178's corrections test
skips the "old text gone" check when `find` is inside `replace`, and the Pol manifests' comments still
say Jowett has 11 chapters in Book V; #123's palette no longer jumps on `1094a.`, and the desktop
annotation queue loses pending writes on quit, exports stale state, and leaves write failures
unhandled (desktop only).

**#180, why:** the first build of #178 left four Bekker anchors unresolved that resolved before it
(DA 410b30, Mirab 844b5, Phgn 814a5, Pol 1314a1): the corrections moved the proportional column cuts,
and each phrase now straddled a cut or sat in the neighbouring column. `_resolve_anchors` looked only
in its own column's chunk, and its fallback, for a phrase found verbatim anywhere, pinned the tick to
the end of its own column whatever its line: main's build had **126 segments with ticks out of line
order**, among them about 60 Politics line-1 ticks at their column's end. Now the chunk is searched
joined with its same-book neighbours (whole phrase only); a phrase starting in the column keeps its
place, one in the next column pins to the last sentence boundary, one starting in the column before
places only line 1, at offset 0; a pin yields to any tick found in place. The gutter's first-line
default at offset 0 yields to an anchor found there for a later line. Against main's build: 278 tick
changes, nothing else; segments out of order 126 → 19 (all 19 already so on main); about 20
straddling lines (DA 410b30 among them) get real ticks. Phgn 814a5 and Mirab 844b5 start in the
previous column and are not line 1, so they keep interpolated ticks. Known cost: EE 1239b and Phgn
812b/813a, whose proportional cuts are far off, show estimated ticks bunched near the one found tick
(pairs under 30 chars apart 85 → 90), and Sens's anchors, a column or more out of step (447a15–447b30
share one phrase), fall back to interpolation. Anchor-driven column cuts would fix both. The
"anchors: N unresolved" counts now count the anchors the old fallback placed wrongly, so several rose.
Three Codex passes on #180: the first two found faults, fixed with tests; the third found none.

**Build:** full `build:public` from `claude/anchor-cut-ticks` `95972d93a0` (Node 22.23.1); main at
`0cf1bdc400` differs from it only in #179's docs (`docs/redesign-kit/`, `HANDOFF-REDESIGN.md`,
`CLAUDE.md`), so the build was not rerun. 41 works, stage 2 PASS throughout (Pol and Cael included,
Pol's 1316a/1316b allowance gone); no "words not at offset" or "landed in no chunk"; stage 9 English
22,387 words from 57 sources, 345 shards; preflight ok; shared LSJ verified (63,261 keys); 6,586
pages. Pipeline tests 3,756 passed (on main before #180, 3,739 passed and 0 skipped where 3,737 + 2
skipped were expected: the two skips need the TLG data this machine has).

**Gates:** link integrity **0 broken** (6,589 / 565,831 / 434,070). Leak check at baseline (Rackham 2,
`EN/footnotes.json`, `EN/manifest.json`; positive control 1,621; 29 gated book files clean). Shard
gate: 139 indexes, 3,842,957 postings. Dangling-reference gate: 10 removed bundles, 0 referenced.

**Deploy diff:** 780 files — 3 A / 767 M / 3 D / 7 R, every A/D/R an `_astro` bundle. Data: the book
files of 39 works, 302 search shards, 132 ngrams. rsync staged 21 `data/search-shards/english/` files
for deletion and the script restored them: they are stale, not live-only. Each holds an OCR misreading
or markup that #178 corrected away (`cjions`, `lphicrates`, `zvhat`, `href`, …), the new
`search-shards/index.json` lists none of them in its English stream, and `shared/lib/search.ts`
fetches only listed shards, so they are never read. Remove them with
`--allow-data-deletions=data/search-shards/english` on a later deploy. 0 deletions under `data/`.

**Live-verified:** the script's URL set (new `Reader.eB2EXhyv.js` 200, old bundles 404, `/bonitz/`
404). Fetched from live: Pol book 5's chapter 12 starts in 1315b (1315b11–1316b27) with "Yet no forms
of government are so short-lived" there and English in 1316a and 1316b; De Caelo I.12 ends in 283b
"…the very same that destroy it."; EN 1137b reads "the error is not in the law"; Pol's label is
"Benjamin Jowett, rev. W. D. Ross (Oxford, 1921)"; Pol 1257a line 1 at offset 0; DA 410b30 a real
tick at 2300.

## 2026-10-26 — DEPLOYED: Bekker alignment of 17 works, rulings (PRs #168–#175)

`gh-pages 100ed975 → 17ab83bd`, source `origin/main` `c243c40b9b` (the #175 merge). John said
"merge in that order" and then "deploy": #173, #174, #168, #169, #171, #172, #175, each updated from
main and green before merging, the stacked ones retargeted to main by hand. #170 was closed: #169
carried its one file unchanged. `npm run deploy:dry`, then `npm run deploy -- --verify`.

**What shipped:** Bekker gutters for the 17 main translations that had none (Top, PA, GA, EE, IA,
MA, Long, Mirab, DM, Mech, Oec, Vent, Aud, Col, MXG, Phgn, VV), by Message Batches (Haiku 5.5
glosses, an Opus 5.5 check by John's line-bulk rule). The rest: De Caelo re-checked by that rule; Meta's public
build now reads its anchors (all 14 books); VV's chapter list now follows Solomon's; the Col/MXG/Phgn
"Part" markers moved to the paragraph that renders each Greek chapter's opening; the two live
misplacements fixed (Phys 237b20 686 → 1645, now after 237b15 at 1173; APr 54b10 132 → 982).
Committed rulings (`alignment-results/<vid>/rulings/`) carry Poet's eight pins and Phys's June
fixes; Poet's data is unchanged.

**Build:** full `build:public` from main (Node 22.23.1): 41 works, stage2 ok throughout, preflight
ok, shared LSJ verified (63,261 keys), 6,586 pages. The first attempt died at its first step:
Finder wrote a `.DS_Store` into `build/dist` while it was being removed (ENOTEMPTY); the re-run was
clean.

**Gates:** link integrity **0 broken** (6,589 / 565,831 / 434,070). Leak check at baseline (Rackham
2, `EN/footnotes.json`, `EN/manifest.json`; positive control 1,621; EE now among the 29 gated book
files, clean). Shard gate: 139 indexes, 3,838,861 postings. Dangling-reference gate: 5 removed, 0
referenced.

**Deploy diff:** 1,124 files — 4 A / 1,115 M / 4 D / 1 R. Data: the book files of the works above,
`VV/chapters.json`, the `search/` files of Col, MXG, Phgn and VV, 202 search shards, 118 ngrams,
285 lemma pages, 2 reports. The five `_astro` bundles that changed differ only in Svelte's scoped
class names (`svelte-1k6ope4` → `svelte-zaamrj` and so on, the same in JS and CSS): Svelte hashes the
component's path, and the 10-21 build ran in a cloud checkout. 0 deletions under `data/`.

**Live-verified:** the script's URL set (old bundles 404 after about 2 minutes; `/bonitz/` 404).
Fetched from live: Phys book 6 segment 13 reads lines 1, 5, 10, 15, 20, 23 at 0, 205, 654, 1173,
1645, 1974. Meta book 1 (public) has 189 ticks, 150 of the old 178 moved off the proportional
cut; Top book 1 has 144, 116 of 133 moved.

## 2026-10-21 — DEPLOYED: custom domain aristotle.johnhboyer.com (PR #167)

`gh-pages ca588f1f → 100ed975`, source `origin/main` `a3bb66591d` (the #167 merge). Run from a
cloud session (John said go): an app-only build whose `data/` was copied from the live `gh-pages`
tree, so the data matched live file for file; `npm run deploy:dry`, then `npm run deploy` without
`--verify` (the session could not reach either host). It replaces the aristotle.lyceum.institute
plan: Pages takes one custom domain.

**What shipped:** the site at the root of the new domain. `base: '/'`, `site` and `robots.txt` on
the new origin, `app/public/CNAME`, `LIVE_BASE` and the desktop app's live link moved;
`check-links.mjs` `BASE` is `''` and its require-the-base rule applies only when there is a base (a
leftover `/aristotle-reader/` link fails as a missing target). Before the deploy: the Cloudflare
CNAME (DNS only, so GitHub can issue the certificate) and `johnhboyer.com` verified as a Pages domain
on John's GitHub account (TXT `_github-pages-challenge-johnhboyer-sys`).

**Gates:** link integrity **0 broken** (6,589 / 565,831 / 434,070). Leak check at baseline (Rackham
2, `EN/footnotes.json`, `EN/manifest.json`; positive control 1,621). Shard gate: 139 indexes,
3,838,862 postings. Dangling-reference gate: 15 removed bundles, 0 referenced.

**Deploy diff:** 6,614 files — 9 A / 6,590 M / 8 D / 7 R. Every page (links lose the prefix), the
bundles with `BASE_URL` baked in, `robots.txt`, the sitemaps, `sw.js`; added `CNAME`. 0 changes and
0 deletions under `data/`.

**Live-verified (by John, in a browser):** the reader at https://aristotle.johnhboyer.com/ over
HTTPS, search returns hits, and the old deep link
`johnhboyer-sys.github.io/aristotle-reader/EN/book/1/?loc=1094a:5` lands on the same page and line at
the new address. Readers' saved settings (theme, last book and line, recent works, translation and
font choices) live in localStorage, which belongs to an origin, so they start fresh once here.

## 2026-10-19 (night) — DEPLOYED: review follow-ups (PRs #160–#166)

`gh-pages d73941fb → ca588f1f`, source `origin/main` `4b63c9fab8` (the #166 merge).
`npm run deploy:dry`, then `npm run deploy -- --verify` (John said go).

**What shipped:** the seven follow-ups to the reviews of #159, each Codex-reviewed with its
findings fixed. #160 `english_words` drops footnote and sidenote markers in one pass, as the
browser does. #161 the search page reads the `?q=` its SearchAction advertises (Greek script to
the Greek box, else English; an explicit `g`/`e` wins). #162 the Isagoge's 16 chapter starts on
Busse heading lines snap to the next line, so it gets all 17 chapter bounds; preflight now checks
every work's bounds against `chapters.json`. #163 the reader never cuts a footnote or sidenote
marker in two, and glued footnotes each get a button. #164 a star footnote label stays out of the
emphasis pass. #165 the text glued to a footnote takes an entity whole. #166 Mirabilia chapters no
longer share a start; preflight refuses a shared start. #164–#166 were stacked on #162/#163 and
retargeted to main after those merged (the repo does not delete merged branches, so GitHub does
not retarget). Main after all seven: shared 641, pipeline 649, scripts 83, app 89.

**Build:** full `build:public` from main (Node 22.23.1), about 4 minutes: 41 works, stage2 PASS
throughout, stage 9 shards, preflight ok (with the new chapter-bounds gate), shared LSJ verified,
6,586 pages. Isa `chapter_bounds` 17 (was 1); Mirab 178.

**Gates:** link integrity **0 broken** (6,589 / 565,831 / 434,070). Leak check at baseline (Rackham
2, `EN/footnotes.json`, `EN/manifest.json`; positive control 1,621; gated shards public slots only).
Shard gate: 139 indexes, 3,838,862 postings. Dangling-reference gate: 6 removed, 0 referenced.

**Deploy diff:** 1,059 files — 3 A / 1,050 M / 3 D / 3 R. Traced before pushing: every content
change is the Isagoge's `offsets.json` or the Mirabilia — 520 `Mirab/english` shard postings and
263 `data/lemmata` pages whose Mirabilia hits moved chapter (e.g. ablabes: ch. 155 846a6–21 → ch.
154 846a9–16), plus Mirabilia ngrams. Every other work's four `search/` files changed bytes only
(identical as JSON). 0 deletions under `data/`.

**Live-verified:** the script's URL set (new `Reader.C2ANQaQ-.js` 200; old bundles and `/bonitz/`
404). In a browser: `/search/?q=happiness` fills the English box and gives 484 hits; Greek
`logos` in the Isagoge shows hits under chapters 2, 3, 6 and 7 instead of one block; English
"water" in the Mirabilia gives 38 hits in 27 chapters, none repeated; no console errors.

## 2026-10-19 (evening) — DEPLOYED: word forms, search shards, chapter pages, searches in the address (PR #159)

`gh-pages 84ddf0b8 → d73941fb`, source `origin/main` `5197f6fb3f` (the #159 merge). John ran
`npm run deploy -- --dist=/Users/johnboyer/Developer/aristotle-worktrees/search-integration/app/dist --verify`
from the main checkout: the merge's tree is identical to `claude/search-integration` `3c69e66f59`
(0-line diff), so that worktree's full build was main's build and no second rebuild was needed.

**What shipped:** #159 joins four branches written in parallel sessions (#158 closed into it).
English "any form of this word" (default on; "means" never expanded, John's ruling) and Latin
ligature/accent folding in both stage 6 and the browser; corpus stage 9 search shards
(`build/dist/search-shards/`, by a word's first two letters) with the per-work fallback, `meta.json`
cut to `{id, book, column}`, the no-positions English fallback removed; results page with per-word
English counts, a works chip row, chapter-aligned pages (`search-pages.ts`), an aria-live status;
the whole search in the address (`search-url.ts`, incl. `ef` and `wf`). Explainer:
https://claude.ai/artifact/SSEFY1J3RjSyusGg2mZ2NH

**Reviews:** Codex GPT-6.1-Sol on each branch, on #158 as it stood (constructor/inherited key,
theses→these, stomach→stomachs: fixed), and on the joined diff (three late-result races: fixed, each
with a test that failed first). Reviews in `~/.claude/reviews/review-158.md` and
`review-search-integration-1.md`.

**Build:** full `build:public` on the integration branch (Node 22.23.1): 41 works, stage2 PASS
throughout, stage 9 (lemma 302 / form 378 / English 366 shards; English from 57 sources), preflight
ok (now compares every shard posting with its per-work index), shared LSJ verified, 6,586 pages.
Stage 8 took far longer than usual: the disk was nearly full (4.8 GB free) and shared with other
sessions' builds. Tests: shared 624, pipeline 630, desktop 464 (21 skipped), app 89, scripts 83.

**Gates:** link integrity **0 broken** (6,589 pages / 565,831 links / 434,070 anchors). Leak check at
baseline: Ackrill 0, Tredennick 0, Irwin 0, Rackham 2 (`EN/footnotes.json`, `EN/manifest.json`);
positive control "Aristotle" 1,621; gated shards carry only the public slots (Cat, Int: english,
overlay-owen, secondary; Pol: english, secondary). New shard gate: 139 per-work indexes, 3,838,862
postings compared. Translation-index gate: 117 book files, 16 translations beyond the primary.
Dangling-reference gate: 8 removed bundles, 0 referenced; 8/8 added referenced.

**Deploy diff:** 1,519 files — 1,053 A / 458 M / 5 D / 3 R. Added: 1,048 under
`data/search-shards/` and 5 `_astro` bundles. Changed: every work's `search/` files (the fold and the
cut `meta.json`), 119 `data/ngrams`, 5 `data/reports`, pages naming the new bundles. 0 deletions under
`data/`, nothing to restore.

**Live-verified:** the script's URL set as expected after about 2 minutes (new `Reader.BTnRD2JO.js`
200; old bundles and `/bonitz/` 404). In a browser on live: `/search/?e=happiness&wf=EN` gives 349
hits, Rackham 97 / Ostwald 92 / Peters 84 / Ross 76, fetched from `search-shards/index.json` and
`english/ha.json` with no per-work English index; "coming-to-be" 894; "men" in the NE as typed
(`ef=0`) 1,019; the reader link from a result (`hle=happiness&hlf=any`) marks 46 words in Book I;
no console errors. Counts now go by matched word, so they run higher than this morning's (104 for
"happiness" in the NE).

## 2026-10-19 — DEPLOYED: English search across every translation (PRs #156, #157)

`gh-pages 3c5e21be → 84ddf0b8`, source `origin/main` `ee2489c9be` (the #157 merge; #156 is
`d1588fe894`). `npm run deploy:dry`, then `npm run deploy -- --verify` (John asked for the deploy).

**What shipped:** #156 — an English query asks every translation a work carries, not only the
primary (16 more translations in 11 works), and says whose words each hit is in. #157 — hyphenated
words are found ("coming-to-be" is three words to the index), `*ness` works in English, the reader
marks exactly the words search found, and English marks appear in the default translation without
switching. Data: `data/<Work>/search/english-<slot>.json` (secondary, third, overlay-<id>), written
by stage 7.

**Build:** full `build:public` in the main checkout (Node 22.23.1), not the 2-second `translations`
re-index: #156 also changed `english_words()` (inline footnote and sidenote markers are no longer
words), which the primary `english.json` and stage 8's English n-grams share, so the quick path
would have left those stale. 41 works, stage2 PASS throughout, preflight ok (it now checks every
translation index against the book text), shared LSJ verified (14,047 entries / 63,261 keys),
6,586 pages.

**Gates:** link integrity **0 broken** (6,589 pages / 565,831 links / 434,070 anchors — unchanged).
Leak check at baseline: Ackrill 0, Tredennick 0, Irwin 0, Rackham 2 (`EN/footnotes.json`,
`EN/manifest.json`); positive control "Aristotle" 1,623. Gated-slot check now covers the indexes:
Cat and Int (overlay-owen, secondary), Pol (secondary) all public. Search-index gate: 117 book files,
16 translations beyond the primary, each with its index. Dangling-reference gate: 11 removed
bundles, 0 referenced; 11/11 added bundles referenced.

**Deploy diff:** 306 files — 20 A / 275 M / 4 D / 7 R. Added: the 16 indexes (8.1 MB: APo 2, APr,
Cat 2, DA, EN 3, Int 2, Poet, Pol, Rhet, SE, Top) and 4 `_astro` bundles. Changed data: 112
`data/ngrams` files and `data/Isa/search/english.json` — the new word splitter; no other work's
primary index changed. 0 deletions under `data/`, nothing to restore; the 11 retired `_astro`
bundles are the 4 D + 7 R. The rest is pages carrying the new bundle names.

**Live-verified:** the script's URL set as expected after about 2½ minutes (new `Reader.BJ8nmCKa.js`
200; old bundles and `/bonitz/` 404). In a browser on live: "happiness" restricted to the NE gives
104 hits with Rackham 29 / Ostwald 26 / Peters 25 / Ross 24 side by side; "coming-to-be" across all
works gives 100 hits; the APo result link (`?hle=coming-to-be&trans=mure&loc=85b:28`) opens the
reader with 9 `<mark>`s, three runs of coming/to/be; `/EN/book/1?hle=happiness` with no `trans=`
marks 52 words, all "happiness", in the default translation.

## 2026-10-06 — DEPLOYED: word cards read common words correctly (PR #155)

`gh-pages 821abd67 → 3c5e21be`, source `origin/main` `5c4dbabaa8` (the #155 merge).
`npm run deploy -- --verify --allow-data-deletions=data/lemmata` (John asked for the deploy).

**What shipped:** #155 — a reviewed table of 430 Morpheus overrides
(`pipeline/aristotle_pipeline/morphology_overrides.json`) applied in stage 7: οὐ "not" (was "u"),
μή "not" ("will"), ἄν "modal particle" ("he came"), the article "the" ("the following"), δῆλον
"clear" ("Delos"), λέγω "say" (λέγος "lewd" first), οἶδα "know" ("behold!"), ἔχει "have" 3rd sg;
LSJ's `<foreign>` tags stripped from every gloss (1,189 before). Rule (John): an override fixes a
wrong word or a junk gloss only. Reviewed by Grok (mechanism + 70 sampled entries).

**Build:** full `build:public` in the main checkout (Node 22.23.1): 41 works, stage2 PASS
throughout, preflight ok, shared LSJ verified, 6,586 pages (6,609 last time: see deletions).

**Gates:** link integrity **0 broken** (6,589 pages / 565,831 links / 434,070 anchors). Leak check
at baseline: Ackrill 0, Tredennick 0, Irwin 0, Rackham 2 (`EN/footnotes.json`, `EN/manifest.json`).
Dangling-reference gate: 5 removed bundles, 0 referenced; 5/5 added bundles referenced.

**Deploy diff:** 604 files — 14 A / 529 M / 60 D / 1 R. **Deletions, all intended:** 28 lemma
pages and their `data/lemmata/*.json` for readings the overrides moved off the front, which no
token now resolves to (legos, era, boa, eidoi, hyphe, anoos, elegos, apis, the invented -όω verbs
androo/gynaikoo/podoo/asteroo/hymenoo/apeiroo, the blank stubs oinon/piston/zoion/phys, …) —
hence `--allow-data-deletions=data/lemmata`; 4 rehashed `_astro` bundles. Added: 5 lemma pages
for the words now shown first (apeiros-2, konia, o, protos, zoon).

**Live-verified:** the script's URL set as expected (old bundles and `/bonitz/` 404). From the live
`data/Meta/analyses.json`: `ou)` → "not", `mh/` → "not", `a)/n` → a)/n1 "modal particle",
`e)/xei` → e)/xw "have, hold"; 0 `<foreign>` tags. `/lemma/legos/` and `/lemma/era/` 404;
`/lemma/protos/` and `/lemma/zoon/` 200. Not checked in a browser.

## 2026-09-30 — DEPLOYED: Lyceum corrections (PR #124); Lin and Mech English cleaned, Lin's real Bekker breaks (PR #125)

`gh-pages e3c745f3 → 821abd67`, source `origin/main` `a667a32202` (the #125 merge; #124 is
`e891918020`). Plain `npm run deploy -- --verify` — no `--allow-data-deletions`.

**What shipped:** #124 — 62 print-checked corrections to the English of Cael, DA, GC, Lin, Meta,
Mete, Phys, SE, PA and Sens (`sources/english-corrections.json`), and 37 edition labels. #125 —
De Lineis Insecabilibus: Joachim's commentary out of his translation (25 spans, ~4,500 of 9,400
words), the lost page 969a26–b3 restored, his 80 margin numbers as real Bekker ticks, and column
breaks at the real columns (`anchor_cuts`, Lin only). Mechanica: Joachim's 1908 imprint and Lin
preface off the end, a dozen run-in footnotes out, seven dropped lines restored, Part 4's opening
made whole, ~150 junk spots and ~50 figure letters fixed from the Greek. Reviewed by Grok 4.6
(text) and GPT-6-Sol (the anchor-cut code); dispositions in the PR and commit messages.

**Build:** full `build:public` in the vibrant-wiles worktree (Node 22.23.1) from a tree identical
to `a667a32202`: 41 works, stage2 PASS throughout, preflight ok, shared LSJ 63,261 keys resolve,
6,609 pages. The first run died in the Astro step on a full disk (ENOSPC) after the corpus stages
had finished; the app build and link gate were rerun once space was freed. **A full rebuild plus
the deploy clone needs ~3 GB free.**

**Gates:** link integrity **0 broken** (6,612 pages / 578,726 links / 446,166 anchors). Leak check
at baseline: Ackrill 0, Tredennick 0, Irwin 0, Rackham 2 (`EN/footnotes.json`, `EN/manifest.json`),
positive control 1,623. Bundle gate: 6,642 files scanned; 9 removed bundles, 0 referenced; controls
9/9 added bundles referenced, 6,609 pages naming a bundle.

**Deploy diff:** 501 files — 5 A / 487 M / 5 D / 4 R. `_astro` 9 (the `works` registry and the
bundles importing it), one page per book of every work (the `Reader` hash), `data/ngrams` 130 (the
English phrase index), and per-work data. 0 data deletions; nothing to restore. Four
`search/*.json` files per work show as modified by file mode only (755 → 644, content identical):
a worktree build writes them 644.

**CI note:** `claude-review` failed on both PRs in 2 s with no model usage — the action did not run
(auth or quota), not a finding. The six real checks passed; it is not a required check.

**Live-verified:** the script's URL set as expected (new `Reader.BcucvPPJ.js` 200; the 9 old
bundles and `/bonitz/` 404). From the live data: `Lin/book-01.json` has no Apelt/MSS, carries
"counting is movement combined with pausing" (969b2–3), 80 real ticks, and 968b opens "in a finite
time. And since"; `Mech/book-01.json` has no Frowde/Hayduck/Capelle and ends "all objects must
necessarily collect there."; `Cael/book-02.json` reads "rest upon water but not upon air".
`/Lin/book/1/` and `/Mech/book/1/` 200. Not checked in a browser.

**Left for later:** Joachim's notes as real footnotes (needs a fresh read of all ~166 from the
scan; the source held a third of them). PR #123 (desktop) is still open, awaiting John's QA.

## 2026-09-16 — DEPLOYED: no quotations request for works without them (PR #120), under the fixed bundle gate (PR #121)

`gh-pages 7e66d263 → e3c745f3`, source `origin/main` `f84e3edb24` (the #121 merge; #120 is
`0846f853a3`). Plain `npm run deploy -- --verify`.

**What shipped:** every reader page asked for `data/<work>/quotations.json` and logged a 404 in the
console for every work but the Metaphysics. The registry now flags Meta (`quotations: true` in
`shared/lib/works.ts`) and the reader asks only for a flagged work; a test keeps the flags equal to
`pipeline/data/quotations/*.json`. Grok 4.6 reviewed it: no findings beyond two notes.

**The first attempt was refused, wrongly, and the refusal exposed a gate that had been skipping.**
The change touched one shared module, so `works.*.js` and the six bundles importing it took new
hashes. git staged the six as renames. The dangling-reference gate read only D/A entries and only
HTML: it never looked for the six old names, and the one "added" bundle (`works.*`) is named only by
other bundles, so its positive control failed. A manual grep of the build found 0 references to the
7 old names and every new name referenced. No override was used; #121 fixed the gate instead:
renames count as removed + added, `.html`/`.js`/`.css` are scanned, and a second control requires a
page naming an `_astro` bundle. The Astro 7 deploy above had one rename the old gate never checked.
Grok reviewed #121 twice (three should-fix, all fixed; notes in
`.claude/reviews/2026-09-16-deploy-check-grok.md`, git-ignored). Script tests 61/61.

**Build:** app-only `PUBLIC_SHOW_PRIVATE=0 npm run build` (Node 22.23.1), 6,609 pages, from
`f84e3edb24`. No pipeline change since `a2b15077f8`.

**Gates:** link integrity **0 broken** (6,612 pages / 578,726 links / 446,166 anchors). Leak check at
baseline: Ackrill 0, Tredennick 0, Irwin 0, Rackham 2 (`EN/footnotes.json`, `EN/manifest.json`),
positive control 1,626. Bundle gate: 6,642 html/js/css files scanned; 7 removed bundles, 0
referenced; controls 7/7 added bundles referenced, 6,609 pages naming a bundle.

**Deploy diff:** 169 files — 1 A / 161 M / 1 D / 6 R, all `_astro` except 161 reader pages (the
`Reader` bundle hash). 0 data files; nothing to restore.

**Live-verified:** the script's URL set — new `Reader.LxAeDsrc.js` / `global.D4AlQbbO.css` 200; all 7
old bundles (`works.DM2Cvq5d.js` and the six renamed) and `/bonitz/` 404. In Chrome: `/EN/book/1/`
and `/Phys/book/1/` make no quotations request and log no console error; `/Meta/book/1/` shows 1
marker (Parmenides fr. 13 DK) and `/Meta/book/3/` 3 (Empedocles fr. 36 DK first), popups open.

## 2026-09-16 — DEPLOYED: Astro 7 (PR #117), with the CI compile step (PR #118)

`gh-pages 8b932dfb → 7e66d263`, source `origin/main` `dedd7833cd` (the #118 merge; #117 is
`2bf8498493`). Plain `npm run deploy -- --verify` — no `--allow-data-deletions`.

**What shipped:** the site is built with Astro 7.3.2 (was 6.4.6), `@astrojs/svelte` 9, Vite 8.
Readers should see no change. Two source changes the upgrade needed: `compressHTML: true` in
`app/astro.config.mjs` (Astro 7's default `'jsx'` ran words together on 6,609 of 6,612 pages
in a control build), and `LemmaPage.astro`'s `<script>` moved inside `<body>` (it sat after
`</html>`; the Go compiler moved it silently, the Rust compiler does not). #118 changes CI only.

**Checked before merge** (Node 22 builds of #117 against main `919299db97`): visible words
identical on all 6,612 pages; markup identical once hashes, scoped-style ids, island uids,
comments, entities and whitespace runs are normalized; inline scripts compared per page — five
distinct bodies differ, four re-minified by Vite 8 (read by hand, same logic) and Astro's island
runtime, whose import retry now uses `?astro-retry=` not `#astro-retry=`; computed style and box
of 157,734 elements on 14 pages at 844×390 and 1440×900 identical; word popup and `/lemma/logos/`
render the same grammata entry, and the same fallback text with grammata blocked. Grok 4.6
reviewed it: no defects, two gaps in the checks, both closed. Review and dispositions:
`.claude/reviews/2026-09-16-astro7-grok.md` (git-ignored). The lemma page script is now an
external module wrapped in Vite's preload helper, so if that chunk itself fails to load the
"not available" fallback does not appear either — accepted.

**Build:** app-only `PUBLIC_SHOW_PRIVATE=0 npm run build` (Node 22.23.1, after `npm ci`), 6,609
pages, byte-identical (html/css/js) to the build verified on the PR branch. No pipeline change
since `a2b15077f8`, so `build/dist` was current.

**Gates:** link integrity **0 broken** (6,612 pages / 578,726 links / 446,166 anchors). Leak check
at baseline: Ackrill 0, Tredennick 0, Irwin 0, Rackham 2 (`EN/footnotes.json`, `EN/manifest.json`),
positive control 1,626. Dangling references to removed bundles 0 (positive control 18/26).

**Deploy diff:** 6,669 files — 26 A / 6,609 M / 33 D / 1 R, all `_astro` except the modified pages
(every page picks up new asset hashes; `lemma` 6,442). 0 data files; nothing to restore.

**Live-verified:** the script's URL set as expected — new `Reader.B7FlwZsq.js` /
`global.D4AlQbbO.css` 200, all 33 removed bundles and `/bonitz/` 404. In Chrome at 844×390:
live `/lemma/logos/` ends `</main><script type="module" src=".../LemmaPage.astro_...js"></script></body> </html>`
and renders the λόγος entry (523 chars); `/EN/book/1/` word popup on Πᾶσα renders LSJ πᾶς (737 chars).
The one console error there, a 404 on `data/EN/quotations.json`, is older than this deploy
(present in the Astro 6 build too); only Meta has a quotations file.

## 2026-09-11 — DEPLOYED: every compare column level under a chapter title (PR #115)

`gh-pages 5a112c42 → 8b932dfb`, source `origin/main` `481cbfcd39` (the #115 merge). Plain
`npm run deploy -- --verify` — no `--allow-data-deletions`; the 09-09 ngram flag was not needed.

**What shipped:** in compare view a translation's chapter title heads its own column only, so at
EN 1094a1 Ross's first line sat level with Ostwald's HEADING, not his prose. Each prose column
with prose in the block and no title of its own now carries a hidden copy of its neighbour's
(`.overlay-chapter-title-gap`), and the Greek spacer answers to either column's title, not only
the left's. Grok 4.6 reviewed it DO NOT SHIP on three MEDIUMs, fixed in `56cb9b9` and re-reviewed
SHIP: below 680px compare stacks, so the gap and the Greek spacer left a blank band under the
column label (the spacer did so on main already) — both `display:none` there now; the
right-titled case had no test (added, fails on main's Reader.svelte); the negative test counts
both classes by name. Both counterweights take `pointer-events:none; user-select:none`. Left
alone: the hidden copy is `titleText()` where the visible title is `renderThird()`, and two
titles of different lengths are not equalised.

**Build:** app-only `PUBLIC_SHOW_PRIVATE=0 npm run build` (Node 22.23.1), 6,609 pages. No
pipeline change since `a2b15077f8`, so `build/dist` was current. Built from the PR branch, which
contained `origin/main`; the merged tree was checked identical before deploying.

**Gates:** link integrity **0 broken** (6,612 pages / 572,285 links / 446,166 anchors). Leak check
at baseline: Ackrill 0, Tredennick 0, Irwin 0, Rackham 2 (`EN/footnotes.json`, `EN/manifest.json`),
positive control 1,626. Tests: shared 489; the seven PR checks green.

**Deploy diff:** 6,613 files — 2 A / 6,609 M / 2 D. The pairs are the `Reader` and `global.css`
rehashes; every page picks up the new stylesheet hash. 0 data files; nothing to restore;
dangling references 0 (positive control 2/2).

**Live-verified** (~90 s after push): the script's URL set as expected — new
`Reader.1PHDm2pn.js` / `global.D0hUXNW8.css` 200, old `Reader.CPccYIWj.js` / `global.jhbSq3zm.css`
and `/bonitz/` 404. Live `/EN/book/1/` at 1280×800 in compare Ostwald | Ross: Greek line 1,
Ostwald's prose and Ross's prose all at the same top (y=26), Ostwald's title above in his column,
the gap present in Ross's. At 375px (dev server) gap and spacer are `display:none`; Ross's prose
starts 5px under his label.

## 2026-09-09 — DEPLOYED: the catch-up branch, corpus rebuild and the lettered-line repair

`gh-pages 5f358186 → 5a112c42`, source `a2b15077f8` on `claude/weekly-usage-catchup-h8go43`
(not merged to main; `origin/main` was still `8e55062` — the merge-base — with nothing on it
that this branch lacked, so the branch-not-main precondition held).

Command: `npm run deploy -- --allow-data-deletions=data/ngrams/english`.

**That flag was for this deploy only. Do not make it the habitual invocation** — it switches off
the protection that caught the files below.

Diff: 7,330 files — 7 A / 7,307 M / 12 D / 4 R. The 7,307 modifications are expected: the English
index now carries word positions, so every `search/` file moves. Deletions were the 7 superseded
`_astro` bundles plus 5 stale files, deliberately let through:

- `data/ngrams/english/_.json` and its four `occ/_-*.json` companions. The `_` shard is the bucket
  for phrases not starting a–z (`stage8_ngrams._shard_letter`). It held 1,862 phrases, every one
  opening with an apostrophe. This branch made the page's apostrophe fold like a typed one, so all
  1,862 re-bucketed into the letter shards and the build stopped emitting `_` entirely. Restoring
  it — the script's default — would have left the site answering apostrophe-initial phrase searches
  out of an index built by the old code, with the old offsets and no word positions. Verified 404
  on live after the deploy.

**The corpus rebuild ran and passed**, which resolves the two gates the 2026-09-07 note flagged as
possibly-red:

- **The Isagoge's stage 2 passed** (`columns=ok`). Its Busse column check now compares against the
  manifest's declared range rather than the spine against itself; the export is not missing a page.
- **The link gate failed the first build**, correctly, on a real regression — see below. It reports
  `0 broken` on what shipped.
- All 41 works `overall: PASS`; preflight clean; shared LSJ verified (14,047 entries / 24 shards,
  63,261 referenced keys, all resolve).

### The regression the link gate caught, and the three commits that fixed it

GA column 775a is the only place in the corpus where a Bekker line has no unlettered member: the
TLG source prints `11a`, `11b`, `11c` and no bare `11`. (Of 38 duplicate-line-number groups in the
corpus, the other 37 keep an unlettered first record.) The branch's lettered-line work gave those
their own anchors, but the consumers that address a line by number were not all updated.

- `dc848396fb` — the lemma deep link carries the letter; the link gate's `loc` pattern widened from
  `(\d+)` to `(\d+[a-z]?)`, because it had been *skipping* lettered citations rather than failing
  them — a check that declines to look reports green on a link it never verified.
- `06682bae3b` — the printed citation now says what the link does. Round one moved the href and
  left the text reading `775a11`, so three chips said the same thing and went to three different
  lines. Found by adversarial review (Grok), confirmed on the built page.
- `a2b15077f8` — search and the reader's snap-to-nearest can both see a lettered line. Search read
  `line.n` and dropped the suffix, so Physics 244b5a printed and linked as `244b5` — a real but
  different line, so the reader was sent one line up silently. The snap matched only ids ending in
  a digit, so a citation of `775a11` landed on line 10. Both rules now live in `lib/data` beside
  `lineRef` (`lineAtPosition`, `nearestLineAnchor`) because neither was testable inside a
  component. Found by adversarial review (Codex).

Verified on live: `lemma/gyne` links `775a:11a` / `775a:11c` and prints `775a11a` / `775a11c`
(0 bare `775a:11` links remain); `GA/book/4` emits `L775a-11a/-11b/-11c`. Sitewide before deploy:
417,900 lemma citations, 212 lettered, 0 where the label disagrees with its link.

Post-deploy checks, all as expected (Pages published ~130 s after push): 200 on `/`, `/EN/book/1/`,
`/lemma/logos/`, `/data/lsj-heads.json`, `/data/Meta/quotations.json`, `/data/reports/quality_EN.json`,
the new `_astro/Reader.CPccYIWj.js` and `_astro/global.jhbSq3zm.css`; 404 on `/bonitz/`, all 7
superseded bundles, and the 5 deleted ngram files.

### Known and NOT fixed by this deploy

Four residual lettered-line defects, all desktop-only or cosmetic, from the same Codex review:
annotation capture rejects a lettered line id (no highlight or note on one); the scroll tracker
cannot turn a lettered anchor into a citation, so the URL and saved position go stale; both copy
formatters emit the anchor's hyphen (`775a-11a`), which Bekker Jump then cannot parse; and the
command palette's separate citation parser rejects `775a11a` that Bekker Jump accepts. Also
unchanged: the snap still ignores a wrapped continuation line's `-c` id, as it did before.

The LSJ forms-block audit was run and is a finding, recorded in HANDOFF-LSJ: `tables lost 208`
against an expected ~123, and 5 entries reported as losing characters. The 5 are benign — the only
absent text is the renderer's own `${forms.rows} forms` disclosure label, which those entries no
longer get because they are prose now; the dictionary text is identical. The 208 is unexplained and
is John's call, and it blocks nothing here: `shared/lib/html.ts` renders no LSJ entry on the
website, only in the desktop app.

## Pending on `claude/weekly-usage-catchup-h8go43` — NOT deployed (2026-09-07)

Fifteen commits, all tests green (shared 441, app 8, desktop 464, workbench 1,829, pipeline 255, scripts 27), nothing built or deployed: the session ran in a container with no `build/dist`, no TLG, and no network. What each piece needs before it is live:

- **Corpus rebuild (`npm run build:public`)** for the pipeline fixes to reach the site: `english.json` postings carry word positions (`[[seg_idx, word_pos], …]`, so an English exact phrase is an adjacency test and no longer limited to the first 500 characters of a segment) and key possessives and contractions as one word (`aristotle's`, not `aristotle` + `s`); chapter bounds on doubled or lettered lines; chapter ranges that end on a real line (PA 689a); preflight now refuses data built from the private manifest against a public one. Expect the English index and every `search/` file to change; `english_head` and offsets should not. The reader reads both index shapes, so an app-only deploy before the rebuild is safe.
- **The link gate is stricter.** `check-links.mjs` now fails any root-relative href in emitted HTML that lacks `/aristotle-reader`. Every source was traced and none should trip it, but the first `build:public` is the proof; a false fail is loud.
- **Deploy with `npm run deploy:dry` first**, then `npm run deploy`. New script; its clone and rsync path has never run against the real gh-pages.
- **Desktop LSJ forms block**: three rules built, corpus audit NOT run. `node shared/scripts/audit-forms-block.mjs origin/main build/dist/lsj` before the desktop picks up `shared/lib/html.ts`. Then rebuild the desktop `.app`; its library writes are now `.tmp` + rename under a new `fs:allow-rename` grant.
- **Workbench**: the Add work… dialog shipped this morning threw `ReferenceError` on render — a prop declared in its `$props()` type and never destructured, which `tsc` cannot see because it does not read `.svelte` files. Fixed, and a sweep of all 31 components now guards the class. Rebuild the `.app`; re-import Physics from the disc, type one character, quit, reopen — the outline must still show eight books (SESSION-HANDOFF.md item 0).
- **Patch forward to plato-reader and homer-reader**: `shared/lib/html.ts` (sanitizer: stray `<` escaped, attribute entities decoded before the scheme check), `shared/lib/betacode.ts` (capital with iota subscript), `shared/lib/search.ts` and `data.ts` (the search fixes, the memo helper, the lettered line), `shared/components/Reader.svelte` and `Phrases.svelte`. Both repos exist and are pushable, but attaching them to a session was refused by the permission classifier on 2026-09-07, so none of this has been ported.
- **CI now gates more**: the repo-level script tests run, the workbench is typechecked, and the pipeline job no longer tolerates a pytest run that collects nothing. A registry-versus-manifest drift test runs in the pipeline job — it reads `works.ts` with regexes, so if that file is restructured its first test fails loudly rather than passing over an empty list.
- **Diff `build/dist` after the rebuild, do not just gate on it.** Two pipeline fixes change emitted VALUES, not shape: a chapter opening now needs a word boundary (it could match inside a longer word and still be stamped `wordAnchor`), and the milestone fallback searches from the monotonic cursor instead of the start of the work, so a chapter that used to be filed above the one before it moves. Chapter `column`/`line`/`wordIndex` can shift, and a previously-resolved chapter may come out unresolved — that is the intended trade, but read the diff. Separately, `add_bekker_gutter` no longer lets an interpolated tick evict a real hand-keyed anchor, so the per-chunk ticks of the densely-anchored works (Categories and its family) can move.
- **The Isagoge's stage 2 may newly fail.** Its Busse column check compared the spine against itself and so could not fail; it now compares against the manifest's declared range. If the export really is missing a page, the build stops — the point of the gate, but it has never once been exercised.
- **The lettered-line gap is closed end to end** (it was recorded here as the one rebuild decision left): `line_runs` carries a line's letter, `offsetRef` returns it, and the reader gives 244b5a its own anchor, gutter label and citation instead of sharing 244b5's. The third element is additive, so the shipped reader ignores it and the new reader reads either build — but the lettered lines are only cited correctly after the rebuild.

## Latest deploy — 2026-09-03 (the /lemma pages mount grammata's T8 entry)

- **gh-pages:** `103ce1df` → `5f358186`
- **Source:** `origin/main` `52fad397b5` (PR #109, two commits; PR #108 — Bonitz out of this repo — merged earlier the same day and needed no deploy)
- **What shipped:** `LemmaPage.astro` no longer renders the LSJ shards at build time. Each `/lemma/<slug>/` page carries `<div class="grammata-mount" data-key=…>` and a page script that imports `https://grammata.pages.dev/t8/lookup.js` and calls `lookup('', el, { lang: 'grc', key })` — the popup's contract (PR #105). John, shown the three residual forms-block classes on the live pages: "let's replace those lsj entries on index with the lsj t8 from grammata." The website renders no LSJ entry locally now; `shared/lib/html.ts` is live only in the desktop app.
- **Build:** app-only `PUBLIC_SHOW_PRIVATE=0 npm run build` (Node 22.23.1), from `main` after the merge, `main == origin/main` checked. 6,609 pages in 18 s — the shard rendering was the two minutes. No `bonitz.astro` to move aside any more (PR #108).
- **Gates:** link integrity **0 broken** (6,612 pages / 563,473 links / 437,237 anchors — down from 570,808 / 449,187 because the lemma pages no longer carry LSJ citation links and sense anchors; that is the change). Leak-check at baseline with the glob quoted: Ackrill 0, Tredennick 0, Irwin 0, Rackham 2 (`EN/manifest.json`, `EN/footnotes.json`); positive control "Aristotle" 1,626. Tests: app security 5; the six PR checks green.
- **Deploy diff:** 6,441 files, all `lemma/*/index.html` — every lemma with an LSJ key, and the one without is untouched. 0 A / 0 D after the two restore paths (`data/reports` 88 files, `data/Meta/quotations.json`) were restored; the dry-run staged exactly those and nothing else. One stray `data/.DS_Store` dropped before commit. No bundle or stylesheet changed (the page script is per-page, not in the Reader bundle). Spot diff `lemma/arithmos`: 2 lines out, 2 in.
- **Reviewed cross-family:** Grok 4.6, SHIP, one minor (HANDOFF-LSJ §3 still described the build-time path; fixed on the branch before merge). It verified from the built HTML that Astro emitted one module script with the TypeScript stripped, that both failure paths reach the fallback text, that no CSP exists to block the import, and that title/JSON-LD never depended on the removed HTML.
- **Live-verified (≈90 s after push):** `/lemma/arithmos/` `/lemma/zoion/` `/lemma/holos/` `/EN/book/1/` `/data/reports/quality_EN.json` `/data/Meta/quotations.json` all 200, `/bonitz/` 404. The live arithmos page carries the mount and the lookup URL and no `lsj-forms`; ζώϊον's "poet. for" label is gone. In a browser the live page renders the T8 entry (2,750 characters: headword, senses I–XIII, Logeion link), 0 local forms blocks.

## Previous deploy — 2026-09-01 evening (125 more LSJ labels freed of their headword)

- **gh-pages:** `22e9578e` → `103ce1df`
- **Source:** `origin/main` `e194646040` (PR #107, two commits)
- **What shipped:** stages 1–2 of the headword-in-label repair, 463 → 338. The vocabulary guard tests only the LAST comma-clause of the lead — the part that becomes the label — so the article and gender go up with the head ("δεσμός, ὁ, pl." labels the row `pl.`, 26 entries). And `firstAt` is `formAt`'s answer, so leads whose first form is `lsj-greek + lsj-bibl` reach the cut at all ("ἀπολείπω, aor. -έλιπον", 99 entries) — with the >22 length path FORBIDDEN for that shape, or ἀναγκαίη's 29-character prose lead would be labelled "for". That trap now has a test that reaches the code.
- **Build:** app-only, Node 22.23.1, `bonitz.astro` aside under a trap. 6,609 pages. Built from the branch tree after checking `origin/main` unmoved.
- **Gates:** link integrity **0 broken** (6,612 / 570,808 / 449,187 — identical). Leak-check at baseline (Rackham 2 known-benign; positive control "Aristotle" 1,626). Tests: shared 268. Corpus audit: exactly 125 entries change, every new first label a suffix of the old and grammatical vocabulary; non-whitespace characters identical; 0 unbalanced tags.
- **Deploy diff:** 216 files — 214 M (97 content = exactly the changed entries with a lemma page, set-compared both ways, 0 either side; 117 pages that load the Reader bundle, rehashed because `html.ts` is bundled into it), 1 A / 1 D (the bundle pair). `global.css` unchanged. Both restore-before-commit paths restored.
- **Reviewed cross-family:** Grok 4.6, SHIP, **zero findings** — it recounted the corpus independently (125 / 463→338 / characters identical), spot-rendered 26 entries against the printed LSJ text, proved `citFirst` holds on all 95,688 citation tags, confirmed the five prose controls untouched, and confirmed both new tests fail on the parent.
- **Live-verified:** `/lemma/desmos/` opens `pl.`, `/lemma/achilleus/` opens `gen.`, `/lemma/haireo/` still `impf.`; new `Reader.DEnkf2zT.js` 200, old `Reader.DZMUvdM2.js` and `/bonitz/` 404. 80 s after push.

## Previous deploy — 2026-09-01 (one shared Greek track; the headword and "cf." out of form labels)

- **gh-pages:** `b2f3f9df` → `22e9578e`
- **Source:** `origin/main` `56d36c3d1` (PR #106, nine commits)
- **What shipped:**
  - **One Greek track for the whole work (#106).** Each chapter-block is its own CSS grid row, and `max-content` sized the Greek column to THAT block's longest line, so the English column — and the marginal Bekker numbers riding on it — started at a different x on every block: 73px of drift across the first ten blocks of NE I. `shared/lib/greek-track.ts` measures the widest `.greek-line` once per work, view and type scale (measured, not computed: the width depends on the face and which glyphs the work uses) and Reader.svelte publishes it as `--greek-track` on `.reader-body`; `global.css:770` and `desktop.css:47,67` consume it with their old value as fallback. The same number serves the greek-only view (candidate B): every section one width, centred, nothing wrapped. Facets 1 and 3 of the P0 layout pass; facets 2 and 4 (row-lock blank space, the column decouple) are measured and unbuilt — at 140% type the row lock collapses but a naive decouple measures worse, so the answer is probably a type threshold, not the rewrite. Grok 4.6 found the P0 in the first cut — the track was never taken on a cold load, because the re-measure key was spent before the segments existed — and the key now carries the segment count.
  - **A headword is not a form's label (#106).** `buildFormsBlock` cut the introduction off the first form's segment only past 22 characters, so "αἱρέω, impf." stayed whole and labelled ᾕρεον. 949 of 14,047 entries opened that way. The cut now fires wherever what follows the headword is LSJ's own grammatical vocabulary — tense, mood, voice, dialect, case, person and number, plus "late", "only", "dual" and the aorist class digit — and cuts at the LAST comma of that run, so "προσερέσθαι, aor. 2 inf., fut." labels the future "fut." and keeps "aor. 2 inf." with the lemma. Codex found that the first version tested a label's shape, not its words (it took "cf." and rejected "aor. 1"); its run was cancelled mid-way and the finding was recovered from its session log on disk rather than by rerunning it. **949 → 463** headword-in-first-label; the 463 left are a different cut (article, homograph letter or quantity mark between headword and label; cross-references with no form in them) — see HANDOFF-LSJ.md §5.
  - **A clause LSJ opens with "cf." is a comparison, not a row (#106).** ἱδρόω's first citation sits inside its quantity aside — "[ῐ by nature, cf. ἀφῐδρωσον Com.Adesp. 3 D.]" — and `formAt` took it for the first form, labelling the row "cf." and pushing fut. -ώσω to row two. Grok's HIGH on the branch. A segment whose first citation follows "cf." now declines as a whole; 12 entries change, ἱδρόω opens on fut., ἀμέλει and ἡμέρα render as prose with no table, and eight verbs each fold a "cf." row into the row above. Audited over all 14,047: non-whitespace characters 9,009,097 → 9,009,109 (text a "cf." label had dragged out of the prose), no entry loses any, 0 unbalanced tags.
- **Build:** app-only `PUBLIC_SHOW_PRIVATE=0 npm run build` (Node 22.23.1 via nvm; `bonitz.astro` moved aside under a shell trap and restored). 6,609 pages. No corpus rebuild. Built from the branch tree before the merge, which is valid only because `origin/main` had not moved since the fork — checked, 0 commits ahead.
- **Gates:** link integrity **0 broken** (6,612 pages / 570,808 links / 449,187 anchors — identical to 08-30). Leak-check at baseline: Ackrill 0, Tredennick 0, Irwin 0, Rackham 2 = `EN/manifest.json` attribution + Ostwald's two editor-citations in `EN/footnotes.json`; positive control "Aristotle" 1,626. **The first run of the leak grep reported 0 for everything, "Aristotle" included** — zsh had expanded the unquoted `--include=*.json` and the grep never ran. The positive control is what caught it; quote the glob. Tests: shared 265, app 5, desktop 434 (+21 skipped).
- **Deploy diff:** 6,613 files — 6,609 M, 2 A, 2 D. The 2 deletions are the old bundle hashes (`Reader.ETiPKPRU.js`, `global.CzLKCRk8.css`), paired with the 2 additions; dangling references to the old hashes 0. Both restore-before-commit paths restored (`data/reports` 88 files, `data/Meta/quotations.json`); the dry-run showed no third. **Content check:** with bundle hashes normalised, exactly **306** lemma pages differ from live, and they are exactly the 306 changed LSJ entries that have a lemma page — set-compared both ways, 0 either side. Nothing else in the deploy changes page content.
- **Reviewed cross-family, three rounds:** Grok 4.6 on the layout commit (a P0, the cold-load key); Codex on the headword commit (the negative test never reached the guard; the vocabulary gap); Grok 4.6 twice on the vocabulary and "cf." commits — DO NOT SHIP on ἱδρόω, then SHIP with one MEDIUM and three LOWs, all pre-existing garbage rows that move rather than new defects, recorded in HANDOFF-LSJ.md §5. Grok's suggested fix for ἱδρόω (gate the >22 path on the vocabulary) was measured and not taken: 228 of that path's 386 leads end in a non-vocabulary clause.
- **Live-verified:** `/` `/EN/book/1/` `/lemma/haireo/` (opens `impf.`) `/lemma/boetheo/` (opens `Med., fut.`) `/lemma/amelei/` `/data/lsj-heads.json` `/data/Meta/quotations.json` `/data/reports/quality_EN.json` and the new `global.jhbSq3zm.css` / `Reader.DZMUvdM2.js` all 200, 70 s after the push; `/bonitz/` and the old `global.CzLKCRk8.css` 404. ἱδρόω itself has no lemma page (it does not occur in Aristotle); the desktop app renders it.

## Previous deploy — 2026-08-30 (the word popup moves to grammata; two forms-block repairs)

- **gh-pages:** `cf1ad322` → `b2f3f9df`
- **Source:** `origin/main` `cd86d7f34` (PRs #104, #105)
- **What shipped:**
  - **The word popup's dictionary is served by grammata, not rendered here (#105).** `WordPopup` fetches the entry from `https://grammata.pages.dev/t8/lookup.js` **by LSJ key**, so one grammata deploy updates every reader site. The key matters: passing the surface form made the widget re-analyse from scratch and discard this reader's own disambiguation — εἰσὶ returned ἵημι, εἰμί and εἶμι with ἵημι first, so the entry under a card reading "εἰμί" was a different verb. grammata added the `key` option at our request; their pack key space is Perseus betacode, identical to ours, so `a.lsj[0]` passes through verbatim. The packaged desktop app is offline-first and keeps rendering bundled shards through `renderLsjEntry`; the split is the `__TAURI_INTERNALS__` check `runtime.ts` already uses.
  - **One card per dictionary entry, not per morphological analysis (#105).** A word could stack seventeen cards whose headword, gloss and corpus link were identical. Cards are keyed on the ENTRY, so an analysis naming several entries joins each of their cards and no card names more than one. **15,041 cards → 9,847**; νοῦν 17 → 4, δεῖ 9 → 3, ὅμοιος 6 → 1, ἡδέα 5 → 1. Parses sit in a two-column grid, label left, as the LSJ forms block sets them. **Dialects print only where a form has NO Attic reading** — Aristotle is Attic, so `(attic epic ionic)` says nothing while `(doric)` says the reading is unavailable in his dialect; the cut is on Attic's presence, not on how many dialects are named, or `(attic)` alone would flag and `(epic ionic)` would stay silent. 2,007 of 15,041 flag. **Homographs carry LSJ's own letter**, read from the entry text — never derived from the key's trailing digit, which disagrees on `ka/r2` and `li^to/s2` and does not exist for 32% of numbered keys. The entry opens under the card tapped, so a reader who wanted only the parse fetches no dictionary at all.
  - **The website stops downloading LSJ letter shards (#105).** `lookupWord` fetched a whole shard per lookup and, once grammata served the entry text, used it for exactly two things — the Unicode headword and the homograph letter — discarding every sense and citation unread. Three word clicks pulled **9.1 MB**; `e.json` alone is 6.7 MB (1,144 KB gzipped). `lemmata.json` could not serve this: it is the lemma-PAGE manifest and holds 6,214 of the 14,047 keys, missing the commonest words in the corpus (ὁ, καί, δέ, γάρ, μέν). New `app/scripts/build-lsj-heads.mjs` emits **`data/lsj-heads.json`** — every key an analysis names, all 14,047, 558 KB raw / **139 KB gzipped**, fetched once. `lookupWord` takes `{ withLsj }`, default `true`, so only the website changed. Measured after: **zero shard fetches**.
  - **Two forms-block repairs, both visible on lemma pages (#104 and the earlier merge).** The label-then-form line break that stranded `fut.`, `aor.` and `Ep.` at the ends of the lines above (John reported it from λέγεται); and **quantity marks opening the forms table on the lemma** — `formAt` took a headword's `[ᾰπ]` for the first form, so ἀλήθεια, ἀπατάω and 71 others labelled themselves with their own quantity. Audited over all 14,047 entries: bracket-outside 62 → 3, bracket-inside 11 → 0, 0 unbalanced tags, and non-whitespace characters **761,764 → 761,822** — the count RISES because `plainLabel` strips `:;—` off both ends and every entry dragged into a label had lost its sense separator. The 3 survivors are `lsj-cit` spans left deliberately: κάτειμι is correct as it stands, since `[κάτε]ιτι` is an epigraphic restoration inside a real form.
  - **The Greek face in served entries is the reader's own.** grammata added `--grammata-greek` at our request; entries render in Cardo throughout, with Athena Lyceum behind it per glyph so an unshapeable mark falls back rather than showing tofu. Their fix also wrapped every Greek run in `lang="grc"` — 66 runs on δέω where there were none — so **screen readers now switch to Greek pronunciation inside dictionary entries**. That is the more valuable half for this reader.
- **Build:** app-only `PUBLIC_SHOW_PRIVATE=0 npm run build` (Node 22.23.1 via nvm — the machine default is v24, which `app/` engines reject; `bonitz.astro` moved aside and restored). 6,609 pages. No corpus rebuild: no pipeline stage changed, and the one new data file is emitted by the app build itself.
- **Gates:** link integrity **0 broken** (6,612 pages / 570,808 links / 449,187 anchors). Leak-check at baseline, read in context: Ackrill 0, Tredennick 0, Irwin 0, Rackham 2 = the `EN/manifest.json` attribution field (`H. Rackham (Loeb, 1926)`) and two of Ostwald's own footnotes citing him as an EDITOR of the Greek. Positive control on the leak grep: "Aristotle" in 1,626 files, so it was genuinely running. Tests: shared 253, app 5, desktop 434 (+21 skipped).
- **Deploy diff:** 7,270 files — 7,261 M, 10 A, 9 D. The 9 deletions are all `_astro` bundle rehashes, paired one-for-one with 9 of the additions; the 10th addition is `data/lsj-heads.json`. Dangling references to all 9 removed hashes: **0**, with a positive control (new `Reader.ETiPKPRU.js` found in 117 pages, new `global.CzLKCRk8.css` in all 6,609).
- **⚠️ A SECOND restore-before-commit case, not previously documented.** `data/Meta/quotations.json` is live but absent from this machine's `build/dist` — it was generated in the quirky-sanderson worktree on 2026-08-22 and never landed in the main checkout, so `rsync --delete` staged it for deletion and this deploy would have **silently removed a live feature**. Restored with `git checkout HEAD --` alongside the 76 `data/reports` files. Caught by reading the deletions by category rather than by count. A stray `data/.DS_Store` was also stripped before committing.
- **Reviewed cross-family, two rounds** (implementation was Claude, so neither round was Claude-only): **Grok 4.5** on the branch — verdict DO NOT SHIP on a HIGH, the grouping feature mislabelling its own headline example (νοῦν's unresolved νέω fans a "swim" gloss onto νέω (B) "spin" and νέω (C) "heap", so the card lied about the definition it was about to open), plus two MEDIUMs: `fetchLsjHeads` resolved a failed response to `{}` and cached it, and the manifest builder printed its hole and exited 0. **Grok 4.6** on the fixes — verdict SHIP with one MEDIUM, a hole opened while closing the HIGH: marking a card exact on an EMPTY gloss froze it blank on 92 tokens (οἰκοδόμου has two analyses of `oi)kodo/mos`, the first glossed `""`). Its suggested fix contradicted its own δύσει finding and was not taken verbatim; the rule now distinguishes where a gloss came from. Order-independence proved by simulation over all **122,540 tokens**, forward and reversed: 0 differences.
- **⚠️ Component `<style>` blocks do not reach this site.** Every rule for the new cards was written in `WordPopup.svelte`'s `<style>` block, worked in `astro dev`, and would have shipped nothing — reader pages load `global.css` and nothing else. Verified against `app/dist/_astro` before moving them. It also fixed a defect older than the branch: `.lemma-link`'s base styling had never reached production, only the margin tweak in `global.css` above it. **Confirmed in the shipped stylesheet:** `.card-face`, `.card-open-hint`, `.parse-rows`, `.lemma-hom`, `.grammata-mount`, `.lemma-link` and `.lsj-form` all present.
- **Live-verified:** `/` `/EN/book/1/` `/lemma/logos/` `/data/lsj-heads.json` `/data/Meta/quotations.json` `/data/reports/quality_EN.json` and the new `global.CzLKCRk8.css` all 200; `/bonitz/` and the old `global.XHxyXjGu.css` 404. Live `/lemma/aletheia/` opens its forms table at `Dor. ἀλάθεια`, not at the headword's own quantity mark.

## Previous deploy — 2026-08-22 (full corpus rebuild: Meta Z.17 restored, both text strips, quotation citations)

- **gh-pages:** `101aba86` → `cf1ad322`
- **Source:** `origin/main` `6c2853756` (PRs #94–#97 merged since the last deploy; the corpus also picks up #88–#93's data, which the 2026-08-19 app-only deploy could not ship)
- **What shipped:**
  - **Meta 7.17's English is whole again (#97).** classics.mit.edu serves `metaphysics.7.vii.html` cut off mid-sentence at 101,481 bytes — the vendored source matched the live page byte for byte, so every prior deploy ended Z.17 at "…the syllable, no l". The missing tail (~1,450 chars, through "e.g. a and b are the elements of the syllable.") is spliced verbatim from the archive's own full dump (`metaphysics.mb.txt`), marked with a provenance comment in the source file. Chapters 1–16 parse byte-identical; 7:17's gloss anchors all sit in the unchanged prefix, so only `ross_len` moved (3269 → 4723).
  - **The archive's repeat quotation marks stripped from Meta (#95)** — the MIT transcription sets each chapter as an old-convention quotation; every shipped Meta paragraph had opened with a stray `"`. Gloss map migrated in place (7,510 anchors shifted, context-verified).
  - **"Home Search Help" nav furniture stripped (#96)** — every archive-sourced book's LAST chapter (15 works) had ended with leaked footer nav; `_NAV_WEAK` now tolerates the footer's whitespace-only lines. 13 Meta book-final `ross_len` −16 each; cross-family Grok review, no findings.
  - **Reader wiring for word distinctiveness + quotation citations (#94)** — new `data/<work>/quotations.json` layer (Meta pilot), distinctiveness data on lemma pages. This and #88–#93's attestation/DK/curation data are why lemmata (6,216 files), ngrams (366), lemma-map, and the 24 LSJ shards all changed: the live corpus data predated 2026-08-18's build.
- **Build:** full `npm run build:public` in the quirky-sanderson worktree (Node 22.23.1 via nvm — the machine default is now v24, which `app/` engines reject; `build/export` rsynced from the main checkout first, `bonitz.astro` moved aside and restored). All works PASS every stage gate; preflight ok; shared LSJ ok; 6,609 pages.
- **Gates:** link integrity **0 broken** (6,612 pages / 584,215 links / 462,594 anchors). Leak-check at baseline, read in context: Ackrill 0, Tredennick 0, Irwin 0, Rackham = EN `manifest.json` attribution + Ostwald's two editor-citations. Quality reports regenerated by the full build (88 files) — the app-only `data/reports` deletion TRAP does not apply to a full rebuild.
- **Deploy diff:** 13,453 files (9 A / 13,434 M / 8 D / 2 R), read by category: 8 bundle rehash pairs + 2 renames (#94's reader code) propagated to all 6,609 pages; Meta 18 + 1 new `quotations.json`; the 15 nav-strip works' books; corpus-wide lemmata/ngrams/lsj from #88–#94's data; remaining per-work `search/*` diffs are the known zero-content EOF-newline serializer artifact (word-level empty, checked on Poet). Dangling references to all 10 removed hashes: **0**, with a positive control (new Reader hash found in 117 pages, new Search hash in `search/index.html`).
- **Live-verified:** `/` `/EN/book/1/` `/Meta/book/7/` `/search/` `/lemma/logos/` `/data/Meta/quotations.json` and the new Reader bundle all 200; `/bonitz/`, the old Reader bundle, and the old `global.css` all 404. Live `data/Meta/book-07.json` carries the full Z.17 ending and no truncation remnant; live `book-08.json` has 0 "Home Search" hits.

## Previous deploy — 2026-08-19 (the LSJ sense hierarchy, and one quotation per line)

- **gh-pages:** `f1e0c735` → `101aba86`
- **Source:** `origin/main` `3a561b34f` (PR #92 restored the sense wrappers; PR #93 made the hierarchy correct for every entry and was reviewed across three cross-family rounds before shipping)
- **What shipped:**
  - **The hierarchy, per entry (#93).** #92 got the sense wrappers past the sanitizer, but both the styling and the jump list read the ABSOLUTE `data-level`, and an entry need not start at level 1. **759 of 14,047 entries have no level-1 sense** — λόγος opens at level 2, so its I/II/III were set as sub-senses — and **1,836 skip a rank outright** (1,621 run 1 → 3), which subtraction alone left a step too deep. `renderLsjEntry` now stamps **`data-depth`**: the ranks an entry actually uses, compressed onto 1..n, stamped AFTER sanitizing like the outline ids so nothing new is allowlisted. `data-level` stays in the markup, which is why the Workbench's own `[data-level="1"]` rule and the pre-existing tests kept working untouched.
  - **One quotation per line.** A sense carries dozens of quotations and they ran as one block. The break is inserted BEFORE the citation so LSJ's own semicolon stays at the end of the line it closes, and it is a rendered break, never punctuation — nothing is added to the dictionary's text. Suppressed where a citation opens a sense, which had stranded the number alone on its line (192 senses) or left a blank first line (2).
  - **A jump list that cannot lie.** It indexes the shallowest depth that is a real division (two numbered sections sharing one parent), must COVER the entry rather than one branch of it, and is refused outright if its numbers repeat. **92 → 1,628 entries.** Repeated-number lists 479 → 0; lists omitting a section above them 12 → 0; blank rows 11 → 0.
  - **Two hard rules had been broken by #92 and are fixed:** sense numbers had been cut from 13.6px to 12.0px and inherit the entry size again (this reader is vision impaired); level-4/5 numbers measured **4.40:1** on the dark popup ground — under the 4.5:1 floor, on the 23 such senses λόγος shows there — and now take `--text-mid` at **7.06:1**. Nothing in the jump list is smaller than the entry it indexes. On a phone in landscape the list was **372px of a 430px screen**; capped and scrolling inside itself at 164px, type untouched, desktop measured identical.
- **Build:** app-only `PUBLIC_SHOW_PRIVATE=0 npm run build` (Node 22, `bonitz.astro` moved aside). No corpus rebuild — no pipeline stage changed and no data file changed. 6,609 pages.
- **Gates:** link integrity **0 broken** (6,612 pages / 570,809 links / 449,188 anchors, the new same-page fragment links included). Leak-check at baseline and read in context, not counted: Ackrill 0, Tredennick 0, Irwin 0, Rackham 3 = one `EN/manifest.json` attribution field plus two of Ostwald's own footnotes citing him as an EDITOR of the Greek. Tests: shared 227, app 5, desktop 324.
- **Deploy diff:** 7,111 files. 7 bundle rehashes paired with the 7 removals, 1 rename, 7,096 pages. Dangling references to the removed hashes: **0** (checked with a positive control — a bare `grep --include` under zsh fails to glob and reports a clean 0 without ever running).
- **⚠️ TRAP, caught in the diff — an app-only build DELETES `data/reports`.** The 82 quality reports shipped on 2026-08-18 are pipeline output, are NOT tracked in git, and only 12 survive in `app/public/data` on this machine. A plain `rsync --delete` therefore staged **76 live files for deletion**. Restored with `git checkout HEAD -- data/reports` in the gh-pages clone before committing, so the reports are byte-unchanged. **Any future app-only deploy must do the same** until the reports are either tracked or regenerated by the app build.
- **Reviewed across model families, three rounds** (implementation was Claude, so no round was Claude-only): **Sol** on the sanitizer allowlist — SAFE WITH NITS, all four findings unreachable, and its top one disproved empirically by scanning all 24 shards (0 unbalanced divs in 14,047 entries). **Grok** on the renderer — found the λόγος defect and BOTH accessibility breaches. **Sol** again on the corrections — found ἄγω silently dropping a main section, εὔσημος mislabelling one branch as the entry's main senses, and Greek capitals (Α) rejected as sense numbers. Every finding fixed or recorded with its reason.
- **Live-verified:** `/` `/EN/book/1/` `/PA/book/4/` `/search/` `/lemma/logos/` `/lemma/ampelos/` `/data/lsj/l.json` all 200; `/bonitz/` and the old `global.BYSQEDPF.css` 404; both assets the live page references 200. Live `/lemma/logos/` carries **64 sense divs, all 64 stamped, depths 10/31/23**, and a ten-row list headed "10 main senses". The shipped stylesheet carries `.lsj-cit:before{content:"\a"}` and the first-child suppression (the minifier writes ONE colon — grepping for `::before` finds nothing and looks like a failure). The preserved `data/reports/quality_EN.json` and `quality_Meta.json` both 200. Screenshotted on the live site: λόγος reads I. at the margin, 1. indented under it, b. indented again, each quotation on its own line.

## Previous deploy — 2026-08-18 (LSJ citation links + 18 restored Greek lines + armed quality gate)

- **gh-pages:** `5955ce62` → `f1e0c735`
- **Source:** `origin/main` `e50527bb9` (PRs #80–#86 merged today: specs, LSJ citations, quality gate, hyphen-range fix, bracketed-word rendering, gate armed, repeated-line token pairing; #68 workbench-only rode along deploy-neutral)
- **What shipped:**
  - **Live LSJ citations (#81)** — every fully-resolvable `Arist.` citation in an LSJ entry links into the reader. Shard HTML carries base-less hrefs; WordPopup and LemmaPage prefix `BASE_URL` at render. LSJ-side work-number table (039→SE, 018→Juv, 001 split APr/APo by column, 047→MXG), all 39 keys verified against the Diogenes LSJ. `.lsj-bibl` links get the reader's nearest-line contract in check-links (LSJ's edition lineation differs on ~48 of ~21k; the reader snaps to the nearest line in the column). Unresolvable citations stay inert spans.
  - **18 restored lines of Greek (#83)** — the exports tag a physical line straddling two Bekker numbers as `n="13-14"`; `_line_no()` filed those as headings and dropped them (PA ×10, Cael ×4, DM ×4, masked by `expected_line_gaps`), plus one collateral damaged line (DM 401a3). Among the restored: **both Empedocles quotations in De Caelo** — two lemmata new to the corpus (κόρση, ἄξων) exist for the first time. Phys 226b26 now one true Bekker line (comma-overlap merge, declared).
  - **Breathing-position quality gate, armed (#82, #85)** — every token checked at stage3; crasis and rho-breathing classified; manifest allowlist; `HARD_GATE = True`. Baseline: 848k tokens, 8 flagged, the 1 genuine hit (PA 689a12 ὑποὑγρὰ) root-caused to #83's dropped lines and fixed. Reports ship work-qualified (`data/reports/quality_<work>.json`, 82 files).
  - **Repeated-line token pairing (#86)** — 8 Greek lines carried another line's token list (stage7 keyed tokens by `(n, sub)`, colliding on repeated unlettered numbers, DA 430b.20 clearest); paired positionally now, click targets restored. **Bracketed-word rendering (#84)** — OCT sigla inside a token print once.
- **Build:** full `npm run build:public` (Node 22, `bonitz.astro` moved aside). All 41 works `overall: PASS`, **41/41 `stage3-quality: ok` under the armed gate**. Gates: preflight ok; shared LSJ ok; link integrity **0 broken** (6,612 pages / 584,215 links / 457,979 anchors — the new LSJ shard pass included).
- **Deploy diff:** 5,274 files (92 A / 5,176 M / 6 D), read by category. Adds: 82 quality reports, 6 bundle rehashes (paired with the 6 deletes: Reader/CommandPalette/Phrases/Search js + phrases/search css), 2 new lemma pages + data (κόρση, ἄξων — from the restored lines). Modified data: 24 LSJ shards (citation links), PA/Cael/DM ×11 each + Phys ×7 (restored lines, 226b merge), DA/APr (#86 token pairing — verified token-level), 248 ngrams + 108 lemmata + lemma-map/picker (restored words), EN/VV/Vent search files = **pure EOF-newline diffs, word-level empty** (serializer difference vs the 2026-08-13 build). Dangling references to removed hashes: **0**.
- **Leak-check:** at baseline — Ackrill 0, Tredennick 0, Rackham = EN attribution + Ostwald's two editor-citations, inspected in context.
- **Tests:** pipeline 163, shared 178, app 5 (all green through the day's five cross-model-reviewed PRs).
- **Live-verified (functional):** `/` `/EN/book/1/` `/PA/book/4/` `/Cael/book/2/` `/lemma/korse/` `/lemma/axon/` `/search/` all 200; `/bonitz/` and old `Reader.CGZQQ5l4.js` 404. Restored text live: ὑποκείσθω in `PA/book-04.json`, ἀναύχενες (Empedocles) in `Cael/book-03.json`. LSJ links live: shard `a.json` carries base-less `<a class="lsj-bibl">`; `/lemma/genos/` renders `href="/aristotle-reader/Pol/book/3?loc=1285a:16"`. **In-browser on live EN I.1: clicking αἴτιόν opens the popup with 2 citation anchors, first `/aristotle-reader/APr/book/1?loc=41b:9`; unresolvable citations remain spans (Πᾶσα: 199 spans, 0 anchors — correct).**

## Previous deploy — 2026-08-13 (Ostwald apparatus + pared-down phone-landscape reader)

- **gh-pages:** `4de53972` → `5955ce62`
- **Source:** `origin/main` `6c11c5313` (PRs #75, #76, #77 merged this session; the held #70–#74 rode along)
- **The hold is released.** Live had predated PRs #70–#74 since 2026-08-12 at John's explicit word. This deploy ships them.
- **What shipped:**
  - **Ostwald's apparatus as the 1962 edition prints it (#70–#74, held since 2026-08-12)** — Markdown furniture stripped, emphasis as `<em>`, footnotes renumbered per book (`5.28`), all 116 chapter titles rendered over Ostwald's own column, 13 previously unreachable notes cited, both note diagrams drawn as SVG, three transcription splices repaired, 44 marginal line numbers restored from photographs of John's copy, 35 punctuation-glued line numbers parsed. Book I is 133 real Bekker ticks of 133; Ostwald overall 1,297 real of 1,327.
  - **Pared-down phone-landscape reader (#76)** — every phone rule in `global.css` is keyed on `max-width: 680px`, so a phone held sideways (an iPhone Pro Max in landscape is 932×430) missed all of them and got the full desktop chrome: **221 px of furniture on a 430 px screen, first line of Greek at y=375**. A new `(orientation: landscape) and (max-height: 500px)` block collapses the header to one 55 px row and drops the nav panel and control strip, re-homing what they carried in the Contents drawer and the Settings sidebar. Type size deliberately NOT cut — the reader this was built for is vision impaired. Desktop measures identical before and after, live-verified.
  - **#75** — commentary-layer plan and UX survey, Hicks 1907 scan vendored with provenance, workbench source import. Deploy-neutral (nothing under `app/`, `shared/`, `build/`, `pipeline/`).
- **⚠️ Bug caught in the deploy diff, fixed before shipping (#77):** the rebuild emitted `data/APo/third-titles.json` holding **Ostwald's Ethics titles** — "The good as the aim of action" over the Posterior Analytics. `build/stage1` is scratch shared by every work and `build-public.mjs` does not clean it, so the last work's `third_titles.json` is still on disk for the next. stage7's existing guard asked *whether* a work declares a third translation; APo declares one of its own (Owen), so it passed and copied the stale file. The guard caught the Isagoge (no third at all) and missed this. The file is keyed by translator, so that is the gate now. 5 tests written failing first; pipeline suite 131 passed. **Verified live: `/data/APo/third-titles.json` 404, and `/APo/book/1/` carries 0 occurrences of the Ostwald title.**
- **⚠️ bonitz gotcha, corrected:** deleting `app/dist/bonitz/` after the build removes the page but leaves `_astro/bonitz.*.css`, which no previous deploy had ever shipped. Rebuilt with `bonitz.astro` moved aside instead (the recipe at the top of this file). Do it that way.
- **Build:** full `npm run build:public` (Node 22) — the pipeline and the Ostwald/Owen/Wallace sources had changed since the last deploy and `build/dist` is not tracked, so an app-only build would have served the new reader code over stale Ethics data. All 46 works rebuilt, every one `overall: PASS`. Gates: **preflight ok**; **shared LSJ ok** (14,045 entries / 24 shards / 63,238 keys / 41 works); link integrity **0 broken** (6,610 pages / 555,051 links / 428,859 anchors).
- **Deploy diff:** 6,633 files — 2 bundle changes (`Reader.B4vnZepr → CGZQQ5l4` for the Ostwald apparatus, `global.PbNm8Zdq → BYSQEDPF` for the landscape block) propagated to every page; 23 data files (EN books 1–10 + footnotes, Isa book/footnotes/search-meta, Poet, Rhet book-02, 6 pipeline reports); 1 new `data/EN/third-titles.json`. Dangling references to the two removed hashes: **0**.
- **Leak-check:** at baseline — Ackrill 0, Tredennick 0, Irwin 0, Rackham = `EN/manifest.json` attribution + two of Ostwald's own footnotes citing him as an *editor of the Greek*. Inspected in context, not just counted.
- **Tests:** pipeline 131 passed (5 new), app 4/4, workbench 1,760 passed / 36 skipped.
- **Live-verified (functional):** `/` `/EN/book/1/` `/APo/book/1/` `/Cat/book/1/` `/Isa/book/1/` `/search/` `/data/EN/third-titles.json` all 200; `/bonitz/`, `/data/APo/third-titles.json`, and the old `global.PbNm8Zdq.css` all 404. Live `EN/third-titles.json` has 10 books keyed `ostwald`, I.1 = "The good as the aim of action"; live `EN/footnotes.json` keys are per-book (`1.1`…) and `5.28` resolves. At 932×430 on the live site: header **55 px**, nav panel and control strip `none`, Help hidden, Ostwald's chapter title rendering over his column. At 1280×800: header 135 px, nav panel and control strip `flex`, Help visible, drawer's top actions hidden — desktop untouched.

## Previous deploy — 2026-08-11 (⌘K jumps to a Bekker citation from anywhere)

- **gh-pages:** `9222625e` → `4de53972`
- **Source:** `origin/main` `79a170ad0` (pushed direct to main, no PR)
- **What shipped:** the ⌘K palette only offered a citation jump when a work was already open **and** that work owned the column, so `1103a14` from the home page — or from any other work — fell through to corpus search. `parseCitation` also demanded 3–4 digits, rejecting every Organon citation (`8b20`, `16a3`). A new build step (`app/scripts/build-bekker-index.mjs`, wired into `app`'s `build`) aggregates every work's `columns.json` into **`data/bekker.json`** (2,537 columns / 41 works / 63 KB), fetched on the first keystroke that looks like a citation. `citationTargets()` picks the book whose line range holds the citation, snaps to the nearer range in a gap, puts the work being read first on a tie, and drops works paginated by another editor — the Isagoge's Busse pages collide with the Categories' columns and mean something else. The corpus-search item is dropped once a citation resolves.
- **Rode along (John cleared it):** Bekker **tick re-anchoring** in the English column, 32 data files — interpolated ticks (`real: false`) becoming real anchors, offsets nudged. De Anima re-anchored on every segment (from `sources/da-wallace/anchors.yaml`, committed after the deploy); single-tick fixes in Phys, HA, Pol, APo, APr, Cat, GC, Mete, SE. **No translation prose changed.**
- **Build:** app-only `PUBLIC_SHOW_PRIVATE=0 npm run build` (Node 22, `bonitz.astro` moved aside → no `app/dist/bonitz`). Corpus gates run standalone: **preflight ok**. Link integrity **0 broken** (6,610 pages / 555,051 links / 428,859 anchors).
- **Deploy diff:** 6,658 files — 9 bundle rehashes (`CommandPalette`, `Reader`, `Search`, `data`, `works`, `BekkerJump`, `Phrases`, `WorkSwitcher`, `global.css`) propagated to 6,606 pages; 39 data files (1 new `bekker.json`, 32 tick re-anchorings, 6 pipeline reports). Dangling references to the 9 removed hashes: **0**.
- **Leak-check:** at baseline — Ackrill 0, Tredennick 0, Rackham = `EN/manifest.json` attribution + Ostwald's own footnotes in `EN/footnotes.json`.
- **Tests:** shared 173/173 (6 new palette tests, written failing first), app 2/2.
- **Live-verified (functional):** `/` `/EN/book/2/` `/Cat/book/1/` `/search/` `/data/bekker.json` 200, `/bonitz/` 404. On the live home page ⌘K + `1103a14` → one result "Nicomachean Ethics · Book 2"; opening it lands on `/EN/book/2/?loc=1103a:14` with `L1103a-14` carrying `.target` (Διττῆς δὴ τῆς ἀρετῆς…). From the reader, `100b18` → **Topics I first, Posterior Analytics II second** — the shared column split by line.
- **⚠️ Note for the next deploy:** the reader's `?loc=` jump uses `scrollIntoView({behavior:'smooth'})`, which is a no-op in the in-app browser pane (an instant `scrollIntoView` on the same element scrolls fine, and the target line does get `.target`). Pre-existing on the path search results already used — unverified in a real browser.

## Previous deploy — 2026-07-29 (c · footnote click closes word panel)

- **gh-pages:** `a0c67b95` → `9222625e`
- **Source:** `origin/main` PR #60 merge — John's ruling on the stopPropagation interplay flagged in the b-deploy: **a footnote click closes the word panel.**
- **What shipped:** the outside-click close listener moved to the **capture phase**. Reader's footnote-marker / Bekker-info / print-menu handlers `stopPropagation()`, so the bubble listener never saw those clicks and the word panel stayed open behind the popup they raised. Capture sees every outside click first; the `.word-sidebar`/`.tok` exemptions are unchanged (swap and in-panel clicks unaffected).
- **Reviews:** Codex re-raised the focus-restore concern; refuted for this exact path — the footnote popup takes focus on open and holds it through the word panel's teardown (pointer-opened panels capture `body` as `previousFocus`; tokens aren't keyboard-focusable).
- **Build/gates:** app-only `PUBLIC_SHOW_PRIVATE=0` build (Node 22, bonitz aside, `/bonitz/` 404); link integrity **0 broken** (6,610 pages); leak baseline unchanged. Deploy diff: 118 files (one `Reader` rehash `CuX9yajB → C48ZWL93` + 117 pages), **0 data files**, 0 dangling refs.
- **Tests:** 167/167 (new: outside click with stopped propagation still closes).
- **Live-verified:** footnote-marker click closes the word panel and opens the footnote; swap / in-panel / empty-space behaviors unregressed.
- **⚠️ Cross-repo:** plato-reader and classical-philosophy-reader still close on the bubble phase — the ruling should be applied there too.

## Previous deploy — 2026-07-29 (b · word popup closes on click, honest non-modal)

- **gh-pages:** `3333a919` → `a0c67b95`
- **Source:** `origin/main` PR #59 merge (backport of classical-philosophy-reader `1c7a538`, Sol/GPT-5.6 adversarial-review fixes)
- **What shipped:** two fixes to the morning's close path. (1) Close on window **click**, not pointerdown — a touch pan, text-selection drag, or right-click no longer dismisses the panel mid-gesture or fights the Reader's ~360ms open scroll pin; same tap-not-pan semantics the old backdrop had. (2) Dropped `aria-modal="true"` and the Tab focus trap — the panel is genuinely non-modal (word clicks swap it, outside clicks land on targets), so claiming modality misinformed assistive tech. Escape-close, mount focus, and both `preventScroll` restores stay.
- **Reviews:** Codex cross-review raised two P2s, both verified empirically. Focus-steal: **refuted** — opening always goes through a click on a non-focusable token, which blurs any control first, so `previousFocus` is `body` and the restore is a no-op (probed with a control focused pre-open; the closing control kept focus at +150ms and +900ms). stopPropagation interplay: **real but pre-existing in the reviewed reference** — a footnote-marker click opens the footnote without closing the word panel; spun off as a UX decision (task chip), applies to all three reader repos.
- **Build:** app-only `PUBLIC_SHOW_PRIVATE=0 npm run build` (Node 22, `bonitz.astro` moved aside). Link integrity **0 broken** (6,610 pages / 555,051 links / 428,859 anchors). Leak-check at baseline (Ackrill 0, Tredennick 0, Rackham = EN attribution + Ostwald footnotes).
- **Deploy diff:** 119 files, **0 data files** — one bundle rehash (`Reader.BmRS7_R7 → Reader.CuX9yajB`; no CSS change) touching only the 117 pages that load Reader. Dangling references to the removed hash: 0.
- **Tests:** shared suite 166/166 (close matrix on real `MouseEvent('click')`; new test pins bare pointerdown / right-button mousedown do NOT close).
- **Live-verified (functional, touch context):** `/EN/book/1/` — swap in place Πᾶσα → πᾶσα; genuine touch pan (CDP scroll gesture) leaves the panel open while the page scrolls; right-click outside leaves it open; plain click on empty space closes; `aria-modal` absent from the DOM.

## Previous deploy — 2026-07-29 (a · word popup closes via outside pointerdown)

- **gh-pages:** `99f0b57f` → `3333a919`
- **Source:** `origin/main` `3971e93ec` (PR #58 merge)
- **What shipped:** port of the plato-reader WordPopup fix (2026-07-29). The transparent full-page `.popup-backdrop` swallowed clicks on other Greek words (close-then-reopen, two page snaps) — deleted, replaced by a window `pointerdown` handler that ignores targets inside `.word-sidebar` or `.tok`, so clicking a second word swaps the analysis in place. Focus restore on open and close passes `preventScroll`, so closing no longer snaps the page. The reactive `lookupWord` + request-id guard was already present here (2026-07-13 deploy); unchanged. Regression tests ported (`shared/__tests__/word-popup.test.ts`, shared suite 165/165).
- **Reviews:** Codex standard review clean (svelte-check 0 errors). Codex adversarial review flagged one medium ("teardown steals focus from an outside control the user clicked") — **refuted empirically**: Svelte runs `onDestroy` synchronously at pointerdown, before native mousedown focus lands on the clicked control, so the control keeps focus (verified headless: ☰ Contents button retains focus through teardown). Same code order as plato-reader.
- **Build:** app-only `PUBLIC_SHOW_PRIVATE=0 npm run build` (Node 22, `bonitz.astro` moved aside) — no corpus data changed. Link integrity **0 broken** (6,610 pages / 555,051 links / 428,859 anchors).
- **Deploy diff:** 6,611 files, **0 data files changed** — 2 bundle rehashes (`Reader` = popup, `global.css` = backdrop CSS removal) propagated to every page. Dangling references to the two removed hashes: 0.
- **bonitz:** `bonitz.astro` moved aside during the build → no `app/dist/bonitz`; `/bonitz/` 404 confirmed live.
- **Leak-check:** clean, same baseline — Ackrill 0, Tredennick 0, Rackham only `EN/manifest.json` attribution + Ostwald footnotes (`EN/footnotes.json`).
- **Live-verified (functional):** `/` · `/EN/book/1/` · `/Cat/book/1/` · `/search/` all 200; `/bonitz/` and both removed bundles 404; new `Reader.BmRS7_R7.js` + `global.C0E-2nPH.css` 200. On the live page: no `.popup-backdrop` in the DOM; clicking Πᾶσα opens the panel, clicking πᾶσα directly swaps it in place (one sidebar throughout); clicking empty margin closes it with zero scroll delta. Pre-deploy dev-server check also confirmed the clicked word holds its viewport position to within 0.02px across close when scrolled mid-text.

## Previous deploy — 2026-07-28 (phrase index takes the inflected phrase + sort/work controls)

- **gh-pages:** `de0cfb2f` → `99f0b57f`
- **Source:** `origin/main` `35c3ed89a` (PR #57 merge)
- **What shipped:**
  - **The dictionary-form phrase index now takes the phrase as it stands on the page.** It is keyed on headwords, so `to ti hn einai` matched nothing typed literally — τό is not a headword, ὁ is — and the commonest formula in the Metaphysics returned zero rows while occurring 127 times. Each typed word now resolves through `/data/lemma-map` and every reading is matched: 47 rows, with a line under the box naming what it read. Rules: a single character never widens (the letter-browse buttons type into the same box, and `h` is the surface of ἡ → ὁ); a mapped word uses its headwords alone (a dictionary form is always among its own headwords, and reading τό literally fetched a 3.3 MB shard with nothing in it); an unmapped word falls back to itself, which is the fragment still being typed.
  - **A query resolves to a plan of (shard letter, prefixes) pairs**, because the readings of one phrase do not share a shard — `hn einai` reads E, H and O and merges 686 rows. Worst case across all 45,942 mapped surface forms is 4 shards; 96% of words need 1.
  - **A row's occurrences now come from the row's own key**, not the typed letter, which had been silently reaching into the wrong shard for any widened row.
  - **Sort moved above the results it orders** (out of the filter panel), and the **work filter is a checkbox list** — picking two works out of 41 in a `<select multiple>` needs a modifier key nobody is told about, and one stray click discarded the whole selection. Stream radio relabelled "Word in any of its forms".
- **Build:** app-only `PUBLIC_SHOW_PRIVATE=0 npm run build` (Node 22, `bonitz.astro` moved aside) — **not** `build:public`, no corpus data changed. Link integrity **0 broken** (6,610 pages / 555,051 links / 428,859 anchors).
- **Deploy diff:** 171 files, **0 data files changed** — 6 bundle changes (`Phrases`, `phrases.css`, `search`, `Search`, `Reader`, `CommandPalette`; the shared chunks rehash because `search.ts` gained two exports) propagated to 162 pages. Checked for dangling references to all six removed bundle hashes: 0.
- **bonitz:** `bonitz.astro` moved aside during the build → no `app/dist/bonitz` to remove; source restored after; `/bonitz/` 404 confirmed live.
- **Leak-check:** clean, same baseline as prior deploys. Ackrill 0, Tredennick 0, Irwin 0. Rackham = `EN/manifest.json` attribution ("H. Rackham (Loeb, 1926)", US public domain) + two of Ostwald's own footnotes citing him as an *editor of the Greek*. "Barnes" hits are Joshua Barnes (d. 1712) in LSJ's own apparatus (`cj. Barnes`) in `lsj/{q,n}.json`, both byte-identical to what was already live — not Jonathan Barnes.
- **LSJ gloss-repair hold resolved:** the 1,678 extended glosses were already live. `EN/analyses.json` and `lsj/p.json` compare byte-identical local vs live (0 differing keys), so they shipped with the 2026-07-27 corpus rebuild. Nothing held rode along with this deploy.
- **Live-verified (functional, not just status codes):** `/` · `/search/` · `/advanced/` · `/phrases/` · `/game/` · `/Cat/book/1/` · `/EN/book/1/` · `/Meta/book/7/` · `/lemma/genos/` all 200; `/bonitz/` and the two removed bundles 404. On the live page: `to ti hn einai` in dictionary-form mode → 47 rows, note reads *Reading these words as ο τις εαν ειμι, ο τις ειμι ειμι, ο τις ημι ειμι*, badge `Lemma · O`; expanding ὁ τίς εἰμί εἰμί fetched `ngrams/lemma/occ/o-4.json` and resolved citations with working links (Isagoge 12a3, Physics 185b9, …); ticking Metaphysics + Categories with **plain clicks** took 47 → 35 and fetched occurrence files for the O shard only; Sort present in the results head and absent from the filter panel; 41 checkboxes, old `#phrase-works` select gone. Surface stream `Surface · T` 19 rows unchanged; English `English · A` 15 rows unchanged; single-letter `h` stays an exact H browse with no widening. No console errors.

## Previous deploy — 2026-07-27 (advanced search + English phrase index + furniture strip + game)

- **gh-pages:** `f3dc1025` → `de0cfb2f`
- **Source:** `origin/main` `203c3c11f` (PR #56 merge) + one follow-up on main removing the game card
- **What shipped:**
  - **Advanced search (PR #56, the held 42-commit body of work)** — grammar is combo-only (a standalone `gen-pl-fem` returning 33,504 hits was the argument against it), a **Single lemma picker** panel over 14.9k lemmas, and **a lemma search now takes the word as it stands on the page** (`logou` previously returned nothing for a word occurring 2,269×). Radios relabelled "Any form of this word" / "Only as I typed it". Phrases page made usable, with an illustrated explainer and corrected guide metrics (848,592 words · 173,884 form n-grams · 390,675 lemma).
  - **English phrase index** — 325k phrases over the public translations, ranked with function words filtered out.
  - **Archive furniture strip (`cf5a872bf`)** — `stage1_ross.py` now removes archive.org page furniture (line-wrapped headers, page breaks, ©-labels) from the English. Two near-misses caught by regression tests and deliberately avoided: truncating at the first marker loses half of De Sensu (the furniture repeats mid-document), and `©[^\n]*` eats 2,845 words of the Mechanica (© labels a geometric point there).
  - **Game (PRs #54/#55)** — self-contained retro game at `/game/`, reachable from the home footer ("Play a game"). No external requests, no `eval`/`fetch`/`innerHTML`, no CDN assets; it loads only its own `styles.css` and `game.js`. **PR #54's home-page card was removed** — #54 and #55 each added the game independently and both landed, so main briefly carried a card *and* a footer link; John chose footer-only, which was #55's stated intent.
- **Build:** corpus data reused from the verified 17:54 local rebuild (`build/dist`); app-only `PUBLIC_SHOW_PRIVATE=0 npm run build` (Node 22, `bonitz.astro` moved aside). Corpus gates run standalone and green: **preflight ok**, **shared LSJ ok** (14,045 entries / 24 shards / 63,238 referenced keys across 41 works). Link integrity **0 broken** (6,610 pages / 555,051 links / 428,859 anchors).
- **Deploy diff:** 8,473 files (577 A / 7,872 M / 17 D / 7 R). Adds are the new `data/ngrams/{english,lemma,form}` shards, `data/lemma-map`, `data/lemma-picker`, and `game/`; the 7,872 modifications are the English furniture strip plus the JS/CSS bundle rehash. Deletions are 15 superseded `_astro` bundles and one lemma (`syzeo`) that no longer occurs — nothing links to it (link check clean).
- **bonitz:** `bonitz.astro` moved aside during the build → no `app/dist/bonitz` to remove; `/bonitz/` 404 confirmed live.
- **Leak-check:** clean. Only `Rackham` hits in data are `EN/manifest.json`'s `english_translation` attribution (Loeb 1926, US public domain) and two of Ostwald's own footnotes citing him as an editor — same state cleared in prior deploys. Ackrill 0, Tredennick 0.
- **Live-verified:** `/` · `/search/` · `/advanced/` · `/phrases/` · `/game/` · `/Cat/book/1/` · `/EN/book/1/` · `/lemma/genos/` all 200; `/bonitz/` and the deleted `/lemma/syzeo/` both 404. Home page has "Play a game" in the footer and **zero** "Summa Contra Mundum" card. Data shards served: `ngrams/english/v.json` (returns real phrase rows), `ngrams/lemma/l.json`, `lemma-picker/a.json`, `lemma-map/l.json`. Inflected-form fix confirmed live: `lemma-map` resolves `logou` → `logos`. Archive furniture absent from `/EN/book/1/`.

## Previous deploy — 2026-07-13 (d · popup reload + AA contrast + partial-search disclosure)

- **gh-pages:** `7bf65538` → `f3dc1025`
- **Source:** `origin/main` `d5f6a12b5` (3 commits, direct to main: `2bfe0bc53`, `fd735df35`, `d5f6a12b5`)
- **What shipped (remaining Codex website-review items 1/4/2):**
  - **Word/footnote popups reload on switch** — the sidebar switches word (and the footnote popup switches marker) in place, but both loaded data once at creation, leaving the previous item's analyses/LSJ/note under the new header. Now load reactively on identity (`token.k` / `work+transId+n`) with a request-id guard against out-of-order responses. (EndnoteSidebar already did this.)
  - **Secondary-text contrast → WCAG AA** — `--text-light` was ~2.8:1 (light) / ~4.0:1 (dark) on the page, below 4.5:1 for the citations/source-lines/hints it styles. Darkened light `#9a948e→#6e685f` (~4.8:1) and lightened dark `#837a6c→#8f8676` (~4.7:1); `--text-mid` unchanged so hierarchy holds. John eyeballed both themes.
  - **Partial-search disclosure** — a single work's failed index load was caught and silently dropped, so a partial search read as exhaustive. `search()` now returns `{ results, failedWorks }`; the page shows a warning banner naming the failed works with a Retry.
- **Build:** app-only `PUBLIC_SHOW_PRIVATE=0 npm run build` (Node 22) — no corpus data changed. Link-integrity **0 broken** (6,607 pages / 541,856 links / 428,659 anchors).
- **Deploy diff:** 6,549 files, **0 data files changed** — CSS/JS bundle rehash (`global.css` = contrast, `Reader` = popups, `search` = banner) propagated to every page's `<link>`/`<script>`.
- **bonitz:** removed `app/dist/bonitz/` before rsync → `/bonitz` 404.
- **Leak-check:** clean — 0 Ackrill/Rackham/Tredennick in data JSON.
- **Live-verified:** home / `/Cat/book/1/` / `/search/` / `/lemma/genos/` all 200; `/bonitz/` 404. Contrast tokens `#6e685f` (light) + `#8f8676` (dark) live in `global.Cczc2-ML.css`; `Search.BMpiBMok.js` carries `failedWorks` + the "Incomplete results" banner; `search.CM7zwWs5.css` has `.search-incomplete`/`.retry-btn`. Popup reactive-reload + partial-search banner/Retry verified functionally in the dev server pre-deploy (switching ὄνομα→λέγεται updates lemma/parse/LSJ together; simulated Cat index failure showed the banner and Retry recovered 419→434 instances).

## Previous deploy — 2026-07-13 (c · website-review fixes + Isagoge lexicon exclusion)

- **gh-pages:** `b3938d7f` → `7bf65538`
- **Source:** `origin/main` `f40a18a20` (5 commits pushed direct to main, no PR: `f5f4169b2`, `bef16ba2b`, `58b326f54`, `671a813d5`, `f40a18a20`)
- **What shipped (from a Codex adversarial website review):**
  - **Search highlight** no longer corrupts its own `<mark>` markup — the old term-by-term pass re-matched tags an earlier term inserted (any 2nd+ term starting with "m" — mind/matter — hit the injected `<mark>`); now a single pass over the raw text. Regression tests added.
  - **Isagoge attributed to Porphyry** (not Aristotle) in `<title>`, meta description, and JSON-LD `author` on both the reader (`ReaderShell`) and the work landing (`Landing`) — derived from `work.author`. Site-level labels ("The Aristotle Reader", home breadcrumb) left as-is.
  - **Service-worker cache cleanup** scoped to the `aristotle-reader-` prefix, so a sibling PWA on the same origin can't be wiped on activate.
  - **LSJ/footnote/endnote HTML** routed through the shared sanitizer (was raw `{@html}`); `sanitizeHtml` moved to `shared/lib/html.ts` as the single source of truth. Figures deliberately excluded (need a wider allowlist).
  - **Lexicon concordance excludes non-Aristotle works** — Porphyry's Isagoge no longer folds into counts shown "across Aristotle's works" (`build-lemmata.mjs` filters by manifest author). 26 Isagoge-only lemma pages removed; surviving words' counts drop by their Isagoge occurrences (e.g. γένος 1,536, Aristotle-only).
- **Build:** app-only `PUBLIC_SHOW_PRIVATE=0 npm run build` (Node 22) — **not** `build:public`, since no corpus data changed. `build/dist` confirmed public-clean first (0 Ackrill/Rackham/Tredennick refs in data). Link-integrity **0 broken** (6,607 pages / 541,856 links / 428,659 anchors).
- **Deploy diff:** 993 files (936 M / 2 A / 54 D / 1 R). JS-bundle rehash (`text`/`Search` = highlight fix, `Reader` = sanitizer) propagated to every page's `<script>`; 26 Isagoge-only lemma pages + data deleted; `lemmata/_index.json` + lemma index regenerated; `sw.js` + Isa reader/landing HTML updated.
- **bonitz:** removed `app/dist/bonitz/` before rsync (app build still emits it) → `/bonitz` 404 confirmed live.
- **Leak-check:** clean, identical to prior-live baseline — Ackrill only the Cat/Int in-print "Find in print →" citation; Tredennick 0; Rackham only EN page-metadata (0 data refs, no `ross` files, Ostwald is the served text).
- **Live-verified (functional):** home / `/Isa/` / `/Isa/book/1/` / `/Cat/book/1/` / `/EN/book/1/` / `/lemma/` all 200; `/bonitz/` 404; deleted `/lemma/peripatos/` 404; surviving `/lemma/genos/` 200 (count 1,536, Aristotle-only); Isagoge `<title>` "Porphyry"; Categories "Read Aristotle's"; live `sw.js` deletes by `startsWith(CACHE_PREFIX)`.

## Previous deploy — 2026-07-13 (b · word-sidebar margin fix)

- **gh-pages:** `b7314319` → `b3938d7f`
- **Source:** `origin/main` `8e83c3be4` (PR #51 merge)
- **What shipped:** one app-only CSS change — the LSJ word sidebar now reserves the empty page margin instead of shrinking the reading columns. `.reader-body.word-open` uses `margin-right` gated to `@media (681px–1800px)` instead of an unconditional `padding-right`. Ported from plato-reader PR #16 (`93af609a0`) per `plato-reader/docs/word-sidebar-margin-fix-handoff.md`; Aristotle's values re-derived and identical (measure 1080, panel `min(22rem,86vw)`=352, threshold `1080+2×352→1800px`, mobile 680px).
- **Build:** full `build:public`, all gates green (preflight ok, LSJ ok, link-integrity **0 broken** / 6,633 pages). Deploy diff = CSS bundle rehash (`global.D4bZILl4 → DiDMJTJA`) propagated to every page's `<link>`; **0 data files changed**.
- **bonitz:** removed `app/dist/bonitz/` before rsync again (build:public still builds it) → `/bonitz` 404.
- **Live-verified (headless, functional — no screenshots):** ran a Playwright probe against the live site across Both / Compare-3col / Greek-only at 1920/1500/1300px — all PASS (≥1800px: rightmost column width unchanged on open; never covered by the panel; no h-overflow; graceful narrowing below threshold). Negative control with the old rule restored correctly FAILS at 1920px (508→332), proving the probe detects the bug. Probe recipe: Playwright 1.61.1 at `~/.npm/_npx/*/node_modules/playwright` + ms-playwright cached chromium; drive `astro dev` (:4321, base `/aristotle-reader`), click `.seg-row .greek-col .tok`, measure `.greek-col/.english-col/.ross-col`.

## Previous deploy — 2026-07-13 (a · corpus: Mech 35 / Mirab spans / endnote sidebar)

- **gh-pages:** `a0a53316` → `b7314319`
- **Source:** `origin/main` `c967de015` (PR #50 merge)
- **Built via:** one clean `npm run build:public` (full 41-work rebuild), all gates green in a single run.
- **What shipped (since 2026-07-10, PRs #45–#50):**
  - **Chapter-corruption fixes** — no chapter renders blank. De Mechanica now a clean **35** problems (#49): `skip: [8, 27]` drops First1KGreek's spurious div 8 (the split of problem 8's answer) + its misaligning div 27, and `extra` re-pins Part 27 at 857a22. De Mirabilibus' backwards Bekker spans repaired (#50): degenerate single-point spans for the one-sentence marvels that share a Greek line (1:123/124, 1:148/149, 1:153/154/155).
  - Chapter English-offset de-collision (#48 / d34033da3) — the corruption fix that made 40/41 works pass; Mech #49 brought it to 41/41.
  - **Endnote sidebar** (#47) — commentary-class notes slide in from the right on tap.
  - Apostle-import / projection-garble data hardening (#45/#46).
- **All gates (build:public):** preflight ok (41/41); **verify_shared_lsj ok** (14,025 entries / 63,202 keys). This deploy REGENERATED the shared LSJ shards clean over all works, so **the 2026-07-10 shard gotcha is resolved — main's local `build/dist/lsj` is now complete and deployable.** Astro built `PUBLIC_SHOW_PRIVATE=0`; link-integrity **0 broken** (6,633 pages / 545,080 links / 431,140 anchors).
- **Leak-check:** clean — Tredennick 0; Ackrill only the 2 legit Cat/Int landing citations; Rackham only page-metadata (EN's canonical primary name) + Ostwald's scholarly footnote citations (identical to prior live). No gated translation prose in the data JSON.
- **⚠️ bonitz gotcha (for next deploy):** `build:public` does NOT move `bonitz.astro` aside (the recipe line above is stale on this point), so `/bonitz` gets built into `app/dist`. Removed `app/dist/bonitz/` before the rsync → `/bonitz` 404 confirmed live. (The 6,465 `Bonitz`-the-scholar lemma sections, `lx-bonitz`, are the unrelated Index Aristotelicus feature — they stay.)
- **Live-verified:** home 200, `/EN/book/1/` 200, `/Mech/` + `/Mech/book/1/` 200 (35 chapters, last `858b4–31`), `/Mirab/book/1/` 200 (ch123 → `842b1`, ch153/154 degenerate), `/bonitz/` 404.

## Previous deploy — 2026-07-10

- **gh-pages:** `3e59fff1` → `a0a53316`
- **Source:** `origin/main` `4f67b7294` (PR #44 merge)
- **What shipped (PRs #33–#44, the improvement-sequence day):**
  - Reading-position **resume** (#41): "Continue reading" card on home, "Resume at ‹cite›" on work landings, desktop parity; column-level citation hashes now scroll on open.
  - **⌘K command palette** (#43): Bekker citations, work names (with resume), Greek lemma lookup, corpus-search handoff (`/search?g=/?e=` prefill+autorun); `[`/`]` book keys; ⌘K hint chip.
  - **Offline PWA** (#44): cache-as-you-read service worker (network-first HTML **and** data — fresh deploys never pair with stale cached JSON; cached copies offline), installable manifest + icons, offline fallback page. Users gain offline from their second visit; a breaking deploy bumps `VERSION` in `sw.js`.
  - **Rhet books 2–3 chapter-1 anchors** fixed (#36) + data rebuilt.
  - Infrastructure (not user-visible): reader core extracted to `shared/` (#35); claude-review CI un-vacuoused + workbench CI job + **link-integrity deploy gate** (#33/#39) — this deploy is the first gated one: **6,633 pages, 545,076 links, 0 broken**.
- **⚠️ LSJ shard gotcha (important for the NEXT deploy):** the main checkout's `build/dist/lsj/` shards were regenerated by a session without the 10 spuria loaded — `verify_shared_lsj` FAILS against them (1,373 missing refs). This deploy kept the previous deploy's live shards + grafted the 1 new Rhet key (`misqo/foros`); coverage re-verified 0 missing across 41 works. **Do not deploy main's local lsj/ shards until the shared LSJ is regenerated over all 45 works.**
- **Leak-check:** clean (EE/Rackham 0, Meta/Tredennick 0, Cat ackrill data 0; the 2 Cat/Int landing-page "Ackrill" hits are the legitimate in-print citation). `PUBLIC_SHOW_PRIVATE=0` (the recipe line above says `PUBLIC_HIDE_PRIVATE=1` — the actual env var is `PUBLIC_SHOW_PRIVATE`, unset/0 = hidden). `bonitz.astro` moved aside (`/bonitz` 404).
- **Live-verified:** see session log 2026-07-10 (home + reader + sw.js + manifest + Rhet `ch-2-1` + /bonitz 404).

## Previous deploy — 2026-07-09

- **gh-pages:** `d175d6eb` → `90766a22` (PR #27) → `3e59fff1` (PR #28)
- **Source:** `origin/main` `304e62e4c` (PR #28 merge; PR #27 was `ee10e3b19`)
- **PR #28 (home layout):** grouped all 11 spurious works into a dedicated **"Spurious Works"** section rendered *outside* the numbered corpus divisions (no numeral, top rule, italic header; cards keep their Spurious badge). Live-verified: home 200, appendix section + 11 Spurious badges present. Small changeset (homepage + re-hashed search/CSS bundle).
- **What shipped (PR #27):** **10 spurious/dubious works** added to the reader, each `spurious`-badged with parallel Greek‖public-domain-English: De Virtutibus et Vitiis (`VV`, Solomon 1915), De Mundo (`DM`, Forster 1914), Mechanica (`Mech`, Forster 1913), De Coloribus (`Col`), Physiognomonica (`Phgn`), De Melisso Xenophane Gorgia (`MXG`) [Loveday & Forster 1913], De Audibilibus (`Aud`), De Lineis Insecabilibus (`Lin`, Joachim 1908), Ventorum Situs (`Vent`, Forster 1913), De Mirabilibus Auscultationibus (`Mirab`, Dowdall 1909, 178 marvels). All Codex-cleaned from cached archive OCR; pipeline green + Opus-reviewed.
- **Leak-check:** clean — the 10 new works reference only their PD translators; gated Ackrill/Tredennick/Rackham still hidden (Pol/EE/Meta serve Jowett/Solomon/Ross publicly). `build PUBLIC_HIDE_PRIVATE=1`, `bonitz.astro` moved aside (`/bonitz` 404).
- **Live-verified:** home 200 + lists De Mundo, `/VV/` 200 + "Spurious" badge + Greek (Ἐπαινετὰ) ‖ Solomon, `/DM/book/1/` 200, `/Mirab/book/1/` 200, `/Col/` 200, `/bonitz/` 404.
- **Built from the `dubious-spuria` worktree** (mirrors origin/main `ee10e3b19`); its `build/dist` already held all 45 works' data (the new works' pipeline data is gitignored, produced this session).
- **Still pending** (not built/deployed): Magna Moralia, Athenian Constitution (both need the non-Bekker spine), Problemata (21.5k-line chunked clean), De Spiritu (English PD only 2027-01-01).

## Previous deploy — 2026-07-08

- **gh-pages:** `284edf2b` → `d175d6eb` (built by GitHub Pages in ~66s, no incident)
- **Source:** `origin/main` `c66b652a`
- **What shipped (backlog since the last deploy, 2026-07-02 `284edf2b`):**
  - PR #26 — Organon Resources section (Ars Syllogistica link) on Organon landing pages
  - PR #25 — Workbench D8 (isolated to `workbench/`, no site impact)
  - PR #24 — PDF importer (desktop-only, no site impact)
  - PR #23 — History of Animals / D'Arcy Thompson §5b correction (Books 8–9)
  - PR #22 — De Anima / J. A. Smith Tier 2 gloss alignment
  - PR #21 — Dubious/spurious works labeling layer + first dubious work, Oeconomica (`Oec`)
  - PR #20 — Translation Workbench (isolated to `workbench/`, no site impact)
  - PR #16 — Ostwald NE paragraph-break fixes (37 stray page-boundary breaks + orphaned footnote 277)
- **Leak-check:** 0 Ackrill/Tredennick/Rackham-in-Pol/EE/Meta in data JSON, JS bundles, and reader HTML (live-verified post-deploy). The 2 "Ackrill" hits in `Cat`/`Int` landing-page HTML are the legitimate in-print commentary citation, not the gated translation — expected, not a leak.
- **Live-verified:** home 200, `/Oec/` 200 + "Spurious" badge, `/DA/book/1/` 200, `/HA/book/8/` 200, `/APr/` has the Resources section, `/bonitz/` 404.
- **build/dist used as-is** (not regenerated from Diogenes this round) — it already reflected all of the above from the 2026-07-06 alignment/Oeconomica sessions and the 2026-07-02 Ostwald fix; verified by diffing each work's last data-touching commit timestamp against its `build/dist` mtime before deploying.

## Not yet deployed / known gaps
- Desktop app v0.2.0 signed release still sits as a DRAFT GitHub Release (publishing held for the reader-layout pass — see memory `aristotle-desktop-app`).
- Bonitz reader (`/bonitz`) deliberately kept off live — XSS fix still outstanding.
