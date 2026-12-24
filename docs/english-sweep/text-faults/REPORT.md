# Faults in the English texts, mended against the prints (2026-12-24)

The Bekker audits listed words lost, repeated or garbled in our copies. Each was looked up in a scan of the printed book; then every translation was
compared with its print, stops and list numbers included. **590 places mended in 33 translations** (357 to begin with, 59 after the last works' faults came in, 174 after the Organon's and Poetics' lists: see "The second look" and "The third"), each with its scan in
`sources/english-corrections.json`. Not deployed.

## Counts

| | Mended | The print has it too | No print to settle it |
|---|---|---|---|
| Listed by the audits, the brief or the managing session (142) | 54 (55 entries) | 88 | 0 |
| Found by the wider search | 302 | see below | 4 |

Of the first 357, 209 were read on the page image, among them every one that touches a word or a list number. The other 148 are
stops, marks and capitals on which two scans of the edition agree. No mend had to be undone. By kind: 235 stops, marks and capitals,
57 changed words, 47 lost words, 9 stray or doubled, 9 spacing. 92 change the number of words.

Worst: Pol. 1266b34 (a line and a half garbled); EN 1121a ("and falls short in" lost); HA IX.37 ("In marine creatures, also, one" twice);
Meta. 1002a ("generation and instruction" for "destruction"); Pol. 1286b ("have guards" for "gave guards"), 1298b ("party" for "partly"), 1335a ("in-developed"
for "ill-developed"); Cael. 308a ("and absolute lightness" lost); "he" for "be" nine times in the Metaphysics.

## Which edition our copies follow

The question is whether a "mend" could be another edition's wording. Three translators have more than one edition. Our
text as it stood before the mends was compared word by word with two scans of each, reading only the places where the editions differ.

| | Our copy follows | Has that edition's wording against the older one | Has the older wording against it |
|---|---|---|---|
| Jowett, *Politics* | Ross's revision, Oxford 1921, in American spelling | 1,271 places | 0 |
| Ross, *Metaphysics* | the second edition, 1928 | about 3,800 places | 0 |
| Butcher, *Poetics* | the fourth edition | about 140 places, some of them scan slips | 0 |

- The comparison also printed 64, 267 and 6 places where our text seemed to side with the older edition. The three lists were
  read through: broken or joined words, page headings and footnotes in the scans, and spelling. None is a difference of wording.
- Jowett's older text was read in the 1885 Clarendon edition (`politicsofaristo01arisuoft`) and the 1908 reprint (`aristotlespoliti00arisuoft`); Ross's in two scans
  of 1908 (`workstranslatedi08aris`, `worksaristotle08arisgoog`); Butcher's in the third edition (`in.ernet.dli.2015.93185`, `dli.bengal.10689.14220`) and the first.
- "most able", "have guards" and "mental wisdom" are in none of the Jowett editions: 1885, 1908 and 1921 print "most liable", "gave" and "wisdom".

## The second look: the last works' faults, and why the first missed a lost ending

**Problems XVI.13** ended in mid-sentence at "it stops alike the moving". The print goes on for 76 words over a page turn, and
they are back. `fulldiff.py` skipped any run of more than 60 scan words with nothing of ours opposite, which was meant
for footnotes; a long loss looks the same. `lost.py` has no such limit and tells notes by their smaller type. With XVI.13 cut as it was, it lists it.

- **Every translation was searched again with it** (55, against one or two scans each; Fyfe's scan is another edition, Taylor and Ostwald have none here).
  XVI.13 is the only lost passage of five words or more. No other chapter ends in mid-sentence; Problems VI.4 has no stop in the print either.
- **Problems XXXI.24** has lost nothing: Forster's print ends where ours does, with no English for the last clause.
- **Two scans can share one misreading.** "because *a* beginning" (Prob. 941a10) and "made *a* sound" (921b30) had lost their "a" because it stands beside a margin
  number and both scans read "10a", "30a"; "movement allows" and "revered as sacred" are set so tight that both read one word; "-and coughs", "-rushes", "-into" and "-The causes" are specks on
  the page. Each kind was then looked for by itself in every translation.
- **One scan can be blank where the other is right.** The rule that two must agree hid "Folly's … *rightly* begin alike" (we had "lightly"), "or '*if* the sons of Tyndareus" (Rhetoric II.23), "'*my son*,' 'so and so's son'"
  and "whilst" (Politics II.3, IV.15). Now one scan is enough to raise a place when no scan supports us; the page decides.
- Also mended: garbled Greek in English letters in the Rhetoric ("peperhasmeuou" for peperasmenon, and 15 more); Ellis's "sesumnetes", "lapygi", "xeugitai"; "homceomerous" and "egual" in the
  Physics; 22 compounds that had lost their hyphen and were no longer words ("closepacked", "selforiginated"); stray marks and spaces in the Economics.

**The audits' list for the last works (about 200 rows, read at `claude/bekker-audit-ga-ha` 149b1e1e).** Nearly all are what the print has, so they are Forster's own readings, or his printer's slips, and stay: every line that differs from the Greek in sense; "a centuated", "y a flute" (the letter is missing in both copies seen), "foursided",
"middled-aged", "Why is that the feet", "Why it is that", "get its name", "by process of", "does possess moral character", "(nete" with its bracket, "the root is is heavier", "of the nature of which we". "Heilenia", "Antariates", "for in those parts because", "colours, as also does . . ." and the rest of the rows for the volume VI works are printed so too. Not touched: slips in the Greek.

Left as they are, and counted: spaces before a stop, thin in the print (Mechanics 35, De Audibilibus 18, De Lineis 15); ordinary compounds our copies join and the print hyphenates (Peters "warship", "moneymaking", Butcher "nonsignificant",
Jowett "guardhouses", "taxpayers": about 60 places). Printer's slips kept in Bouchier ("rectlinear", "invarably", "specificially"), Wallace ("sensient") and Taylor ("eveidnt").

## The third: quotation marks, two tables, and two cuts of the first sweep undone

The lists for the Topics, Sophistical Refutations and Poetics (`claude/bekker-audit-physics-caelo`, `bekker-audit-top-se-poet/FAULTS.md`), and two places in the De Interpretatione.

- **Quotation marks: 162 places.** The archive's copy lost many opening marks and turned footnote numbers into closing ones. Each word's marks were set
  against two scans, in every translation that has two; a change was taken only where both agree *and* it repairs an unpaired mark in our text.
  Unpaired marks in the Topics fell from 98 to 32, the Refutations 53 to 30, Joachim 69 to 31. Every added mark was then checked for its partner; that showed one half-mended pair (Meta. 1012a35, now closed) and three marks
  in Joachim's quotation from Leucippus (GC I.8) that the print only repeats at the head of each line, withdrawn. What is left is partly double marks for verse, set the archive's way (Rhetoric, Politics), and partly not settled.
- **De Interpretatione 10 and 13: the tables.** Our copy ran straight across the two columns ("that it that it should be. should be.") and drew the diagonals with strokes and an X. The words now stand column by column, as printed.
  `table.py`, run after `level.py --record`, sends each Greek word to its own column.
- **Letters lost:** "A" three times in the Refutations (17, 19, 30) and once in 6; β in Topics VII.3 (written b, as our copy writes α a).
- **Two entries of the first sweep were wrong and are withdrawn.** SE 178a and 179a print "*in a manner in which*", "*in a way in which*" in italics; the scan's text cannot read them, and the sweep had cut the "in". The other
  single-word cuts of that sweep that could be the same mistake (nineteen) were looked up: 16 read on the page and right, SE 178a wrong, and two (Phys. 203b, Meta. 1072a) resting on the scans' text as before.
- **As the print has them, left:** Topics I.9 (no "quantity"), V.6 "1:2 … 2:1", V.7 "the 'becoming' the one be", V.4 "either never", III.2 "raised suppose" and "are themselves also desirable", IV.6 "on the other, the species", VI.6 "'Virtue is a good or noble state:", VI.13 end, VII.1 "predicted",
  VIII.2 "each others'", VIII.5 "other's opinions", VIII.11 "conclusions", VIII.13 "one other", I.15 "have been had", IV.5 "wonderment the astonishment"; Refutations 13 "snub-ness", 22 "questions", "slow" quick', 23 "by itself.' Does" and "singly? 'Yes", 25 "things be of use", 34 "sophistry (sophistic)".

### Fyfe's Poetics: nothing touched

Ours is the 1932 revision. The Archive has it only in a lending copy (`aristotlepoetics0000fyfe`, a 1960 printing) that does not open from here; the open scan is of 1927, another text. To look up there:

| Place | Ours | Likely |
|---|---|---|
| ch. 3 | "round the villages( κῶμαι)" | "villages (κῶμαι)" |
| ch. 6 | "with out character-study"; "song making" | "without"; "song-making" |
| ch. 13 | "falls into the fortune"; "many … of his end" | "misfortune" (1927 has it); a word lost |
| ch. 16 | "shuttle In Sophocles’" | "in" |
| ch. 17 | "was was made"; "Carcinus" beside "Carcinos" | "was made" |
| ch. 21 | πόληος for πολέως | πόλεως |
| ch. 22 | "small. with He set"; "by pleading rare word" (ch. 25) | a stray stop; words or marks lost |
| ch. 20-22, 25 | verses and words without quotation marks | italic lost |
| ch. 26 | "epic —it"; "actor’s poses" | "epic—it"; "actors’" |

## Listed, but the print has them: left alone

- **GA** 743a35, 748b16, 756a23, 757b13, 758a3, 758b26, 758b32, 759b34, 762b15, 762b21, 767a30 ("medical condition"), 771b1, 780a5, 781a35, 783b21 ("this phenomena"), 788b14 ("found").
- **HA** 487b4, 488a27, 490a1 (the list ends there), 490b21, 496b22, 498b9, 499a26, 499b31, 502b1, 505a8 ("Morever"), 505a33 (the dots and the repeat), 506a18, 509a21, 513a30, 517a9 (a dash), 517a25,
  517b18, 521a24, 521b33, 525a26, 532b12, 533a8, 540a29, 540b10, 541a12, 541a24, 542b9, 543a24, 549b10 ("less then"), 555a17, 558a31, 559a11, 562a7, 562a26 ("yokes"), 566b3, 567a12, 567a13, 568a24,
  573a7, 575a20, 575b14, 576b20, 578a19, 579b22, 582b3, 582b27, 583a30, 586a3, 590b4 (the bracket too), 594b31, 596b4, 597b13, 598a27, 602a9, 605a14, 605a29 ("a costive"), 606a9, 607a16, 607a25, 609a2, 611a8 (a chapter break),
  611b23, 615b13, 616b27, 617a21 ("the Illas"), 618b20, 622a29, 624b32, 629b24. (492b13, a dash, and 585a26, a chapter break, are not counted.)
- **Ellis** III.5 "there will no inconvenience".
- **PA III.10/11.** Ogle prints "The purposes, then, for which the viscera severally exist … differ from other parts." at the end of chapter 10 (`worksofaristotle05arisuoft` and
  `worksofaristotle0005jasm_g6c9`). Our copy is right; the Greek edition divides the chapters a paragraph earlier.
- The Greek slips in the GA and HA list (718b10, 765b18, 491a10, 548a11, 551b3) are for the Greek text, not this job; see the next section.

## Our Greek: reported, not changed

- **ς inside a word (πρεςβυτάτας, ὥςπερ): our own processing.** No word in `corpus/greek/` has it. 370 lines there, in 37 works, end in ς and a hyphen, as an edition prints a word cut
  at the line end (HA 546a4 "πρες-"). `_rejoin_hyphens` in `stage1_greek.py` joins the halves and keeps the ς. The 25 works compared show 292 such words. HA has most (81 lines), then Prob. 29, Pol. 22,
  PA 21, Cael. 19, EN 17, Top. 17. One line of code would mend them all.
- **In the source files themselves** (`corpus/greek/`): HA 491a10 συρβεβηκότα, HA 548a11 κανούμενοι, GA 718b10 νῦ (the next line opens δὲ), GA 765b18 τότους, HA 551b3 τρυφὴν if τροφὴν is meant. A printed
  edition must settle each.

## Slips of the print where our copy already reads better: left alone

Pol. 1328b25 (print "ought to share is every sort"), Pol. 1274a25 ("the first people who"), Meta. 1057a1 ("for if is fewer"), Phys. 219a20 ("in motion identical"), Phys. 234a5 ("is such that that there").
The print's own, and ours too: Bouchier APo. I.6 no stop after "premises"; MM II.11 "the way, For"; Prob. VI.4 no closing stop.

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
- **The audits' proposed files** quote 70 phrases that these changes touch, and must be re-read there (`audit_phrases.py` lists them; it reads the branches as they were on 24 December):

- pol-ellis: 1252b15, 1272a10, 1272a35, 1274a20, 1299b35, 1303a5
- pol-jowett: 1263a20, 1269b15, 1272b30, 1273b1, 1275b25, 1284b10, 1293b30, 1307b35, 1336b1
- ga-platt: 718a20, 754a10, 780a30, 783a15
- ha-thompson: 493b5, 506b15, 510a35, 527a5, 579a25, 620b10
- oec-forster: 1345a5, 1351b15
- prob-forster: 898a1, 941a10
- meta-ross: 991a5, 1012a35, 1012b35, 1027a25, 1048a1, 1051b1, 1080a1, 1084a25
- phys-hardie: 197a15, 220a1, 238a20
- sr-pickard: 168b35, 169a10, 177b30, 179a1, 182b20
- top-pickard: 105a30, 107b30, 107b35, 113b20, 121a1, 125b30, 140b10, 142b1, 151a1, 154a20
- gc-joachim: 321a1, 323a1, 325a30, 328a20, 331a7, 332b10, 336b20
- rhet-roberts: 1405a1, 1406b5, 1410a30
- ia-farquharson: 708b30
- insomn-beare: 459a15
- ma-farquharson: 702b10
- pa-ogle: 646a30, 660a5

## Checks

- The new parse is the old one with exactly the 590 recorded changes (`../apply/verify.py`).
- With the whole corpus built: pipeline 5,007 passed, scripts 321, app 258, shared 2,209; 0 failed. (Three shared tests write to `/private/tmp`, which has to exist.)
- **Full public build and link gate at 41c50b97: 7,564 pages, 422,052 links, 0 broken.** `check_build.py` against the build of caf3901a: 2.16 million English words, 41,815 markers, Greek and all else the same. The deploy rehearsal and its leak check were not run.
- Three placed numbers changed because the column starts are estimates that snap to a full stop: APr. 54a35 now stands on its phrase; **APo. 83b5 lost its place and is estimated** (the false stop we removed had held it); Phys. 226b35, never on its phrase, fell on another sentence. The audits' own column starts cure all three.
- Since caf3901a three more: Meta. 1012a35 had stood on the wrong sentence, out of order, and is now estimated at the end of its column; the column starts GC 316b1 and Top. 154a1 fell one sentence on. All three want the audits' placing.

## Files

`fulldiff.py` (words and stops against a scan; blind to losses over 60 words), `lost.py` (losses of any length), `level.py`, `check_build.py`, `audit_phrases.py`, `changes.tsv`, `level-shift.json`.
