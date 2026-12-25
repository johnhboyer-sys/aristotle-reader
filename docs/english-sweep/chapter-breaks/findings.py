"""The disagreements as read by hand, Greek beside English (2026-12-24). build_list.py checks each against the
live text and writes LIST.md and proposed-changes.json.

F(work, book, chapter, translation, kind, theirs, berlin, english)
  theirs   where that translator opens the chapter in our Greek: "<Bekker line> <first word there>"
  berlin   where Bekker's Berlin edition (1831) sets the chapter number: "ours", "theirs", another place, or None
  english  the first words of the English that would move if the English gave way: for a translator who starts late,
           words near the end of the chapter before; for one who starts early, the words where the chapter would open
"""
R = []
def F(work, book, ch, who, kind, theirs, berlin, english=None, note=""):
    R.append(dict(work=work, book=book, chapter=ch, who=who, kind=kind, theirs=theirs, berlin=berlin, english=english, note=note))

# (a) our Greek is the odd one out; Bekker's own number stands where the translator starts
E = "Solomon"
RK = "Rackham's Loeb (not on the public site) starts it there too."
F("EE", 2, 8, E, "a", "1223b38 ὅτι", "theirs", "That the voluntary then", RK)
F("EE", 2, 9, E, "a", "1225a36 ἐπεὶ", "theirs", "So that if the voluntary", RK)
F("EE", 2, 10, E, "a", "1225b18 περὶ", "theirs", "Such, then, is the completion", RK)
F("EE", 3, 2, E, "a", "1230a36 περὶ", "theirs", "In regard, then, to what things", RK)
F("EE", 4, 5, E, "a", "1239b6 ἐπεὶ", "theirs", "That, then, there are several sorts", RK)
F("EE", 4, 6, E, "a", "1240a8 περὶ", "theirs", "The number then of kinds", RK)
F("EE", 4, 7, E, "a", "1241a1 οἰκεῖον", "theirs", "The various senses then of loving", RK)
F("EE", 4, 8, E, "a", "1241a35 ἀπορεῖται", "theirs", "So much then about agreement", RK)
F("EE", 4, 9, E, "a", "1241b11 δοκεῖ", "theirs", "So much then for friendship", RK)
P = "Platt"
F("GA", 1, 2, P, "a", "716a2 Περὶ", "theirs", "Plants, however, must")
F("GA", 1, 4, P, "a", "717a12 Περὶ", "theirs", "Such is the description")
F("GA", 1, 9, P, "a", "718b27 Ἔχει", "theirs", "and where is the end", "Our Greek opens this chapter inside a sentence.")
F("GA", 2, 7, P, "a", "745b22 Ἔχει", "theirs", "We have now stated how each")
F("GA", 3, 2, P, "a", "752a10 Ἀποκρίνεται", "theirs", "We have thus stated why some eggs")
F("GA", 3, 4, P, "a", "755a7 οἱ", "theirs", "Such is the process of development")
F("GA", 3, 5, P, "a", "755b1 Ὅτι", "theirs", "So much for the growth of such eggs")
F("GA", 4, 4, P, "a", "769b30 Δημόκριτος", "theirs", "for monstrosity is also a kind", "Our Greek opens this chapter inside a sentence.")
F("GA", 4, 5, P, "a", "773a32 Τῶν", "theirs", "We have now spoken of the production")
T = "Thompson"
F("HA", 8, 3, T, "a", "592a29 Τῶν", "theirs", "And so much for the food of fishes")
F("HA", 8, 7, T, "a", "595b5 Οἱ", "theirs", "So much for these animals")
F("HA", 8, 12, T, "a", "596b20 Αἱ", "theirs", "So much for the food of animals")
F("HA", 8, 27, T, "a", "605b7 Τῶν", "theirs", "So much, then, for quadrupeds")
F("MM", 1, 21, "Stock", "a", "1191a37 σωφροσύνη", "theirs", "Such, then, are courage", "Bekker numbers it 22; the place is the same.")
F("MM", 1, 32, "Stock", "a", "1193a28 ἀλήθεια", "paragraph", "Such, then, is the friendly man")
F("MM", 2, 4, "Stock", "a", "1200a36 μετὰ", "theirs", "So much then for these matters")
F("MM", 2, 9, "Stock", "a", "1207b20 ἐπειδὴ", "theirs", "So much then about good fortune")
F("PA", 3, 3, "Ogle", "a", "664a13 ὑπὸ", "theirs", "So much, then, of the parts")
F("PA", 3, 5, "Ogle", "a", "667b13 Ἑπόμενον", "theirs", "Thus much of the heart")
F("PA", 3, 11, "Ogle", "a", "673b4 Πάντα", "theirs", "The purposes, then, for which the viscera")
F("Pol", 8, 3, "Jowett", "a", "1337b23 ἔστι", "theirs")
F("Pol", 8, 3, "Ellis", "a", "1337b23 ἔστι", "theirs")
F("Rhet", 3, 9, "Freese", "a", "1409a24 τὴν", "theirs", "That the style should be rhythmical")
F("Rhet", 3, 9, "Roberts", "a", "1409a24 τὴν", "theirs", "We have now seen that our language")

# (a) a word or two out: our Greek opens inside a sentence because the place was given by line alone
W = "Our Greek opens at the start of the printed line, inside a sentence."
F("Cat", 1, 10, "Edghill", "word", "11b15 ὑπὲρ", "theirs", note=W)
F("Int", 1, 8, "Edghill, Taylor, Owen", "word", "18a12 μία", "theirs", note=W)
F("Int", 1, 11, "Edghill, Taylor, Owen", "word", "20b12 τὸ", "theirs", note=W)
F("IA", 1, 7, "Farquharson", "word", "707a16 δῆλον", "theirs", note=W)
F("VV", 1, 5, "Solomon", "word", "1250b12 ἐγκρατείας", "theirs", note=W)
F("AthPol", 1, 65, "Kenyon", "word", "65a1 αὐτ", None, note=W)
F("AthPol", 1, 66, "Kenyon", "word", "66a1 ἐπειδὰν", None, note=W)
F("AthPol", 1, 68, "Kenyon", "word", "68a1 τὰ", None, note=W)
F("AthPol", 1, 69, "Kenyon", "word", "69a1 πάντες", None, note=W)

# (b) one translator is off; Bekker's number stands with our Greek
B = "Bouchier"
F("APo", 1, 22, B, "b", "82b35 ὅτι", "ours", "It clearly terminates in the case")
F("APo", 1, 25, B, "b", "86a32 ὅτι", "ours", "This may suffice to shew")
F("APo", 2, 3, B, "b", "90a36 πῶς", "ours", "It has now been made clear")
F("APo", 2, 4, B, "b", "91a12 τοῦ", "ours", "This may be regarded as the answer")
O = "Owen"
F("APr", 2, 11, O, "b", "61a18 ὁ", "ours", "What therefore conversion is")
F("APr", 2, 12, O, "b", "62a22 ἐν", "ours", "It is palpable, therefore")
F("APr", 2, 23, O, "b", "68b9 ὅτι", "ours", "How therefore terms subsist")
F("Cat", 1, 10, "Taylor", "b", "11b16 περὶ", "ours", "What has been said, therefore, of the proposed", "Counted from the corrected opening at “ὑπὲρ μὲν οὖν”.")
F("Cat", 1, 10, O, "b", "11b16 περὶ", "ours", "Of the proposed genera therefore", "Counted from the corrected opening at “ὑπὲρ μὲν οὖν”.")
F("Cael", 4, 3, "Stocks", "b", "310a13 Τὰ", "ours", "We may begin our own statement")
F("GC", 1, 8, "Joachim", "b", "324b26 Τοῖς", "ours", "We must go on to discuss")
F("GC", 2, 5, "Joachim", "b", "332a4 Εἰ", "ours", "Let us nevertheless supplement")
F("GC", 2, 10, "Joachim", "b", "336a13 Ἡμῖν", "ours", "Further, since the change")
F("HA", 5, 15, T, "b", "546b14 Περὶ", "ours", "We now proceed to treat of generation")
F("HA", 6, 10, T, "b", "564b13 Περὶ", "ours", "It has been previously stated that fishes")
F("HA", 7, 5, T, "b", "585a26 Καὶ", "ours", "Milk that is produced earlier")
F("HA", 9, 37, T, "b", "620b9 Τὰ", "ours", "In marine creatures, also")
F("HA", 9, 40, T, "b", "623b4 Καὶ", "ours", "Of insects, there is a genus")
F("HA", 9, 42, T, "b", "628b31 Τὰ", "ours", "Anthrenae do not subsist")
F("Juv", 1, 4, "G. R. T. Ross", "b", "469a23 κατὰ", "ours", "But it follows by deduction")
F("Meta", 9, 7, "Ross", "b", "1048b35 τὸ", "ours", "But we must distinguish when")
F("Meta", 12, 2, "Ross", "b", "1069b3 Ἡ", "ours", "Further, something persists")
F("Meta", 12, 8, "Ross", "b", "1073a13 ταῦτα", "paragraph ours", "But we must not ignore the question")
F("Oec", 2, 2, "Forster", "b", "1346a25 Τὰ", "paragraph ours", "Cypselus, the Corinthian")
F("PA", 2, 6, "Ogle", "b", "651b17 Καὶ", "ours", "The marrow also is of the nature")
F("PA", 3, 10, "Ogle", "b", "672b8 Περὶ", "ours", "The latter are separated from the former")
F("Rhet", 2, 15, "Roberts", "b", "1390b12 περὶ", "paragraph ours", "We will now turn to those Gifts")
F("SE", 1, 5, O, "b", "166b20 Οἱ", "ours", "Paralogisms, then, which arise from accident")
F("Sens", 1, 2, "Beare", "b", "437a18 Περὶ", "paragraph ours", "But as to the nature of the sensory organs")
F("Top", 1, 8, O, "b", "103b2 ὅτι", "ours", "Let therefore")
F("Top", 5, 7, "Pickard-Cambridge", "b", "136b33 Ἔπειτ", "ours", "Next, look from the point of view of the inflexions")
F("Top", 6, 12, "Pickard-Cambridge", "b", "149a38 Πάλιν", "ours", "If he has rendered the definition of the differentia")
F("Isa", 1, 6, O, "b", "13a6 Ἀφορισθέντων", None, "Now it is common to them all", "Busse's printed heading (1887) stands with our Greek.")
F("Isa", 1, 15, O, "b", "20a8 τὸ", None, "It is common then to species and property", "Busse's printed heading (1887) stands with our Greek.")
F("Isa", 1, 17, O, "b", "21a18 Λείπεται", None, "It is common then to property and inseparable", "Busse's printed heading (1887) stands with our Greek.")
F("AthPol", 1, 26, "Kenyon", "b", "26a1 μετὰ", None, "In this way was the Council", "Not in Bekker; the papyrus was found in 1890.")

# (c) the translators, or a translator and the edition, differ: no answer proposed
F("APr", 1, 13, O, "c", "32a16 περὶ", "theirs", "and concerning the necessary", "Jenkinson starts with our Greek. Bekker sets the 13 beside the second line of the paragraph, where Owen starts.")
F("Pol", 7, 7, "Jowett", "c", "1327b18 περὶ", "1327b19", "This is a subject which can be easily", "Bekker sets the 7 beside 1327b19, where Ellis starts. No one starts with our Greek.")
F("Pol", 7, 7, "Ellis", "c", "1327b19 ποίους", "theirs", "but this any one will easily perceive", "Bekker sets the 7 beside 1327b19, where Ellis starts. No one starts with our Greek.")
F("Pol", 8, 2, "Ellis", "c", "1337a34 τίς", "theirs", "It is evident, then, that there should be laws", "Jowett starts with our Greek.")
F("Rhet", 2, 5, "Freese", "c", "1382a21 ἔστω", "theirs", "The things and persons that men fear", "Roberts starts with our Greek.")
F("Rhet", 2, 13, "Freese", "c", "1389b13 οἱ", "theirs", "Such then is the character of the young", "Roberts starts with our Greek.")
F("Rhet", 2, 25, "Freese", "c", "1402a30 περὶ", "theirs", "So much for real or apparent enthymemes", "Roberts starts with our Greek.")
F("Rhet", 3, 16, "Freese", "c", "1416b16 διήγησις", "theirs", "Let this suffice for the question of prejudice", "Roberts starts with our Greek.")

# (d) the break falls inside an English sentence
F("APo", 2, 18, "Mure", "d", "99b7 Εἰ", "ours", "is the cause of the property", "Bouchier and Owen start with our Greek.")
F("DA", 2, 8, "Wallace", "d", "419b4 ἔστι", "ours", "for the present we must first proceed", "Smith starts with our Greek.")
F("Pol", 3, 3, "Ellis", "d", "1276a8 ἀποροῦσι", "ours", "but whether justly or unjustly", "Jowett starts with our Greek.")
F("Rhet", 1, 8, "Freese", "d", "1365b19 ἐκ", "ours", "but the most important and effective", "Roberts starts with our Greek.")
F("Isa", 1, 11, O, "d", "17a14 Τὸ", None, None, "All of Owen’s chapter 11 is the summary that ends our chapter 10. Moves together with chapter 12. Busse's printed headings (1887) stand with our Greek.")
F("Isa", 1, 12, O, "d", "18a11 Κοινὸν", None, "but it is the property of difference", "Moves together with chapter 11. Busse's printed headings (1887) stand with our Greek.")
