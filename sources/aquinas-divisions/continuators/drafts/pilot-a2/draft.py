"""Writes GC.json, Mete.json and their notes from the tables below: python3 -I draft.py"""
import json
from pathlib import Path
D = Path(__file__).resolve().parent
# (id, heading, la, said, first, ibi, extra)
GC = [
 ("1", "What generation and the other changes require, touch before the rest", "incipit determinare de quibusdam quae ad haec requiruntur", "1.18.1", "1.18.1", None, {"broad": True, "unsure": "The announced part runs past the lecture, to action and passion (1.19) and mixture (1.24); the heading adds what this lecture reaches."}),
 ("1.1", "What must be treated before the elements, and why", "Et primo dat intentionem suam", "1.18.1", "1.18.1", None, {}),
 ("1.1.1", "The matter to be treated: things prior to the elements", "primo determinat intentionem suam", "1.18.1", "1.18.1", None, {}),
 ("1.1.2", "Necessity of treating mixture, action and passion, and touch", "secundo ostendit necessitatem suae intentionis", "1.18.1", "1.18.2", "omnes enim qui et elementa", {}),
 ("1.2", "Touch, action and passion, and mixture", "secundo prosequitur intentum", "1.18.1", "1.18.3", "fere quidem", {"note": "Only touch falls in this lecture: action and passion begin in 1.19, mixture in 1.24."}),
 ("1.2.1", "Touch", "Primo determinat de tactu", "1.18.3", "1.18.3", None, {}),
 ("1.2.1.1", "The many senses of the word “touch”", "primo distinguit hoc nomen tactus", "1.18.3", "1.18.3", None, {}),
 ("1.2.1.2", "Touch itself, in the proper and the transferred sense", "secundo incipit agere de ipso", "1.18.3", "1.18.4", "sed tamen principaliter", {}),
 ("1.2.1.2.1", "Touch in the proper sense", "et primo de tactu proprie sumpto", "1.18.4", "1.18.4", None, {}),
 ("1.2.1.2.1.1", "Search for the definition of touch through its conditions", "primo investigat definitionem tactus", "1.18.4", "1.18.4", None, {}),
 ("1.2.1.2.1.1.a1", "First condition", "Primo ergo manifestum supponit concludens primam conditionem", "1.18.4", "1.18.4", None, {"arg": True}),
 ("1.2.1.2.1.1.a2", "Second condition", "ponit secundam conditionem", "1.18.5", "1.18.5", "si igitur est ut determinatum", {"arg": True}),
 ("1.2.1.2.1.1.a3", "Third condition", "investigat tertiam conditionem", "1.18.6", "1.18.6", "quoniam autem positio", {"arg": True}),
 ("1.2.1.2.1.1.a4", "Fourth condition", "investigat quartam conditionem", "1.18.7", "1.18.7", "quoniam autem movens", {"arg": True}),
 ("1.2.1.2.1.2", "The definition of touch", "secundo investigatam concludit", "1.18.4", "1.18.8", "sed determinatio", {}),
 ("1.2.1.2.2", "Touch in the transferred sense", "secundo de tactu sumpto transumptive", "1.18.4", "1.18.9", "est autem ut aliquando", {}),

 ("2", "The moving principle of generation and corruption", "primo determinat de ipso", "2.10.1", "2.10.1", None, {"broad": True}),
 ("2.1", "What the moving principle of generation is", "primo dicit quid est principium movens ad generationem", "2.10.1", "2.10.1", None, {}),
 ("2.1.1", "The motion of the heavenly circle as mover of generation", "primo ostendit quod movens ad generationem est motus circuli caelestis", "2.10.1", "2.10.1", None, {}),
 ("2.1.1.1", "Local motion of the heavens as cause of generation", "primo dicit quod movens ad generationem est motus circuli caelestis", "2.10.1", "2.10.1", None, {}),
 ("2.1.1.1.1", "The thesis that the motion of the heavens makes generation continuous", "primo proponit", "2.10.1", "2.10.1", None, {}),
 ("2.1.1.1.2", "Proof that local motion is prior to generation and its cause", "secundo probat", "2.10.1", "2.10.2", "simul autem manifestum", {}),
 ("2.1.1.1.2.a1", "First argument", "Quarum primam ponit", "2.10.2", "2.10.2", None, {"arg": True}),
 ("2.1.1.1.2.a2", "Second argument", "Secundam rationem ponit", "2.10.3", "2.10.3", "multum enim rationabilius", {"arg": True}),
 ("2.1.1.2", "Which heavenly motion causes generation: that of the oblique circle", "secundo ostendit quis sit ille motus", "2.10.1", "2.10.4", "quoniam autem suppositum", {}),
 ("2.1.1.2.1", "Proof by argument that the oblique circle causes generation and corruption", "primo probat hoc per rationem", "2.10.4", "2.10.4", None, {}),
 ("2.1.1.2.1.1", "Contrary effects from the sun’s approach and withdrawal in the oblique circle", "primo ponit rationem", "2.10.4", "2.10.4", None, {}),
 ("2.1.1.2.1.2", "Corollary: every time and every life measured by a period", "secundo infert quoddam corollarium", "2.10.4", "2.10.5", "ideoque et tempus", {}),
 ("2.1.1.2.2", "Proof from the senses that the oblique circle causes generation and corruption", "secundo per ea quae sunt sensui manifesta", "2.10.4", "2.10.6", "apparent autem", {}),
 ("2.1.2", "The continuity of generation on the part of the end", "secundo ostendit idem ex parte finis", "2.10.1", "2.10.7", "semper vero ut dictum est", {}),
 ("2.1.2.1", "Nature’s desire for being, fulfilled by continuous generation", "ponit continuitatem generationis ex parte finis: et hoc primo", "2.10.7", "2.10.7", None, {}),
 ("2.1.2.2", "Solution to the ancients’ question why the elements are not separated", "secundo ex determinatis solvit quandam quaestionem antiquorum", "2.10.7", "2.10.8", "simul autem manifestum", {}),
 ("2.2", "Proof of what was supposed: the continuity of the heavenly motion", "secundo probat quoddam quod supposuerat", "2.10.1", "2.10.9", "quoniam autem necesse", {}),
 ("2.2.1", "Proof that the motion is continuous and everlasting", "primo ostendit motus continuitatem", "2.10.9", "2.10.9", None, {}),
 ("2.2.2", "The source of the motion’s continuity", "secundo dicit unde talis motus continuitatem habeat", "2.10.9", "2.10.10", "continuus autem motus", {}),
 ("2.2.2.1", "Whether motion is continuous from the mobile, the place, or the passion", "primo movet quaestionem", "2.10.10", "2.10.10", None, {}),
 ("2.2.2.2", "Solution to the question of continuity: from the mobile moved in a circle", "secundo solvit", "2.10.10", "2.10.11", "manifestum itaque quia eo", {}),
]
METE = [
 ("1", "The halo", "Et primo determinat de halo", "3.4.1", "3.4.1", "primo autem de figura", {"broad": True}),
 ("1.1", "Cause and manner of the halo’s generation", "primo assignat causam generationis et modum", "3.4.1", "3.4.1", None, {}),
 ("1.1.1", "How the halo is generated", "primo ostendit modum generationis halo", "3.4.1", "3.4.1", None, {}),
 ("1.1.1.1", "The matter to be treated: the halo and its figure", "Quantum ad primum igitur primo praemittit intentionem suam", "3.4.1", "3.4.1", None, {}),
 ("1.1.1.2", "Disposition of the vapor from which the sight is refracted", "declarat, quomodo se habeat vapor huiusmodi a quo fit refractio", "3.4.2", "3.4.2", "fit quidem igitur", {"unsure": "The next lemma (3.4.3, the cloud's position towards the star) has no number, and stays in this part; it may be a third member."}),
 ("1.1.2", "Cause of the halo’s figure", "secundo ostendit causam figurae eius", "3.4.1", "3.4.4", "undique autem", {}),
 ("1.1.3", "Cause of the halo’s color", "tertio ostendit causam coloris illius", "3.4.1", "3.4.5", "oportet autem", {}),
 ("1.2", "Why the halo appears more often about the moon than the sun", "secundo reddit causam cuiusdam accidentis halo", "3.4.1", "3.4.6", "saepius autem", {}),

 ("2", "The coagulable and the liquefiable, with the thickenable and the softenable", "Prosequitur de coagulabili et liquefactibili", "4.9.1", "4.9.1", None, {"broad": True, "unsure": "The lecture announces no division; its four lemmas are in the notes. The last two terms of the heading come from 4.9.4 and 4.9.5."}),
 ("2.1", "Signs that coagulation separates the moist and liquefaction the earthy dry", "coagulatio fiat per separationem humidi, et liquatio fiat per separationem sicci terrei, patet triplici signo", "4.9.2", "4.9.2", None, {"unsure": "A counted series, not a numbered member of a division; made a part so that the signs have what they are signs of above them."}),
 ("2.1.a1", "First sign", "Primo, quia ferrum in quo relictum est parum de humiditate", "4.9.2", "4.9.2", None, {"arg": True}),
 ("2.1.a2", "Second sign", "Secundum signum est, quia et lapis qui dicitur pyrimachus", "4.9.2", "4.9.2", None, {"arg": True}),
 ("2.1.a3", "Third sign", "Tertium est, quod plumbum", "4.9.2", "4.9.2", None, {"arg": True}),
]
GCN = [
 ("1.18.1", "doubt", "quod quidem potest dupliciter intelligi: uno modo", "Two readings of “indeterminate” in the text; the commentator's own."),
 ("1.18.4", "doubt", "Nam sicut dicit Commentator super loco isto", "Averroes on place in mathematicals, and the commentator's qualification, to the end of the paragraph."),
 ("1.18.7", "doubt", "et hoc dupliciter: aliquid enim simpliciter nullo modo movetur", "The commentator's distinction of unmoved movers."),
 ("1.18.7", "doubt", "duo possunt concludi: primum scilicet, quod agens et patiens habent contrarias qualitates", "Two numbered conclusions, but “can be concluded”, not said to be Aristotle's; not listed. The call is close."),
 ("1.18.7", "pointer", "Ex his ergo quae dicta sunt concludit corollarium quoddam", "A corollary (unmoved movers touch what they move) not announced and without a lemma; stays in the fourth condition."),
 ("1.18.7", "doubt", "Ad evidentiam illorum quae hic dicuntur considerandum est, quod agens sive faciens potest sumi dupliciter", "The commentator's distinction of agent, common and physical."),
 ("1.18.8", "pointer", "Et ex hoc concludit ulterius quoddam corollarium", "A second corollary, not announced and without a lemma; stays in the definition of touch."),
 ("1.18.9", "closing", "Ulterius epilogat, dicens quod de tactu in naturalibus dictum est hoc modo", "Closing words on touch, not announced."),
 ("2.10.3", "doubt", "Hoc autem est intelligendum, quia in uno et eodem generabili prius est generatio quam loci mutatio", "The commentator's restriction of the second argument."),
 ("2.10.4", "doubt", "oportet esse multos contrarios motus altero duorum modorum", "A disjunction inside the argument (by contrary motions, or by unequal relation), without ordinals; not listed."),
 ("2.10.4", "doubt", "Considerandum est autem, quod motus unius medietatis circuli non est contrarius motui alterius medietatis per se", "The commentator's own gloss on contrariety in the oblique circle."),
 ("2.10.4", "pointer", "Ex hoc autem concludit quod tempus generationis est aequale tempori corruptionis", "A conclusion without a lemma or announcement, resuming Aristotle after the gloss; stays in the argument."),
 ("2.10.6", "doubt", "Prima tamen expositio magis est secundum litteram", "Two expositions of the “confusion” (of the elements, or of the sun with the planets), the first preferred."),
 ("2.10.6", "doubt", "Ad evidentiam autem eorum quae hic dicuntur, duo sunt consideranda", "A long digression, to the end of the paragraph: what the generator is, and what makes a period. Its primum and secundum are the commentator's."),
 ("2.10.7", "mismatch", "ponit continuitatem generationis ex parte finis", "Announced in 2.10.1 as “idem ex parte finis”, where the last thing named was the mover; taken up as the continuity of generation. The heading follows 2.10.7."),
 ("2.10.8", "mismatch", "Deinde cum dicit: simul autem manifestum et cetera, ex determinatis solvit quandam quaestionem", "The same lemma as at 2.10.2, for another place in the text: an anchor on the lemma alone would go wrong."),
 ("2.10.8", "doubt", "intelligendum est secundum partem, et non totum: aliter enim destrueretur mundus", "The commentator's qualification of the change of the elements."),
 ("2.10.8", "closing", "Ultimo epilogat quae dicta sunt, et est planum in littera", "An epilogue, not announced."),
]
METEN = [
 ("3.4.2", "mismatch", "Probat autem primum: quia talis ingrossatio vaporis ostendit continuam inspissationem nubis", "Rain, wind, and fair weather as signified by the halo: “primum”, “secundum”, then the third without a number, and no count; not listed. The call is close."),
 ("3.4.3", "pointer", "Deinde cum dicit: refrangitur autem a consistente et cetera", "The cloud's position towards the star. Belongs to how the halo is generated, but no “tertio” is given; stays in 1.1.1.2."),
 ("3.4.3", "doubt", "Ad cuius intelligentiam considerandum est, quod in apparitione halo inter visum et astrum mediat nubes tenuis", "The commentator's optics, to the end of the paragraph."),
 ("3.4.4", "doubt", "Quod quidem facile est probare, si supponamus secundum veritatem quod refrangatur obiectum, non visus", "The commentator's own proof of the circle. Aristotle's returns at “Sed Aristoteles hic non accipit” and “Assumptum vero sic probat”."),
 ("3.4.4", "pointer", "Assumptum vero sic probat per rationem mathematicalem", "Aristotle's proof, with its major and minor; no lemma, no number; stays in the figure."),
 ("3.4.6", "doubt", "Considerandum est autem quod halo fit etiam circa lucernas de nocte tempore hiemali", "The commentator on halos about lamps, to the end of the lecture."),
 ("4.9.1", "doubt", "Sed videtur quod quaedam coagulentur ab humido: quia mel elixatum coagulatur in aqua", "The commentator's doubt and its solution; its “primo … secundo” makes no parts. Aristotle returns at “Quaecumque igitur sunt aquea”."),
 ("4.9.1", "doubt", "Sed tamen ista coagulatio diversimode fit a calido et a frigido", "The commentator's distinction. Aristotle returns at “Dicit autem quod sunt quaedam”."),
 ("4.9.2", "pointer", "Deinde cum dicit: quaecumque quidem et cetera, determinat de liquabili", "Answers to no announced member. As a part it would be “The liquefiable”."),
 ("4.9.2", "doubt", "Sed ista sunt in duplici differentia: quaedam enim coagulantur a frigido non educente totum humidum superfluum", "A distinction inside the exposition, without ordinals; not listed."),
 ("4.9.3", "pointer", "Deinde cum dicit: quaecumque autem et cetera, ostendit quae sint incoagulabilia et illiquefactibilia", "Answers to no announced member. As a part it would be “What can neither be coagulated nor liquefied”."),
 ("4.9.3", "doubt", "omnia quae coagulantur a sicco calido, sunt in duplici differentia", "A distinction inside the exposition, without ordinals; not listed."),
 ("4.9.4", "pointer", "Deinde cum dicit: quaecumque autem mixta et cetera, determinat de ingrossabili et non ingrossabili", "Answers to no announced member. As a part it would be “The thickenable and the not thickenable”."),
 ("4.9.5", "pointer", "Deinde cum dicit: adhuc autem haec et cetera, agit de mollificabili et non mollificabili", "Answers to no announced member. As a part it would be “The softenable and the not softenable”."),
 ("4.9.5", "closing", "inquantum mollificatio est via ad liquefactionem, dictum est in superioribus", "Closing words of the lecture, not announced."),
]
flat = lambda s: ' '.join(s.split()).lower()
for work, rows, notes in (("GC", GC, GCN), ("Mete", METE, METEN)):
    paras = json.load(open(D.parent.parent / f"in/{work}.json", encoding="utf-8"))
    text = {p["k"]: p for p in paras}
    out = []
    for i, en, la, said, first, ibi, x in rows:
        par = i.rpartition(".")[0]
        n = dict(id="P:" + i, parent="P:" + par if par else "W", en=en, la=la, said=said, first=first, ibi=ibi,
                 lectio=text[first]["lectio"], author=text[first]["author"], broad=x.get("broad", False))
        n.update({k: v for k, v in x.items() if k != "broad"})
        out.append(n)
    for k, kind, la, _ in notes:
        assert flat(la) in flat(text[k]["la"]), (k, la)
        assert len(la.split()) <= 20, (k, la)
    dump = lambda name, v: (D / name).write_text(json.dumps(v, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    dump(f"{work}.json", out)
    dump(f"{work}.notes.json", [dict(k=k, kind=kind, la=la, note=note) for k, kind, la, note in notes])
    print(work, len(out), "nodes", len(notes), "notes")
