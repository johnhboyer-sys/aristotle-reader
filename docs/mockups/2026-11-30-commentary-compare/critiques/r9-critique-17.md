# Critique 17: r9/D (book view) and r9/B (compare view)

## Method

I worked through De anima 402a1–4 as a scholar would, phone first. I used Playwright with `devices['iPhone 13']`, `['iPhone SE']` and `['Pixel 7']` and `locator.tap()`, in Chromium. Then I worked at 1440×900 and 1024×768, with one full journey by keyboard only at 1440.

- Screenshots are in `r9/t17/` (341 files, with montages `M-*.png` and `G-*.png` and crops `crop-*.png`). I looked at them through the montages and crops. The scripts are in `r9/t17/s/`.
- `node accept2.js r9`: ALL 132 PASSED, exit 0, and X-1 (accept.js) passes. The log is `r9/t17/accept2.log`.
- No page scrolls sideways and none throws a script error at any size.
- The web fonts load in this environment (`s/fonts.js`), so the measurements below are made with Literata and Sofia Sans.

### Journeys

**D on the phone** (`s/d1.js`, all three phones). phil-1 read through; the strip opened and widened; the 402a10 tag; the lens on all three words, scrolled to the end; the contents, commentator and Text sheets; Next; them-1-p1, aq-1, `#by=alexander`, simp-3 and phil-2.

**D to B and back on the phone** (`s/a1.js`, `s/b1.js`). Compare from them-1-p1, phil-1, simp-3 and phil-8 on each phone. In B: the chart, line a2, the simp-2 bar, the to-chart band, Settings with Notes set to English, Next passage to passage 4, then Back. D came back in English only.

**Desktop** (`s/w1.js`). D: phil-1 plain, at y=600, with the quoted line, with the lens from the strip, plus them-1-p1, aq-1 and phil-8. B: arrival from simp-3 and phil-1, the B-U2 steps, four commentators open, and Settings.

**Keyboard, 1440** (`s/kb.js`). D: Skip to the note, Tab through the note, Enter on a strip word, Escape, Enter on the 402a10 tag, Escape, Enter on Next, Enter on Compare. B: Tab to the chart, arrow keys between bars, Enter on a bar, Enter on line 402a3, Enter on Next passage, Settings opened and closed with Escape, Back.

**Accessibility tree.** I read `locator.ariaSnapshot()` for the D note, the lens, the quote sheet, the contents, commentator and Text sheets, the B chart, a B note on the phone and at 1440, and B Settings (`d1-*.log`, `b1-*.log`, `s/ax.js`). The trees are sound:
- The word buttons are a group with `pressed`.
- Lens links have distinct names ("Open Simplicius (?) 6,35").
- The quote sheet says "quoted:" before each marked span.
- Settings uses radiogroups. Number-only buttons have names ("Philoponus 21,8, his report of Alexander of Aphrodisias, under the chart").
- Greek and Latin are tagged `grc` and `la` throughout (`s/lang.js`).

## 1. JUDGE items

| Item | Verdict | Evidence |
|---|---|---|
| D-R5 | Pass | On all three phones, at 1440 and at 1024, the Greek and the English of the note read as one size (`D-iPhone13-01-top`, `W1440-D-01`). Aquinas's Latin matches too (`D-iPhone13-12-by_aquinas…`). |
| D-B3 | Pass | `markOrig`, `markEnglish` and `quotedHTML` mark only exact substrings held in `quotes[].orig`, `.en` and `.aristotle[].gr/.en`, through `markSpan` or `indexOf`. There is no word-run matching against Aristotle's lines. |
| D-B4 | Pass | `lemmaCheck` (shared core) walks the lemma along the lines of the note's own range plus one line either side, from the data alone. There is no alignment data. The six D-H6 cases show correctly (`W1440-D-08-phil8`, simp-3 on the phone). |
| B-R6 | Pass | In the columns at 1440 and 1024, and in the phone stream, the Greek and the English read as one size (`B-iPhone13-05-bar-simp2`, `F14-02`). |
| B-U2 | Pass | At 1440 I picked 402a4 and used "Read it here" on Themistius 402a4–7, then scrolled to the end (`W1440-B-06`, `-07-scroll1…6`). Each head stays over its own column down to that column's end mark, and the end marks sit level. No head or rule is left over an ended column. Same at 1024 (`M-BU2-1024.png`). |
| B-B3 | Pass | Each of `p, l, c, order, open, ar, cm, len, exp, from, cur, at, off` changes the page at 1440. On iPhone 13 every key changes it except `open`, which the phone does not write (B-F4) (`s/bb3.js`). |
| B-B4 | Pass | `renderReading` keys its rows on `Math.max(u.f, p.f)`, the start line only. `alignRows` evens out the heights of cells in the same row. |

## 2. Items added or tightened in r9, checked by eye

| Item | Verdict | What I saw |
|---|---|---|
| D-C5 | Pass | Lens on ἀκρίβεια, Aquinas row: *Si vero consideretur … certior … Nihilominus tamen illa est melior …* is now in aq-1, as shown in the note (`D-iPhone13-12-by_aquinas…-b`). |
| D-F13 | Pass | Strip word ἀκρίβειαν, Enter, Escape: focus goes back to the strip word, on screen (top 136px). |
| D-F14 | Pass | "Open Themistius pp. 1–2, lines unchecked, part 1", "Open Philoponus 22,17", and so on. |
| D-U10 | Pass | At 1440 and 1024 the quoted-line panel sits at the foot of the window and stays clear of the header after a 600px scroll (`W1440-D-04-quote-y600`). |
| D-U11 | Pass | On every phone each "Open" shares the name line (`M-D13-c/d/e`, `M-DSE-a`). |
| D-H10 | Pass | Sheet and panel: "Philoponus writes πάντῃ δὲ πάντως χαλεπώτατόν ἐστι …", with χαλεπώτατόν ἐστι underlined and explained. Below it, only πάντῃ δὲ πάντως and λαβεῖν τινα πίστιν περὶ αὐτῆς are dotted (`D-iPhone13-05-quote-sheet`). |
| B-C6 | Pass in letter; spirit weak | From simp-3 at 1440, Themistius and Philoponus each show their head and "Still on 402a1–4, 22,17." on the first screen. Philoponus 22,17 itself starts 1,281px above and Themistius part 1 2,933px above (`s/c6.js`). The status is plain text, not a way to the note. I take no point, because the item names a status as enough and Conflicts lets alignment win. Making the status a link that brings the note in would serve the reader. |
| B-F14 | Met in letter only | See B-new-3. |
| B-H6 | Pass | The current phil-8 bar shows pale dashes on the ink fill on the phone and at 1440 (`crop-CH-i13-phil8b.png`). |
| B-U13 | Pass | No "Read in full" cuts a line on any phone or at 1440. |
| B-U14 | Pass | Passage 4 on SE: "not held here" sits in one opaque cell with no rule through it (`M-CH-SE.png`). |
| B-H9 | Pass | Passage 3, Themistius: "↑ a4–7 · ¶ runs on, no part matched · a10–13 ↓". No line is called silent. |

### 30 other items looked at, all met

- **D, Reading:** D-R1, D-R2, D-R3, D-R4, D-R7.
- **D, Comparison:** D-C1, D-C2, D-C3.
- **D, Functionality:** D-F5, D-F7, D-F12.
- **D, UI craft:** D-U2, D-U8, D-U9.
- **D, Scale and honesty:** D-H4, D-H5, D-H6, D-H9.
- **D, Restraint:** D-X2, D-X3.
- **B, Reading and Comparison:** B-R2 (four open: notice names Aquinas), B-C2, B-C3, B-C4.
- **B, Functionality, UI craft and Phone:** B-F7, B-F8, B-U1, B-U7, B-U11, B-P1, B-P4 (SE shows "‹ Back", allowed below 340), B-P9.
- **B, Scale and honesty:** B-H1, B-H3, B-H4, B-H7 (B's variant mark matches D's: `crop-variant-marks.png`), B-H8.

### Items met only in letter

- **B-F13** (Enter on a passage line leaves focus in the list). At 1440 the focus is on the list's heading, but the heading is hidden under the sticky band. See B-new-2.
- **B-F5** (Enter on a bar puts focus in that bar's note). Focus is in the note, but the note's citation line and lemma are hidden under the sticky bars. See B-new-2.
- **B-F14** (focus kept on the note after "Read in full"). Focus moves to "Show less", 700px below the window. See B-new-3.

## 3. New defects

### D

None that costs a point. Noted, no points:
- On the phone, "Open" in the lens loads the note but leaves focus on `body`. At 1440 focus goes to the new h1. A sighted reader does not see this.
- B's Back link returns D to the top of the note, not to the reader's scroll position. Browser Back keeps the position (y=1500 on iPhone 13).
- At 1440 and 1024 the quoted-line panel covers the note's Quotes, Reports and Next while open. Hide closes it.

### B

**B-new-1. Bars do nothing for an open commentator who is not shown side by side.** (Functionality)
1. Open D at 1024: `r9/D/index.html#by=philoponus&note=phil-1`. Click Compare.
2. B opens `open=philoponus,themistius,simplicius` and shows two columns, with "Also open, not shown side by side: Simplicius (?)". His chart row still says "Close ⌃".
3. Click the 6,35 bar, or focus it and press Enter. The bar turns black and `cur=simp-2` is written to the hash. Nothing else happens: the page does not move, 6,35 appears nowhere, and by keyboard focus falls to `body`.

This is the default state at 1024 after Compare from every note I tried (phil-1, them-1-p1, simp-2). It also happens at 1440 with four open (aq-1 bar). A bar for a note that cannot be shown should bring that commentator in as a column, or say why it cannot. (`s/bj3.js`, `s/bj4.js`, `s/bj5.js`; `BJ3-1024-after.jpg`)

**B-new-2. Jumps from the top of the page land 93px too far, under the sticky bars.** (Functionality; B-F5 and B-F13 met in letter only)
1. 1440 or 1024, fresh page `#p=1&c=themistius,philoponus,simplicius&open=…`, at the top. Click or press Enter on any chart bar.
2. The note's top lands at 102px. The sticky Aristotle band and the column heads end at 187px, so the citation line ("402a2–3 · In De an. 6,35 …") and the red lemma are hidden. Only the descenders of the lemma show under the head (`BJ-1440-simp-2.jpg`).
3. Same page, click line 402a2 or press Enter on 402a3 in Aristotle's lines. The "Who comments on" heading lands at 89px and the first commentator's row at 120px, both under the band, which ends at 149px. Focus is on that hidden heading. The list then reads as if the first commentator were silent. With Philoponus first, the 402a3 list shows only Themistius, Simplicius and Aquinas (`K-09-line-a3.jpg`, `WL-1440-p1-402a2.jpg`).

The same steps taken after scrolling 250px land correctly (195px), as do arrivals from D. The cause appears to be `scrollUnder` measuring the sticky bars while the compact strip is still hidden at the top of the page. It misses the strip's 93px. (`s/barjump.js`, `s/barjump2.js`, `s/wl.js`)

**B-new-3. "Read in full" sends focus 700px off screen.** (Functionality; B-F14 met in letter only)
1. At 1440, open `#by=philoponus&note=phil-1&len=short&cm=both&ar=both`. Focus phil-1's "Read in full" and press Enter.
2. The note opens in place, but focus moves to "Show less" at the note's foot, 1,616px from the top of a 900px window. No focus ring is on screen (`F14-02.jpg`).

D-F13 already treats focus sent to a control at the foot of the note, off screen, as a failure. Keeping focus on the toggle's place at the top of the note, or on the note itself, would meet both.

**B-new-4. On arrival from D, every phone shows a cut-off fragment of the chart key under the header.** (Phone)
1. On iPhone 13, SE or Pixel 7, open D on them-1-p1, phil-1 or phil-8 and tap Compare.
2. The first screen shows a 12px strip between the header (ends at 48px) and the passage band (starts at 60px). Half-letters of the chart key show in it: "here", "in a lemma: the lemma differs from Aristotle's text here", "notes held on 402a1–7 only)".

This happens in 9 of the 12 arrivals I made. It is the first thing the reader sees. The band reaches its stuck position only after a 12px scroll (`A-montage-top.png`, `s/a2.js`).

**B-new-5. On the SE, two Settings controls overflow their frame.** (UI craft)
1. On iPhone SE, tap Settings in B.
2. The Aristotle and Notes groups have a 182px frame, but their buttons run to 307.6px and 318.3px against a frame edge at 304px (`s/se3.js`).
3. In Notes, the frame's right border runs through the "h" of "English" (`crop-SE-settings2.png`). With English pressed, the black fill sticks out 14px past the rows above and below (`crop-SE-settings-en.png`).

The groups fit on iPhone 13 and Pixel 7.

Noted, no points:
- At 1440 with First lines, a short first paragraph leaves a hole of two blank lines above "Read in full" (Themistius, Simplicius in `F14-02`). Previews show the original language only, even with Notes on Both.
- Settings on the phone says "Only the lemma is in this reader so far" where D says "Only the lemma of this note is held here, not its text". The two could share one wording.

## 4. Scores

A point is withheld only for a RUBRIC item that fails in letter or spirit, or for a reproducible defect above. Phone counts double.

### D, one commentary as a book

| Criterion | Score | Withheld | Cite |
|---|---|---|---|
| Reading | 10 | 0 | |
| Comparison | 10 | 0 | |
| Functionality | 10 | 0 | |
| UI craft | 10 | 0 | |
| Phone (×2) | 10 → 20 | 0 | |
| Scale and honesty | 10 | 0 | |
| Buildability | 10 | 0 | |
| Restraint | 10 | 0 | |
| **Total** | **90 / 90** | | |

### B, commentaries compared

| Criterion | Score | Withheld | Cite |
|---|---|---|---|
| Reading | 10 | 0 | |
| Comparison | 10 | 0 | |
| Functionality | 7 | 3 | B-new-1 (dead bars for a commentator not side by side); B-new-2 (jumps land under the sticky bars; B-F5 and B-F13 in letter only); B-new-3 (focus off screen after Read in full; B-F14 in letter only) |
| UI craft | 9 | 1 | B-new-5 (SE Settings segments overflow their frame) |
| Phone (×2) | 9 → 18 | 2 | B-new-4 (chart-key fragment under the header on arrival from D, every phone) |
| Scale and honesty | 10 | 0 | |
| Buildability | 10 | 0 | |
| Restraint | 10 | 0 | |
| **Total** | **84 / 90** | | |

### What B needs to reach 90

1. A bar for an open commentator who is not side by side should bring him in as a column, for example by swapping him with the column furthest from the bar's line, or by telling the reader what to close. A bar should never mark itself current and stop there.
2. In `scrollUnder`, measure the sticky bars as they will be after the scroll. The compact strip should count even while it is hidden at the top of the page.
3. After "Read in full", keep focus at the top of the note, on the toggle's place or on the article, and keep it on screen.
4. On arrival on the phone, scroll the extra 12px so that the passage band is stuck under the header, or give the key's last line a margin that keeps it clear.
5. Let the Settings segmented groups shrink to fit at 320px, for example with `minmax(0,1fr)` columns and smaller side padding, or let them wrap.
