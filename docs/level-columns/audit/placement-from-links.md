# Where each English Bekker tick belongs, from the word links

Read-only audit, 2026-12-07. Scripts and outputs are in this folder; nothing under `sources/`, `build/`, or any other repo path was changed.

## 1. Method, data, mismatches

**Rule applied** (owner, July 2026): the tick for Bekker line L sits on the English holding the bulk of L's content, not L's first word.

**Links.** `production/organon/merged/<col>-<trans>.json` in worktree `word-hover-i3` (commit 80747b242e, 2026-12-06; Opus ∩ Codex, prompt v6). A unit lists Greek tokens (`g`) and English word numbers (`lit`, `loose`, `sup`). Word numbers index the `english.<trans>.words` list of the matching cut, `~/Developer/word-hover-cuts/organon/cuts/<col>.json` (frozen 2026-12-02). Cut id = column id (`Cat-1b`); the cut's word list is the regex `[A-Za-z’'-]+` over its `text`, which I re-derived and checked equal for every column.

**Labels used.** Literal + Loose. Supplied words are not counted (they render no Greek) but count as 'linked' when I decide whether a Greek token has any English. Why Loose: Literal alone leaves 3 Cat/Edghill lines with no link at all and moves 37 lines into the low-support group, because Opus ∩ Codex drops about 5% of Opus Literal words and leaves function words (`for`, `that`, `of`) unlinked. Literal-only counts are given below; the two differ in about 20 lines.

**Per line.** (a) Each unit's English words go to the line holding most of the unit's Greek tokens (a unit may span two lines). (b) A line's linked words form runs: consecutive linked words at most 7 words apart with no `. ; : ? ! —` between them. (c) The dominant run is the one with the most weight, where weight is the line's Greek tokens whose English falls in the run (a unit's tokens are shared out by where its words lie). Counting Greek tokens, not English words, stops a long English phrase from outvoting a short one. (d) Inside that run, take the median linked word; the tick goes at the start of the comma-or-stronger clause holding it, but never before the run's first word. If the run starts at a clause boundary less than 4 words later than that clause's start, I snap back to the boundary only over words linked to no other line. (e) The tick is written as the first 9 words from that point (more if needed to be unique in the work's English).

**Column edges.** The English is cut proportionally at column edges, so a line at the edge can have no links in its own cut: its English sits in the neighbour's cut (Cat 5b line 1 is the example). When most of a line's Greek tokens have no English in their own cut, I take the stretch of English between the last linked word of one cut and the first linked word of the next, and share it out over the unlinked Greek tokens on both sides in order. The line's tick goes where its first unlinked token falls. This is an estimate (marked `edge est.`). It finds the line's start, not its bulk.

**Comparison.** The current phrase is located in the cut's word list (first hit in the tick's column; shortened-prefix fallback as in `stage1_archive._find_phrase`). Classes: **same** = the two positions differ by at most 2 words; **near** = 3 to 6 words apart with no `. ; : ? ! —` between; **differs** = anything else. A 'differs' row is **low support** when the dominant run holds under half the line's Greek tokens; I do not move those in the proposed file.

**Mismatch check, cuts against the current English source** (`sources/<dir>/book-0N.html`, headings and `[^n]` marks removed, same word regex; difflib over the whole book):

| work / translation | source words | cut words | difference |
|---|---|---|---|
| Cat/edghill | 14444 | 14442 | cut lacks the closing `THE END` (2 words); text otherwise identical |
| Cat/taylor | 14490 | 14812 | **cut has 322 extra words** after word 12881 (the Archytas note inside the body; fixed on main 2026-12-03, PR #246). Every word before and after matches. Taylor 14a is pre-fix in the cut. |
| Cat/owen | 13016 | 13016 | identical |
| Int/edghill | 9900 | 9898 | same: only `THE END` |
| Int/taylor | 9297 | 9297 | identical |
| Int/owen | 8489 | 8489 | identical |
| APr/jenkinson | 48404 | 48375 | source has the Internet Classics Archive header (27 words) and `BOOK II` (2) that the cut leaves out; `AC` in source against `Ac` in cut (1 word) |
| APr/owen | 46887 | 46887 | 1 word: source `incommensurate`, cut `commensurate` |
| APo/mure | 33318 | 33289 | same header (27) and `BOOK II` (2) in source only |
| APo/bouchier | 34358 | 34358 | identical |
| APo/owen | 30821 | 30821 | identical |

So the cuts match the current English, apart from the Taylor note and a few header or trailer words that lie outside every column. Edghill, Owen, Taylor (Int), Bouchier: word-for-word. Edghill's sources have not changed since the 2026-11-03 corrections, before the cuts. A cut's column chunk is a proportional slice of the chapter; the live build recuts it, so a phrase that straddles a live chunk edge may not resolve there. I did not run the build, so that is unchecked.

## 2. Categories / Edghill

Ticks in `sources/cat-edghill/anchors.yaml`: 236. Two have no usable links (`1b5`: Edghill leaves out the Greek parenthesis `οὐδὲν γὰρ τῶν τοιούτων…`, so there is no English for the line; `10b25`: no such line in the Greek cut).

| labels | same | near | differs (confident) | differs (low support) | no result |
|---|---|---|---|---|---|
| Literal + Loose | 122 | 38 | 59 | 15 | 2 |
| Literal only | 106 | 38 | 51 | 37 | 4 |

Of the 74 'differs' rows, 37 put the tick earlier than now and 37 later. 13 ticks rest on the column-edge estimate (all lines at a column's first or last lines).

### Hand-checks (my reading of the Greek, not John's)

| key | verdict | reason |
|---|---|---|
| 1b20 | proposed right | Greek `διαφέρει ἐπιστήμη ἐπιστήμης τῷ δίπους εἶναι` (7 of 9 tokens) is the first sentence; `τῶν δέ γε` opens the next. Tick moves to `One species of knowledge does not differ from another`. |
| 5b1 | proposed right (an estimate) | `βλέποντες καὶ τἆλλα ποσὰ λέγομεν, οἷον πολὺ τὸ λευκὸν` is `we apply quantitative terms to other things. We speak of what is white as large`; all of it sits at the end of the 5a chunk, 52 words before the current tick, which belongs to 5b5 (`τις πόση τις ἡ πρᾶξίς ἐστι`, `how long an action was`). Proposed phrase starts in the 5a chunk. |
| 4b5 | right | `δόξαν καὶ τὸν λόγον δεκτικὰ τῶν ἐναντίων εἶναι` = `statements and opinions are capable of admitting contrary`; current covers only `οὐκ ἔστι`. |
| 9b1 | partly right | edge estimate lands on `πεπονθέναι τι` (`are affected in any way`); the bulk `οὔτε γὰρ τὸ μέλι τῷ πεπονθέναι τι` is `Honey is not called sweet…`, about 5 words later. The current tick, 28 words later, belongs to 9b3. |
| 13b30 | toss-up | `καὶ τὸ μὴ νοσεῖν Σωκράτη` / `ὄντος τε αὐτοῦ φανερὸν ὅτι` are 4 and 5 tokens and English reverses them; neither tick is better. |
| 13b35 | right | one token, `ἀντίκειται` = `are opposite in the sense in which…`; current is the next sentence. |
| 4a15 | right | `οὐδὲ ἡ αὐτὴ πρᾶξις καὶ μία τῷ ἀριθμῷ` (6 of 11 tokens) = `Nor can the same one action`; `λευκὸν καὶ μέλαν` is the short lead. |
| 7a10 | right (marginal) | `τὸ γὰρ πλοῖον οὐ λέγεται` is the biggest piece (5 of 10 tokens); `διὸ οὐκ ἀντιστρέφει` (current) is 3. |
| 12a10 | toss-up | `μὴ ἀναγκαῖον θάτερον ὑπάρχειν` and `τούτων ἔστι τι ἀνὰ μέσον` are one English sentence; both ticks sit in it. |
| 13b10 | right | `ὅλως δὲ τῶν κατὰ μηδεμίαν συμπλοκὴν λεγομένων` (6 of 7 tokens) = `In short, where there is no sort of combination`; current is the single word `τυφλότης` (`blindness`). Proposed starts 2 words late (`where`). |
| 12b25 | right | `τυφλότητος ὄψις` = `the sight of blindness`; current is the next sentence. |
| 7b1 | toss-up | `ἐὰν δέ γε` (current, `On the other hand if`) and `μὴ οἰκείως ἀποδοθῇ` (proposed) are 3 tokens each. |

Random draw: seed 2026 over the 74 'differs' rows, 10 rows. **Result: 6 right, 1 partly right, 3 toss-up, 0 wrong**; plus 1b20 and 5b1 right. Honest caveat: two earlier draws (seeds 7 and 11) found four cases where the first version of the method was wrong (a run chosen by English word count, or a median that crossed a sentence end: 10b30, 15a20, 3a30, 13a15). I changed the method for them, so those draws do not count; the draw above was made after the method was frozen. One known failure remains and is in the table as low support: `6a30` (`ἴσον τε καὶ ἄνισον`, `equal or unequal`, is unlinked, so the cluster is 38 words away and wrong; the current tick is right).

### All 'differs' rows, Categories / Edghill (Literal + Loose)

'Links in run / all' counts linked English words (Literal + Loose). Low-support rows are marked and stay unchanged in the proposed file.

| key | current `at:` | proposed `at:` | Δ words | links in run / all | run Greek-token share | Greek line |
|---|---|---|---|---|---|---|
| 1a1 | Things are said to be named 'equivocally' when,… | though they have a common name, the definition… | +8 | 18 / 18 | 0.89 | Ὁμώνυμα λέγεται ὧν ὄνομα μόνον κοινόν, ὁ δὲ κατὰ |
| 1a10 | is the same in both cases: for if… | for if a man should state in what… | +6 | 5 / 10 | 0.40 (low) | τῆς οὐσίας ὁ αὐτός· ἐὰν γὰρ ἀποδιδῷ τις τὸν ἑκατέρου |
| 1b1 | Thus while knowledge is present in the human… | are both predicable of a subject and present… | -11 | 6 / 8 | 0.50 | λέγεται καὶ ἐν ὑποκειμένῳ ἐστίν, οἷον ἡ ἐπιστήμη ἐν ὑποκειμέ |
| 1b20 | But where one genus is subordinate to another,… | One species of knowledge does not differ from… | -12 | 9 / 12 | 0.67 | διαφέρει ἐπιστήμη ἐπιστήμης τῷ δίπους εἶναι. τῶν δέ γε |
| 2a1 | 'Double', 'half', 'greater', fall under the category of… | 'in the Lyceum', under that of place; 'yesterday',… | +13 | 11 / 14 | 0.40 (low) | οἷον διπλάσιον, ἥμισυ, μεῖζον· ποὺ δὲ οἷον ἐν Λυκείῳ, ἐν |
| 2a15 | the primary substances are included; also those which,… | as genera, include the species. For instance, the… | +8 | 8 / 12 | 0.38 (low) | οὐσίαι λεγόμεναι ὑπάρχουσιν, ταῦτά τε καὶ τὰ τῶν |
| 2a20 | must be predicable of the subject | both the name and the definition of the… | -9 | 7 / 7 | 0.86 | λεγομένων ἀναγκαῖον καὶ τοὔνομα καὶ τὸν λόγον |
| 2b1 | Again, colour is present in body, therefore in… | it could be predicated, it could not be… | -15 | edge est. (5 edge tokens) | - | ἀνθρώπων, οὐδὲ κατὰ ἀνθρώπου ὅλως·— πάλιν τὸ χρῶμα |
| 2b25 | than we should of an individual horse by… | by stating the species to which he belonged,… | -8 | 13 / 13 | 1.00 | τὸν ἄνθρωπον ἀποδιδοὺς ἢ κατὰ τοῦ τινὸς ἵππου |
| 2b30 | for these alone of all the predicates convey… | we concede to species and genera alone the… | -11 | 12 / 12 | 1.00 | τὰ εἴδη καὶ τὰ γένη δεύτεραι οὐσίαι λέγονται· μόνα γὰρ |
| 3a10 | it is clear from the following arguments | apart from others) that they are not present… | +7 | 17 / 19 | 0.73 | φανερὸν μὲν καὶ οὕτως ὅτι οὐκ εἰσὶν ἐν ὑποκειμένῳ· ὁ γὰρ |
| 3a20 | and that of the genus with reference to… | Thus substance cannot be present in a subject.… | +11 | 4 / 8 | 0.56 | καὶ τὸν τοῦ ζῴου.— ὥστε οὐκ ἂν εἴη οὐσία |
| 3b30 | or of 'three cubits long', or of 'ten' | or of any such term. A man may… | +8 | 5 / 11 | 0.45 (low) | ἐναντίον, οὐδὲ τοῖς δέκα, οὐδὲ τῶν τοιούτων οὐδενί, εἰ μή τι |
| 4a15 | white and black. Nor can the same one… | Nor can the same one action be good… | +3 | 5 / 8 | 0.45 (low) | λευκὸν καὶ μέλαν, οὐδὲ ἡ αὐτὴ πρᾶξις καὶ μία τῷ ἀριθμῷ |
| 4b1 | Thus, in respect of the manner in which… | What has been said of statements applies also… | -10 | edge est. (14 edge tokens) | - | κινηθέντος ὁτὲ μὲν ἀληθὴς ὁτὲ δὲ ψευδὴς γίγνεται· |
| 4b5 | his contention is unsound. For statements and opinions | that statements and opinions are capable of admitting… | -10 | 10 / 10 | 0.90 | δόξαν καὶ τὸν λόγον δεκτικὰ τῶν ἐναντίων εἶναι. οὐκ ἔστι |
| 4b10 | In short, there is nothing which can alter… | and not on any power on the part… | -16 | 12 / 14 | 0.78 | οὐ τῷ αὐτὸν δεκτικὸν εἶναι τῶν ἐναντίων· ἁπλῶς γὰρ |
| 5a1 | In the case of the line, this common… | A line, on the other hand, is a… | -24 | edge est. (8 edge tokens) | - | —ἡ δὲ γραμμὴ συνεχές ἐστιν· ἔστι γὰρ λαβεῖν κοινὸν ὅρον |
| 5a5 | namely either a line or a plane. | you can find a common boundary in the… | -15 | 5 / 10 | 0.44 (low) | ἔχοις ἂν λαβεῖν κοινὸν ὅρον, γραμμὴν ἢ ἐπιφάνειαν, πρὸς |
| 5a20 | Similarly the parts of a plane have position | to what sort of part among the rest… | -11 | 7 / 10 | 0.56 | ποῖον μόριον τῶν λοιπῶν συνάπτει·— ὡσαύτως δὲ καὶ τὰ |
| 5a25 | had a relative position each to each, or… | or a particular position, or to state what… | +7 | 12 / 12 | 0.82 | θέσιν τινὰ ἔχει πρὸς ἄλληλα ἢ κεῖταί που, ἢ ποῖά γε |
| 5b1 | For instance, should any one explain how long… | we apply quantitative terms to other things. We… | -52 | edge est. (37 edge tokens) | - | βλέποντες καὶ τἆλλα ποσὰ λέγομεν, οἷον πολὺ τὸ λευκὸν |
| 5b15 | and 'great' of 'small'. But these are not… | argue that 'much' was the contrary of 'little',… | -8 | 11 / 13 | 0.82 | φαίη τις εἶναι ἐναντίον ἢ τὸ μέγα τῷ μικρῷ. τούτων δὲ |
| 6a1 | Nor is there anything which is qualified in… | For though substance is capable of admitting contrary… | -31 | 5 / 5 | 0.56 | ἅμα τὰ ἐναντία ἐπιδέχεσθαι· οἷον ἐπὶ τῆς οὐσίας, δεκτικὴ |
| 6a15 | Indeed, it seems that in defining contraries of… | farther from the extremities of the universe than… | -13 | 7 / 10 | 0.67 | μέσῳ διάστασιν πρὸς τὰ πέρατα τοῦ κόσμου εἶναι. ἐοίκασι |
| 6a30 | Each of the aforesaid quantities is said to… | can all those kinds of quantity that have… | +38 | 6 / 6 | 0.44 (low) | τῶν ῥηθέντων ἕκαστον ἴσον τε καὶ ἄνισον λέγεται. τῶν |
| 6b20 | For 'like' and 'unlike', 'equal' and 'unequal', have… | relatives can admit of variation of degree. For… | -7 | 6 / 8 | 0.78 | καὶ τὸ ἧττον ἐπιδέχεσθαι τὰ πρός τι· ὅμοιον γὰρ |
| 7a5 | Occasionally, perhaps, it is necessary to coin words,… | and of a winged creature as being such… | -12 | 8 / 12 | 0.50 | πτερὸν καὶ τὸ πτερωτὸν πτερῷ πτερωτόν. —ἐνίοτε δὲ καὶ ὀνοματ |
| 7a10 | Thus we cannot use the terms reciprocally, for… | for the word 'boat' cannot be said to… | +7 | 17 / 19 | 0.70 | ἔστι πηδάλια·— διὸ οὐκ ἀντιστρέφει· τὸ γὰρ πλοῖον οὐ λέγεται |
| 7a25 | Let me state what I mean more clearly | Even in the case of acknowledged correlatives, and… | +8 | 6 / 20 | 0.33 (low) | λέγεται, οὐκ ἀντιστρέφει. —λέγω δὲ ὅτι οὐδὲ τῶν ὁμολογουμένω |
| 7b1 | On the other hand, if, of two correlatives,… | one is not correctly termed, then, when all… | +8 | 10 / 10 | 0.50 | ἐὰν δέ γε μὴ οἰκείως ἀποδοθῇ πρὸς ὅ ποτε λέγεται, |
| 7b25 | it would be difficult, if not impossible, to… | we acquire knowledge of objects already existing; it… | -7 | 5 / 8 | 0.83 | τῶν πραγμάτων τὰς ἐπιστήμας λαμβάνομεν· ἐπ' |
| 8a1 | For perception implies a body perceived and a… | for the body is a perceptible thing; and… | +29 | 8 / 10 | 0.67 | καὶ σῶμα, —τῶν γὰρ αἰσθητῶν καὶ τὸ σῶμα,— σώματος |
| 8a25 | But with regard to some secondary substances there… | that in the cases mentioned substance is not… | -9 | 4 / 11 | 0.55 | ὅτι οὐκ ἔστι τῶν πρός τι, ἐπ' ἐνίων δὲ τῶν δευτέρων |
| 8a30 | it is very difficult, if not impossible, to… | to prove that no substance is relative. If,… | +7 | 10 / 10 | 0.90 | χαλεπῶν ἢ τῶν ἀδυνάτων ἐστὶ τὸ λῦσαι ὡς οὐδεμία οὐσία |
| 8a35 | From this it is plain that, if a… | the fact that a thing is explained with… | -18 | 13 / 15 | 0.50 | αὐτοῖς εἶναι τὸ αὐτὰ ἅπερ ἐστὶν ἑτέρων λέγεσθαι. ἐκ δὲ |
| 8b1 | Indeed this is self-evident: for if a man… | he knows that also to which it is… | +36 | 12 / 12 | 0.82 | πρός τί πως ἔχειν, κἀκεῖνο οἶδε πρὸς ὃ τοῦτό πως ἔχει· |
| 8b35 | By a disposition, on the other hand, we… | we mean a condition that is easily changed… | +7 | 15 / 15 | 1.00 | διαθέσεις δὲ λέγονται ἅ ἐστιν εὐκίνητα καὶ ταχὺ |
| 9a10 | difficult to alter. Habits are at the same… | Habits are at the same time dispositions, but… | +3 | 9 / 12 | 0.70 | δυσκινητότερον. —εἰσὶ δὲ αἱ μὲν ἕξεις καὶ διαθέσεις, αἱ δὲ |
| 9a30 | sourness, are examples of this sort | together with all that is akin to these;… | +8 | 7 / 10 | 0.56 | στρυφνότης καὶ πάντα τὰ τούτοις συγγενῆ, ἔτι δὲ θερμότης |
| 9b1 | Similarly heat and cold are called affective | are affected in any way. Honey is not… | -28 | edge est. (17 edge tokens) | - | πεπονθέναι τι· οὔτε γὰρ τὸ μέλι τῷ πεπονθέναι τι |
| 9b5 | capable of producing an 'affection' in the way… | What is meant is that these said qualities… | -9 | 14 / 14 | 0.78 | τι, τῷ δὲ κατὰ τὰς αἰσθήσεις ἑκάστην τῶν εἰρημένων |
| 10a1 | Those, however, which arise from causes easily | irascibility, and so on: for people are said… | -59 | edge est. (16 edge tokens) | - | ἔκστασις καὶ ἡ ὀργὴ καὶ τὰ τοιαῦτα· ποιοὶ γὰρ κατὰ ταύτας |
| 10a5 | rather is said to be affected | for in virtue of them men are said… | -55 | 10 / 10 | 0.62 | καὶ τὰ τοιαῦτα· ποιοὶ γὰρ κατὰ ταύτας λέγονται. |
| 10a15 | or again because it is straight or curved | a thing is said to have a specific… | -9 | 15 / 15 | 0.89 | εἶναι ποιόν τι λέγεται, καὶ τῷ εὐθὺ ἢ καμπύλον. |
| 10b1 | Such a science is classed as a disposition | for those capacities have no name assigned to… | -31 | edge est. (19 edge tokens) | - | παρωνύμως λέγεται· οὐ γὰρ κεῖται ὀνόματα ταῖς δυνάμεσι |
| 10b5 | Sometimes, even though a name exists for the… | the name given to those disposed in this… | -16 | 8 / 10 | 0.50 | τούτων παρωνύμως οἱ διακείμενοι λέγονται.— ἐνίοτε δὲ καὶ |
| 10b15 | for that which is unjust is contrary to… | that which is white to that which is… | +12 | 14 / 16 | 0.55 | ἄδικον τῷ δικαίῳ καὶ τὸ λευκὸν τῷ μέλανι. οὐκ ἐπὶ πάντων |
| 11a1 | However that may be, it is an incontrovertible | and that this is the case with grammatical… | -18 | edge est. (15 edge tokens) | - | ἧττον ἕτερον ἑτέρου, ὡσαύτως δὲ καὶ γραμματικὴν καὶ τὰς |
| 11a5 | The qualities expressed by the terms 'triangular' and… | and so on. The qualities expressed by the… | -3 | 5 / 7 | 0.67 | ὑγιεινότερος, καὶ ἐπὶ τῶν ἄλλων ὡσαύτως. τρίγωνον δὲ καὶ |
| 11b5 | They also admit of variation of degree: for… | for it is possible to heat in a… | +7 | 9 / 12 | 0.45 (low) | τὸ μᾶλλον δὲ καὶ τὸ ἧττον· θερμαίνειν γὰρ μᾶλλον καὶ ἧττον |
| 11b20 | Let me sketch my meaning in outline. | An instance of the use of the word… | +7 | 10 / 17 | 0.33 (low) | τοιούτων, ὡς τύπῳ εἰπεῖν, ὡς μὲν τὰ πρός τι οἷον τὸ διπλάσιο |
| 11b25 | are explained by a reference of the one… | the reference being indicated by the preposition 'of'… | +11 | 24 / 24 | 1.00 | τῶν ἀντικειμένων λέγεται ἢ ὁπωσοῦν ἄλλως πρὸς αὐτά· |
| 12a10 | no such necessity obtains, we find an intermediate | in those contraries with regard to which no… | -7 | 14 / 14 | 0.90 | δέ γε μὴ ἀναγκαῖον θάτερον ὑπάρχειν, τούτων ἔστι τι ἀνὰ |
| 12a30 | when the faculty or possession in question is… | and at the time at which, it should… | +16 | 12 / 13 | 0.78 | δεκτικῶν, ὅταν ἐν ᾧ πέφυκεν ὑπάρχειν καὶ ὅτε πέφυκεν |
| 12b1 | To be in a state of 'possession' is,… | the opposite of being in a state of… | +10 | 4 / 4 | 0.11 (low) | δὲ ὁ ἄνθρωπος οὐδαμῶς λέγεται. ἀντικεῖσθαι δὲ καὶ ταῦτα |
| 12b25 | That those terms which fall under the heads… | the sight of blindness. That those terms which… | -4 | 4 / 4 | 1.00 | τυφλότητος ὄψις. |
| 12b30 | for it is those, as we proved,' in… | ' in the case of which this necessity… | +7 | 19 / 19 | 0.82 | τούτων γὰρ οὐδὲν ἦν ἀνὰ μέσον, ὧν θάτερον ἀναγκαῖον ἦν τῷ |
| 12b40 | one or the other, should be present in… | for fire cannot be cold, or snow black.… | +10 | 5 / 9 | 0.78 | ὁπότερον ἔτυχεν· οὐ γὰρ ἐνδέχεται τὸ πῦρ ψυχρὸν εἶναι |
| 13a1 | In the case of 'positives' and 'privatives', on… | receptive of these qualities, but only in that… | -41 | edge est. (21 edge tokens) | - | τῷ δεκτικῷ θάτερον αὐτῶν ὑπάρχειν, ἀλλὰ μόνον οἷς φύσει |
| 13a15 | one of the pair should be present, and… | plain that 'positives' and 'privatives' are not opposed… | +16 | 8 / 12 | 0.50 | καὶ τούτοις ἀφωρισμένως τὸ ἕν. ὥστε δῆλον ὅτι κατ' οὐδέτερον |
| 13a35 | There may be a change from possession to… | does not regain his sight; the man who… | +21 | edge est. (26 edge tokens) | - | τις πάλιν ἔβλεψεν, οὔτε φαλακρὸς ὢν κομήτης ἐγένετο, οὔτε |
| 13b10 | blindness'. In short, where there is no sort… | where there is no sort of combination of… | +3 | 9 / 9 | 0.75 | τυφλότης· ὅλως δὲ τῶν κατὰ μηδεμίαν συμπλοκὴν λεγομένων |
| 13b25 | able to acquire the power of vision, both… | both are false, as also if Socrates is… | +7 | 11 / 11 | 0.89 | πέφυκεν ἔχειν, ἀμφότερα ψευδῆ,— μὴ ὄντος δὲ ὅλως τοῦ |
| 13b30 | if Socrates exists, one of the two propositions | 'Socrates is not ill', is true, and the… | +11 | 4 / 7 | 0.40 (low) | καὶ τὸ μὴ νοσεῖν Σωκράτη, ὄντος τε αὐτοῦ φανερὸν ὅτι |
| 13b35 | that the rule holds good, that one of… | are opposite in the sense in which the… | -17 | 2 / 2 | 1.00 | ἀντίκειται. |
| 14a1 | But the contrary of an evil is sometimes… | cowardice, and so on | -4 | edge est. (10 edge tokens) | - | ἀδικία καὶ ἀνδρείᾳ δειλία, ὁμοίως δὲ καὶ ἐπὶ τῶν ἄλλων,— κακ |
| 14a5 | that we see instances of this | the contrary of an evil is a good.… | +8 | 7 / 12 | 0.50 | τὸ τοιοῦτον ἴδοι τις, ἐπὶ δὲ τῶν πλείστων ἀεὶ τῷ κακῷ τὸ |
| 14a30 | Secondly, one thing is said to be 'prior'… | when the sequence of their being cannot be… | +10 | 8 / 11 | 0.80 | δὲ τὸ μὴ ἀντιστρέφον κατὰ τὴν τοῦ εἶναι ἀκολούθησιν, οἷον |
| 14a35 | In the third place, the term 'prior' is… | the sequence of two things cannot be reversed,… | -22 | 5 / 14 | 0.44 (low) | ἡ τοῦ εἶναι ἀκολούθησις. τρίτον δὲ κατά τινα τάξιν |
| 14b1 | For in sciences which use demonstration there is… | the letters of the alphabet are prior to… | +32 | 9 / 14 | 0.56 | διαγραμμάτων τῇ τάξει, καὶ ἐπὶ τῆς γραμματικῆς τὰ στοιχεῖα |
| 14b30 | for these are reciprocally dependent, since, if there… | there is also a half, and if there… | +11 | 16 / 16 | 1.00 | γὰρ ταῦτα, —διπλασίου γὰρ ὄντος ἐστὶν ἥμισυ, καὶ ἡμίσεος |
| 15a25 | Thus alteration is a distinct sort of motion;… | if it were not, the thing altered would… | +9 | 5 / 7 | 0.36 (low) | εἴη παρὰ τὰς ἄλλας κινήσεις ἡ ἀλλοίωσις· εἰ γὰρ ἦν ἡ |
| 15b30 | Other senses of the word might perhaps be… | we mean simply that the husband lives with… | -10 | 5 / 8 | 0.30 (low) | σημαίνομεν ἢ ὅτι συνοικεῖ. ἴσως δ' ἂν καὶ ἄλλοι τινὲς |

### 'Near' rows
38 ticks differ by 3 to 6 words inside one sentence. I left them unchanged in the proposed file; the full list is in `out/Cat-edghill-loose.json` (class `near`).

## 3. Int / Edghill, then the other translations

Int/Edghill has an alignment (54 columns) and 51 hand ticks (`sources/int-edghill/anchors.yaml`, wired as `anchors: int-edghill/anchors.yaml` in `manifests/Int.yaml`). One tick per about 5 Greek lines, so far fewer than Cat.

| labels | same | near | differs (confident) | differs (low support) |
|---|---|---|---|---|
| Literal + Loose | 13 | 1 | 30 | 7 |
| Literal only | 11 | 2 | 27 | 11 |

Hand-check (6 random confident 'differs', seed 2026): **5 right, 1 toss-up, 0 wrong.** Right: `17b30` (`οὐκ ἀεὶ ἡ μὲν ἀληθὴς ἡ δὲ ψευδής` = `it is not always the case that one is true`; current is an earlier sentence), `19b10` (`τὸ οὐχ ὑγιαίνει οὐ ῥῆμα`), `20b25` (`ἡ ἐρώτησις μία` = `the question is not a single one`), `23a15` (`οὐκ ἀληθὲς κατὰ τοῦ ἀναγκαίου`, current 43 words early), `21b5` (`ἀληθὲς εἰπεῖν εἶναι μὴ λευκὸν ἄνθρωπον`). Toss-up: `24a1` (`ὅτι οὐκ ἀγαθὸν` leads, `ἐναντία … ὅτι ἀγαθόν ψευδής` follows). Raw dump: `handcheck_dump_int.txt`.

### All 'differs' rows, Int / Edghill (Literal + Loose)

| key | current `at:` | proposed `at:` | Δ words | links in run / all | run Greek-token share | Greek line |
|---|---|---|---|---|---|---|
| 16a10 | It has significance, but there is no truth… | thoughts which do not involve truth or falsity,… | -67 | 10 / 10 | 0.73 | ὁτὲ μὲν νόημα ἄνευ τοῦ ἀληθεύειν ἢ ψεύδεσθαι ὁτὲ δὲ ἤδη |
| 16b30 | It is only when other words are added… | But if we separate one syllable of the… | +17 | 6 / 11 | 0.67 | ἐάν τι προστεθῇ)· ἀλλ' οὐχ ἡ τοῦ ἀνθρώπου συλλαβὴ |
| 17a5 | Thus a prayer is a sentence, but is… | of rhetoric or of poetry. The first class… | +42 | 5 / 11 | 0.38 (low) | μὲν οὖν ἄλλοι ἀφείσθωσαν, —ῥητορικῆς γὰρ ἢ ποιητικῆς |
| 17a15 | We call those propositions single which indicate a… | finds its place in an investigation foreign to… | -11 | 4 / 8 | 0.33 (low) | τοῦτο πραγματείας εἰπεῖν). ἔστι δὲ εἷς λόγος ἀποφαντικὸς ἢ |
| 17a40 | By the term 'universal' I mean that which… | by 'individual' that which is not thus predicated.… | +20 | 8 / 10 | 0.56 | κατηγορεῖσθαι, καθ' ἕκαστον δὲ ὃ μή, οἷον ἄνθρωπος μὲν |
| 17b30 | When, on the other hand, the reference is… | it is not always the case that one… | +16 | 15 / 15 | 0.82 | οὐκ ἀεὶ ἡ μὲν ἀληθὴς ἡ δὲ ψευδής· —ἅμα γὰρ ἀληθές |
| 17b35 | This statement might seem at first sight to… | 'man is not white' appears to be equivalent… | +20 | 9 / 9 | 0.60 | φαίνεσθαι σημαίνειν τὸ οὐκ ἔστιν ἄνθρωπος λευκός ἅμα καὶ ὅτι |
| 18a5 | The denial proper to the affirmation 'every man… | that proper to the affirmation 'some men are… | +16 | 6 / 11 | 0.42 (low) | ἡ οὐ πᾶς ἄνθρωπος λευκός, τῇ δὲ τὶς ἄνθρωπος λευκός ἡ οὐδεὶς |
| 18a15 | Such single propositions are: 'every man is white',… | 'not every man is white'; 'man is white',… | +8 | 8 / 9 | 0.89 | ἄνθρωπος λευκός ἐστιν—οὐκ ἔστι πᾶς ἄνθρωπος λευκός, ἔστιν |
| 18a20 | For instance, if a man should establish the… | the proposition 'garment is white' would not be… | +20 | 7 / 7 | 0.75 | τὸ ἔστιν ἱμάτιον λευκόν, αὕτη οὐ μία κατάφασις |
| 18a25 | If, then, these two propositions have more than… | the first proposition either has more than one… | +22 | 12 / 17 | 0.64 | ἡ πρώτη ἤτοι πολλὰ ἢ οὐδὲν σημαίνει, —οὐ γάρ ἐστιν τὶς |
| 18b1 | Thus, if it is true to say that… | it must necessarily be white; if the reverse… | +12 | 4 / 11 | 0.30 (low) | λευκόν ἐστιν, ἀνάγκη εἶναι λευκὸν ἢ οὐ λευκόν, καὶ εἰ |
| 19a1 | For events will not take place or fail… | ten thousand years or any other space of… | +35 | 9 / 16 | 0.55 | μυριοστὸν ἔτος μᾶλλον ἢ ἐν ὁποσῳοῦν χρόνῳ. ὥστ' εἰ ἐν ἅπαντι |
| 19a15 | In the same way, it is possible that… | it would not be possible that it should… | +19 | 10 / 14 | 0.78 | δυνατόν· οὐ γὰρ ἂν ὑπῆρχε τὸ ἔμπροσθεν αὐτὸ κατατριβῆναι, |
| 19b10 | Every affirmation, then, and every denial, will consist… | 'does not enjoy health' is not a verb… | -13 | 7 / 14 | 0.56 | καὶ τὸ οὐχ ὑγιαίνει οὐ ῥῆμα), ἔσται πᾶσα κατάφασις |
| 19b30 | This then is the proper scheme for these… | 'is not' are added either to 'just' or… | -10 | 10 / 10 | 0.83 | τὸ οὐκ ἔστιν τῷ δικαίῳ καὶ τῷ οὐ δικαίῳ πρόσκειται. ταῦτα μὲ |
| 19b35 | Affirmation Man is not not-just Man is not-just… | in the same way as in the former… | +85 | 26 / 26 | 1.00 | οὐ δίκαιος. πλὴν οὐχ ὁμοίως τὰς κατὰ διάμετρον ἐνδέχεται |
| 20a20 | Further, the proposition 'no man is just' follows… | just' and 'some animals are just' are both… | -9 | 6 / 8 | 0.55 | δίκαιον καὶ ἔστι τι ζῷον δίκαιον. ἀκολουθοῦσι δ' αὗται, τῇ μ |
| 20a35 | For a denial must always be either true… | and he that uses the expression 'not-man', if… | +10 | 8 / 9 | 0.78 | ὁ δ' εἰπὼν οὐκ ἄνθρωπος οὐδὲν μᾶλλον τοῦ ἄνθρωπος |
| 20b5 | For of the proposition 'man is white' the… | appropriate contradictory is 'man is not white', and… | +8 | 9 / 9 | 0.90 | ἀπόφασις τὸ οὐκ ἔστι λευκὸς ἄνθρωπος· τοῦ δὲ ἔστιν ἄνθρωπος |
| 20b25 | For as I have explained in the Topics,… | the question is not a single one, even… | +8 | 10 / 20 | 0.73 | πρὸς ταῦτα· οὐδὲ γὰρ ἡ ἐρώτησις μία, οὐδ' ἂν ᾖ ἀληθής. |
| 20b40 | Or, again, we may combine the predicates 'musical',… | white white man and so on indefinitely. Or,… | -7 | 6 / 8 | 0.75 | λευκὸς λευκός, καὶ τοῦτο εἰς ἄπειρον· καὶ πάλιν |
| 21a15 | Nor yet, if it were true to say… | able to combine the predicates 'animal' and 'biped'… | +80 | 18 / 27 | 0.46 (low) | ἁπλῶς ἀγαθός, ἀλλὰ ζῷον δίπουν· οὐ γὰρ κατὰ συμβεβηκός. |
| 21a25 | But in the case of that which is… | but when they are not present, resolution is… | -115 | 9 / 13 | 0.80 | ἀληθές, ὅταν δὲ μὴ ἐνυπάρχῃ, οὐκ ἀεὶ ἀληθές· ὥσπερ Ὅμηρός |
| 21b1 | Thus the contradictory of the proposition 'man is'… | the contradictory of the proposition 'man is' is… | -92 | edge est. (30 edge tokens) | - | τοῦ εἶναι ἄνθρωπον ἀπόφασις τὸ μὴ εἶναι ἄνθρωπον, οὐ τὸ εἶνα |
| 21b5 | For otherwise, since either the positive or the… | true to say that a piece of wood… | +19 | 10 / 16 | 0.67 | ἀληθὲς εἰπεῖν εἶναι μὴ λευκὸν ἄνθρωπον· εἰ δὲ οὕτως, |
| 21b10 | Thus the contradictory of 'man walks' is 'man… | If then this rule is universal, the contradictory… | +27 | 8 / 9 | 0.78 | εἶναι·— ὥστε εἰ οὕτω πανταχοῦ, καὶ τοῦ δυνατὸν εἶναι |
| 21b15 | Now it appears that the same thing both… | both the positive and the negative propositions will… | +51 | 9 / 13 | 0.56 | οὐκ ἀεὶ ἐνεργεῖ, ὥστε ὑπάρξει αὐτῷ καὶ ἡ ἀπόφασις· |
| 21b20 | For it is a logical consequence of what… | either that the same predicate can be both… | +11 | 24 / 24 | 1.00 | γὰρ ἐκ τούτων ἢ τὸ αὐτὸ φάναι καὶ ἀποφάναι ἅμα κατὰ τοῦ αὐτο |
| 22a5 | The contradictory of 'it is necessary that it… | and the contradictory of 'it is necessary that… | +30 | 11 / 12 | 0.80 | δὲ ἀναγκαῖον μὴ εἶναι τὸ μὴ ἀναγκαῖον μὴ εἶναι. καὶ |
| 22a20 | It follows also that it is not impossible… | that it should not be and that it… | +67 | 9 / 11 | 0.55 | μὴ εἶναι καὶ τὸ ἀδύνατον εἶναι, τῷ δὲ μὴ δυνατῷ μὴ |
| 22b1 | For the proposition 'it is not necessary that… | the negative of 'it is necessary that it… | -318 | edge est. (24 edge tokens) | - | ἀπόφασις τοῦ ἀνάγκη μὴ εἶναι τὸ οὐκ ἀνάγκη εἶναι· ἐνδέχεται |
| 23a10 | For the term 'possible' is ambiguous, being used… | with reference to a state in which realization… | +52 | 10 / 12 | 0.33 (low) | κατ' ἐνέργειαν ὃ λέγεται δυνατόν, τὸ δὲ ὅτι ἐνεργήσειεν |
| 23a15 | Both of that which is walking and is… | but while we cannot predicate this latter kind… | +43 | 14 / 14 | 1.00 | τὸ μὲν οὖν οὕτω δυνατὸν οὐκ ἀληθὲς κατὰ τοῦ ἀναγκαίου |
| 23a25 | Some things are actualities without potentiality, namely, the… | though posterior in time; a third class comprises… | +32 | 5 / 14 | 0.56 | πρότερα, τῷ χρόνῳ δὲ ὕστερα, τὰ δὲ οὐδέποτε ἐνέργειαί |
| 23a30 | Take the propositions 'Callias is just', 'Callias is… | in the proposition 'every man is unjust'. Take… | -7 | 4 / 6 | 0.44 (low) | πᾶς ἄνθρωπος δίκαιος τῷ πᾶς ἄνθρωπος ἄδικος; οἷον ἔστι |
| 24a1 | It remains, therefore, that of the judgement concerning… | the contrary judgement is that it is good;… | +18 | 6 / 7 | 0.55 | ὅτι οὐκ ἀγαθὸν ἐναντία ἡ τοῦ μὴ ἀγαθοῦ ὅτι ἀγαθόν [ψευδής· |

### Other translations (counts; Literal + Loose; no hand-check)

| work / translation | ticks now | same | near | differs | differs, low support | no result |
|---|---|---|---|---|---|---|
| Cat / Edghill | 236 | 122 | 38 | 59 | 15 | 2 |
| Int / Edghill | 51 | 13 | 1 | 30 | 7 | 0 |
| Cat / Taylor | 236 | 107 | 39 | 78 | 10 | 2 |
| Int / Taylor | 67 | 26 | 19 | 21 | 1 | 0 |
| APr / Jenkinson | 774 | 435 | 130 | 176 | 32 | 1 |
| APo / Mure | 469 | 261 | 82 | 92 | 33 | 1 |

Owen (Cat, Int, APr, APo) and Bouchier (APo) have no hand-keyed ticks (`sources/*-owen`, `apo-bouchier` carry no `anchors.yaml`), so there is nothing to compare. For them `out/*-owen-loose.json` and `out/APo-bouchier-loose.json` hold a proposed position for every Greek line (Cat 1,100, Int 622, APr 3,715, APo Owen 2,289 and Bouchier 2,279 lines with a position). Those would be new ticks, not corrections. Some are out of order (34 in Bouchier, 12 in APo Owen, 16 in APr Owen, 8 in Cat Owen, 9 in Int Owen), which a dense gutter would need to resolve first.

Taylor Cat: ticks after the Archytas note (14a on) were found in a cut that still holds the note; positions are right relative to that cut, and the count of words shifts by 322 after word 12881 against the current text.

Jenkinson and Mure: 12 and 7 current phrases resolve outside their own column chunk in the cut (phrases that straddle a chunk edge), which the table counts normally.

## 4. Proposed anchors file

`proposed-anchors-Cat-edghill.yaml` (same `bekker:`/`at:` format, 236 entries, one header comment line) and `proposed-anchors-Cat-edghill.tsv` (every changed row and every 'differs' row left alone, with the reason). Also `proposed-anchors-Int-edghill.yaml` / `.tsv`. Made by `make_anchors.py`.

Rule: a tick moves only if it is 'differs', not low support, still in order after the move, and the new 9-or-more-word phrase is unique in the work's English and re-locates at the intended word. **Cat/Edghill: 58 ticks move, 16 'differs' rows stay (low support or an order clash), 162 unchanged.** The first tick (`1a1`) is kept at the opening words. Everything else is the current text, byte for byte.

**Caution, column ticks.** 11 moved ticks start in a neighbouring column's chunk (rows marked in the tsv: 2b1, 4b1, 5a1, 5b1, 9b1, 10a1, 10b1, 11a1, 13a1, 13a35, 14a1). The build looks for a phrase only in the chunks of its own Bekker column and then falls back to `_pin_across_cut`, so these will not resolve as written. The existing remedy is `anchor_cuts: true` (used for Lin; `_column_starts` in `stage1_archive.py` cuts the column at each `{column}1` entry). I did not test it for Cat. The edge ticks are estimates; I would have John look at those before any apply.

## 5. Unsure / not done

- No build, no pipeline run, no test run. The proposed phrases re-locate uniquely in the cut word lists (checked in `make_anchors.py`) but not in a built chunk.
- Hand-checks are my reading of the Greek against the printed links, not independent of the links: where both Opus and Codex mislinked a phrase, I could be misled by a link that looks plausible. 12 Cat rows and 6 Int rows checked; no hand-check for Taylor, Jenkinson, or Mure.
- 'Bulk' is my definition: the dominant sentence-level run by Greek-token share, then the clause of its median word. Lines split about evenly between two clauses (3 of 10 in the Cat sample) are coin tosses; the current tick can be as good.
- Run-start can be a few words early or late; ticks are phrase starts, so I allow a 2-word band as 'same'.
- Column-edge ticks (13 in Cat) use a proportional share-out of unlinked tokens, so the exact word is a guess within about 5 words. 9b1 shows it.
- Literal-only and Literal + Loose agree on direction but not on every row; Opus ∩ Codex leaves 3 Cat/Edghill lines with no Literal link.
- Near rows (38 in Cat, 1 in Int) were not touched.
- The `1a1` tick, and any chapter's first tick, may want to stay at the chapter's opening whatever the links say; I kept only `1a1`.
- Owen and Bouchier: no hand ticks, so no comparison; positions for every line exist but are unreviewed.

## Files

All under `/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/audit/`: `common.py`, `yaml_lite.py`, `check_cuts.py`, `place.py`, `handcheck.py`, `make_anchors.py`, `build_report.py`, `run_all.sh` (stdlib python3 only); `out/<work>-<trans>[-loose].json` (one row per tick or Greek line); `cut_vs_source.json`; `handcheck_dump.txt`, `handcheck_dump_int.txt`; `proposed-anchors-*.yaml|tsv`; this report.
