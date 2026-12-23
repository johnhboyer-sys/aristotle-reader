"""Second reader, second-2: writes Mete.json, Pol.json and their notes beside this file."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
IN = HERE.parent.parent / 'in'

class Doc:
    def __init__(s, work, by):
        s.lec = {p['k']: p['lectio'] for p in json.load(open(IN / f'{work}.json', encoding='utf-8'))}
        s.work, s.by, s.out, s.notes = work, by, [], []
    def n(s, i, en, la, said, first, ibi=None, broad=False, arg=False, **kw):
        body = i.split('.')
        parent = 'S:' + '.'.join(body[:-1]) if len(body) > 1 else 'W'
        s.out.append({'id': 'S:' + i, 'parent': parent, 'by': s.by, 'en': en, 'la': la, 'said': said, 'first': first,
                      'ibi': ibi, 'lectio': s.lec[first], 'broad': broad, 'arg': arg, **kw})
    def a(s, i, en, la, said, first=None, ibi=None, **kw):
        s.n(i, en, la, said, first or said, ibi, arg=True, **kw)
    def note(s, k, kind, la, note, **kw):
        s.notes.append({'k': k, 'kind': kind, 'la': la, 'note': note, **kw})
    def write(s):
        for name, v in ((s.work + '.json', s.out), (s.work + '.notes.json', s.notes)):
            (HERE / name).write_text(json.dumps(v, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

m = Doc('Mete', 'Anonymous')
# 2.17
m.n('1', "Refutation of others' opinions on lightning and thunder", 'hic ostendit opiniones aliorum suae opinioni contrarias, et improbat eas', '2.17.1', '2.17.1', broad=True,
    note='2.16.2 announced only two members, what is premised and his own opinion on lightning and thunder; this third stage is first named here.')
m.a('1.a1', 'First opinion', 'Primo ergo dicit quod quidam, scilicet Empedocles et Anaxagoras, ponunt in nubibus esse aliquem ignem', '2.17.1')
m.n('1.a1.1', "Refutation of Anaxagoras's opinion that the fire is drawn down from the ether", 'magis tamen irrationabilis est opinio Anaxagorae, qui dixit ignem esse interceptum per detractionem ab aethere superiori, propter duas rationes', '2.17.1', '2.17.1',
    unsure='No member is announced; the part is made so that the two counted arguments have a place.')
m.a('1.a1.1.a1', 'First argument', 'Prima est, quia de natura ignis est ascendere et non descendere', '2.17.1')
m.a('1.a1.1.a2', 'Second argument', 'Secunda ratio est, quia si ignis descendit per impossibile', '2.17.1')
m.n('1.a1.2', "Refutation of Empedocles's opinion that the fire is caught from the sun's rays", 'Similiter etiam non est probabilis opinio Empedoclis propter duas rationes', '2.17.1', '2.17.1',
    unsure='As with Anaxagoras: made to hold the two counted arguments.')
m.a('1.a1.2.a1', 'First argument', 'Prima, quia secundum opinionem Empedoclis eodem modo deberet fieri tonitruum in qualibet parte nubis', '2.17.1')
m.a('1.a1.2.a2', 'Second argument', 'Secunda ratio est, quia si nubes inspissata interciperet ignem', '2.17.1')
m.a('1.a2', 'Second opinion', 'Secundo ibi: sunt autem quidam et cetera, ponit secundam opinionem, et reprobat eam', '2.17.2', ibi='sunt autem quidam',
    unsure='"Ponit ... et reprobat" is one phrase, without primo and secundo, so Clidemus\'s opinion and its refutation are not made two parts.')
# 3.2
m.n('2', 'The fiery wind (_incensio_)', 'tertio de incensione, ibi: cum autem detractus igniatur et cetera', '3.1.2', '3.2.1', 'cum autem detractus igniatur', broad=True)
m.n('3', 'The thunderbolt', 'quarto determinat de fulmine, ibi: si autem in ipsa nube et cetera', '3.1.2', '3.2.2', 'si autem in ipsa nube', broad=True)
m.n('3.1', 'The generation of the thunderbolt and its two kinds', 'primo determinat de fulmine', '3.2.2', '3.2.2')
m.n('3.2', "The thunderbolt's effects", 'secundo de effectu eius, ibi: hic quidem enim et cetera', '3.2.2', '3.2.3', 'hic quidem enim')
m.n('3.2.1', 'Why bodies that resist suffer more from the thunderbolt', 'magis patiuntur ab hoc fulmine, quia ea adurit propter duas rationes', '3.2.3', '3.2.3',
    unsure='No member is announced; the part holds the two counted reasons and the two counted examples that show the same thing.')
m.a('3.2.1.a1', 'First reason', 'primo quia ea quae sustinent fixionem fulminis maiori tempore, magis patiuntur ab eo', '3.2.3')
m.a('3.2.1.a2', 'Second reason', 'secundo quia quando resistitur spiritui, tunc spiritus fortificatur', '3.2.3')
m.a('3.2.1.a3', 'First example', 'Primo quia visum est quandoque, quod clypeus a parte interiori erat coopertus aere', '3.2.3')
m.a('3.2.1.a4', 'Second example', 'Secundo dicit, quod sicut dictum est, fulmen aliquando interfecit hominem', '3.2.3')
m.n('3.3', 'Corollary: the thunderbolt as kindled exhalation, not a stone', 'tertio concludit quoddam corollarium ex dictis, ibi: quare et quod spiritus et cetera', '3.2.2', '3.2.4', 'quare et quod spiritus')
# 3.6
m.n('4', "The generation of the rainbow's other colors", 'tertio de generatione aliorum colorum, ibi: quoniam autem color et cetera', '3.5.2', '3.6.1', 'quoniam autem color', broad=True,
    note='At 3.5.2 the xanthos color is a member beside all the principal colors; at 3.6.1 it is the second member of this part. The plan of 3.6.1 is followed.')
m.n('4.1', 'Cause of the other principal colors', 'primo assignat causam colorum principalium', '3.6.1', '3.6.1')
m.n('4.1.1', 'Suppositions on color and sight needed for the cause of the colors', 'primo praemittit quasdam suppositiones necessarias ad propositum', '3.6.1', '3.6.1')
m.a('4.1.1.a1', 'First supposition', 'Et primo, quod sicut dictum est, lucidum sive fulgidum, apparens in nigro per refractionem', '3.6.1')
m.a('4.1.1.a2', 'Second supposition', 'Secundo supponendum est, quod visus de longe videns obiectum, debilius et minus videt', '3.6.1')
m.a('4.1.1.a3', 'Third supposition', 'Tertia suppositio est, quod nigrum in genere colorum est velut privatio', '3.6.1')
m.a('4.1.1.a4', 'Fourth supposition', 'Quarta suppositio, quae est magis propinqua proposito', '3.6.1')
m.a('4.1.1.a5', 'Fifth supposition', 'Quinta suppositio est, quod nubes quanto fuerit propinquior soli, tanto minus est colorata colore iridis', '3.6.1')
m.n('4.1.2', 'Red, green, and blue (_halurgus_) from the weakening of the refraction', 'secundo ex talibus suppositionibus concludit propositum, ibi: qui quidem igitur et cetera', '3.6.1', '3.6.2', 'qui quidem igitur')
m.n('4.2', 'Cause of a less principal color: yellow (_xanthos_), from red beside green', 'secundo cuiusdam alterius coloris minus principalis, ibi: xanthos autem et cetera', '3.6.1', '3.6.5', 'xanthos autem')
m.a('4.2.a1', 'First sign', 'Et primo, quia quando apparet iris in nube spissa et valde nigra', '3.6.5')
m.a('4.2.a2', 'Second sign', 'Secundum signum est, quia marcescente nube', '3.6.5')
m.a('4.2.a3', 'Third sign', 'Tertium et maximum signum est, quia in iride facta a luna in nocte', '3.6.5')
m.a('4.2.a4', 'Fourth sign', 'Quartum signum est, quia textores texentes flores', '3.6.5')
# 4.6
m.n('5', 'Roasting (_optesis_), another species of digestion', 'Determinat de optesi, quae est alia species digestionis, et definit eam', '4.6.1', '4.6.1', broad=True,
    note='4.4.1 announced the species after ripening together ("secundo agit de aliis speciebus, ibi: hepsesis autem"); this one is not named there by itself.')
m.n('5.1', 'Proof that roasting and boiling (_hepsesis_) come from nature, not only from art', 'Dicit autem quod optesis et hepsesis fiunt, non solum ab arte, sed a natura', '4.6.1', '4.6.1',
    unsure='No member is announced; the part holds the two numbered proofs, for which he gives no noun ("Et hoc probat: primo ... Secundo").')
m.a('5.1.a1', 'First argument', 'primo, quia ars in suis effectibus imitatur naturam', '4.6.1')
m.a('5.1.a2', 'Second argument', 'Secundo, quia sicut in corpore humano fit digestio similis hepsesi', '4.6.1')
# 4.10
m.n('6', 'The less principal species of the passive qualities', 'nunc determinat de aliis speciebus minus principalibus', '4.10.1', '4.10.1', broad=True)
m.n('6.1', 'Corollary: lower bodies as constituted by the hot and the cold', 'Primo quasi corollarie concludit quoddam superius determinatum', '4.10.1', '4.10.1')
m.n('6.2', 'What coagulates from heat or from cold, what dissolves it, and what cannot coagulate', 'Secundo ibi: de coagulabili quidem igitur et cetera, dicit quod de coagulabili et non coagulabili', '4.10.2', '4.10.2', 'de coagulabili quidem igitur',
    unsure='The second member only takes up again, "propter maiorem claritatem", what 4.9 treated; the heading names that matter.')

P = m.note
P('2.17.1', 'mismatch', 'Est autem hoc quod dicitur de extinctione ignis in nube, manifeste contra experientiam sensus', 'After the two arguments counted against Empedocles come two more objections, to the hissing and to the quenching of the fire, that he neither counts nor assigns to one of the two men.')
P('2.17.2', 'closing', 'Deinde recolligit ea quae dicta sunt de coruscatione et tonitruo', 'Summary of what was said on lightning and thunder; not announced.')
P('2.17.2', 'corollary', 'Deinde addit quod omnia ista, scilicet ventus, terraemotus, tonitruum et coruscatio, sunt idem secundum substantiam', 'Wind, earthquake, thunder, and lightning are one in substance, dry exhalation. Added at the end, without a lemma and unannounced.')
P('2.17.2', 'exposition', 'Considerandum tamen est, quod terraemotus, tonitruum, coruscatio et alia huiusmodi, dupliciter considerari possunt', "The commentator's distinction (formally, and as to their foundation); its two members make no parts.")
P('3.2.3', 'doubt', 'Si autem verum sit quod fulmen habet alios effectus, qui proferuntur vulgo', "The commentator's own: why thunderbolts strike bell towers and churches.")
P('3.2.3', 'exposition', 'Sciendum est etiam quod Seneca tres species fulminis dicit esse', "Seneca's three kinds of thunderbolt, reduced to the two named.")
P('3.2.4', 'doubt', 'Considerandum tamen est, quod quandoque cum fulmine antefertur lapis', "The commentator's own: stones that fall with the thunderbolt.")
P('3.2.5', 'pointer', 'Deinde cum dicit: semper enim oportet et cetera, reddit rationem cuiusdam accidentis circa fulmen', '3.2.2 announced three members only; this comes after the third.', en='Why things struck by a thunderbolt seem to move before they are struck', under='S:3.3')
P('3.2.6', 'pointer', 'Deinde cum dicit: et tonitrua autem et cetera, comparat fulmen ad tonitruum', '3.2.2 announced three members only.', en='Comparison of the thunderbolt to thunder', under='S:3.3')
P('3.2.6', 'closing', 'Deinde recapitulat ea quae dicta sunt, dicens quod de tonitruo et coruscatione et Ecnephia', 'Summary of all that comes from the dry exhalation in the clouds; not announced.')
P('3.6.1', 'mismatch', 'secundo cuiusdam alterius coloris minus principalis, ibi: xanthos autem et cetera', 'At 3.5.2 "xanthos autem" opens the second of two parts on the colors, beside the principal ones; here it opens the second member of the part on the colors other than red. The part S:4.2 could hang one level higher.')
P('3.6.1', 'exposition', 'Causa primi dicta est. Sed causa secundi est, quia sicut supra dictum est, visibile emittit radios', 'Causes why distant things look darker, smaller, and flatter: an explanation inside the fourth supposition, not a series that divides the text.')
P('3.6.1', 'corollary', 'Ex quibus omnibus ultimate concludit, manifestum esse quod alba visa per refractionem', 'Conclusion from the five suppositions, before "qui quidem igitur"; neither announced nor counted.')
P('3.6.3', 'pointer', 'Deinde cum dicit: quoniam autem quod et cetera, assignat rationem numeri colorum iridis', '3.6.1 announced only the suppositions and the conclusion from them.', en='Why the rainbow has three colors only', under='S:4.1.2')
P('3.6.4', 'pointer', 'Deinde cum dicit: propter quod et iris et cetera, ostendit ordinem et positionem colorum in iride', 'Not announced.', en='The order and position of the colors in the two rainbows', under='S:4.1.2')
P('3.6.4', 'closing', 'Deinde recapitulat ea quae dicta sunt, et dicit quod si, pro quia, ea quae prius supposita sunt', 'Summary on the three colors.')
P('3.6.5', 'closing', 'Deinde epilogat, dicens quod dictum est propter quid iris habet tres colores principales', 'Epilogue on the three principal colors and the fourth.')
P('3.6.6', 'pointer', 'Deinde cum dicit: dupla autem et cetera, assignat causam quorundam dictorum prius de iride', 'Not announced. Inside it he gives "Ratio primi" and "Causa autem secundi" (the darker colors of the outer rainbow, and their contrary order), and then why no more than two rainbows usually appear.', en='Why the outer rainbow has darker colors in the contrary order', under='S:4.2')
P('3.6.7', 'doubt', 'Sed ad maiorem evidentiam illorum quae Aristoteles dixit de coloribus iridis, oportet quaedam considerare', "The commentator's own questions on the colors of the rainbow, to the end of the lecture. First: whether light is in the medium as something real or only intentionally.")
P('3.6.7', 'mismatch', 'Sexto videndum est de causa cuiusdam iridis quae apparet, alio modo se habente nube ad solem', 'He announces six questions, then asks eight, numbering afresh: two on light, prefixed for the sake of the first, push the rest on by two.')
P('3.6.8', 'doubt', 'Secundo videndum est, utrum lumen in eo corpore a quo refrangitur, sit principium alicuius coloris non praeexistentis', "Second question, the commentator's own.")
P('3.6.9', 'doubt', 'Quaeritur tertio, utrum colores iridis habeant rationem veri coloris', "Third question, the commentator's own.")
P('3.6.10', 'doubt', 'Quarto quaeritur, utrum colores iridis sint subiective in partibus specularibus rorationis', "Fourth question, the commentator's own.")
P('3.6.11', 'doubt', 'Quinto quaeritur, utrum illud quod continetur intra minorem peripheriam iridis', "Fifth question, the commentator's own.")
P('3.6.12', 'doubt', 'Sexto quaeritur, utrum medium duarum iridum sit puniceum', "Sixth question, the commentator's own; Alexander's answer is reported and rejected.")
P('3.6.13', 'doubt', 'Septimo videndum est, utrum possibile sit apparere simul plures irides duabus', "Seventh question, the commentator's own.")
P('3.6.14', 'doubt', 'Quaeritur octavo, utrum non existente nube possit interdum apparere iris in superficie maris', "Eighth question, the commentator's own.")
P('4.6.1', 'corollary', 'Deducit autem corollarie ex dictis, quod animalia, id est vermes, non generantur in superiori ventre', 'Worms are generated in the lower belly, not the upper; neither announced nor counted.')
P('4.6.1', 'doubt', 'Sciendum tamen est quod id quod hic dicitur, intelligi debet ut in pluribus', "The commentator's qualification: worms are sometimes generated in the stomach.")
P('4.6.2', 'pointer', 'Deinde cum dicit: molynsis quidem igitur et cetera, determinat finaliter de indigestione opposita optesi, quae dicitur stateusis', 'The lecture opens with no plan, so this answers to no announced member. Its "duas causas" (little dry heat, or much moisture) are named with "aut ... aut" and not numbered.', en='Scorching (_stateusis_), the indigestion opposed to roasting', under='S:5')
P('4.6.2', 'mismatch', 'Deinde cum dicit: molynsis quidem igitur et cetera', 'The lemma names "molynsis", already treated at 4.5.2; the matter is "stateusis".')
P('4.6.2', 'closing', 'Deinde epilogat, et est clarum in littera', 'Epilogue on the species of digestion and indigestion.')
P('4.10.1', 'mismatch', 'Quae autem et quot sint istae de quibus est agendum, est clarum in littera', 'He announces two members, a corollary and a return to the coagulable. The turn to the passive qualities by which bodies differ, and their list, stands inside the first and is named in neither.')
m.write()

p = Doc('Pol', 'Peter of Auvergne')
# 3.8
p.n('1', 'Who ought to rule in the city, and by excess in what good', 'in parte ista inquirit quem oportet esse principantem in civitate', '3.8.1', '3.8.1', broad=True,
    note="Aquinas announced this place at 3.5.1 as the third member of his division (\"Tertio ostendit quae politiarum sit potior, ibi, habet autem dubitationem\"); Peter describes it anew.")
p.n('1.1', 'Who ought to rule in the city', 'In prima inquirit quem oportet esse principantem in civitate', '3.8.1', '3.8.1', broad=True)
p.n('1.1.1', 'The doubt who should rule: multitude, rich, virtuous, one best, or tyrant', 'In prima movet dubitationem, tangens quasi solutionem', '3.8.1', '3.8.1')
p.n('1.1.2', 'Objections to the proposed answers on who should rule', 'Secundo arguit contra solutionem, ibi, sed haec et cetera', '3.8.1', '3.8.2', 'sed haec')
p.n('1.1.2.1', 'Objections to each claimant: multitude, rich, virtuous, and one virtuous man', 'In prima facit quod dictum est', '3.8.2', '3.8.2')
p.n('1.1.2.1.1', 'Proof that rule by the multitude or by the rich is not expedient', 'Primo arguit quod non expedit dominari multitudinem, aut divites', '3.8.2', '3.8.2')
p.n('1.1.2.1.1.1', 'Proof that rule by the multitude is not expedient', 'Primo ostendit quod non expedit multitudinem dominari', '3.8.2', '3.8.2')
p.a('1.1.2.1.1.1.a1', 'First argument', 'In prima dicit quod omnia ista videntur habere difficultatem', '3.8.2')
p.a('1.1.2.1.1.1.a2', 'Second argument', 'Secunda, ibi, rursumque et cetera', '3.8.2', '3.8.3', 'rursumque')
p.a('1.1.2.1.1.1.a3', 'Third argument', 'Tertia, ibi, adhuc et actiones et cetera', '3.8.2', '3.8.4', 'adhuc et actiones')
p.n('1.1.2.1.1.2', 'Proof that rule by the few rich, or by the virtuous, is unjust', 'Secundo, quod nec paucos divites, ibi, ergo ne pauciores et cetera', '3.8.2', '3.8.5', 'ergo ne pauciores',
    note='Announced of the few rich only; when it opens (3.8.5) it is divided so as to take in the virtuous, few or many.')
p.n('1.1.2.1.1.2.1', 'Proof that rule by the few rich is unjust', 'In prima ostendit quod non expedit paucos divites dominari', '3.8.5', '3.8.5')
p.n('1.1.2.1.1.2.2', 'Proof that rule by the virtuous alone, few or many, is unjust', 'Secundo quod nec virtuosos, sive paucos sive plures, ibi, sed epiiches et cetera', '3.8.5', '3.8.6', 'sed epiiches')
p.n('1.1.2.1.2', 'Objections to rule by one virtuous man, and to rule by law', 'Secundo quod nec unum studiosum, ibi, sed unum et cetera', '3.8.2', '3.8.7', 'sed unum')
p.n('1.1.2.1.2.1', 'Proof that rule by one virtuous man is not expedient', 'In prima facit quod dictum est', '3.8.7', '3.8.7')
p.n('1.1.2.1.2.2', 'Whether law should rule rather than man', 'quia posset aliquis dicere quod non expedit hominem principari, sed hominem per legem ostendit contrarium, ibi, sed forte dicet et cetera', '3.8.7', '3.8.8', 'sed forte dicet')
p.n('1.1.2.1.2.2.1', 'Argument for the rule of law: law is without passions', 'Et primo ponit rationem per quam videtur quod lex debet dominari', '3.8.8', '3.8.8')
p.n('1.1.2.1.2.2.2', 'Argument against the rule of law: laws framed for oligarchy or democracy', 'Secundo arguit in contrarium, ibi, si igitur et cetera', '3.8.8', '3.8.9', 'si igitur')
p.n('1.1.2.2', 'Whether rule by the multitude or by the few virtuous is more expedient', 'Secundo specialiter inquirit, utrum magis expediat multitudinem dominari aut paucos virtuosos, ibi, de his et cetera', '3.8.2', '3.8.10', 'de his')
p.n('1.1.2.2.1', 'The matter to be treated: the multitude and the few virtuous, other claimants omitted', 'In prima praemittit quod omissis aliis, de quibus non est argutum', '3.8.10', '3.8.10')
p.n('1.1.2.2.2', "The multitude's claim to rule against the few virtuous", 'Deinde cum dicit multos enim prosequitur', '3.8.11', '3.8.11', 'multos enim',
    note='Its second member, the solution to the question and to one annexed ("ibi, quapropter"), is lecture 3.9, S:2.',
    unsure='3.8.10 says "dividitur in duas" and names only the first; the second is quoted from where it opens.')
p.n('1.1.2.2.2.1', 'Proof that rule by the multitude is more expedient than by the few virtuous', 'primo ostendit quod magis expediat multitudinem dominari quam paucos virtuosos', '3.8.11', '3.8.11')
p.n('1.1.2.2.2.1.1', 'The proposition that many, not virtuous singly, together make something virtuous', 'Primo declarat unam propositionem', '3.8.11', '3.8.11')
p.n('1.1.2.2.2.1.1.1', 'The union of many in virtue and prudence, from likenesses', 'Primo manifestat illam propositionem', '3.8.11', '3.8.11')
p.n('1.1.2.2.2.1.1.2', 'Difference between the virtuous man and each of the many', 'Secundo ponit differentiam inter aliqua de quibus erat mentio facta, ibi, multos enim et cetera', '3.8.11', '3.8.12', 'multos enim',
    unsure='The lemma announced, "multos enim", opens the whole of 3.8.11; this part really opens at "sed hoc differunt" (3.8.12).')
p.n('1.1.2.2.2.1.2', 'Argument from the proposition: some multitudes better than a few virtuous men', 'Secundo arguit ex illa, ibi, si igitur et cetera', '3.8.11', '3.8.13', 'si igitur')
# 3.9
p.n('2', 'Solution to the question of the multitude or the few virtuous, and to one annexed', 'Secundo solvit dubitationem, et quamdam aliam annexam illi, ibi, quapropter et cetera', '3.8.11', '3.9.1', 'quapropter', broad=True,
    note='In the joined outline this is the second member of S:1.1.2.2.2.')
p.n('2.1', 'Solution to the first question, and the annexed question of electing and correcting rulers', 'Primo infert solutionem quaestionis ex determinatis, et ponit quaestionem annexam', '3.9.1', '3.9.1')
p.n('2.2', 'Solution to the annexed question: what share in rule the multitude should have', 'Secundo solvit illam, ibi, participare et cetera', '3.9.1', '3.9.2', 'participare')
p.n('2.2.1', "The multitude's share in rule: not the whole, not none, but some", 'Et primo solvit eam', '3.9.2', '3.9.2')
p.n('2.2.1.1', 'Rule by the multitude as unfitting and unsafe', 'In primo ostendit quod inconveniens et non securum est multitudinem principari', '3.9.2', '3.9.2')
p.n('2.2.1.2', 'Exclusion of the multitude from all share in rule as a thing to fear', 'Secundo, quod terribile est eos nullo modo participare principatum, ibi, non tradere', '3.9.2', '3.9.3', 'non tradere')
p.n('2.2.1.3', 'Some share in rule as expedient: deliberating and judging', 'Tertio, quod expedit aliquo modo, ibi, restat utique et cetera', '3.9.2', '3.9.4', 'restat utique')
p.n('2.2.2', 'Confirmation of the solution by the laws of the ancients', 'Secundo solutionem confirmat per leges antiquorum, ibi, quapropter et cetera', '3.9.2', '3.9.5', 'quapropter',
    note='3.9.5 opens the part with "propter quod".')
p.n('2.2.2.1', "Solon's law: rulers elected and corrected by the multitude together, not singly", 'In prima facit quod dictum est', '3.9.5', '3.9.5')
p.n('2.2.2.2', "Objections to the ancients' ordinance, and their solutions", 'In secunda arguit contra ordinationes illorum, ibi habet autem ordinatio et cetera', '3.9.5', '3.9.6', 'habet autem ordinatio')
A = '2.2.2.2.a1'
p.a(A, 'First objection', 'In prima dicit: ita dictum est quod Solon et quidam alii legislatores ordinaverunt', '3.9.6')
p.n(A + '.1', 'Objection that electing and correcting rulers belong to those who know', 'In prima tangit obiectionem', '3.9.6', '3.9.6')
p.n(A + '.1.1', 'Two propositions: judging and electing belong to the one who knows', 'Primo praemittit duas propositiones', '3.9.6', '3.9.6')
p.a(A + '.1.1.a1', 'First proposition', 'Et ad declarationem praemittit istam propositionem', '3.9.6')
p.a(A + '.1.1.a2', 'Second proposition', 'Secunda, ibi, deinde circa electionem et cetera', '3.9.6', '3.9.7', 'deinde circa electionem')
p.n(A + '.1.2', 'Argument from the two propositions against election and correction by the people', 'Secundo arguit ex illis, ibi, quare secundum et cetera', '3.9.6', '3.9.8', 'quare secundum')
p.n(A + '.2', 'Solution to the objection from those who know', 'Secundo solvit, ibi, sed forte et cetera', '3.9.6', '3.9.9', 'sed forte')
p.a(A + '.2.a1', 'First solution', 'In prima dicit, quod forte omnia ista non habent veritatem, nec bene dicta sunt', '3.9.9',
    unsure='He says only "dupliciter removet ipsam"; the word "solution" is taken from "solvit". The first denies the minor, the second the major.')
p.a(A + '.2.a2', 'Second solution', 'Secunda ibi, et quia de quibusdam et cetera', '3.9.9', '3.9.10', 'et quia de quibusdam')
B = '2.2.2.2.a2'
p.a(B, 'Second objection', 'Secunda, ibi, alia autem est habita et cetera', '3.9.6', '3.9.11', 'alia autem est habita')
p.n(B + '.1', 'Objection that the greatest matters should not be committed to the depraved', 'In prima ponit obiectionem', '3.9.11', '3.9.11')
p.n(B + '.2', 'Solution to the objection from the greatest matters', 'In secunda solvit, ibi, similiter itaque et cetera', '3.9.11', '3.9.12', 'similiter itaque')
p.n(B + '.2.1', 'The whole multitude as better and more honorable than a few', 'Et primo facit hoc', '3.9.12', '3.9.12')
p.n(B + '.2.2', 'What is manifest and what is not from the doubt on who should rule', 'Secundo ostendit quid ex dictis potest esse manifestum et quid immanifestum, ibi, prima autem dicta dubitatio et cetera', '3.9.12', '3.9.13', 'prima autem dicta dubitatio')
p.n(B + '.2.2.1', 'What is manifest: when law should rule and when the ruler', 'Et primo ostendit quid est manifestum', '3.9.13', '3.9.13')
p.n(B + '.2.2.2', 'What is not manifest: which laws are right', 'Secundo quid est immanifestum, ibi, quales tamen quasdam et cetera', '3.9.13', '3.9.14', 'quales tamen quasdam')
# 3.11
p.n('3', 'The truth on the good by whose excess rule should be distributed', 'Secundo inquirit veritatem secundum intentionem suam, ibi sed ex quibus et cetera', '3.10.3', '3.11.1', 'sed ex quibus', broad=True)
p.n('3.1', 'The goods of which the city is made up', 'In prima ostendit quae sunt illa, ex quibus est civitas', '3.11.1', '3.11.1')
p.n('3.1.1', 'Goods ordered to the city as reasonably in doubt: riches, nobility, and liberty', 'Primo proponit quod de bonis illis, quae ordinantur ad civitatem, rationabiliter aliquis dubitabit', '3.11.1', '3.11.1')
p.n('3.1.2', 'Conclusion: a reasonable doubt whether rule follows excess in these goods', 'Secundo concludit intentum suum, ibi, ad civitatem quidem et cetera', '3.11.1', '3.11.2', 'ad civitatem quidem')
p.n('3.2', 'Whether rule should be distributed by excess in the goods of the city', 'In secunda inquirit, utrum secundum excessum illorum debeat fieri, ibi, quoniam autem et cetera', '3.11.1', '3.11.3', 'quoniam autem')
p.n('3.2.1', 'Arguments on both sides of the distribution of rule', 'In prima ponit rationes ad utramque partem', '3.11.3', '3.11.3')
p.n('3.2.1.1', 'Arguments for distributing rule by the dignity of some one good', 'In prima ostendit quod secundum dignitatem alicuius istorum debeat distribui principatus', '3.11.3', '3.11.3')
p.n('3.2.1.1.1', 'Claims of riches, liberty, virtue, and multitude to rule', 'In prima facit quod dictum est', '3.11.3', '3.11.3')
p.n('3.2.1.1.1.1', 'Argument for distributing rule by excess of riches', 'Primo ostendit quod secundum excessum divitiarum debeat fieri distributio principatus', '3.11.3', '3.11.3')
p.n('3.2.1.1.1.2', 'Arguments for distributing rule by the dignity of liberty', 'Secundo, quod secundum dignitatem libertatis, ibi, liberi autem et ingenui et cetera', '3.11.3', '3.11.4', 'liberi autem et ingenui')
p.a('3.2.1.1.1.2.a1', 'First argument', 'Primo, quia illis magis debetur principatus qui magis attingunt ad civitatem', '3.11.4',
    unsure='He says only "et hoc dupliciter"; the word "argument" is supplied.')
p.a('3.2.1.1.1.2.a2', 'Second argument', 'Secundo, quia illis magis debetur principatus qui meliores sunt', '3.11.4')
p.n('3.2.1.1.1.3', 'Argument for distributing rule by the dignity of virtue', 'Tertio, quod secundum dignitatem virtutis, ibi, similiter autem dicemus et cetera', '3.11.3', '3.11.5', 'similiter autem dicemus')
p.n('3.2.1.1.1.4', 'Argument for distributing rule by the dignity of the multitude', 'Quarto, quod secundum dignitatem multitudinis, ibi, at qui et cetera', '3.11.3', '3.11.6', 'at qui',
    note='3.11.6 opens the part with "at vero et".')
p.n('3.2.1.1.2', 'Whether contention over rule arises when all the claimants are in one city', 'Secundo inducit quamdam quaestionem, ibi, ergo si omnes sunt et cetera', '3.11.3', '3.11.7', 'ergo si omnes sunt')
p.n('3.2.1.2', 'Arguments against distributing rule by the dignity of any one good', 'Secundo arguit in contrarium, ibi, est autem dubitatio et cetera', '3.11.3', '3.11.8', 'est autem dubitatio')
p.n('3.2.1.2.1', 'Argument against distributing rule by riches or free birth', 'In prima arguit, quod secundum dignitatem divitiarum et ingenuitatis non debet fieri distributio principatus', '3.11.8', '3.11.8')
p.n('3.2.1.2.2', 'Argument against distributing rule by virtue', 'Secundo, quod nec secundum dignitatem virtutis, ibi, idem autem iis accidet et cetera', '3.11.8', '3.11.9', 'idem autem iis accidet')
p.n('3.2.1.2.3', 'Argument against distributing rule by multitude', 'Tertio, quod nec secundum dignitatem multitudinis, ibi, igitur si et multitudo et cetera', '3.11.8', '3.11.10', 'igitur si et multitudo')
p.n('3.2.2', 'Solution to the doubt on the distribution of rule', 'Secundo solvit dubitationem, ibi, omnia itaque haec et cetera', '3.11.3', '3.11.11', 'omnia itaque haec')
p.n('3.2.2.1', 'No one good by itself as the measure; the multitude containing them all', 'Et primo ponit solutionem', '3.11.11', '3.11.11')

Q = p.note
Q('3.8.1', 'beyond', 'Secundo inquirit secundum cuius excessum debeat distribui, ibi, quoniam autem et cetera', 'Second member of S:1; it begins at 3.10.1, outside the lectures given.')
Q('3.8.10', 'mismatch', 'Deinde cum dicit de aliis omissis aliis, specialiter descendit ad inquirendum', 'Announced at 3.8.2 with the lemma "de his"; opened here with "de aliis".')
Q('3.8.10', 'mismatch', 'Et dividitur in duas. In prima praemittit quod omissis aliis', 'Two parts are announced and only the first is named; the second is "Deinde cum dicit multos enim prosequitur" (3.8.11).')
Q('3.8.11', 'mismatch', 'Secundo ponit differentiam inter aliqua de quibus erat mentio facta, ibi, multos enim et cetera', 'The lemma is that of the paragraph\'s own opening; the part opens at 3.8.12 with "sed hoc differunt". Probably a slip in the text.')
Q('3.8.12', 'exposition', 'Circa quod intelligo quod pictor volens aliquid pingere per artem', "The commentator's explanation of the likeness of the painted image.")
Q('3.9.6', 'exposition', 'Ulterius dicit quod medicus triplex est: unus quidem est qui non novit artem', 'A threefold distinction of the word physician inside the first proposition; it sorts and does not divide the text.')
Q('3.9.9', 'exposition', 'Ex quo apparet, quod philosophus respondet per interemptionem minoris', "The commentator's analysis of the first solution.")
Q('3.9.10', 'exposition', 'Et est intelligendum quod tres sunt artes se habentes per ordinem', "The commentator's three ordered arts, to explain why the user judges best.")
Q('3.9.12', 'exposition', 'Et ex his apparet quod philosophus intendit quod magis expedit totam multitudinem habere potestatem', "The commentator's summary of the meaning, and the two things a polity's rule needs.")
Q('3.9.13', 'exposition', 'Ista litera dupliciter potest exponi. Primo, ut referamus istam literam ad dubitationem', 'Two expositions of "prima autem dicta dubitatio"; they make no parts.')
Q('3.9.14', 'mismatch', 'Deinde cum dicit quales tamen ostendit quid est manifestum ex dictis', 'Announced at 3.9.13 as what is not manifest, and so argued here; "manifestum" is probably a slip for "immanifestum".')
Q('3.11.4', 'exposition', 'Sed intelligendum circa hoc quod dicit, quod meliores ex melioribus generantur, quod bonus dicitur dupliciter', "The commentator's distinctions of good and of virtue.")
Q('3.11.5', 'exposition', 'Quod potest dupliciter exponi. Uno modo sic quod omnes aliae sibi consequuntur', 'Two expositions of how every virtue follows justice.')
Q('3.11.7', 'mismatch', 'Adhuc etiam magis considerandum est in speciali, si in civitate sint valde pauci viri virtuosi', 'One question is announced; a second, how the few virtuous are to be determined, is added and solved with no announcement.')
Q('3.11.7', 'doubt', 'Sed quantam oportet esse multitudinem omnium habitantium in civitate? Dicendum quod tanta debet esse', "The commentator's own question on the size of the city, with a reference to Book VII.")
Q('3.11.11', 'exposition', 'haec enim est consuetudo philosophi, cum arguit ad aliquam dubitationem ad utramque partem', "The commentator's remark on the way the solution is gathered from both sides.")
Q('3.11.11', 'corollary', 'et propter hoc in electione principatus oportet ad multa inspicere non ad unum', 'Closing inference: many things, not one, are to be looked at in choosing who rules.')
Q('3.11.11', 'beyond', 'Secundo inducit quaedam ad declarationem eius, ibi, ex quo ad quaestionem illam quam afferunt', 'Second member of S:3.2.2; it begins at 3.12.1, outside the lectures given.')
p.write()
