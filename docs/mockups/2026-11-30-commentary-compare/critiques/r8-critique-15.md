# Critique 15: r8/D (book view) and r8/B (compare view)

## Method

- Playwright 1.63 in Chromium with `devices['iPhone 13']`, `['iPhone SE']` and `['Pixel 7']` and `locator.tap()`, then 1440×900 and 1024×768 with the mouse, and 1440 with the keyboard only. WebKit is not installed, so the iPhone profiles ran in Chromium.
- 196 screenshots are in `r8/t15/`. I looked at every one that carries a step, including the contact sheets (`SHEET-*.jpg`). Scripts are in `r8/t15s/`.
- Playwright 1.63 has no `page.accessibility.snapshot()`. I used `locator.ariaSnapshot()` for the same tree (`r8/t15s/ax.txt`).
- `node accept2.js r8`: ALL 121 PASSED, exit 0, accept.js (X-1) included (`r8/t15s/accept2.log`).
- No page scrolls sideways or throws a script error at any size.
- The shared core is byte-identical in D and B and unchanged from r7.

## 1. JUDGE items

| Item | Verdict | Evidence |
|---|---|---|
| D-R5 | Pass | Greek 17.5px, English 17px, both Literata. On screen the lowercase of the two reads as one size (`D1-iPhone13-02`, `KD2-04`). |
| D-B3 | Pass | `markOrig`, `markEnglish` and `quotedHTML` mark exact substrings from `quotes[].orig`, `.en` and `.aristotle`, by `indexOf`. No word-run matching. The quote sheet dots πάντῃ δὲ πάντως … αὐτῆς and leaves ἐκείνην καὶ τοῖς ζῴοις ὑπάρχειν plain (`D4-SE-q-01`). |
| D-B4 | Pass in spirit | `lemmaCheck` is unchanged from r7. It reads the note's range plus one line each side. The extra line keeps μᾶλλον in simp-2 from being marked. It uses Bekker ranges only. |
| B-R6 | Pass | Greek 17px and English 16.5px on the phone, 16.5px and 16px at 1440. They read as one size (`B1-iPhone13-10`, `KB3-B-03`). |
| B-U2 | Pass | 1440 and 1024: pick 402a4, "Read it here" on Themistius 402a4–7, scroll. The Philoponus head leaves when its column ends. The Themistius and Simplicius heads stay only over their own columns, down to their end marks (`U2-1440-02` to `-10`, `U2-1024-*`). |
| B-B3 | Pass | Each hash key changes the page on both layouts (`t15s/bb3.js`). `open` is not written on the phone. |
| B-B4 | Pass | `renderReading` keys rows on `Math.max(u.f, p.f)`. `alignRows` only equalises cell heights within a row. |

### The note text as the "Read in full" button (B)

Sound for touch. Weak for the keyboard. Unsound for screen readers.

- **Touch.** The target is the whole preview, 358×76 on iPhone 13 and 288×76 on SE. Nothing else sits inside it. A tap anywhere opens the note and keeps it under the bars.
- **Keyboard.** One tab stop per note and a clear focus ring are good. But Enter replaces the button with the full note, and focus falls to `body`. The next Tab goes back up to the column's Close. "Show less" does the same. See B-new-1.
- **Screen readers.**
  - The button's name is its `aria-label`, "Read Philoponus 21,8 in full". A button's contents are not read, so the Greek first lines are silent. A screen reader user can no longer compare openings.
  - `aria-expanded="false"` never turns true, because the button is removed.
  - The visible label "Read in full" is not a run of words in the name, so a voice command "Read in full" may not find it (WCAG 2.5.3).

A plain fix keeps the preview as text, makes "Read in full" its own button with that name, and moves focus to the opened note. The note already has `tabindex="-1"`.

## 2. AUTO items checked by looking (48)

All items marked "added r8" or "tightened r8" are included.

**Met only in letter:**

- **B-C6 (added r8): letter only.**
  - At 1440, five of 18 arrivals open the second and third columns with nothing in them on the first screen: phil-2, phil-4, phil-7, phil-10 and simp-3.
  - simp-3 is the rubric's own example. It still shows Simplicius alone. The other heads are gone, and the right two thirds of the screen are blank (`K1440-B-simp-3-01`, `K1440-B-phil-2-01`, `K1440-B-phil-4-01`).
  - Philoponus 22,17 and Themistius part 1 sit about 3,000px above, in the 402a1 row.
  - The check passes because it counts a column whose top lies above the screen.
  - At 1024, the same five show the same thing, and so does them-1-p2 (`t15s/c6.js`).
- **B-H6: letter only on arrival from a lemma-only note.**
  - The r8 fix for B-U12 fills the current bar with ink.
  - Its border is still `dashed`, but in ink on an ink fill, so no dash shows (`t15s/cb.js`).
  - From phil-5 to phil-10 and aq-2, the bar of the note you came from looks like a full excerpt (`B4-iPhone13-phil-8-01`, `B4-iPhoneSE-aq-2-01`). The key still says "dashed: lemma only".
- **B-F13 (added r8): met for the three named actions, failed in spirit.** "Read in full" and "Show less" by keyboard drop focus to `body` (B-new-1).
- **B-U13 (added r8): met by looking, but the check now examines nothing.** The label sits in the third line's slot and no glyph straddles its top (`B3-iPhone13-both-el-phil-1.png`). The check skips text inside the button, and all the text is now inside it.

**Met:**

| Item | Evidence |
|---|---|
| D-U8 (r8) | "ALSO ON 402a1" (`D1-iPhone13-04`); "QUOTED: DE AN. 402a10–11" (`D4-SE-q-01`). |
| D-U9 (r8) | 1024 after the 402a10 tag: εἴδησιν, ἀκρίβειαν, ἱστορίαν have a solid grey underline; the quoted words have red dots (`D4-1024-01`). |
| D-P5 (r8) | Every lens link is 44px tall on all phones; "Open that note" is 106×44 (`t15s/d2.js`). |
| D-X3 (r8) | The lens head is "Lens · Summaries are the editor's". There is no sentence below it (`D1-iPhone13-06`). |
| B-U11 (r8) | "HOW EACH DIVIDES 402a1–4" (`B1-iPhone13-05`). |
| B-U12 (r8) | The phil-8 and aq-2 current bars read white on ink. |
| B-R3 (r8) | As B-U12. |
| B-C3 (r8) | Every phone bar label shows a range ("↑ a9–10 27", "a10–11 28"). |
| B-F5 (r8) | One tab stop for the chart. Arrows, Home and End move between bars. Enter puts focus in that bar's note (`KB2-B-01`). |
| B-H7 (r8) | περὶ ψυχῆς in simp-3 has a solid red underline. The key says "underlined in a lemma: the lemma differs from Aristotle's text here". |
| B-P8 (r8) | Two whole English lines on SE (`B3-iPhoneSE-en-el-simp-2.png`). |
| B-P9 (r8) | On SE passage 4, "402a10" is clear of ἐκείνην (`B4-iPhoneSE-p4-01`). |
| D-R3 | Only the quoted words are dotted. |
| D-F3 | From a word button. |
| D-F5 | Escape on the quote returns to its tag. |
| D-F7 | Skip link. |
| D-F8 | Headings. |
| D-U2 | One contents heading. |
| D-U6 | The SE lens top is about 19%. |
| D-P1 | |
| D-P2 | |
| D-C1 | |
| D-C2 | |
| D-C3 | |
| D-H1 | |
| D-H2 | |
| D-H4 | |
| D-H5 | |
| D-H9 | |
| D-F12 | |
| B-C2 | |
| B-P4 | |
| B-R5 | |
| B-U1 | |
| B-U3 | |
| B-H1 | |
| B-H3 | |
| B-H8 | |
| B-F6 | |
| B-F7 | |
| B-R2 | 3 columns at 1440, 2 at 1024. |

## 3. Use as a scholar, and new defects

I read phil-1 and them-1-p1 in D on all three phones and used the lens on all three words. I opened the quoted line, contents, commentators and Text. I went to B by Compare, picked a2, read simp-2 in full and went back. I then repeated this at 1440 and 1024, and at 1440 with the keyboard only (`KD*`, `KB*`). The reading itself is calm and sure on every phone. These defects remain.

**D-new-1. The lens returns focus to a hidden button.** (D, Functionality)
1. Go to 1440 or 1024, phil-1.
2. Tab to ἀκρίβειαν in the Aristotle strip ("Lens on ἀκρίβεια") and press Enter. Focus goes into the lens, as it should.
3. Press Escape, or click Close.
4. Focus lands on the word button "ἀκρίβεια a2" at the foot of the note, 1,930px down and off screen. It does not return to the strip word.
5. The next Tab scrolls the page 1,174px down. For ἱστορία, the next Tab goes to `body` (`t15s/kd3.js`).

D-F3 is met only because it starts from the word button.

**D-new-2. The quoted-line panel slides over the header.** (D, UI craft)
1. Go to 1440 or 1024, phil-1, and click the 402a10 tag.
2. Keep reading: scroll about 600px.
3. The panel is `position:absolute; z-index:35`. It rides up over the sticky header and strip.
4. At 1024 it covers all six language buttons. At 1440 it covers "Greek" and the work title (`D4-1024-02-quote-y600`, `D4-1440-02-quote-y600`, `t15s/qp.js`).

**B-new-1. "Read in full" and "Show less" drop focus.** (B, Functionality)
1. Go to 1440, `#by=philoponus&note=phil-1&len=short`.
2. Tab 18 times to Philoponus 21,8's preview and press Enter.
3. Focus goes to `body`. The next Tab lands on the column's Close.
4. "Show less" does the same.
5. On the phone, VoiceOver loses its place the same way. Its preview is silent, as described above.

Steps and shots: `t15s/kb2.js`, `KB3-B-02`, `KB3-B-03`.

**Noted, no points.**
- D lens, iPhone 13 and 1024: the Aquinas head is longer in r8 ("n. 3–6 · on Moerbeke's historia"). It wraps, and "Open" sits alone on a second 44px line (`D1-iPhone13-13`, `D3-d1024-02`). Themistius does the same on SE.
- D lens rows are plain text with three links each named "Open". A screen reader's link list cannot tell them apart.
- In the quote sheet, the quoted words are marked only by the dotted line, and the tree does not mark them. "Dotted: the words the note quotes" means nothing to a screen reader.
- B at 1440, First lines: the box is a fixed 159px. Themistius part 1's four-line paragraph leaves a gap above "Read in full" and fades its own last line (`KB3-B-02`).
- B chart: the bars have no group role or hint that arrow keys move between them.

## 4. Scores

Each withheld point cites a failing item or a defect above. Phone counts double.

### D, one commentary as a book

| Criterion | Score | Withheld and cite |
|---|---|---|
| Reading | 10 | |
| Comparison | 10 | |
| Functionality | 9 | 1: D-new-1 (lens focus returns off screen; D-F3 met only from the word button) |
| UI craft | 9 | 1: D-new-2 (quoted-line panel covers the header controls) |
| Phone (×2) | 10 → 20 | |
| Scale and honesty | 10 | |
| Buildability | 10 | |
| Restraint | 10 | |
| **Total** | **88 / 90** | |

### B, commentaries compared

| Criterion | Score | Withheld and cite |
|---|---|---|
| Reading | 10 | |
| Comparison | 9 | 1: B-C6 met in letter only (simp-3, phil-2, phil-4, phil-7, phil-10 show one commentator on the first screen) |
| Functionality | 9 | 1: B-new-1, B-F13 failed in spirit (focus to `body` after "Read in full" and "Show less"; preview silent to screen readers) |
| UI craft | 10 | |
| Phone (×2) | 10 → 20 | |
| Scale and honesty | 9 | 1: B-H6 met in letter only (the current lemma-only bar's dashes are ink on ink) |
| Buildability | 10 | |
| Restraint | 10 | |
| **Total** | **87 / 90** | |

### What reaches 90

**D:**
- Return focus to the control that opened the lens, whether a strip word or a word button.
- Keep the quoted-line panel below the header's stacking level, or close it when it scrolls under the header.

**B:**
- On arrival, scroll to the top of the row that holds the came-from note's neighbours when they start earlier, or name the neighbours above the note.
- Keep "Read in full" a separate button over the preview text. Move focus to the opened note, and back to the preview after "Show less".
- Draw the current lemma-only bar's dashes in paper, or inset a dashed paper rule.
