import json, os
D = os.path.dirname(os.path.abspath(__file__))
def N(i, en, la, said, first, ibi=None, **x):
    i = 'P:' + i
    par = i.rsplit('.', 1)[0] if '.' in i.split('~')[-1] else 'W'
    n = dict(id=i.replace('~', ''), parent=par.replace('~', ''), en=en, la=la, said=said, first=first, ibi=ibi,
             lectio=first.rsplit('.', 1)[0], broad=par == 'W', author='Anonymous')
    n.update(x); return n
def A(*a, **x): return N(*a, arg=True, **x)
GC = [
 N('1', 'What generation and alteration require: contact, action and passion, and mixture', 'incipit determinare de quibusdam quae ad haec requiruntur', '1.18.1', '1.18.1',
   note='The part runs on past this lecture: action and passion, and mixture, come in the lectures after it.'),
 N('1.1', 'What must be settled before the elements, and why', 'Et primo dat intentionem suam', '1.18.1', '1.18.1'),
 N('1.1.1', 'The matter to be treated: what must be settled before the elements', 'primo determinat intentionem suam', '1.18.1', '1.18.1'),
 N('1.1.2', 'Necessity of treating mixture, action and passion, and contact', 'secundo ostendit necessitatem suae intentionis', '1.18.1', '1.18.2', 'omnes enim qui et elementa'),
 N('1.2', 'Contact, action and passion, and mixture in themselves', 'secundo prosequitur intentum', '1.18.1', '1.18.3', 'fere quidem',
   unsure='Announced as three parts; only the first, contact, begins in this lecture.'),
 N('1.2.1', 'Contact', 'Primo determinat de tactu', '1.18.3', '1.18.3'),
 N('1.2.1.1', 'The many senses of the name “contact”', 'primo distinguit hoc nomen tactus', '1.18.3', '1.18.3'),
 N('1.2.1.2', 'Contact itself in each of its senses', 'secundo incipit agere de ipso', '1.18.3', '1.18.4', 'sed tamen principaliter'),
 N('1.2.1.2.1', 'Contact in the proper sense', 'primo de tactu proprie sumpto', '1.18.4', '1.18.4'),
 N('1.2.1.2.1.1', 'Search for the definition of contact through its conditions', 'primo investigat definitionem tactus', '1.18.4', '1.18.4'),
 A('1.2.1.2.1.1.a1', 'First condition', 'Primo ergo manifestum supponit concludens primam conditionem', '1.18.4', '1.18.4'),
 A('1.2.1.2.1.1.a2', 'Second condition', 'ponit secundam conditionem', '1.18.5', '1.18.5', 'si igitur est ut determinatum'),
 A('1.2.1.2.1.1.a3', 'Third condition', 'investigat tertiam conditionem', '1.18.6', '1.18.6', 'quoniam autem positio'),
 A('1.2.1.2.1.1.a4', 'Fourth condition', 'investigat quartam conditionem', '1.18.7', '1.18.7', 'quoniam autem movens'),
 N('1.2.1.2.1.2', 'Definition of contact: between things with position that move and act on each other', 'secundo investigatam concludit', '1.18.4', '1.18.8', 'sed determinatio'),
 N('1.2.1.2.2', 'Contact in the transferred sense', 'secundo de tactu sumpto transumptive', '1.18.4', '1.18.9', 'est autem ut aliquando'),

 N('2', 'The moving principle of generation and corruption', 'primo determinat de ipso', '2.10.1', '2.10.1',
   note='The questions raised on this principle, the second member of the same division, begin in lecture 11.'),
 N('2.1', 'What the moving principle of generation is: the motion of the heavenly circle', 'primo dicit quid est principium movens ad generationem', '2.10.1', '2.10.1'),
 N('2.1.1', 'Continuity of generation from its efficient cause, the motion of the heavenly circle', 'primo ostendit quod movens ad generationem est motus circuli caelestis, ex quo etiam probat continuitatem generationis et corruptionis', '2.10.1', '2.10.1'),
 N('2.1.1.1', 'The motion of the heavenly circle as moving to generation', 'primo dicit quod movens ad generationem est motus circuli caelestis', '2.10.1', '2.10.1'),
 N('2.1.1.1.1', 'The heavenly motion as bringing the sun, the generator, near and away', 'primo proponit', '2.10.1', '2.10.1'),
 N('2.1.1.1.2', 'Proof that the heavenly motion is the cause of generation', 'secundo probat', '2.10.1', '2.10.2', 'simul autem manifestum'),
 A('2.1.1.1.2.a1', 'First argument', 'Quarum primam ponit', '2.10.2', '2.10.2'),
 A('2.1.1.1.2.a2', 'Second argument', 'Secundam rationem ponit', '2.10.3', '2.10.3', 'multum enim rationabilius'),
 N('2.1.1.2', 'Which heavenly motion causes generation: that of the oblique circle', 'secundo ostendit quis sit ille motus', '2.10.1', '2.10.4', 'quoniam autem suppositum'),
 N('2.1.1.2.1', 'Proof by argument that the oblique circle causes generation and corruption', 'primo probat hoc per rationem', '2.10.4', '2.10.4'),
 N('2.1.1.2.1.1', 'The argument from contrary effects, which need contrary motions', 'primo ponit rationem', '2.10.4', '2.10.4'),
 N('2.1.1.2.1.2', 'Corollary: every time and every life as measured by a heavenly period', 'secundo infert quoddam corollarium', '2.10.4', '2.10.5', 'ideoque et tempus'),
 N('2.1.1.2.2', 'Proof from the senses that the oblique circle causes generation and corruption', 'secundo per ea quae sunt sensui manifesta', '2.10.4', '2.10.6', 'apparent autem'),
 N('2.1.2', 'Continuity of generation from its end', 'secundo ostendit idem ex parte finis', '2.10.1', '2.10.7', 'semper vero ut dictum est'),
 N('2.1.2.1', 'Continuous generation as fulfilling nature’s desire for everlasting being', 'ponit continuitatem generationis ex parte finis: et hoc primo', '2.10.7', '2.10.7'),
 N('2.1.2.2', 'Solution to the ancients’ question why the elements have not separated', 'secundo ex determinatis solvit quandam quaestionem antiquorum', '2.10.7', '2.10.8', 'simul autem manifestum'),
 N('2.2', 'Proof of what was supposed: the continuity of the motion that causes generation', 'secundo probat quoddam quod supposuerat', '2.10.1', '2.10.9', 'quoniam autem necesse'),
 N('2.2.1', 'Proof that motion is continuous', 'primo ostendit motus continuitatem', '2.10.9', '2.10.9'),
 N('2.2.2', 'The source of the motion’s continuity', 'secundo dicit unde talis motus continuitatem habeat', '2.10.9', '2.10.10', 'continuus autem motus'),
 N('2.2.2.1', 'Whether motion is continuous from the mobile, the place, or the passion', 'primo movet quaestionem', '2.10.10', '2.10.10'),
 N('2.2.2.2', 'Solution to the question of the motion’s continuity: it comes from the mobile', 'secundo solvit', '2.10.10', '2.10.11', 'manifestum itaque quia eo'),
]
ME = [
 N('1', 'The halo', 'Et primo determinat de halo', '3.4.1', '3.4.1', 'primo autem de figura'),
 N('1.1', 'Cause and manner of the halo’s generation', 'primo assignat causam generationis et modum', '3.4.1', '3.4.1'),
 N('1.1.1', 'The manner of the halo’s generation', 'primo ostendit modum generationis halo', '3.4.1', '3.4.1'),
 N('1.1.1.1', 'The matter to be treated: the halo and its shape', 'primo praemittit intentionem suam', '3.4.1', '3.4.1'),
 N('1.1.1.2', 'The vapor from which sight is refracted to make a halo', 'philosophus declarat, quomodo se habeat vapor huiusmodi a quo fit refractio', '3.4.2', '3.4.2', 'fit quidem igitur',
   unsure='3.4.3 (“refrangitur autem a consistente”), on the cloud’s position, has no number and is kept inside this part.'),
 N('1.1.2', 'Cause of the halo’s shape', 'secundo ostendit causam figurae eius', '3.4.1', '3.4.4', 'undique autem'),
 N('1.1.3', 'Cause of the halo’s color', 'tertio ostendit causam coloris illius', '3.4.1', '3.4.5', 'oportet autem'),
 N('1.2', 'Cause of an accident of the halo: its greater frequency around the moon', 'secundo reddit causam cuiusdam accidentis halo', '3.4.1', '3.4.6', 'saepius autem'),

 N('2', 'What can and cannot congeal, liquefy, thicken, or soften', 'Prosequitur de coagulabili et liquefactibili', '4.9.1', '4.9.1',
   unsure='The Latin here names only congealing and liquefying; thickening and softening are taken from 4.9.4 and 4.9.5, opened by unannounced pointers.'),
 N('2.1', 'Signs that congealing is a separation of the moist, liquefying of the earthy dry', 'patet triplici signo', '4.9.2', '4.9.2',
   unsure='Not a member of any division: a proof with counted signs, given a node so that the signs hang on what they prove.'),
 A('2.1.a1', 'First sign', 'Primo, quia ferrum in quo relictum est parum de humiditate', '4.9.2', '4.9.2'),
 A('2.1.a2', 'Second sign', 'Secundum signum est, quia et lapis qui dicitur pyrimachus', '4.9.2', '4.9.2'),
 A('2.1.a3', 'Third sign', 'Tertium est, quod plumbum', '4.9.2', '4.9.2'),
]
def T(k, kind, la, note): return dict(k=k, kind=kind, la=la, note=note)
GN = [
 T('1.18.1', 'doubt', 'quod quidem potest dupliciter intelligi: uno modo', 'His own two readings of “indeterminate”; his “uno modo … alio modo” makes no parts.'),
 T('1.18.4', 'doubt', 'Nam sicut dicit Commentator super loco isto', 'Averroes’s exposition on place and mathematicals, and his own remarks after it.'),
 T('1.18.7', 'doubt', 'duo possunt concludi: primum scilicet, quod agens et patiens habent contrarias qualitates', 'Two conclusions he draws in explaining; “possunt concludi” is not said of the author he expounds. Not listed.'),
 T('1.18.7', 'pointer', 'Ex his ergo quae dicta sunt concludit corollarium quoddam', 'A corollary on immobile movers, neither announced nor given a lemma. Kept inside the fourth condition.'),
 T('1.18.7', 'doubt', 'Ad evidentiam illorum quae hic dicuntur considerandum est, quod agens sive faciens potest sumi dupliciter', 'His own distinction of two senses of “agent”.'),
 T('1.18.8', 'pointer', 'Et ex hoc concludit ulterius quoddam corollarium', 'A second corollary, neither announced nor given a lemma. Kept inside the definition.'),
 T('1.18.8', 'mismatch', 'quod est in habentibus positionem, moventibus et motis, a se invicem activis et passivis', 'The definition as concluded omits the second condition, “ultima simul”, which 1.18.4 and 1.18.5 give; perhaps words lost.'),
 T('1.18.9', 'closing', 'Ulterius epilogat, dicens quod de tactu in naturalibus dictum est hoc modo', 'Unannounced closing on contact.'),
 T('2.10.3', 'doubt', 'Hoc autem est intelligendum, quia in uno et eodem generabili prius est generatio quam loci mutatio', 'His own qualification of the second argument.'),
 T('2.10.4', 'doubt', 'Considerandum est autem, quod motus unius medietatis circuli non est contrarius motui alterius medietatis per se', 'His own remark on how the oblique circle has contrariety.'),
 T('2.10.4', 'pointer', 'Ex hoc autem concludit quod tempus generationis est aequale tempori corruptionis', 'An inference without announcement or lemma; the announced corollary is the next one, 2.10.5.'),
 T('2.10.6', 'doubt', 'Prima tamen expositio magis est secundum litteram', 'He weighs two expositions of “confusionem adinvicem”: the four elements, or the sun with the other planets.'),
 T('2.10.6', 'doubt', 'Ad evidentiam autem eorum quae hic dicuntur, duo sunt consideranda', 'His own long digression (what the generator is; what makes a period). Its “primum … secundum” makes no parts.'),
 T('2.10.8', 'doubt', 'Quod autem dictum est de transmutatione elementorum, intelligendum est secundum partem, et non totum', 'His own qualification.'),
 T('2.10.8', 'closing', 'Ultimo epilogat quae dicta sunt, et est planum in littera', 'Unannounced epilogue, left unexplained.'),
]
MN = [
 T('3.4.2', 'mismatch', 'Probat autem primum: quia talis ingrossatio vaporis ostendit continuam inspissationem nubis', 'The halo as sign of rain, wind, and fair weather: “primum”, “secundum”, but the third has no number and no count is given. Not listed.'),
 T('3.4.3', 'pointer', 'Deinde cum dicit: refrangitur autem a consistente et cetera, ostendit quomodo et qualiter se habente nube', 'On the cloud’s position toward the star; answers to no announced member. Kept inside the part on the vapor.'),
 T('3.4.3', 'doubt', 'Ad cuius intelligentiam considerandum est, quod in apparitione halo inter visum et astrum mediat nubes tenuis', 'His own explanation from optics.'),
 T('3.4.4', 'doubt', 'Quod quidem facile est probare, si supponamus secundum veritatem quod refrangatur obiectum, non visus', 'His own proof on the true supposition; the expounded one resumes at “Sed Aristoteles hic non accipit”.'),
 T('3.4.6', 'doubt', 'Considerandum est autem quod halo fit etiam circa lucernas de nocte tempore hiemali', 'His own addition on halos around lamps, with a question passed over to optics.'),
 T('4.9.1', 'doubt', 'Sed videtur quod quaedam coagulentur ab humido: quia mel elixatum coagulatur in aqua', 'His own doubt; the answer (“Dicendum quod … primo quia … secundo quia … Vel potest etiam dici”) makes no parts.'),
 T('4.9.2', 'pointer', 'Deinde cum dicit: quaecumque quidem et cetera, determinat de liquabili', 'No division announced in the lecture; first of four such pointers.'),
 T('4.9.2', 'doubt', 'Sed ista sunt in duplici differentia: quaedam enim coagulantur a frigido non educente totum humidum superfluum', 'A sorting of things, not a division of the text; the same phrase stands in 4.9.3.'),
 T('4.9.3', 'pointer', 'Deinde cum dicit: quaecumque autem et cetera, ostendit quae sint incoagulabilia et illiquefactibilia', 'Unannounced.'),
 T('4.9.4', 'pointer', 'Deinde cum dicit: quaecumque autem mixta et cetera, determinat de ingrossabili et non ingrossabili', 'Unannounced; perhaps among the “aliis speciebus” of 4.8.1, but no order is given there.'),
 T('4.9.5', 'pointer', 'Deinde cum dicit: adhuc autem haec et cetera, agit de mollificabili et non mollificabili', 'Unannounced; perhaps among the “aliis speciebus” of 4.8.1, but no order is given there.'),
 T('4.9.5', 'closing', 'sed de coagulatione et liquefactione, de ingrossatione, et de mollificabili', 'Closing list. It names in retrospect the matters the four pointers open.'),
]
for name, v in (('GC', GC), ('GC.notes', GN), ('Mete', ME), ('Mete.notes', MN)):
    json.dump(v, open(f'{D}/{name}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for w, ns, ps in (('GC', GN, GC), ('Mete', MN, ME)):
    t = {p['k']: p['la'] for p in json.load(open(f'{D}/../../in/{w}.json', encoding='utf-8'))}
    for x in ns:
        assert x['la'] in t[x['k']], x
        assert len(x['la'].split()) <= 20, x
    ids = {n['id'] for n in ps}
    for n in ps:
        assert n['la'] in t[n['said']], n
        assert n['parent'] == 'W' or n['parent'] in ids, n
        print('  ' * n['id'].count('.'), n['en'], '|', n['first'])
