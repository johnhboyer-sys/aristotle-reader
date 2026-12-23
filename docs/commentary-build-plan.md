# Building the commentary book view: plan

*Written 2026-12-22, against `main` at 6c251a5c; brought up to date with every ruling on 2026-12-23. Nothing here is built. A model of another family has to review this plan before the build starts (step 0).*

What gets built is D, the book view: one commentator read as a book, on De anima. The page to copy is `docs/mockups/2026-11-30-commentary-compare/r11/D/index.html`, and its rulings are in `HANDOFF-COMMENTARY.md`. This plan replaces two parts of `commentary-layer-decisions.md`: its data types (§2.2) and its URLs (§8, item 8). Its anchoring rules (§5) and gates (§6) stand, with the changes named below.

John's order of work: each commentary readable as a book, then comparison, then commentary beside the Greek in the main reader. This plan covers the first, and leaves places for the other two.

**Marks.** `[texts]` depends on the session preparing the texts (branch `claude/nice-cerf-75dwsl`). `[views]` depends on the session drawing the chapter view, the whole division and the comparison (branch `claude/blissful-curie-p286lm`, `docs/mockups/2026-12-22-commentary-views/`). `[John]` waits on a ruling.

## 1. What the first version holds

- **Aquinas on De anima**, all 56 lectures: Latin (Marietti, ed. Pirotta, 1959, by way of Corpus Thomisticum) beside Foster–Humphries (1951). Both are complete in `sources/aquinas-da/aquinas-de-anima.json`, 874 paragraphs. What is missing is where each lecture stands against Aristotle's lines. Two lectures have it, I.1 and II.16; the rest come from `sources/aquinas-da/placement/` `[texts]`.
- **Philoponus, Simplicius, Themistius, Sophonias**, 402a1–403a2 only, Greek beside an AI translation marked as a draft. Going further needs new translations, which nobody has begun.

**The order (ruled, John, 2026-12-23):** "Quietly roll out as we get them up. So aquinas will go first". Aquinas goes out alone, then each Greek commentator when it is ready. The site makes no announcement and shows no "new" or "coming soon". The release list (section 4) works commentator by commentator, so adding one changes data and that list, not code. This sets the order; it is not leave to merge or deploy.

## 2. The data model, corrected against D

The model in the decisions doc was drafted on 2026-08-07, before any page existed. Set against what D reads:

| Decisions doc | What D needs | Change |
|---|---|---|
| Foster–Humphries is in copyright, gated until 2047, absent from public builds | John cleared it on 2026-11-05: never registered in the US (`docs/translation-base-texts.md`) | It is a hosted stream. Worked example 3b is out of date |
| Latin from the Parma edition, "Marietti §1–§9" | Latin credited "Marietti, ed. Pirotta (1959)"; paragraphs carry Pirotta's numbers, 1–874 through the whole work | `n` is the paragraph's identity. No per-lecture numbers |
| A lectio is one note: one body of HTML per language | A lecture is paragraphs. Each is a row, Latin beside English, with its own lines of Aristotle, its section, its marked words, and places where a long one may break | New `Lecture` and `Para` |
| Bodies are HTML strings | D marks quotations, references and lens words inside the text by finding the words | Bodies are plain text plus `marks`. No HTML in the data, so gate 6 becomes "contains no `<`" and can run in Python |
| A division node has a label, a start, a range, children | Also: where Aquinas states it (`said`), where he takes it up (`go`), how he does it (`how`), the first Greek words and the first English words of the part, and parts that belong to a later lecture | New `Part` |
| A part's start is a line, with `midLine` for a shared one | D cuts the line at the word: `start: "δοκεῖ δὲ καὶ"` | `midLine` goes; a part begins at a line and a word. The gate checks that the word is there, once |
| The division is authored in fragments, one a lecture, and stitched | It exists whole: `division/berquist/out-1..3.json`, 660 records, John's headings | No stitching. Cut per lecture at build |
| A paraphrase paragraph is one `continuous` note | Themistius (21 parts) and Sophonias (19) have parts of ours, each with its own range, citation, English and quotations, some out of Bekker order | `Note.parts` |
| Notes have no quotations or reports | A quotation of De anima, a reference to another work with its passage, a report of a lost reader with its source ("via Plutarch"), and variant readings | `quotes`, `reports` |
| Nothing for other works' passages | D opens the passage beside the text: 24 passages: 17 of Aristotle, 6 of Plato, 1 of Porphyry | `passages`, one file per commentary |
| Nothing for the English of Aristotle by the line | The strip shows Smith line by line. D also has Wallace, by the sentence with its place in the line, for 402a1–403a2 | `smith` on every unit. Smith is the one ruled for (§8), so Aquinas's pages have no Wallace and no switch between the two; `wallace` stays optional, for the Greek commentators' pages |
| One shard per book of Aristotle (`book-01.json`) | A page is one lecture, or one chapter for the Greek commentators. Aquinas's Book II has 24 lectures | One file per **unit** |
| `BekkerPos` is column and number | The site has since given repeated lines a letter: 416b25a–c, 417a30a, 428b20a, 430b20a–b, 434a30a | `sub` is added. **430b20 still occurs twice with no letter** in the live data; both rows must be kept and nothing may be anchored to the second by number alone |
| `Work.commentaries` | Taken: it means works on this site that comment on this one (Categories → Isagoge), read by `Landing.astro:61` and `:246` | The new list never enters `works.ts`; it is `commentaries.json`. The old field keeps its name |

### Types

`shared/lib/commentary.ts`. Every line is a string as the site prints it, `"402a1"` or `"416b25a"`, read by `parseBekker`.

```ts
interface CommentaryEntry {              // data/<work>/commentaries.json, a list
  id: string;                            // "aquinas"
  name: string; dates: string; kind: string;      // as D's commentator menu prints them
  lang: 'la' | 'grc';
  edition: string;                       // "Marietti, ed. Pirotta (1959)"
  english: { by: string; year?: number; ai?: { note: string; model: string; date: string } };
  color: { day: string; night: string };
  unit: 'lecture' | 'chapter';
  covers: { from: string; to: string }[];         // what is held, said plainly on the page
}
interface UnitRef {                      // data/<work>/commentary/<id>/index.json → units
  slug: string;                          // "2-16"
  book: number; n: number; from: string; to: string;
  title?: string; paras?: [number, number];       // lectures only
  chapters: { book: number; chapter: string }[];  // Aristotle's chapters it touches
}
interface Unit {                         // data/<work>/commentary/<id>/<slug>.json
  ref: UnitRef; prev?: UnitRef; next?: UnitRef;
  lines: { loc: string; gr: string; smith: string }[];
  smithTail?: Start;                     // where the next unit begins, if inside our last line
  wallace?: { loc: string; f: number; t: string }[];
  lecture?: { paras: Para[]; division: Part };
  notes?: Note[];                        // the Greek commentators
}
interface Start { loc: string; gr: string; smith: { loc: string; at: string } | null }
interface Para {                         // one of Pirotta's numbered paragraphs
  n: number; la: string; en: string;
  from: string | null; to: string | null;         // null: a preamble that expounds no lines
  part: string | null;                   // the smallest Part it expounds
  setsOut?: boolean;                     // it only announces how the text is divided
  breaks?: { la: string; en: string }[]; // where a long paragraph may be cut into rows
  marks: Mark[]; quotes: Quote[];
}
interface Mark { la: string; en?: string; nth?: number; greek: { loc: string; gr: string }[] }
interface Part {
  id: string; la: string; en: string; how?: string;
  from: string; to: string; start: Start;
  said: number; go: number[];            // paragraph numbers
  item?: 'argument' | 'objection' | 'solution';   // a numbered argument, not a part
  elsewhere?: { book: number; lecture: number };  // greyed: treated in another lecture
  kids: Part[];
}
interface Note {
  id: string; from: string; to: string; lemma: string | null; cite: string;
  orig: string; en: string;
  parts?: { from: string; to: string; cite: string; orig: string; en: string; quotes?: Quote[] }[];
  quotes: Quote[]; reports: { of: string; what: string; via?: string }[];
}
type Quote =
  | { kind: 'line'; loc: string; orig: string; en: string; greek: { loc: string; gr: string }[];
      variants?: { his: string; text: string }[] }
  | { kind: 'work'; passage: string; after: string; en?: string };   // key into passages.json
```

Rules the types cannot say, each a gate in `commentary.py`:

1. Every quoted string (`start`, `mark`, `break`, `quote`) is found in the text it names, once, or at its `nth` place. This matters most: D finds words by looking, and a string that is not there marks nothing and says nothing.
2. The paragraphs of a lecture are exactly the source's, in order, word for word. All 874 appear once across the work.
3. The rows of Smith joined together are Smith's text on the site, letter for letter.
4. A part's children cover it from first line to last, sharing at most the line where one ends and the next begins; items are exempt.
5. Every note's range is inside the unit. A paraphrase's parts may stand out of Bekker order; their ranges stay true.
6. An AI translation carries its label, "AI translation (Draft)", its note and the model; no other English is so labelled.
7. No `<` anywhere.

The texts session's `aquinas_lecture.py` writes D's own shape (`commentary-B-L.js`), and its `aquinas_check.py` already checks much of this against the sources, sharing no code with the builder. The build reads those files through one converter and keeps that independent check. `[texts]`

**The lens.** D's `lens.js` holds, for one passage, which dictionary words each Greek form belongs to. In the build that comes from the site's own `analyses.json` and `lemma-map/`, for the Greek commentators only. It is step 9, after everything Aquinas needs.

## 3. Addresses, the way in, and the way back

- `/DA/commentary/aquinas/2-16/`: a lecture. `/DA/commentary/philoponus/1-1/`: a chapter. One static page each, its text in the HTML, as the reader's books are. 56 pages for Aquinas and 1 for each Greek commentator now; the Worker holds 7,845 files of 20,000.
- `/DA/commentary/`: the list of commentators and what each covers. `/DA/commentary/aquinas/`: the contents. Their layout is `[views]`; until then `/DA/commentary/aquinas/` sends the reader to lecture I.1.
- `/DA/commentary/aquinas/division/`: the whole division, one address a part. `/DA/commentary/chapter/3-5/`: what each commentator says on a chapter. `[views]`
- In a page: `#n-443` for a paragraph, `#402a4` for a line, the form the reader already uses. The page keeps the hash in step with scrolling by `replaceState`, as `Reader.svelte` does.
- Settings are not in the address: languages and layout are saved as the reader saves its own.

**In (ruled, John, 2026-12-23).** The word "Commentary" by the chapter number, one link a chapter. It opens a drawer to pick a commentator and does not go straight to one: from the bottom on a phone, a small box under the link on a laptop. It lists the commentators who have something on that chapter, and each name opens what he says on the chapter's first line. Drawn on the views session's page 1: https://claude.ai/artifact/F81PjNbr9bgWN7guCAQMH3. The work's page gets a "Commentary" section in the place where the Categories lists the Isagoge.

**It has to be able to grow.** John: "Yeah but it might need to change once we add more commentators." The names come from the release list, never from the markup, and the box scrolls inside itself when it is taller than the screen. The same holds for the commentators' menu in the bar. Show him both again when a commentator beyond the first five is added.

**While Aquinas is alone (ruled, John, 2026-12-23): "straight to aquinas until more are added".** The link then opens the first line of the chapter in Aquinas, with no drawer. When a second commentator is on the release list, the link opens the drawer. The list decides this, so adding a commentator changes no code. The test releases one commentator, then two, on made-up lists. A chapter on which only one of several commentators has something is not covered by his words: the plan takes the drawer there, so that the link always does the same thing.

**Back.** D's Aristotle strip already gives the lines; its reference becomes a link to `/DA/book/2/#419b4`. The browser's Back works because every unit is a page.

**Between commentators.** The menu keeps the line: from lect. II.16 at 419b9, Philoponus opens at the note on 419b9, or the menu says that he is not held there. D does this now within one passage.

## 4. Kept off the public site until John says otherwise

One list decides: `manifests/commentary.json`.

```json
{ "DA": { "aquinas": { "released": false, "probes": ["…", "…"] },
          "philoponus": { "released": false, "probes": ["…"] } } }
```

`probes` are phrases of five or more words, two from the original and two from the English of each commentary, which occur nowhere else on the site.

Four things read the list, so that no single slip publishes anything:

1. **Pipeline.** With `--public`, only released commentaries are written to `build/dist`.
2. **App.** `getStaticPaths`, the way in, the work page's section and the sitemap all ask one function, `commentariesShown(work)`: the released ones, or all when `PUBLIC_SHOW_PRIVATE=1`. The public build forces 0.
3. **Deploy.** A new gate, `scanHeldCommentaries`, in `scripts/deploy-gh-pages.mjs` beside `scanHeldWorks`, called by `deploy-cloudflare.mjs`. It reads every file of the build, pages, scripts and data, and refuses on: a path under `data/<work>/commentary/<held id>/` or `<work>/commentary/<held id>/`; the id in `commentaries.json` or the sitemap; or a probe anywhere.
4. **Live.** `verifyLive` asks for `/DA/commentary/aquinas/1-1/` and for its data file and wants 404 for both.

The third is the one that counts. An app-only build copies whatever is in `build/dist`, so a local private build would otherwise carry the data out. And the deploy never deletes from R2, so a mistake would stay there.

**The test that proves it**, written before any page exists:

- *It can see.* Build with `PUBLIC_SHOW_PRIVATE=1`, commentary in place, nothing released. The gate must refuse, and name pages, data and probes. A gate that has only ever passed proves nothing.
- *It passes for the right reason.* The public build passes and reports how many files it read, how many held commentaries it looked for, and how many probes. Zero of any of the three is a failure.
- *The probes are real.* Each probe is found in the source text of its commentary. A mistyped probe fails here.
- *A slip is caught.* Copy one held data file into a clean build: refused. Paste one probe into a page: refused. Take `aquinas` out of the list altogether while its data is present: refused, because a commentary the list does not name counts as held.

To release: set `released` to true, record it in `DEPLOY-STATUS.md`, and deploy. That is John's word each time.

**One name will trip the existing leak check.** D shows a passage of the Ethics in Rackham's English (Loeb, 1926), and `LEAK_NAMES` holds "Rackham". That translation is public domain and already served (`KNOWN_BENIGN`, `data/EN/manifest.json`; John, 2026-12-15, that the Ethics is not gated). When the passages file is built, read the hit and add its line; do not loosen the name.

## 5. What changes in the site

| Part | Change |
|---|---|
| `pipeline/aristotle_pipeline/commentary.py` | The gates above. Its 46 tests stay; those for `midLine`, stitching and book shards are rewritten |
| `pipeline/aristotle_pipeline/stage7_emit.py` | One new call, as `copy_quotations` is |
| `pipeline/data/commentary/DA/` | New: the converted source files |
| `manifests/commentary.json` | New: the release list |
| `shared/lib/commentary.ts` | New: the types, `fetchUnit`, and D's pure functions (`rng`, `placeOf`, `markSpan`, `tagFor`, `pathOf`, `piecesOf`) |
| `shared/components/commentary/` | New: the Svelte parts of D |
| `shared/styles/commentary.css` | New, scoped under `.pg-commentary`. `b.css` gives the colours and faces and is not edited |
| `app/src/pages/[work]/commentary/[comm]/[unit].astro` | New route |
| `app/src/components/CommentaryShell.astro` | New: head, bar and contents, on the pattern of `ReaderShell.astro` |
| `ReaderShell.astro`, `Reader.svelte` | The way in, and nothing else |
| `Landing.astro` | The "Commentary" section lists both kinds |
| `scripts/` | The gate, the live check, `check-links.mjs` for the new hashes |

`Reader.svelte` is 2,882 lines and the desktop app uses it too. The commentary page does not import it or take pieces out of it. It reads the same saved settings by the same keys: `ne-theme`, the typefaces (`reader-gfont`, `reader-efont`), and text size and line spacing, which are kept work by work (`reader-fs-DA`, `reader-lh-DA`). `reader-fonts.ts` is already apart.

`shared/` is also the desktop app's, and the pattern for the Plato and Homer readers, so nothing new there may name De anima or Aristotle's chapters.

## 6. The steps

Each begins with a test that fails. "D checks" are the 82 results of `accept2.js`; they are carried over by giving the script the address of the built page.

| # | Step | The test that fails first | Waits on |
|---|---|---|---|
| 0 | A model of another family reviews this plan. Its findings are answered here | — | review |
| 1 | The release list and the deploy gate | The four tests of section 4, on a made-up build with a commentary in it: today's gates let it through | — |
| 2 | Types, converter and gates, on lect. I.1 and II.16 | A copy of each file with one thing broken (a start word changed, a paragraph dropped, Smith cut twice, a part missing) must be refused, one test a rule. Then: converted and drawn back, both equal D's data, but for lect. I.1's headings, which come from `berquist/` | 5 and 7 are ruled (§8) |
| 3 | Emit: `commentaries.json`, `index.json`, `division.json`, unit files | A `--public` run writes no commentary; a private run writes exactly the units held. `division.json` agrees with the unit files and with `berquist/` (§8). A run that finds no source fails, never writes an empty list | 2 |
| 4 | The route, text only: every paragraph and Aristotle's lines in the static HTML | With scripts off, lect. II.16 shows all twelve paragraphs in both languages and lines 419b4–33. With the flag off the route does not exist and the sitemap does not name it | 1, 3 |
| 5 | The lecture page as D has it: bar, strip, both layouts, language switches, the contents with the open lecture's division, phone sheets | The D checks for Aquinas, at 1440, 1024, 390 and 375, all failing on the plain page. D is older than the rulings of 2026-12-23, so the checks on red, the lecture's heading, the levels, stacked headings and the contents are first rewritten to §8, and must fail on D too | 4; all its rulings are in (§8) |
| 6 | Moving about: next and previous, Go to line, the hash, the way back to the reader | D-L6 and D-L3 on real pages; a line in a lecture not held says so; Back returns to the place left | 5 |
| 7 | Night mode and the reader's saved text settings | D-N1 to D-N3; text size set in the reader is the size here | 5 |
| 8 | All the lectures | `aquinas_check.py` on every unit; 874 paragraphs, each once; 56 units. D-L2 and D-L4 on the ten deepest lectures, since lect. II.16 is not the worst | `[texts]` |
| 9 | After Aquinas is out, each Greek commentator as it is ready: notes, parts, quotations, passages, reports, the lens | The remaining D checks. Before that, at step 5: with Aquinas alone in the list, no page names another commentator, and the menu, the drawer and the "Other commentary" row show no empty place; a made-up second commentator, added to data and list only, appears in all three | 5 |
| 10 | The way in from the reader and the work page | With the flag off, the reader's pages are what they are today, but for the names of script files. With it on and Aquinas alone, the link in all 30 chapters goes straight to him; with a second commentator on a test list, it opens the drawer and each commentator in it leads to what he says on the chapter's first line; with twelve names in a test list, every one can be reached at 390 and 1440 px | 6, 8 |
| 11 | Chapter view, whole division, comparison | That session's `tools/check.cjs`, run on the built pages. For the chapters: lectures I.2, I.11, II.6, III.11 and III.16 each treat parts of two, so the page must give each chapter only its own paragraphs (from `Para.from`) | `[views]`, 8 |
| 12 | Rehearsal: a full public build, all gates, link check at 0 broken, held files 404 | Section 4, on the real build, with Aquinas alone released | 1–8, 10 |
| 13 | Release | John reads it, then says so | `[John]` |

Steps 1 to 7 need neither of the other two sessions. Merging to `main` is safe from step 1 on, because the gate stands before there is anything to hold back.

**Continuous integration has no corpus**, so it cannot build the site. Steps 1 and 2 run there on small fixtures. Steps 4 to 10 run where `build/dist` is, and their results go into the pull request by hand. A fixture build of the one route in CI is worth adding at step 4.

**How John sees it before release.** The workers.dev preview is off by his choice. `npm run dev` shows everything on the laptop. For the phone: two or three built lectures, published as a private artifact, as D is now.

## 7. Where D and the site still differ

Brought into line on 2026-12-22: colours, night mode and its button, reading faces and sizes, the bar, menus, fields, panels, focus rings, phone hyphens. Left, for the build or for John:

| | D | Site | |
|---|---|---|---|
| Contents | A fixed column at the left, over 1100px | A drawer from the ☰ button | D's was asked for; keep |
| Red | Headings, lemmata, current item, line numbers | Chapter numerals and column labels only (John's rule, 12 November) | Ruled: headings and lemmata black (§8) |
| Page title | Small, in the strip | Large, in Oswald | Ruled: "LECTURE 1", like "BOOK I" (§8) |
| Line numbers | Every line, in the strip and by the marked words | Every fifth | Keep: here they are what the note is about |
| Aa | No button | Text size, spacing, typefaces | Build adds the site's; step 7 |
| Search, All works | Absent | In the bar and the drawer | Build adds both; step 5 |
| Bar on a phone on its side | Stays | Hides on scrolling down | Build follows the site; step 5 |
| Fade under the bar | None: the strip is pinned there | 12px | Keep D's |
| Widths where the layout changes | 900 and 1100px | 700 and 960px | Keep D's: three columns need more room |
| Hover on a Greek word in the strip | The lens | The word pop-up | Open: the strip should do what the reader does. The build proposes it with a picture at step 9 |

## 8. What waits on John

Each question's page, and what is ruled so far: `HANDOFF-COMMENTARY.md`, "Waiting on John".

**Ruled, 2026-12-23.** The contents show all the parts of the open lecture (ruling 1, "For 3, a") and indent every level; D's Levels buttons A to D go. In the text, on a wide screen, levels are told by typeface: levels 1–3 bold, 4–6 italic, 7–9 sans, flush left, each with its own mark only, not the whole path. The phone keeps the whole path. D shows neither yet; step 5 builds them. Its tests: in lect. II.16 no two levels look alike and none is indented in the text; in the contents all 18 parts are listed and each level stands further in than the one above it.

**The contents by Aristotle's books and chapters (question 4, John, 2026-12-23).** "For 4, we want to emphasize the divisions relative to Aristotle's book and chapter divisions (this is the Aristotle reader, not aquinas reader). So add that to c and then we have two options (tabs at top: by lectures; by divisio) or something like that". Then: "Tabs at top of rail". So two tabs stand at the top of the contents, By lectures and By division, both set out by Aristotle's books and chapters. C on that page shows the whole group of parts to which the open lecture belongs. The open lecture still shows all its parts (ruling 1).

**The drawing and the first tab (page 4b, ruled, John, 2026-12-23): A, "By lectures".** The contents open on By lectures. The drawing to follow is `questions/rail.cjs`, branch `claude/blissful-curie-p286lm`, 82bff9e3: https://claude.ai/artifact/Si1DXnMGNZdfbqfCAkkoT5. D's list, by lecture with Aristotle's chapters at the side, is therefore not the one to copy, and step 5 rewrites the D checks on that list. By lectures needs only `chapters` in `index.json`. By division needs parts that lie outside the open lecture, and the model in §2 cuts the division lecture by lecture. So step 3 also writes `division.json`, one a commentary: every part's `id`, heading, range and kids, without the texts. Its test: every part in the unit files is in it with the same heading and range, and every part of `division/berquist/` is there once.

**Several headings that open on one line (page 2b, ruled, John, 2026-12-23): "2b. A all the way".** One list, on laptop and phone. The outer headings are all in one small size and the last, which owns the text, is large; bold, italic and sans still tell the levels apart. On a laptop the marks stand in the margin, the headings over the Greek and the ranges over the English. On a phone the path and the range stand on a line above each heading. The drawing is `aligned`, with the sizes in `base`, in `docs/mockups/2026-12-22-commentary-views/questions/opening.cjs` (branch `claude/blissful-curie-p286lm`, 133d87d4): 16.5px and 22px on a laptop, 16px and 20px on a phone. These replace the sizes by level on page 2. Page: https://claude.ai/artifact/TQZFopRPRCZXpt68BtiaLv. Test at step 5, on 419b4 (six headings), and at step 8 on 412a6 and 429a10 (seven, the most there are): every heading is there with its own mark, range and face, only the last is large, and no two overlap.

**Red (ruling 3, page 6, John, 2026-12-23): "For 6: both black".** Aquinas's headings and the Greek lemmata are in the ink colour, light in night mode. Red marks only line numbers and the reader's place in the contents. D still has them red. Test at step 5 for the headings and step 9 for the lemmata: their computed colour is the text's, in day and night mode.

**The lecture's heading (ruling 4, page 7, John, 2026-12-23): "For 7, make it like BOOK I", and "Lecture 1".** It reads "LECTURE 1" in the site's Oswald, in large black capitals, like "BOOK I". The word is English, not "Lectio". Test at step 5: the heading's face, size, weight and colour equal those of "BOOK I" on the reader's page, at 1440 and 390.

**Lect. I.1's headings (ruling 7, page 9, John, 2026-12-23): B, "The later division".** They come from `division/berquist/`, as for every other lecture, not from D's own of 1 December. Test at step 2: every heading of lect. I.1 is in `berquist/`, and none of D's older ones is left.

No design question waits on John now. Steps 1 to 12 wait on the review (step 0) and on what `[texts]` and `[views]` mark; the release waits on his word and on the date (below).

Before a Greek commentator is released: where a reader reports a mistake in an AI translation (the decisions doc assumed GitHub issues; the site's support page would do).

**The draft English of Aquinas, lect. I.1 (ruled, John, 2026-12-23): "8: delete".** The build never takes it: the converter reads the English from `fh` and refuses a unit where that is missing, and does not fall back to `en`. The question said that no page shows it. That was wrong: the comparison view, `r11/B`, which D's Compare button opens, showed it as "Draft translation", and so did rounds 9 and 10. Told so, John answered "For 8, switch in approved trans". Done the same day: those pages now read Foster–Humphries (1951) under that name, and the draft is out of `data/commentary.json` and `.js`. The notes' `en` is Foster–Humphries; the 15 paragraphs and their `cuts` have only `fh`. The last commit with the draft is 85b4447114. An older mock-up, `docs/aquinas-commentary/mockup/`, has its own copy, which John has not been asked about.

### Before Aquinas can go out

1. Step 0: a model of another family reviews this plan.
2. John's answers on the design: all in, 2026-12-23.
3. Steps 1 to 8, 10 and 12. Steps 9 and 11 can follow the release.
4. The 56 placements `[texts]`: the doubtful places in that session's `sources/aquinas-da/placement/DOUBTS.md` read, and the headings of Books II and III, still drafts, read against the Latin by a model of another family and then by John.
5. The slips in the web copy of Foster–Humphries put right against the book.
6. Aristotle's English in the strip is Smith, 1931 (ruled, John, 2026-12-23: "Oh for artistitle's English? Smith"). **The date is not ruled.** His US copyright may run to the end of 2026, so I advise release on or after 1 January 2027. John was told and did not comment: confirm the date with him before release `[John]`.
7. John reads it on the preview and says so (step 13).

Not asked, because nothing depends on it yet: search in the commentaries, exporting a note, printing.

Settled since the decisions doc, so not to be asked again: the source of the Greek (TLG, not Open Greek and Latin), Foster–Humphries, the name "AI translation (Draft)" and its note.

## 9. Risks

- **The other 54 lectures are not like these two.** D has been looked at with a middling lecture and a deep one. The longest and the ones that cross a chapter or a book have not been seen. Step 8 looks at the extremes before John does.
- **A mark that finds nothing is silent.** Hence rule 1.
- **Two sources for one text.** The Latin sits in `sources/`, D's data and soon `pipeline/data/`. D's copy had fallen behind: "idest", corrected in `sources/` and not in D. After step 3 the mock-up's data is frozen and only `sources/` is edited.
- **Lect. I.1 in D has older headings.** Its division was made by hand before the redraw, with ids of its own; `division/berquist/` words every one of them differently. Lect. II.16 agrees with `berquist/` throughout, and so does the views session's copy (660 records, compared 2026-12-22). The build takes every lecture from `berquist/`, as John ruled (ruling 7).
- **Smith's English of 1931.** The site already serves it, and D uses it. The views session avoided it, since its US copyright may run to the end of 2026. It is free from 1 January 2027. John ruled for Smith; the date is to be confirmed with him before release (§8).
- **The placements are a judgement.** Each has a confidence. The build shows them all alike; the texts session's doubtful ones should reach John as a list.
