# The 76 changes, applied

24 December 2026, on `claude/bekker-rehearsal`. John: **"if the chapter break thing shifts the numbers, why don't we do chapter breaks before we do Becker"**, and **"Tell Becker's session to fix the chapter breaks, yeah."**

All 76 changes in `proposed-changes.json` are in: 40 move the start of a chapter in our Greek, 36 move an English break. Each was read, Greek beside English, first in the sources and again in the built pages. None was left out.
No word of any text changed, and no other chapter's start or text did: the built Greek and all 59 translations were compared with the build before.
The 14 openings of kinds (c) and (d) are as they were. They are John's.

The other files here are the audit's, copied from `claude/chapter-break-audit` (122fa6c3) unchanged. `apply_greek.py`, `apply_breaks.py` and `carry_gloss.py` are the tools that made the change; each has run once and is kept as the record.

## Bekker numbers

Every number within about six lines of a moved break was read against the Greek, on both sides.

**Four moved,** because their own English is now on the other side of the break:

| | Now on |
|---|---|
| On the Heavens 310a15 | "the terms in which they state them." |
| Generation and Corruption 324b25 | "We must go on to discuss how it" |
| Generation and Corruption 332a3 | "Let us nevertheless supplement our theory by" |
| History of Animals 564b14 | "It has been previously stated that fishes are not all" |

Three more stay on their words, but the phrase that marks the place ran across the break and was cut short: Metaphysics 1069b7, On Sense 437a19, History of Animals 546b15.

**Fifteen are gone.** Each marked the line where the chapter used to open and stood only for that; the page now labels the line where it opens today: Eudemian Ethics 1223b37, 1225a34, 1225b17, 1230a34, 1239b3, 1240b38, 1241a34; Parts of Animals 664a12, 673a32; Generation of Animals 717a11, 745b21, 755a6, 755a36; History of Animals 592a28, 605b6.

Two repairs are no longer needed and were taken out: the lines of Generation of Animals 755b and Parts of Animals 673b that stood in the column before, because the translator opened the chapter a column later than our Greek did.

## What else moved with the breaks

- **The level columns** (`pipeline/data/level`): their words were carried to the same words by `docs/bekker-rehearsal/level_check.py --write`.
- **The gloss maps** (`alignment-results`), which the site doesn't read: six carried. Those of History of Animals, On Youth and On Sense didn't fit their texts before this either, and were left alone.
- **Taylor's Categories** is built from its transcript, so `pipeline/tools/build_taylor_1812.py` moves the sentence too (`OPENS_NEXT`).
- **The word links** in `docs/mockups/2026-11-18-word-hover/` count words within the translators' own chapters. They are as they were.

## To undo one

- **A Greek start:** take its line out of `chapters.extra` in the manifest (and the `-public` one). In the Magna Moralia and where the manifest lists every chapter, put back the place in the table.
- **An English break:** move the sentence back in `sources/`.
- Then `docs/bekker-rehearsal/apply.py`, build, and `level_check.py NEW OLD --write`.

## Where each Greek start stood

| Chapter | It stood at | It stands at |
|---|---|---|
| Parts of Animals III.11 | 673a32 Τίνος μὲν οὖν ἕνεκέν ἐστιν | 673b4 Πάντα δὲ τὰ σπλάγχνα ἐν |
| Eudemian Ethics VII.5 | 1239b3 ὅτι μὲν οὖν πλείονες τρόποι | 1239b6 ἐπεὶ δὲ τὸ φίλον λέγεται |
| Eudemian Ethics VII.6 | 1240a5 πόσα μὲν οὖν εἴδη φιλίας | 1240a8 περὶ δὲ αὐτὸν αὑτῷ φίλον |
| Eudemian Ethics II.9 | 1225a34 ὥστ' εἰ τὸ ἑκούσιον καὶ | 1225a36 ἐπεὶ δὲ τοῦτ' ἔχει τέλος |
| Eudemian Ethics III.2 | 1230a34 περὶ ποῖα μὲν οὖν ἐστιν | 1230a36 περὶ δὲ σωφροσύνης καὶ ἀκολασίας |
| Generation of Animals IV.5 | 773a30 Περὶ μὲν οὖν ὀλιγοτοκίας καὶ | 773a32 Τῶν δὲ ζῴων τὰ μὲν |
| Rhetoric III.9 | 1409a22 ὅτι μὲν οὖν εὔρυθμον δεῖ | 1409a24 τὴν δὲ λέξιν ἀνάγκη εἶναι |
| Eudemian Ethics VII.7 | 1240b38 ποσαχῶς μὲν οὖν τὸ φιλεῖν | 1241a1 οἰκεῖον δὲ τῇ σκέψει θεωρῆσαι |
| Generation of Animals III.4 | 755a6 Περὶ μὲν οὖν τῶν ἐν | 755a7 οἱ δὲ πλεῖστοι τῶν ἄλλων |
| Parts of Animals III.5 | 667b10 Καὶ περὶ μὲν τῆς καρδίας | 667b13 Ἑπόμενον δ' ἂν εἴη καὶ |
| Eudemian Ethics II.8 | 1223b37 ὅτι μὲν τοίνυν οὐκ ἔστι | 1223b38 ὅτι δ' οὐδὲ κατὰ προαίρεσιν |
| Eudemian Ethics VII.9 | 1241b10 καὶ περὶ μὲν φιλίας τῆς | 1241b11 δοκεῖ δὲ τό τε δίκαιον |
| Generation of Animals III.5 | 755a36 Ὅτι μὲν οὖν αὐξάνεταί τε | 755b1 Ὅτι δ' ᾠοτοκοῦσι καὶ οὗτοι |
| Generation of Animals II.7 | 745b21 Πῶς μὲν οὖν ἕκαστον συνίσταται | 745b22 Ἔχει δὲ τὴν αὔξησιν τὰ |
| Generation of Animals I.9 | 718b27 ὅπου δὲ τὸ πέρας καὶ | 718b27 Ἔχει δὲ καὶ τὰ ζῳοτοκοῦντα |
| Generation of Animals III.2 | 752a9 Διότι μὲν οὖν τὰ μὲν | 752a10 Ἀποκρίνεται δ' ἐν τοῖς ᾠοῖς |
| History of Animals VIII.3 | 592a28 Τὰ μὲν οὖν περὶ τὴν | 592a29 Τῶν δ' ὀρνίθων ὅσοι μὲν |
| Eudemian Ethics II.10 | 1225b17 περὶ μὲν οὖν τοῦ ἑκουσίου | 1225b18 περὶ δὲ προαιρέσεως μετὰ τοῦτο |
| Generation of Animals I.4 | 717a11 Τὰ μὲν οὖν εἰρημένα μόρια | 717a12 Περὶ δὲ τῆς ἐν τοῖς |
| History of Animals VIII.12 | 596b19 Τροφαῖς μὲν οὖν χρῶνται τὰ | 596b20 Αἱ δὲ πράξεις αὐτῶν ἅπασαι |
| History of Animals VIII.27 | 605b6 Περὶ μὲν οὖν τῶν τετραπόδων | 605b7 Τῶν δ' ἐντόμων τὰ πλεῖστα |
| Parts of Animals III.3 | 664a12 Περὶ μὲν οὖν τῶν ἐν | 664a13 ὑπὸ δὲ τὴν κεφαλὴν ὁ |
| Generation of Animals I.2 | 716a1 Περὶ μὲν οὖν φυτῶν αὐτὰ | 716a2 Περὶ δὲ τῶν ἄλλων ζῴων |
| Eudemian Ethics VII.8 | 1241a34 περὶ μὲν οὖν ὁμονοίας καὶ | 1241a35 ἀπορεῖται δὲ διὰ τί μᾶλλον |
| Magna Moralia I.21 | 1191a36 Ἡ μὲν οὖν ἀνδρεία καὶ | 1191a37 σωφροσύνη δ' ἐστὶν μεσότης ἀκολασίας |
| Generation of Animals IV.4 | 769b30 καὶ γὰρ τὸ τέρας ἀναπηρία | 769b30 Δημόκριτος μὲν οὖν ἔφησε γίγνεσθαι |
| History of Animals VIII.7 | 595b4 Ταῦτα μὲν οὖν τοῦτον ἔχει | 595b5 Οἱ δὲ βόες εἰσὶ μὲν |
| Politics VIII.3 | 1337b24 γράμματα καὶ γυμναστικὴν καὶ μουσικὴν | 1337b23 ἔστι δὲ τέτταρα σχεδὸν ἃ |
| Magna Moralia I.32 | 1193a27 Ὁ μὲν οὖν φίλος τοιοῦτος | 1193a28 ἀλήθεια δέ ἐστιν μεταξὺ εἰρωνείας |
| Magna Moralia II.9 | 1207b19 Περὶ μὲν οὖν εὐτυχίας τοσαῦτα | 1207b20 ἐπειδὴ δὲ ὑπὲρ ἑκάστης τῶν |
| Magna Moralia II.4 | 1200a34 Ταῦτα μὲν μέχρι τούτου μετὰ | 1200a36 μετὰ δὲ ταῦτα ἀναγκαῖόν ἐστιν |
| Progression of Animals 7 | 707a16 ἑκάστην τῶν ἐν τοῖς ῥηθεῖσι | 707a16 δῆλον οὖν ὡς ἢ μόνοις |
| De Interpretatione 11 | 20b12 γίγνεται κατάφασις καὶ ἀπόφασις δῆλον | 20b12 τὸ δὲ ἓν κατὰ πολλῶν |
| Categories 10 | 11b15 ὑπὲρ αὐτῶν ἐῤῥήθη ὑπὲρ μὲν | 11b15 ὑπὲρ μὲν οὖν τῶν προτεθέντων |
| De Interpretatione 8 | 18a12 ἢ ψευδής μία δέ ἐστι | 18a12 μία δέ ἐστι κατάφασις καὶ |
| Virtues and Vices 5 | 1250b12 αἰδώς εὐλάβεια ἐγκρατείας δ' ἐστὶ | 1250b12 ἐγκρατείας δ' ἐστὶ τὸ δύνασθαι |
| Athenian Constitution 66 | 66a1 τὸν μισθόν ἐπειδὰν δὲ πάντα | 66a1 ἐπειδὰν δὲ πάντα πλήρη ᾖ |
| Athenian Constitution 68 | 68a1 ἢ ἀποτεῖσαι τὰ δὲ δημόσια | 68a1 τὰ δὲ δημόσια τῶν δικαστηρίων |
| Athenian Constitution 69 | 69a1 τὸν ξύλινον πάντες δ' ἐπειδὰν | 69a1 πάντες δ' ἐπειδὰν ὦσι διεψηφισμένοι |
| Athenian Constitution 65 | 65a1 εἰληχός αὐτὸς δὲ δείξας̣ π̣ά̣λ̣ι̣ν̣ | 65a1 αὐτὸς δὲ δείξας̣ π̣ά̣λ̣ι̣ν̣ τ̣ῷ |

## Where each English break stood

| Chapter | Translation | The words that crossed | How many | They stood | They stand |
|---|---|---|---|---|---|
| Topics V.7 | Pickard-Cambridge | “Next, look from the point of …” | 312 | at the end of the chapter before | at the head of this chapter |
| Topics VI.12 | Pickard-Cambridge | “If he has rendered the definition …” | 134 | at the end of the chapter before | at the head of this chapter |
| Sophistical Refutations 5 | Owen | “The elenchi, then, which belong to …” | 83 | at the head of this chapter | at the end of the chapter before |
| Economics II.2 | Forster | “We have now mentioned the various …” | 78 | at the head of this chapter | at the end of the chapter before |
| Metaphysics XII.2 | Ross | “Sensible substance is changeable. Now if …” | 52 | at the head of this chapter | at the end of the chapter before |
| On Youth 4 | G. R. T. Ross | “Thus if, on the one hand, …” | 51 | at the head of this chapter | at the end of the chapter before |
| Isagoge 15 | Owen | “In what respect species differs from …” | 43 | at the head of this chapter | at the end of the chapter before |
| Prior Analytics II.12 | Owen | “It is palpable, therefore, that in …” | 25 | at the end of the chapter before | at the head of this chapter |
| Isagoge 17 | Owen | “It remains to speak of property …” | 20 | at the head of this chapter | at the end of the chapter before |
| Isagoge 6 | Owen | “Having discussed all that were proposed, …” | 25 | at the head of this chapter | at the end of the chapter before |
| Parts of Animals II.6 | Ogle | “So much then of blood and …” | 27 | at the head of this chapter | at the end of the chapter before |
| Generation and Corruption II.10 | Joachim | “As to our own theory-we have …” | 29 | at the head of this chapter | at the end of the chapter before |
| Metaphysics IX.7 | Ross | “What, and what kind of thing, …” | 19 | at the head of this chapter | at the end of the chapter before |
| Prior Analytics II.11 | Owen | “What therefore conversion is, and how …” | 20 | at the end of the chapter before | at the head of this chapter |
| Prior Analytics II.23 | Owen | “How therefore terms subsist as to …” | 21 | at the end of the chapter before | at the head of this chapter |
| Parts of Animals III.10 | Ogle | “We have now dealt with the …” | 18 | at the head of this chapter | at the end of the chapter before |
| Rhetoric II.15 | Roberts | “So much for the types of …” | 17 | at the head of this chapter | at the end of the chapter before |
| On the Heavens IV.3 | Stocks | “These, then, are the views which …” | 19 | at the head of this chapter | at the end of the chapter before |
| History of Animals V.15 | Thompson | “So much for the copulations of …” | 10 | at the head of this chapter | at the end of the chapter before |
| History of Animals VI.10 | Thompson | “So much for the conception and …” | 9 | at the head of this chapter | at the end of the chapter before |
| Posterior Analytics I.25 | Bouchier | “This may suffice to shew that …” | 12 | at the end of the chapter before | at the head of this chapter |
| Categories 10 | Taylor | “What has been said, therefore, of …” | 11 | at the end of the chapter before | at the head of this chapter |
| Categories 10 | Owen | “Of the proposed genera therefore, sufficient …” | 9 | at the end of the chapter before | at the head of this chapter |
| On Sense 2 | Beare | “Of the distinctive potency of each …” | 16 | at the head of this chapter | at the end of the chapter before |
| Athenian Constitution 26 | Kenyon | “In this way was the Council …” | 15 | at the end of the chapter before | at the head of this chapter |
| History of Animals VII.5 | Thompson | “When women have partaken of salt …” | 18 | at the head of this chapter | at the end of the chapter before |
| Posterior Analytics II.3 | Bouchier | “It has now been made clear …” | 18 | at the end of the chapter before | at the head of this chapter |
| History of Animals IX.37 | Thompson | “So much for the habits of …” | 7 | at the head of this chapter | at the end of the chapter before |
| History of Animals IX.40 | Thompson | “So much for the spider. …” | 5 | at the head of this chapter | at the end of the chapter before |
| History of Animals IX.42 | Thompson | “So much for the habits of …” | 7 | at the head of this chapter | at the end of the chapter before |
| Posterior Analytics I.22 | Bouchier | “That affirmative demonstration terminates at a …” | 14 | at the head of this chapter | at the end of the chapter before |
| Generation and Corruption II.5 | Joachim | “Let us nevertheless supplement our theory …” | 12 | at the end of the chapter before | at the head of this chapter |
| Metaphysics XII.8 | Ross | “It is clear, then, why these …” | 11 | at the head of this chapter | at the end of the chapter before |
| Topics I.8 | Owen | “Let therefore "same" be triply divided, …” | 10 | at the end of the chapter before | at the head of this chapter |
| Generation and Corruption I.8 | Joachim | “We must go on to discuss …” | 17 | at the end of the chapter before | at the head of this chapter |
| Posterior Analytics II.4 | Bouchier | “This may be regarded as the …” | 11 | at the end of the chapter before | at the head of this chapter |
