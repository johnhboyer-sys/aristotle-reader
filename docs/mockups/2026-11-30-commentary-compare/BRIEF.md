# Brief: comparing commentaries on Aristotle

## The product

Aristotle Reader (aristotle.johnhboyer.com) is a bilingual Greek/English reading site for every work of Aristotle. It is adding a commentary layer: the ancient Greek commentators first (Themistius, Philoponus, Simplicius, from *Commentaria in Aristotelem Graeca*), Latin commentaries (Aquinas) later. The readers are scholars and graduate students who read Greek, many of whom also read Latin, and who read closely, line by line.

The owner has chosen **design D for reading one commentary alone** (screenshots: `ref/d-solo.jpg`, `ref/d-phone.jpg`; markup: `ref/d-solo.html`). In D the commentary is read as a book: a list of its lemmata on the left, the commentator's Greek and English side by side, and a strip at the top holding the lines of Aristotle the current note discusses. D also has a "lens" for comparing commentators on one word (`ref/d-lens.jpg`).

**Your job is the comparison view:** several commentaries on the same passage of Aristotle, seen at once, so a reader can see who says what about these lines, how each one divides the text, and where they agree or differ. It must open from D (for example a Compare control in D's header, keeping the reader's place) and lead back to it.

Three directions were sketched (round 0, in `r0/`):

- **A, lanes** (`r0/A/desktop.jpg`): Aristotle's Greek on the left; beside it thin bars showing the span of lines each note covers; one lane of notes per commentator.
- **B, folds** (`r0/B/desktop.jpg`): Aristotle passage by passage; under each passage one fold per commentator, closed to a first line, open to the notes.
- **C, synopsis** (`r0/C/desktop.jpg`): a table. Rows are spans of Bekker lines, columns are Aristotle and the commentators; a note covering several rows spans them.

## The data

`data/commentary.js` sets `window.DATA` (same content as `data/commentary.json`). Load it with `<script src="../../data/commentary.js"></script>` from `rN/X/index.html`. It holds Aristotle De anima 402a1–13 (Greek lines and English), four commentators plus one lost one, 17 notes with Bekker ranges, lemmata, citations, Greek or Latin and English text, and a status (`excerpt` or `lemma-only`). Use only this text. Never invent commentary, citations or analysis. Where the data has only a lemma and a line count, show that honestly.

Things the data makes hard, which a good design handles:
- Commentators divide the text differently. On 402a1–4 Philoponus has two notes (402a1, then 402a1–4), Simplicius three (a1, a2–3, a3–4), Themistius one paragraph with no lemmata that runs from a1 to a22, Aquinas one block on Moerbeke's Latin.
- Notes overlap and nest; some are long (40+ lines in print), some are lemma-only.
- Languages: Greek, Latin, English. The English of the Greek commentators is an AI translation and must be labelled so, quietly.
- Aquinas comments on Moerbeke's Latin, so his lemma is Latin, mapped to Bekker lines. He is "later": the first release is Greek only, but the design must take him without change.
- Alexander's commentary is lost; Philoponus reports his reading. Reported readers should be findable without pretending they are a full commentary.

## Look

Match the site (redesign "B"): paper `#fbfbf9`, ink `#141413`, mid grey `#5d5c57`, faint `#6c6b66`, rules `#d9d8d2`, red ink `#b42419` for small red text, highlight `#f3e2a4`. Reading face Literata (it has Greek), interface face Sofia Sans (Google Fonts). Header: 60px, black rule beneath, work name in uppercase Sofia Sans 650, segmented controls with a black pressed state. Bekker numbers small, grey, in the margin. Quiet: black rules and type do the work, red is for small text that matters. Commentator colours (`color` in the data) may mark a commentator, never carry meaning alone. Dark mode is not needed this round.

## Rules

- **Nothing gimmicky.** No novelty interactions, animations, decorative graphics, badges or widgets that do not help someone read and compare. Every control must do a job a scholar wants done. Prefer the plain, sturdy solution.
- One self-contained HTML file per version, `rN/<letter>/index.html`, vanilla JS, fonts from Google Fonts only, no other network. Include `<meta name="viewport" content="width=device-width, initial-scale=1">`.
- It must really work: the controls you show must function (open, close, choose commentators, language, move to the next passage, back to D). Fake controls count against you.
- Responsive: judged at 1440px, 1024px and a 390px phone. No sideways page scroll. Phone may be a different arrangement of the same design.
- Interface copy is plain English, short and specific. No slogans, no em-dash asides, no three-part rhetorical lists, no clever headings. Sentence case.
- Render and look at your own work before you finish: `node shoot.js rN/X/index.html rN/X/shot [--click "selector"]` (run from the `hill` folder; writes `shot-desktop.jpg`, `shot-mid.jpg`, `shot-phone.jpg`, and `-clicked` versions; reports sideways scroll and script errors). Use the Read tool to view the JPGs. Fix what you see. Look at least twice.

## Scoring (what the critics use, each 1–10; total out of 90 because Phone counts twice)

1. **Reading**: one note can be read in full in comfort; Greek, Latin and English set well; Aristotle's text stays primary and legible.
2. **Comparison**: you can see at once who comments on these lines, how each divides them, who is silent, and you can read two or three notes against each other.
3. **Functionality**: controls work and do useful jobs (choose commentators and their order, language, open and close, step through passages, keep place to and from D); state survives sensibly.
4. **UI craft**: alignment, spacing, type hierarchy, density, no collisions, overflow or holes; consistent with the site.
5. **Phone** (counts double; the owner reads on a phone and the final design must work there): a real phone design, usable with a thumb, not a squeezed desktop. Every control reachable and at least 44px; text readable without zoom; comparing two commentators possible on a 390px screen; no sideways scroll; works with touch (no hover-only features).
6. **Scale and honesty**: copes with 2 to 5 commentators, long notes, lemma-only notes, Latin, a lost reader, overlapping spans; never shows more certainty than the data has.
7. **Buildability**: needs only data the site will have (Bekker ranges per note; not word alignment); modest code.
8. **Restraint**: no gimmicks; every element earns its place.
