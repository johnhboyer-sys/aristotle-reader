# A second model reads eight finished audits: Metaphysics, Physics, De caelo, De anima (Wallace), Generation and Corruption, Meteorology, Rhetoric (Roberts), Politics

**The second model is making more errors than it catches, but the ones it catches lie in one place.** Where the first two readers of an audit had agreed, the audit's word holds: 1 number in 371 went
against it. Where they had been in dispute, 22 in 292 did (8%), and half of those are R7. So the disputed numbers are worth rereading, the R7 ones first. The agreed numbers are not, and no work needs
redoing as a whole. The disputed ones have since been reread, and 45 of them move (see "The rest of the disputed numbers, read again").

Nothing in the other sessions' files was changed.

## What was done

- **Draw.** 60 settled numbers at random from each work, then 30 more from each that had been in dispute: 720 in all. Seeds and the commit of each audit are in `sources.json`. Left out: what an audit left open, gave to
  John or set by hand, and lines whose English stands in another chapter.
- **Second model.** A smaller model placed all 720 blind, with the brief used for the Eudemian Ethics.
- **Fresh reader.** The main model placed blind the 93 numbers where the second model did not give the audit's word, mixed with 93 where it did. The readers were not told there was a dispute.
- **The second model again.** It read those 186 a second time, blind to its first answers.

"Apart" means more than two words away. Column starts are counted by themselves: there, a reader often gives R3's word and names the audit's as better.

## Random draw, by work

| | numbers, column starts apart | second model apart | column starts | apart | gives R3's word, ours as better |
|---|---|---|---|---|---|
| Metaphysics | 53 | 1 (2%) | 7 | 0 | 0 |
| Physics | 49 | 1 (2%) | 11 | 1 | 1 |
| De caelo | 55 | 7 (13%) | 5 | 0 | 0 |
| De anima | 53 | 2 (4%) | 7 | 0 | 3 |
| Gen. and Corr. | 53 | 2 (4%) | 7 | 0 | 3 |
| Meteorology | 51 | 3 (6%) | 9 | 1 | 1 |
| Rhetoric | 52 | 2 (4%) | 8 | 0 | 1 |
| Politics | 57 | 2 (4%) | 3 | 0 | 2 |
| **all** | **423** | **20 (5%)** | **57** | **2** | **11** |

The fresh reader upheld the audit on both column starts.

## Agreed and disputed, both draws (column starts apart)

| | agreed: read | apart | fresh reader against the audit too | disputed: read | apart | fresh reader against the audit too |
|---|---|---|---|---|---|---|
| Metaphysics | 52 | 1 | 0 | 31 | 6 (19%) | 2 |
| Physics | 43 | 0 | 0 | 36 | 6 (17%) | 1 |
| De caelo | 49 | 3 | 0 | 36 | 12 (33%) | 3 |
| De anima | 47 | 1 | 0 | 36 | 7 (19%) | 2 |
| Gen. and Corr. | 43 | 1 | 0 | 40 | 12 (30%) | 3 |
| Meteorology | 44 | 3 | 1 | 37 | 4 (11%) | 3 |
| Rhetoric | 47 | 0 | 0 | 35 | 6 (17%) | 4 |
| Politics | 46 | 0 | 0 | 41 | 9 (22%) | 4 |
| **all** | 371 | 9 | 1 | 292 | 62 (21%) | 22 |

## Whose side the fresh reader took (71 numbers, column starts apart)

| | the audit's | the second model's | neither |
|---|---|---|---|
| first two readers had agreed | 8 | 1 | 0 |
| had been in dispute | 38 | 22 | 2 |
| **all** | **46 (65%)** | **23 (32%)** | **2** |
| Metaphysics | 5 | 2 | 0 |
| Physics | 5 | 1 | 0 |
| De caelo | 11 | 3 | 1 |
| De anima | 6 | 2 | 0 |
| Gen. and Corr. | 9 | 3 | 1 |
| Meteorology | 3 | 4 | 0 |
| Rhetoric | 2 | 4 | 0 |
| Politics | 5 | 4 | 0 |

| by the audit's rule | the audit's | the second model's | neither | disputed numbers read | of these, both later readers against the audit |
|---|---|---|---|---|---|
| R1 | 18 | 7 | 0 | 132 | 7 (5%) |
| R2 | 4 | 2 | 0 | 23 | 2 |
| R4 | 3 | 0 | 1 | 24 | 0 |
| R5 | 2 | 1 | 0 | 17 | 1 |
| R6 | 11 | 2 | 1 | 28 | 2 |
| **R7** | **8** | **11** | 0 | **68** | **10 (15%)** |

- **Controls.** Where the second model had given the audit's word, the fresh reader was still apart on 6 of 93, five of them disputed numbers: Meta. 983b30, 1073b35, De an. 423b20, 430a25, Mete. 344b20, Pol. 1308b30.
  On 1073b35 and 344b20 the second model, read again, was off the audit's word too.
- **The second model against itself.** Read again on the 71, it repeated its answer on 44, went back to the audit's word on 25 and gave a third place on 2. Where the fresh reader sided with the audit it went back about half
  the time (22 of 46). Where the fresh reader sided with it, it held on 19 of 23.

## What the figures support

1. **Agreed numbers stand.** The second model was apart on 9 of 371, and the fresh reader upheld the audit on 8 of the 9. There is no case for rereading them.
2. **Disputed numbers do not all stand.** There are 752 of them among 7,018 settled numbers, column starts left out (`pool.py`). At 8%, some 55 to 60 of them would have two later readers against them, with a likely range of about 35 to 85.
   One more reading by each model would find them. 460 have not been read here.
3. **R7 is the rule to reread first.** It is the only rule on which the fresh reader sided with the second model more often than not. The usual case is a line that opens with a word or two closing a sentence, where
   the audit moved the number on to the next sentence although the line's own words before it are not outnumbered (Pol. 1278a25, Phys. 263a10, Rhet. 1377a25). 181 disputed numbers are R7, 113 of them not read here.
4. **R6 is where the second model errs.** It was apart on 13 of 28 disputed R6 numbers, and the fresh reader sided with the audit on 11 of the 14 R6 numbers it read. It is no reason to touch R6.
5. **No work stands out.** De caelo and Generation and Corruption have the highest rates of difference, but mostly by the second model's error: the fresh reader upheld the audit on 11 of 15 and 9 of 13. Rhetoric,
   Meteorology and Politics have the most cases against the audit, 4, 4 and 4. These counts are too small to rank the works.
6. **How to use a second model.** Do not take its word alone. Have it read twice, and send on only what it says both times.

**Two cautions.** The fresh reader is the same model as the audits' own readers, so it may share their mistakes, and "sides with the audit" is weaker proof than it looks. And two later readers against an audit do not prove it wrong: on
Mete. 379a10, 341b35 and Rhet. 1368b15 every earlier reading listed in the audit had given the audit's word.

## The 23 numbers with both later readers against the audit

In brackets: rule and word number in the chapter. "Settled by" is the audit's own label. Mete. 389b10 is the one the first two readers had agreed on: both first gave the place the later readers give, and the R7 recount moved it.

| | Greek line | the audit | both later readers | settled by |
|---|---|---|---|---|
| Meta 1091b15 | ᾤοντο εἶναι μάλιστα. —ἡ μὲν οὖν ἀπορία αὕτη, ποτέρως δεῖ | they thought its substance lay mainly (R2, 396) | This then is the (R7, 405) | third |
| Meta 993b10 | φέγγος ἔχει τὸ μεθ' ἡμέραν, οὕτω καὶ τῆς ἡμετέρας ψυχῆς | blaze of day so is the (R7, 153) | are to the blaze (R1, 150) | third |
| Phys 263a10 | συμβαίνει ἠριθμηκέναι ἀριθμόν· τοῦτο δ' ὁμολογουμένως ἐστὶν | we have reckoned an infinite number (R7, 1457) | we have the result (R1, 1446) | third |
| Cael 273b15 | ἀδύνατον. Ἔτι δὲ καὶ ἐγχωρεῖ σύμμετρα λαβεῖν· οὐδὲν γὰρ | Again b we may assume weights (R7, 519) | impossibility as before Again (R2, 516) | third |
| Cael 290a5 | μείζων περιοισθήσεται κύκλος), τό τε μὴ διασπᾶσθαι τὸν | And secondly the fact that the (R7, 573) | the revolution of the (R1, 557) | third |
| Cael 301a20 | ἐξ ἑνὸς καὶ συγκεκριμένου. Ὅτι μὲν οὖν ἐστι φυσική τις κίνησις | of unity and combination These arguments (R2, 867) | a previous state of (R2, 864) | third |
| DA 406b10 | δ' ἑτέρου ἕνεκεν. τὴν δὲ ψυχὴν μάλιστα φαίη τις ἂν ὑπὸ τῶν | And yet about the only thing (R5, 855) | the good relative. And (R2, 852) | three of five |
| DA 435b10 | κατὰ συμβεβηκός, οἷον ἂν ἅμα τῷ ψόφῳ ὦσις γένηται | as for example when a push (R7, 345) | incidentally destroy the animal (R1, 338) | R7 counted |
| GC 317b15 | καὶ νῦν λεκτέον, ὅτι τρόπον μέν τινα ἐκ μὴ ὄντος ἁπλῶς | the following concise restatement of our (R6, 289) | must here be offered (R1, 296) | three of five |
| GC 321a30 | δ' ἄν τις καὶ τί ἐστι τὸ αὐξανόμενον, πότερον ᾧ προστίθεταί | One might raise a further difficulty (R1, 1466) | What is 'that which (R7, 1472) | R7 counted |
| GC 323b5 | μᾶλλον ποιητικὸν ἢ παθητικὸν εἶναι θάτερον θατέρου (πάντα | neither of two 'likes' is more (R6, 37) | is more apt than (R1, 41) | three of five |
| Mete 341b35 | διάττειν γίγνονται. ὁτὲ μὲν οὖν ὑπὸ τῆς κινήσεως ἡ ἀναθυμίασις | The cause of these shooting-stars is (R7, 415) | we get what are (R2, 409) | three of five |
| Mete 356b10 | ἐλάττω τε γίγνεσθαι τὸ πλῆθος, ὥσπερ φησὶ Δημόκριτος, | the sea is diminishing and will (R1, 92) | thinks like Democritus that (R4, 88) | three of five |
| Mete 379a10 | γὰρ ἐγένετο, καὶ ὡρίσθη τῷ ὑγρῷ τὸ ξηρὸν ἐργαζομένων | were their matter and the operation (R1, 398) | and the operation of (R7, 401) | three of five |
| Mete 389b10 | γονὴ καὶ μυελὸς καὶ ὀπὸς καὶ πάντα τὰ τοιαῦτα, φθειρόμενα | but when they perish and fall (R7, 236) | semen marrow fig-juice and (R1, 216) | R7 counted |
| Rhet 1360b30 | τοίνυν ὁμοίως καὶ τούτων ἕκαστον τί ἐστιν. | As we have already ascertained what (R1, 292) | what each of these (R7, 309) | three |
| Rhet 1368b15 | ἢ μίαν ἢ πλείους, περὶ τοῦτο ὃ μοχθηροὶ τυγχάνουσιν | the bad quality or qualities that (R1, 182) | or qualities that he (R1, 185) | reread |
| Rhet 1374a20 | νόμοι ἀγορεύουσιν εἴρηται, τῶν δ' ἀγράφων δύο ἔστιν εἴδη· | the laws have something to say (R7, 812) | We have now discussed (R1, 804) | three |
| Rhet 1377a25 | αὐτόν, ὑπὲρ ὧν ἐκείνους ἀξιοῖ ὀμόσαντας δικάζειν. εἰ δὲ | in a case where you demand (R7, 2078) | you yourself were unwilling (R1, 2070) | reread |
| Pol 1278a25 | τεχνιτῶν. ἐν Θήβαις δὲ νόμος ἦν τὸν δέκα ἐτῶν μὴ ἀπεσχημένον | At Thebes there was a law (R7, 398) | of them are rich (R2, 394) | third, and three readings |
| Pol 1278a30 | μὴν ἀλλ' ἐπεὶ δι' ἔνδειαν τῶν γνησίων πολιτῶν ποιοῦνται | when there is a dearth of (R1, 461) | the law is relaxed (R6, 457) | third |
| Pol 1302b30 | μάχην κακῶς πολιτευομένων ἡ δημοκρατία διεφθάρη, καὶ | the bad administration of the democracy (R7, 295) | the battle of Oenophyta (R1, 291) | third |
| Pol 1319a30 | γένος ὡς εἰπεῖν ῥᾳδίως ἐκκλησιάζει· οἱ δὲ γεωργοῦντες διὰ | people of this class can readily (R1, 748) | class can readily come (R2, 751) | again, third |

## The rest of the disputed numbers, read again

After these figures the managing session asked for every disputed number not yet read: 459 more from the eight audits, and 94 of mine from the works in the two folders beside this one. Each was read
once by each model. The brief (`BRIEF-REST.md`) spelled out the R7 count for a line that opens with a word or two closing a sentence, and gave no hint of the audits' words. With the numbers above, 846 numbers now have a
second-model reading: 845 disputed, and one agreed, Mete. 389b10, which both later readers had gone against. One Physics number in dispute could not be drawn.

**On 744 of the 846 (88%) at least one later reader gives the audit's word, and it holds. On 102 neither does.** Those were settled one by one:

| | move | both words recorded | stay | |
|---|---|---|---|---|
| R7 in play: the words counted, before and after (`counts.json`) | 41 | - | 6 | the count decides, not the vote |
| no R7: all readings, old and new | 4 | - | 20 | it moves only if another place has more of them than the audit's |
| R4, R5 or an R6 short opener in play | - | 31 | - | left for John's answers |

By work:

| | read | move | recorded | stay |
|---|---|---|---|---|
| Meta | 100 | 5 | 2 | 2 |
| Phys | 118 | 6 | 4 | 2 |
| Cael | 61 | 3 | 2 | 3 |
| DA | 55 | 1 | 1 | 2 |
| GC | 55 | 2 | 4 | 1 |
| Mete | 92 | 3 | 4 | 3 |
| Rhet | 108 | 10 | 1 | 5 |
| Pol | 163 | 9 | 7 | 5 |
| Sens | 3 | 1 | 1 | 0 |
| Mem | 2 | 0 | 0 | 0 |
| Somn | 1 | 0 | 0 | 0 |
| Insomn | 5 | 0 | 1 | 0 |
| Juv | 12 | 2 | 0 | 0 |
| MA | 4 | 1 | 0 | 0 |
| IA | 5 | 1 | 0 | 0 |
| PA | 42 | 1 | 2 | 1 |
| EE | 9 | 0 | 1 | 0 |
| MM | 11 | 0 | 1 | 2 |

- **28 of the 41 undo an R7 move the count does not support.** On 19 of them it is a tie, and a tie stays; on the other 9 the earlier line's words are fewer, are supplied by the translator, or too few of the line's own follow.
- **13 go the other way:** the count calls for an R7 move and the audit had not made it, or had stopped short.
- **5 of the moves are close** and are marked so: Cael. 270a20, De an. 435b10, Rhet. 1360b30, 1377a25, Pol. 1319b35. Three turn on whether words the translator supplies count, which is on John's page.
- The counts were made by one reader, who could see the audit's word. The readings were blind; the counts were not. Each count is written out so that it can be checked.
- On 15 of the 41 the count goes against most of the readings, old and new: Cael 270a20, Meta 1034a10, Mete 341b35, Mete 379a10, Phys 203a25, Phys 244a15, Pol 1278a25, Pol 1253a30, Pol 1277b20, Pol 1300a15, Pol 1303b20, Pol 1319b35, Rhet 1373a35, Rhet 1396a25, Rhet 1418b10.
- An audit's reason for passing over earlier readings is not weighed in the vote, only the readings.

The moves, with reasons and all readings, are in `moves/`, one file a work, and in one list in `moves/README.md`. In a move settled by count, "stays" means that the number stays on the line's own first words, not on the audit's.
Only my own works have been changed: six numbers in `../bekker-audit-pn-ma-ia-pa`.

## Files

`draw.py` (the draws), `score.py` (every figure here: `score.py OUT READ --final`), `pool.py` (how many numbers had been in dispute), `BRIEF.md` and `check.py` (the readers' brief and answer check), `data/` (keys and
all readings: `second/`, `fresh/`, `again/`; `set-p/` and `set-q/`, the main and the second model on the rest; `old.json`, every reading the audits had taken). For the rest: `own.py`, `draw.py … rest`, `pack.py`, `gather.py`, `rest.py`, `moves.py`.
