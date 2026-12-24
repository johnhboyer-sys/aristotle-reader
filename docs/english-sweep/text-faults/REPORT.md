# Faults in the English texts, mended against the prints (2026-12-24)

The Bekker audits listed words lost, repeated or garbled in our copies. Each was looked up in a scan of the printed book; then every translation was
compared with its print, stops and list numbers included. **326 places mended in 28 translations**, each with its scan in
`sources/english-corrections.json`. Not deployed.

## Counts

| | Mended | The print has it too | No print to settle it |
|---|---|---|---|
| Listed by the audits or in the brief (113) | 48 (49 entries) | 65 | 0 |
| Found by the wider search | 277 | see below | 4 |

80 of the 326 were read on the page image; 246 rest on the scans' own text (two scans of the edition agree for 214). By kind: 206 stops, marks and capitals,
57 changed words, 47 lost words, 9 stray or doubled, 7 spacing. 91 change the number of words.

Worst: Pol. 1266b34 (a line and a half garbled); EN 1121a ("and falls short in" lost); HA IX.37 ("In marine creatures, also, one" twice);
Meta. 1002a ("generation and instruction" for "destruction"); Pol. 1286b ("have guards" for "gave guards"), 1298b ("party" for "partly"), 1335a ("in-developed"
for "ill-developed"); Cael. 308a ("and absolute lightness" lost); "he" for "be" nine times in the Metaphysics.

## Listed, but the print has them: left alone

- **GA** 743a35, 748b16, 756a23, 757b13, 758a3, 758b26, 758b32, 759b34, 762b15, 762b21, 767a30 ("medical condition"), 771b1, 780a5, 781a35, 783b21 ("this phenomena"), 788b14 ("found").
- **HA** 487b4, 488a27, 490a1 (the list ends there), 490b21, 496b22, 498b9, 499a26, 499b31, 502b1, 505a8 ("Morever"), 505a33 (the dots and the repeat), 506a18, 509a21, 513a30, 517a9 (a dash), 517a25,
  517b18, 521a24, 521b33, 525a26, 532b12, 533a8, 540a29, 540b10, 541a12, 541a24, 542b9, 543a24, 549b10 ("less then"), 555a17, 558a31, 559a11, 562a7, 562a26 ("yokes"), 566b3, 567a12, 567a13, 568a24,
  573a7, 575a20, 575b14, 576b20, 578a19, 579b22, 582b3, 582b27, 586a3. (492b13, a dash, and 585a26, a chapter break, are not counted.)
- **Ellis** III.5 "there will no inconvenience".
- The Greek slips in the GA and HA list (718b10, 765b18, 491a10, 548a11, 551b3, ς inside words) are for the Greek text, not this job.

## Slips of the print where our copy already reads better: left alone

Pol. 1328b25 (print "ought to share is every sort"), Pol. 1274a25 ("the first people who"), Meta. 1057a1 ("for if is fewer"), Phys. 219a20 ("in motion identical"), Phys. 234a5 ("is such that that there").
The print's own, and ours too: Bouchier APo. I.6 no stop after "premises"; MM II.11 "the way, For"; Prob. VI.4 and XVI.13 no closing stop; Rh. Al. 5 "possible,it".

## Open: what to look up

| Place | Ours | Likely | Where |
|---|---|---|---|
| Owen, APr. II.9 | "by contradiction, For let A" | a full stop, or "for" | `organonorlogicalt01aris`, the line has a note mark in both scans |
| Owen, Top. VIII.1 | "when this. is assumed that also, is assumed" | "when this, is assumed, that also is assumed" | `bub_gb_cm4TmBSZEn8C`, note marks again |
| Taylor, Cat. 2 | "of any subject By being" | a full stop | Taylor 1812 (our text was read from the page; look again) |
| Taylor, Int. 10 | "truly affirmed For instance" | a full stop | the same |

Not compared: **Fyfe's Poetics** (ours is the 1932 revision; the scan is of 1927, a different text), Taylor beyond the tests above, and **Ostwald** (in copyright, no scan; another branch has his stray numbers).
About **230 commas** that both scans print and ours lacks were left: `sweep/BRIEF.md` mends a comma only where the sense turns on it. The archive's "(See diagram.)" (HA, Meteor., Meta., EN) is its own addition, left.

## Hyphens for dashes: counted, none changed

Where the scan prints a dash. A low count: a pair is counted only when the scan's dash was read.

| Translation | Two words joined ("exercise-and") | Hyphen and a space ("parts- one") |
|---|---|---|
| meta-ross | 442 | 2 |
| phys-hardie | 261 | 3 |
| rhet-roberts | 221 | 17 |
| apo-mure | 234 | 2 |
| gc-joachim | 197 | 5 |
| ross | 142 | 44 |
| pol-jowett | 4 | 138 |
| ha-thompson | 120 | 0 |
| poet-butcher | 0 | 92 |
| cael-stocks | 76 | 0 |
| apr-jenkinson | 60 | 0 |
| top-pickard | 44 | 0 |
| pa-ogle | 39 | 0 |
| sr-pickard | 31 | 3 |
| mete-webster | 31 | 0 |
| sens-beare | 3 | 15 |
| juv-ross | 14 | 0 |
| ma-farquharson | 0 | 9 |
| mem-beare | 9 | 0 |
| somn-beare | 8 | 0 |
| ee-solomon | 4 | 0 |
| insomn-beare | 4 | 0 |
| cat-edghill | 2 | 0 |
| int-edghill | 2 | 0 |
| long-ross | 2 | 0 |
| ia-farquharson | 1 | 0 |
| **All** | **1951** | **330** |

Ellis's were not dashes. His print has a semicolon or colon in those places (18 of them), so they were mended.

## What moved with the text

- `changes.tsv`: every change by translation, slot, book, chapter, line, **word number** (in the text before, counted from 0, words as the reader counts them) and words added or removed.
- Gloss maps, per-book maps and anchors were moved by the tools in `../apply/`; every anchor phrase found once before is still found once. SE's `paragraphs.yaml` is gone: with its full stop back, the source gives that paragraph.
- Level columns: `level.py`, run once from main's files (`level-shift.json` has the runs). If a later branch changes `pipeline/data/level`, start from its files and run it once. `--check` fails until it is done.
- Word links (not on the site) are not moved; `level-shift.json` is what they need.
- **The audits' proposed files** quote 33 phrases that these changes touch, and must be re-read there (`audit_phrases.py` lists them):

- pol-ellis: 1252b15, 1272a10, 1272a35, 1299b35
- pol-jowett: 1263a20, 1269b15, 1272b30, 1273b1, 1275b25, 1284b10, 1293b30, 1307b35, 1336b1
- ga-platt: 718a20, 754a10, 780a30, 783a15
- ha-thompson: 493b5, 506b15, 510a35, 527a5
- meta-ross: 1012b35, 1048a1, 1084a25
- phys-hardie: 220a1, 238a20
- gc-joachim: 328a20, 336b20
- ia-farquharson: 708b30
- insomn-beare: 459a15
- ma-farquharson: 702b10
- pa-ogle: 646a30, 660a5

## Checks

- The new parse is the old one with exactly the 326 recorded changes (`../apply/verify.py`).
- Pipeline tests 4,745 passed. Scripts 321 passed. App 255 passed, 1 failed; shared 2,205 passed, 4 failed: all five want the whole built corpus or `/private/tmp` (HANDOFF-ENGLISH 8). Two timing tests failed under load and pass alone.
- The 26 works touched were built before and after (`check_build.py`): 1.84 million English words, 34,791 markers, Greek and all else the same. The full site and link gate were not run.
- Three placed numbers changed because the column starts are estimates that snap to a full stop: APr. 54a35 now stands on its phrase; **APo. 83b5 lost its place and is estimated** (the false stop we removed had held it); Phys. 226b35, never on its phrase, fell on another sentence. The audits' own column starts cure all three.

## Files

`fulldiff.py` (words and stops against a scan), `level.py`, `check_build.py`, `audit_phrases.py`, `changes.tsv`, `level-shift.json`.
