"""Writes Int.json and Int.notes.json (Cajetan's continuation of the Peri hermeneias, 2.3-2.14). Headings from the Latin."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
paras = {p['k']: p for p in json.load(open(HERE.parent.parent / 'in/Int.json', encoding='utf-8'))}
N, notes = [], []
ORD = ['First', 'Second', 'Third', 'Fourth', 'Fifth', 'Sixth']


def p(i, en, la, said, first=None, ibi=None, broad=False, unsure=None, note=None):
    first = first or said
    par = i.rpartition('.')[0]
    last = i.rpartition('.')[2]
    n = dict(id='C:' + i, parent='C:' + par if par else 'W', en=en, la=la, said=said, first=first, ibi=ibi,
             lectio=paras[first]['lectio'], broad=broad, arg=last.startswith('a'), by=paras[first]['by'])
    if not n['arg']:
        del n['arg']
    if unsure:
        n['unsure'] = unsure
    if note:
        n['note'] = note
    N.append(n)


def b(*a, **k):
    p(*a, broad=True, **k)


def x(k, kind, la, note, en=None, under=None):
    n = dict(k=k, kind=kind, la=la, note=note)
    if en:
        n['en'], n['under'] = en, 'C:' + under
    notes.append(n)


# ---------------------------------------------------------------- 2.3
b('1', 'Enunciations with a finite subject taken universally', 'hic intendit distinguere enunciationes, in quibus subiicitur nomen finitum universaliter sumptum', '2.3.1')
p('1.1', 'Likeness of these universal enunciations to the indefinite ones', 'primo, ponit similitudinem istarum enunciationum ad infinitas supra positas', '2.3.1',
  note='The printed text has "infinitas"; the exposition (2.3.2-3) compares them with the indefinite enunciations, "indefinitis supra positis".')
p('1.2', 'Unlikeness of these universal enunciations to the indefinite: the truth of diagonal enunciations', 'secundo, ostendit dissimilitudinem earumdem', '2.3.1', '2.3.4', 'sed non similiter')
p('1.3', 'Number of the oppositions among these enunciations: two', 'tertio, concludit numerum oppositionum inter dictas enunciationes', '2.3.1', '2.3.8', 'hae duae igitur')
b('2', 'Enunciations with an infinite subject and "is" as third adjacent', 'intendit declarare diversitatem enunciationum de tertio adiacente, in quibus subiicitur nomen infinitum', '2.3.9', ibi='aliae autem ad id quod est')
p('2.1', 'Distinction of the enunciations with an infinite subject', 'primo, proponit et distinguit eas', '2.3.9')
p('2.1.1', 'Opposition of those with an infinite subject and a finite predicate', 'primo, ponit oppositiones inter affirmativam et negativam habentes subiectum infinitum et praedicatum finitum', '2.3.9', ibi='non homo est iustus, non homo non est iustus')
p('2.1.2', 'Opposition of those with an infinite subject and an infinite predicate', 'Secundo, ponit oppositionem alteram inter affirmativam et negativam, habentes subiectum infinitum et praedicatum infinitum', '2.3.9', ibi='non homo est non iustus, non homo non est non iustus')
p('2.2', 'No more oppositions of enunciations than these', 'secundo, ostendit quod non dantur plures supradictis', '2.3.9', '2.3.10', 'magis autem')
p('2.3', 'Relation of enunciations with an infinite subject to those with a finite subject', 'tertio, ostendit habitudinem istarum ad alias', '2.3.9', '2.3.11', 'hae autem extra')
b('3', 'Enunciations with adjectival verbs', 'determinat de enunciationibus in quibus ponuntur verba adiectiva', '2.3.12', ibi='in his vero in quibus est')
p('3.1', 'Distinction of enunciations with adjectival verbs', 'primo, distinguit eas', '2.3.12')
p('3.2', 'Why the negation that makes infinite is never added to a universal or particular sign', 'secundo, respondet cuidam tacitae quaestioni', '2.3.12', '2.3.13', 'non enim dicendum est')
p('3.2.1', 'The negation that makes infinite as belonging to the noun, not to "every"', 'primo, ponit solutionem quaestionis', '2.3.13')
p('3.2.2', 'Proof that "every" signifies not a universal thing, but that something is taken universally', 'deinde, probat eam', '2.3.13', '2.3.14', 'manifestum est autem')
p('3.3', 'Conditions that adjectival enunciations share with those having "is" as second adjacent', 'tertio, concludit earum conditiones', '2.3.12', '2.3.16', 'ergo et caetera eadem')

x('2.3.1', 'mismatch', 'Postquam philosophus distinxit enunciationes in quibus subiicitur nomen infinitum non universaliter sumptum', 'Text looks faulty: what went before (Aquinas, 2.2.1) was the finite noun not taken universally, "nomen finitum non universaliter sumptum".')
x('2.3.1', 'mismatch', 'ponit similitudinem istarum enunciationum ad infinitas supra positas', 'Text looks faulty: 2.3.2-3 make the comparison with the indefinite enunciations ("indefinitis supra positis").')
x('2.3.3', 'mismatch', 'ponatur primo particularis negativa de praedicato infinito, et sub ea universalis affirmativa de praedicato finito', 'Text looks faulty: the figure needs the particular negative with the finite predicate and the universal affirmative with the infinite predicate.')
x('2.3.4', 'exposition', 'primo exponenda sunt secundum eam, quam credimus esse ad mentem Aristotelis, expositionem; deinde secundum alios', 'The order of two expositions of the diagonal enunciations (Boethius, whom he follows, 2.3.4-5; Herminus, 2.3.6). It divides the expositions, not the text.')
x('2.3.6', 'exposition', 'Herminus autem, Boethio referente, aliter exponit', "Herminus's exposition of the oppositions and of the unlikeness of the diagonals.")
x('2.3.7', 'doubt', 'Sed videtur expositio ista deficere ab Aristotelis mente quoad modum sumendi oppositiones', "Cajetan's objection to Herminus's exposition.")
x('2.3.8', 'exposition', 'Et potest dupliciter exponi; primo, ut ly hae demonstret universales', 'Two expositions of "hae"; he prefers the second, that all the finite and infinite enunciations are meant.')
x('2.3.8', 'mismatch', 'hae igitur duae et cetera, concludit numerum propositionum', 'Announced at 2.3.1 as the number of the oppositions, with the lemma "hae duae igitur". The exposition is of the oppositions.')
x('2.3.15', 'doubt', 'Notato hic duo: primum est quod non dixit omnis et nullus significat universaliter, sed quoniam universaliter', 'Two remarks of his own on the wording: "quoniam universaliter", and "de homine affirmant vel negant".')

# ---------------------------------------------------------------- 2.4
b('4', 'Doubts about the diversity of enunciations, and their solution', 'hic intendit removere quaedam dubia circa praedicta', '2.4.1')
p('4.a1', 'First doubt', 'Quia ergo supra dixerat quod in universalibus non similiter contingit angulares esse simul veras', '2.4.1', note='Why diagonal negatives can be true together and diagonal affirmatives cannot.')
p('4.a1.1', 'Conditions of contrary and subcontrary enunciations', 'primo, declarat conditiones contrariarum et subcontrariarum', '2.4.1')
p('4.a1.2', 'Diagonal affirmatives as contraries, and diagonal negatives as subcontraries', 'secundo, quod angulares affirmativae sint contrariae et quod angulares negativae sint subcontrariae', '2.4.1', '2.4.2', 'sequuntur vero')
p('4.a1.2.1', 'Diagonal affirmatives as contraries, from the equivalence of the universals', 'Et primum quidem ex eo quod universalis affirmativa infinita et universalis negativa simplex aequipollent', '2.4.2')
p('4.a1.2.2', 'Diagonal negatives as subcontraries, from the equivalence of the particulars', 'Secundum vero declarat ex eo quod particularis affirmativa finita et particularis negativa infinita aequipollent', '2.4.2')
p('4.a2', 'Second doubt', 'movet secundum dubium de vario situ negationis', '2.4.4', ibi='manifestum est autem', note='Whether it matters to truth and falsity if the negation is put before or after.')
p('4.a3', 'Third doubt', 'solvit tertiam dubitationem, an infinita nomina vel verba sint negationes', '2.4.5', ibi='illae vero secundum infinita', note='Whether infinite nouns or verbs are negations.')
p('4.a3.1', 'Infinite words as only seeming to be negations', 'primo, proponit solutionem', '2.4.5')
p('4.a3.2', 'Proof that infinite words are not negations: they say nothing true or false', 'Deinde probat distinctiones infinitas non esse negationes', '2.4.5')
p('4.a4', 'Fourth doubt', 'respondet quartae dubitationi', '2.4.6', ibi='significat autem', note='In what sense enunciations with an infinite subject stand by themselves, apart from the others.')
p('4.a5', 'Fifth doubt', 'respondet quintae quaestioni', '2.4.7', ibi='illa vero quae est', note='Whether there is any consequence among enunciations with an infinite subject.')
p('4.a6', 'Sixth doubt', 'solvit sextam dubitationem', '2.4.8', ibi='transposita vero nomina', note='Whether transposing nouns or verbs varies the signification of the enunciation.')
p('4.a6.1', 'Transposed nouns and verbs as signifying the same', 'primo, ponit solutionem', '2.4.8')
p('4.a6.2', 'Proof by the impossible: otherwise two negations of one affirmation', 'probat praedictam solutionem ex numero negationum contradictoriarum ducendo ad impossibile', '2.4.9', ibi='nam si hoc non est')

x('2.4.3', 'doubt', 'Sed est hic unum dubium', 'How the finite negative and the infinite affirmative follow on each other here, when Prior Analytics I and the expositors above deny it.')
x('2.4.5', 'exposition', 'Vel sic: illae vero, scilicet dictiones, secundum infinita, id est secundum infinitorum naturam', 'A second way of construing the text.')
x('2.4.5', 'mismatch', 'Deinde probat distinctiones infinitas non esse negationes tali ratione', 'Text looks faulty: "distinctiones" for "dictiones" (the paragraph has "dictio infinita" throughout).')
x('2.4.10', 'doubt', 'Adverte hic primo quod Aristoteles per illas duas negationes', 'His own remark on why two negations are named under a disjunction. Goes with "Nota secundo", 2.4.11.')
x('2.4.11', 'doubt', 'Nota secundo quod Aristoteles contempsit probare quod contradictoria primae affirmationis sit contradictoria secundae', 'His own remark on what is taken as known of itself.')
x('2.4.12', 'doubt', 'Occurrit autem dubium circa hoc, quia non videtur verum quod nominibus transpositis eadem sit affirmatio', 'Solved by distinguishing transposition of place from transposition of form.')

# ---------------------------------------------------------------- 2.5
b('5', 'Addition that takes away the unity of the enunciation', 'hic intendit determinare quid accidat enunciationi ex hoc quod additur aliquid subiecto vel praedicato tollens eius unitatem', '2.5.1')
b('5.1', 'Diversity of multiple enunciations', 'primo, determinat diversitatem earum', '2.5.1')
p('5.1.1', 'How an enunciation is multiple: one said of many, or many of one', 'primo, ponit earum diversitatem', '2.5.1')
U = 'He offers this fourfold division as a subtler reading ("Possumus ... subtilius textum introducere, ut quatuor hic faciat") of words he has already expounded in 2.5.1-2; could be an exposition instead.'
p('5.1.1.1', 'What a multiple enunciation is in general', 'Et primo quidem, resumit quae sit enunciatio in communi', '2.5.3', ibi='enunciatio plures est', unsure=U)
p('5.1.1.2', 'What is meant by "one": unity of signification, not of name', 'Deinde dilucidat illum terminum de uno', '2.5.3', ibi='dico autem unum', unsure=U)
p('5.1.1.3', 'Ways in which one name is given to many that do not make one', 'Deinde tertio, dividendo declarat, et declarando dividit, quot modis contingit unum nomen imponi pluribus', '2.5.3', unsure=U)
p('5.1.1.3.a1', 'First way', 'quorum prior est, quando unum nomen imponitur pluribus ex quibus fit unum, non tamen in quantum ex eis fit unum', '2.5.3', note='One name for many things that do make one, but not insofar as they make one.')
p('5.1.1.3.a2', 'Second way', 'Secundus autem modus, quo unum nomen impositum est pluribus ex quibus non fit unum', '2.5.3', ibi='ex albo autem et homine et ambulante', note='One name for many things that can in no way make one.')
p('5.1.1.4', 'Conclusion: one affirmed of such many as one affirmation in voice only', 'Demum concludit totam sententiam', '2.5.4', ibi='quare nec si aliquis affirmet unum de his pluribus', unsure=U)
p('5.1.2', 'Proof that one said of many, or many of one, is many enunciations', 'secundo, probat omnes enunciationes esse plures', '2.5.1', '2.5.5', 'si ergo dialectica')
p('5.1.2.1', 'Argument from dialectical interrogation: no one answer to a multiple enunciation', 'primo, ponit rationem ipsam ad hoc probandum per modum consequentiae', '2.5.5')
p('5.1.2.1.1', 'The antecedent: dialectical interrogation as asking for one side of a contradiction', 'Cuius rationis primo ponit antecedens', '2.5.5')
p('5.1.2.1.2', 'Proof of the consequence: a proposition as belonging to one contradiction', 'Deinde subdit probationem consequentiae', '2.5.6', ibi='propositio vero unius contradictionis est')
p('5.1.2.1.3', 'The consequent: neither one answer nor one interrogation', 'Sequitur deinde consequens', '2.5.6', ibi='non erit una responsio ad hoc')
p('5.1.2.2', 'Proof that dialectical interrogation asks for one side of a contradiction', 'deinde probat antecedens dictae consequentiae', '2.5.5', '2.5.8', 'dictum est autem de his')
p('5.1.2.2.1', 'Proof from the authority of the _Topics_', 'primo, auctoritate eorum quae dicta sunt in Topicis', '2.5.8')
p('5.1.2.2.2', 'Proof by a sign: the question "what is it?"', 'secundo, a signo', '2.5.8', ibi='quod similiter')
p('5.1.2.2.2.1', 'The question "what is it?" as not dialectical', 'Primo, ponit ipsum signum', '2.5.8')
p('5.1.2.2.2.2', 'Proof that "what is it?" is not dialectical: no choice between contradictories', 'Deinde subiungit probationem assumpti', '2.5.8', ibi='oportet enim ex data')

x('2.5.2', 'exposition', 'Potest enim intelligi ut sit exemplum ab opposito', 'First reading of "ut homo est fortasse animal et mansuetum et bipes".')
x('2.5.2', 'exposition', 'Porphyrius autem, Boethio referente et approbante, separat has textus particulas', "Porphyry's reading: an enunciation is multiple even when the many make one, if they are said separately.")
x('2.5.4', 'exposition', 'Habemus ergo enunciationis pluris seu multiplicis duos modos, quorum, quia uterque fit dupliciter, efficiuntur quatuor modi', "Cajetan's own count of four modes, numbered first to fourth, and a remark on the member passed over.")
x('2.5.5', 'doubt', 'Ad huius intelligendos terminos nota quod idem sonant enunciatio, interrogatio et responsio', 'Three remarks on the terms of the argument: enunciation, interrogation, response; two kinds of interrogation; two kinds of response.')
x('2.5.6', 'doubt', 'Ubi notandum est quod si responsio dialectica posset esse plures', 'Remarks on the force of the proof, and on the wording ("propositio" alone; the place of "ergo").')
x('2.5.7', 'pointer', 'Quod autem addidit: nec si sit vera, eiusmodi est', 'An addition of the text, against an opinion someone might hold; answers to no announced member.', 'No one answer to a multiple enunciation, even if the answer is true of all', '5.1.2.1.3')

# ---------------------------------------------------------------- 2.6
b('5.2', 'Consequences of multiple enunciations', 'secundo, consequentias earum', '2.5.1', '2.6.1', 'quoniam vero haec quidem')
p('5.2.a1', 'First doubt', 'Est ergo dubitatio prima: quare ex aliquibus divisim praedicatis de uno sequitur enunciatio', '2.6.1', note='Why some predicates said separately of one thing may be said of it jointly, and others not.',
  unsure='A counted pair of doubts, so listed, though each fills a lecture; could be broad parts headed by their matter.')
p('5.2.a1.1', 'Why some separate predicates may be said jointly and others not', 'primo, proponit quaestionem', '2.6.1')
p('5.2.a1.2', 'Reasonableness of the question: absurdities if all predicates could be joined', 'secundo, ostendit rationabilitatem quaestionis', '2.6.1', '2.6.2', 'si enim quoniam')
p('5.2.a1.2.1', 'Reduction to explicit nugatory repetition', 'primo deducit ad nugationem explicitam', '2.6.2')
p('5.2.a1.2.2', 'Reduction to implicit nugatory repetition', 'secundo ad implicitam', '2.6.2', ibi='amplius, si Socrates')
p('5.2.a1.3', 'Solution to the question of joining separate predicates', 'tertio, solvit eam', '2.6.1', '2.6.3', 'eorum igitur')
p('5.2.a1.3.1', 'Reply to the instances in the question: predicates by accident not joined', 'primo, respondet instantiis in ipsa propositione quaestionis adductis', '2.6.3')
p('5.2.a1.3.1.1', 'Joint predication as following from predicates per se, not by accident', 'primo namque, declarat veritatem', '2.6.3')
p('5.2.a1.3.1.1.1', 'Example of predicates by accident of some third thing', 'Et primo, primum, quando scilicet illa plura per accidens dicuntur de tertio', '2.6.4', ibi='ut si homo albus est et musicus')
p('5.2.a1.3.1.1.2', 'Example of predicates by accident of each other', 'Deinde explanat secundum, quando solum illa plura per accidens de se mutuo praedicantur', '2.6.4', ibi='nec si album musicum verum est dicere')
p('5.2.a1.3.1.2', 'Application to the instances in the question', 'secundo, applicat ad propositas instantias', '2.6.3', '2.6.7', 'quocirca')
p('5.2.a1.3.1.2.1', 'Application to "good" and "lute player"', 'Et primo, ad secundam partem', '2.6.7')
p('5.2.a1.3.1.2.2', 'Application to "animal" and "two-footed"', 'secundo, ad aliam partem quaestionis', '2.6.7', ibi='sed animal bipes')
p('5.2.a1.3.2', 'Reply to the instances in the proof: predicates contained in one another not joined', 'secundo, satisfacit instantiis in probatione positis', '2.6.3', '2.6.11', 'amplius nec quaecumque')

x('2.6.2', 'closing', 'manifestum est ex dictis; quomodo autem faciendum est, nunc, id est, in sequentibus dicemus', 'Closing of the reduction to absurdity, with a promise of the solution; not counted among its members.')
x('2.6.2', 'doubt', 'Et nota quod iste textus non habetur uniformiter apud omnes quoad verba', 'A remark on variants of the text.')
x('2.6.5', 'doubt', 'Notandum est hic quod cum duo membra per accidens enumerasset, unico tamen exemplo utrumque membrum explanavit', 'His own remark on why one example serves both members.')
x('2.6.6', 'exposition', 'quod, secundum accidens, potest dupliciter accipi', 'He distinguishes two senses of "by accident"; here it is opposed to "by reason of itself".')
x('2.6.7', 'doubt', 'Adverte quod Aristoteles, eamdem tenens sententiam de citharoedo et bono et musico et albo', 'Whether the inference from "musical and white" to "good lute player" is sufficient.')
x('2.6.8', 'doubt', 'Nec praetereundum est quod, cum tres consequentias adduxit quaestionem proponendo', 'Why the solution is silent on the second consequence ("man" and "white"), and whether it is good. Runs through 2.6.10.')
x('2.6.8', 'mismatch', 'est citharoedus et bonus; ergo est homo albus', 'Text looks faulty: a doubling of the examples; only three consequences are meant.')
x('2.6.9', 'doubt', 'Nec obstat quod album faciat unum per accidens cum homine', 'An objection to his answer, and the reply.')

# ---------------------------------------------------------------- 2.7
p('5.2.a2', 'Second doubt', 'Secunda incipit', '2.6.1', '2.7.1', 'verum autem est dicere', note='Whether what is said jointly of a thing may be said of it separately.')
p('5.2.a2.1', 'Whether separate predications follow from a joint predicate', 'primo, movet ipsam quaestionem', '2.7.1')
p('5.2.a2.2', 'Solution to the question of dividing a joint predicate', 'secundo, solvit eam', '2.7.1', '2.7.2', 'sed quando in adiecto')
p('5.2.a2.2.1', 'When a joint predicate may not be divided', 'primo, respondet parti negativae quaestionis, quando scilicet non licet', '2.7.2')
p('5.2.a2.2.1.1', 'A joint predicate made of opposites as never divisible', 'primo, ostendit quod numquam ex praedicato coniuncto ex oppositis possunt inferri eius partes divisim', '2.7.2')
p('5.2.a2.2.1.2', 'A joint predicate made of non-opposites as not always divisible', 'secundo, quod nec hoc licet universaliter in praedicato coniuncto ex non oppositis', '2.7.2', '2.7.6', 'vel etiam quando')
p('5.2.a2.2.1.2.1', 'Correction of what was said: without opposition, division not always true', 'Et primo, hoc proponit quasi emendans quod immediate dixerat', '2.7.6', unsure='"Et primo" has no "secundo"; the proof in 2.7.7 is taken as the second member.')
p('5.2.a2.2.1.2.2', 'Proof from "is" as said of Homer by accident', 'probat hoc, quod modo dictum est', '2.7.7', ibi='secundum accidens', unsure='Taken as the second member after "Et primo, hoc proponit" (2.7.6), though he does not number it.')
p('5.2.a2.2.2', 'When a joint predicate may be divided', 'respondet parti affirmativae, quando scilicet licet', '2.7.2', '2.7.8', 'quare in quantiscumque')
p('5.2.a2.2.2.a1', 'First condition', 'quod nulla inter partes coniuncti oppositio sit', '2.7.8', note='No opposition between the parts of the joint predicate.', unsure='He counts two conditions and later calls the other "secundae conditionis" (2.7.9), but does not number this one.')
p('5.2.a2.2.2.a2', 'Second condition', 'quod secundum se praedicentur', '2.7.8', note='Each part predicated of the subject in virtue of itself, not of the other part.')
p('5.2.a2.3', 'Refutation of the error that what is not, is, because it is an object of opinion', 'ex hoc excludit quemdam errorem', '2.7.1', '2.7.17', 'quod autem non est')

x('2.7.3', 'doubt', 'Dubitatur hic primo circa id quod supponitur, quomodo possit vere dici, Caesar est homo mortuus', 'First of his doubts: how contradictories can be truly said together. "Dubitatur secundo": why the consequence is not good. Both answered in 2.7.4.')
x('2.7.5', 'doubt', 'Dubitatur quoque circa id quod ait: inest aliquid oppositorum quae consequitur contradictio', 'Whether the words "on which contradiction follows" are superfluous.')
x('2.7.7', 'doubt', 'Considerandum est hic quod ad solvendam illam conclusionem negativam', 'One instance is enough to prove "not always".')
x('2.7.9', 'exposition', 'Ad evidentiam secundae conditionis hic positae, nota quod ly secundum se potest dupliciter accipi', 'He distinguishes "in virtue of itself" as positive and as negative, and settles what it refers to.')
x('2.7.10', 'exposition', 'Et hoc modo exponunt Averroes et Boethius; et vera invenitur regula', 'Averroes and Boethius agree with his exposition of the second condition. 2.7.11 applies it to the earlier text.')
x('2.7.12', 'doubt', 'Sed occurrit circa hanc expositionem dubitatio non parva', 'Whether an inference from "is" as third adjacent to "is" as second is ever good. Answered in 2.7.13.')
x('2.7.14', 'doubt', 'Sed contra hoc instatur', 'Objection from "Socrates is white, therefore he is".')
x('2.7.15', 'doubt', 'Sed instatur adhuc quia secundum hoc, dicendo, est animal, ergo est, fit illatio divisa', 'Further objection from "he is an animal, therefore he is".')
x('2.7.16', 'doubt', 'Potest ulterius dubitari circa principale', 'Objection from "coloured quantity" to his exposition of the second condition.')

# ---------------------------------------------------------------- 2.8
b('6', 'Addition to the composition of the enunciation: modal enunciations', 'hic intendit declarare quid accidat enunciationi, ex eo quod aliquid additur, non suis partibus, sed compositioni eius', '2.8.1')
b('6.1', 'Opposition of modal enunciations', 'primo, determinat de oppositione earum', '2.8.1')
p('6.1.1', 'The matter to be treated: affirmations and negations of the possible and the not possible', 'primo, proponit quod intendit', '2.8.1')
p('6.1.2', 'Contradiction of modal enunciations: by negation of the verb or of the mode', 'secundo, exequitur', '2.8.1', '2.8.7', 'nam si eorum')
p('6.1.2.1', 'Arguments on both sides: whether contradiction is made by negating the verb', 'primo, movendo quaestionem arguit ad partes', '2.8.7')
p('6.1.2.1.1', 'Argument that the negation is to be put to the verb', 'primo, arguit ad partem affirmativam, quod scilicet addenda sit negatio ad verbum', '2.8.7', '2.8.8')
V = 'The members are joined by "inchoans ... Deinde ... Deinde ...", with no number.'
p('6.1.2.1.1.1', 'Induction from enunciations with "is" as second adjacent', 'Et subdit inductionem, inchoans a secundo adiacente', '2.8.9', ibi='eius enunciationis quae est, esse hominem', unsure=V)
p('6.1.2.1.1.2', 'Induction from enunciations with "is" as third adjacent', 'Deinde prosequitur inductionem in substantivis de tertio adiacente', '2.8.10', ibi='eius quae est, esse album hominem', unsure=V)
p('6.1.2.1.1.3', 'Induction from enunciations with adjectival verbs', 'Deinde prosequitur inductionem in enunciationibus adiectivi verbi', '2.8.11', ibi='quod si hoc modo', unsure=V)
p('6.1.2.1.1.4', 'Conclusion: "possible not to be" as the negation of "possible to be"', 'Deinde ponit secundam partem inductionis', '2.8.12', ibi='et si hoc modo in omnibus sumenda est contradictio', unsure=V)
p('6.1.2.1.2', 'Argument that the negation is not to be put to the verb', 'secundo, ad partem negativam, quod non apponenda sit negatio ipsi verbo', '2.8.7', '2.8.13', 'videtur autem')
p('6.1.2.1.2.1', 'The minor premise: the same thing as possible to be and possible not to be', 'primo ponitur in littera minor cum sua probatione', '2.8.13')
p('6.1.2.1.2.2', 'The major premise: contradictories as never true of the same thing', 'secundo maior', '2.8.13', ibi='at vero impossibile est de eodem veras esse contradictiones')
p('6.1.2.1.2.3', 'Conclusion: "possible not to be" as not the negation of "possible to be"', 'tertio conclusio', '2.8.13', ibi='non est igitur ista')
p('6.1.2.2', 'True contradiction of modal enunciations: by negation of the mode', 'secundo, determinat veritatem', '2.8.7', '2.8.14', 'contingit autem')
p('6.1.2.2.1', 'Contradiction of modals as not made by negation of the verb', 'primo, determinat veritatem primae petitionis, quod scilicet contradictio harum non fit negatione verbi', '2.8.14')

x('2.8.1', 'doubt', 'praelibandum est esse quasdam modales enunciationes, et qui et quot sunt modi reddentes propositiones modales', 'His own introduction to modal enunciations, 2.8.1-6: what they are, how many modes, their subject and predicate, their unity, their order, and why they need a treatise.')
x('2.8.13', 'doubt', 'Adverte quod quia possibile est multiplex, ut infra dicetur', 'Remarks on "sic possibile", and on not taking "possible" always for what is open to either side.')

# ---------------------------------------------------------------- 2.9
p('6.1.2.2.2', 'Contradiction of modals as made by negation of the mode', 'secundo determinat veritatem secundae petitionis, quod scilicet fiat modalium contradictio ex negatione modi', '2.8.14', '2.9.1', 'est ergo negatio')
p('6.1.2.2.2.1', '"Not possible to be" as the negation of "possible to be"', 'primo, determinat veritatem summarie', '2.9.1')
p('6.1.2.2.2.2', 'Reason: the modes as what is predicated in modal enunciations', 'secundo, assignat determinatae veritatis rationem', '2.9.1', '2.9.2', 'fiunt enim')
p('6.1.2.2.2.3', 'The contradictory of each modal enunciation', 'tertio, explanat eamdem veritatem in omnibus modalibus', '2.9.1', '2.9.4', 'eius vero')
p('6.1.2.2.2.3.1', 'Contradictories of enunciations of the possible', 'Et primo in illis de possibili', '2.9.4')
p('6.1.2.2.2.3.2', 'Contradictories of enunciations of the necessary', 'Deinde declarat hoc idem in illis de necessario', '2.9.4', ibi='similiter eius quae est, necessarium esse')
p('6.1.2.2.2.3.2.1', 'The contradictory of "necessary to be"', 'Et primo, in affirmativa habente dictum affirmatum', '2.9.4')
p('6.1.2.2.2.3.2.2', 'The contradictory of "necessary not to be"', 'Deinde subdit de affirmativa de necessario habente dictum negatum', '2.9.4', ibi='eius vero, quae est, necessarium non esse')
p('6.1.2.2.2.3.3', 'Contradictories of enunciations of the impossible', 'Deinde transit ad illas de impossibili', '2.9.4', ibi='et eius, quae dicit, impossibile esse')
p('6.1.2.2.2.4', 'Universal rule: affirmation and negation to be put to the same mode', 'quarto, universalem regulam concludit', '2.9.1', '2.9.5', 'universaliter vero')

x('2.9.2', 'mismatch', 'contingere vero et posse oppositiones, id est modi, praedicationes sunt', 'Text looks faulty: "oppositiones" for "appositiones", as the same words are quoted in 2.9.3.')
x('2.9.3', 'doubt', 'Et sic patet responsio ad argumentum in oppositum primo adductum', 'He draws out the reply to the first argument of 2.8.8; 2.9.1 says the reason given serves as that reply. Then a remark on the word "appositiones".')
x('2.9.5', 'doubt', 'Item cum dixit negationem alio tantum modo ad modum apponi debere, non exclusit modi copulam, sed dictum', 'His own remark: negation put to the verb of the mode comes to the same.')
x('2.9.5', 'pointer', 'Quod autem in fine addidit, verum et non verum, insinuat', 'Last words of the text, with no announced member.', '"True" and "not true" as further modes besides the four', '6.1.2.2.2.4')

# ---------------------------------------------------------------- 2.10
b('6.2', 'Consequences of modal enunciations', 'secundo, de consequentiis', '2.8.1', '2.10.1', 'consequentiae vero')
b('6.2.1', 'Which modal enunciations follow on which', 'primo, tradit veritatem', '2.10.1')
p('6.2.1.1', "The ancients' opinion on the consequences of modal enunciations", 'primo, ponit consequentias earum secundum opinionem aliorum', '2.10.1', '2.10.2')
W = 'A counted series inside a reported opinion ("Formaverunt enim quatuor ordines modalium"); could be left unlisted.'
p('6.2.1.1.a1', 'First order', 'Et hic est primus ordo modalium consequentium se', '2.10.3', unsure=W, note='What the ancients held to follow on "possible to be".')
p('6.2.1.1.a2', 'Second order', 'In secundo autem dixerunt', '2.10.3', note='What the ancients held to follow on "possible not to be".')
p('6.2.1.1.a3', 'Third order', 'In tertio vero ordine dixerunt', '2.10.3', note='What the ancients held to follow on "not possible to be".')
p('6.2.1.1.a4', 'Fourth order', 'In quarto demum ordine dixerunt', '2.10.3', note='What the ancients held to follow on "not possible not to be".')
p('6.2.1.2', "Correction of the ancients' opinion, and the true consequences", 'secundo, examinando et corrigendo dictam opinionem, determinat veritatem', '2.10.1', '2.10.5', 'ergo impossibile')
p('6.2.1.2.1', 'Consequences of the impossible: rightly drawn by the ancients', 'primo examinat consequentias earum de impossibili', '2.10.5')
p('6.2.1.2.2', 'Consequences of the necessary: in part wrongly drawn by the ancients', 'secundo, illarum de necessario', '2.10.5', '2.10.6', 'necessarium autem')
p('6.2.1.2.2.1', "Objections to the ancients' consequences of the necessary", 'primo examinat dicta antiquorum', '2.10.6')
p('6.2.1.2.2.1.1', 'Contraries of the necessary rightly placed by the ancients, their contradictories wrongly', 'Primo, declarat quid bene et quid male dictum sit ab antiquis in hac re', '2.10.6')
p('6.2.1.2.2.1.2', 'Reply to a tacit defence: "necessary not to be" and "not necessary to be" not contradictories', 'respondet cuidam tacitae obiectioni, qua defendi posset consequentia enunciationis de necessario in primo ordine ab antiquis facta', '2.10.7', ibi='non enim est negatio eius')
p('6.2.1.2.2.1.3', 'Why the necessary does not follow on the possible as the impossible does', 'manifestat id quod praemiserat, scilicet, quod non simili modo ad illas de possibili sequuntur illae de impossibili et illae de necessario', '2.10.9', ibi='causa autem cur')
p('6.2.1.2.2.1.4', 'Proof that the ancients misplaced the contradictories of the necessary', 'manifestat aliud quod proposuerat, scilicet, quod contradictoriae de necessario male situatae sint', '2.10.11', ibi='aut certe impossibile est')
p('6.2.1.2.2.2', 'True consequences of the necessary', 'secundo, determinat veritatem intentam', '2.10.6', '2.10.13', 'at vero neque necessarium')
p('6.2.1.2.2.2.1', 'What follows on "possible to be": "not necessary not to be"', 'primo, determinat quae enunciatio de necessario sequatur ad possibile', '2.10.13')
p('6.2.1.2.2.2.1.a1', 'First ground', 'Primum motivum est per locum a divisione', '2.10.13')
p('6.2.1.2.2.2.1.a1.1', 'Exclusion of "necessary to be" and "necessary not to be"', 'primo proponit reliqua duo membra excludenda', '2.10.13')
p('6.2.1.2.2.2.1.a1.2', 'Proof that "necessary to be" and "necessary not to be" diminish "possible to be"', 'secundo probat hoc', '2.10.13', ibi='illi enim')
p('6.2.1.2.2.2.1.a1.2.1', 'The possible as open to being and not being at once', 'Et primum horum explanans', '2.10.13', ibi='cum dico, possibile esse')
p('6.2.1.2.2.2.1.a1.2.2', 'The necessary as leaving only one of the two possible', 'Quoad secundum vero subdit', '2.10.13', ibi='Si vero dicas, necesse esse')
p('6.2.1.2.2.2.1.a1.3', 'Conclusion: "not necessary not to be" as what goes with "possible to be"', 'Tertio subdit conclusionem', '2.10.13', ibi='relinquitur ergo')
p('6.2.1.2.2.2.1.a2', 'Second ground', 'Secundum motivum ad idem, correspondens tacitae obiectioni antiquorum quam supra exclusit', '2.10.17', ibi='hoc enim verum est')
p('6.2.1.2.2.2.2', 'The order of the consequences of all modal enunciations', 'secundo, ordinat consequentias omnium modalium', '2.10.13', '2.10.18', 'sequuntur enim')

x('2.10.2', 'doubt', 'Quoad primum considerandum est quod cum quilibet modus faciat duas affirmationes', 'His own count of the sixteen modal enunciations, before the text is taken up.')
x('2.10.8', 'exposition', 'Boethius autem et Averroes non reprehensive legunt tam hanc, quam praecedentem textus particulam', 'They read 2.10.6-7 as reporting the figure, not as blaming the ancients. He keeps his own reading, with Albert.')
x('2.10.10', 'exposition', 'Hinc apparet quod supra posita nostra expositio conformior est Aristoteli', 'He confirms his exposition against that of Boethius and Averroes.')
x('2.10.12', 'doubt', 'Dubitatur hic: quia in I priorum dicitur quod ad possibile sequitur non necessarium', 'Solved by two senses of "possible": in common, and open to either side.')
x('2.10.13', 'mismatch', 'Et circa hoc tria facit: primo, determinat quae enunciatio de necessario sequatur ad possibile; secundo, ordinat consequentias omnium modalium', 'Three announced, two given; no third is found before 2.11.')
x('2.10.13', 'mismatch', 'at vero neque necessarium esse, neque necessarium non esse, sequitur ad possibile non esse', 'Text looks faulty: the argument needs "ad possibile esse".')
x('2.10.14', 'doubt', 'Occurrit in hac parte dubium circa hoc quod dicit quod, ad possibile non sequitur necessarium', 'How neither the necessary nor the not necessary follows on the possible. Answered in 2.10.15.')
x('2.10.16', 'doubt', 'Oritur quoque alia dubitatiuncula', 'Whether "possible" is taken in two senses in the two texts.')

# ---------------------------------------------------------------- 2.11
b('6.2.2', 'Doubt about the consequences of modal enunciations, and another order drawn from it', 'secundo, movet quandam dubitationem circa determinata', '2.10.1', '2.11.1', 'dubitabit autem')
b('6.2.2.1', 'Solution to the doubt whether the possible follows on the necessary', 'primo dubitationem absolvit', '2.11.1')
p('6.2.2.1.1', 'Arguments on both sides: whether the possible follows on the necessary', 'primo, movet quaestionem', '2.11.1')
p('6.2.2.1.1.1', 'Whether "possible to be" follows on "necessary to be"', 'Movet ergo quaestionem: primo', '2.11.1')
p('6.2.2.1.1.2', 'Argument that the possible follows on the necessary', 'secundo, arguit ad partem affirmativam', '2.11.1', ibi='nam si non sequatur')
p('6.2.2.1.1.3', 'Argument that the possible does not follow on the necessary', 'Tertio, arguit ad partem negativam', '2.11.2', ibi='at vero rursus')
p('6.2.2.1.2', 'Answer from the ways in which the possible extends to opposites', 'secundo, determinat eam', '2.11.1', '2.11.3', 'manifestum est')
p('6.2.2.1.2.1', 'How the possible and power are related to opposites', 'primo, declarat veritatem simpliciter', '2.11.3')
p('6.2.2.1.2.1.1', 'Not everything possible as open to opposites', 'Proponit ergo primo ipsam veritatem declarandam', '2.11.3')
p('6.2.2.1.2.1.2', 'How power itself is related to opposites', 'Deinde, quia possibile a potentia nascitur, manifestat qualiter se habeat potentia ipsa ad opposita', '2.11.3')
p('6.2.2.1.2.1.2.1', 'Powers so called in one same sense, in relation to opposites', 'primo manifestat hoc in potentiis eiusdem rationis', '2.11.3')
p('6.2.2.1.2.1.2.1.1', 'Irrational power as not extending to opposites', 'primo manifestat qualiter potentia irrationalis se habeat ad opposita', '2.11.3')
p('6.2.2.1.2.1.2.1.2', 'Rational power as extending to opposites', 'Secundo, manifestat quomodo potentia rationalis se habeat ad opposita', '2.11.6', ibi='ergo potestates secundum rationem')
p('6.2.2.1.2.1.2.1.3', 'Irrational powers distinguished: active ones as fixed, passive ones as open to opposites', 'Tertio, explanat id quod dixit de potentiis irrationalibus', '2.11.7', ibi='irrationales vero potentiae')

x('2.11.4', 'exposition', 'potentia activa, cum nihil aliud sit quam principium quo in aliud agimus, dividitur in potentiam rationalem et irrationalem', 'Distinction from _Metaphysics_ IX, with two numbered differences between rational and irrational power.')
x('2.11.5', 'doubt', 'Quod autem dixit primum ordinem, nota, ad secundum genus possibilis infra dicendum', 'What "primum quidem" looks forward to: the possible that already is in act (2.12.4).')
x('2.11.8', 'pointer', 'ideo subdit quod hoc idcirco dictum est', 'A further remark of the text on its own purpose; answers to no announced member.', 'Why active and passive irrational powers were distinguished: powers of one species differing toward opposites', '6.2.2.1.2.1.2.1.3')
x('2.11.8', 'exposition', 'Potest et ly hoc demonstrare utranque differentiam', 'A second reading of "hoc".')

# ---------------------------------------------------------------- 2.12
p('6.2.2.1.2.1.2.2', 'Powers so called equivocally, in relation to opposites', 'secundo, in his quae aequivoce dicuntur potentiae', '2.11.3', '2.12.1', 'quaedam vero potentiae')
p('6.2.2.1.2.1.2.2.1', 'Nature of equivocal power: the possible as what already is in act', 'primo, declarat naturam talis potentiae', '2.12.1')
p('6.2.2.1.2.1.2.2.1.a1', 'First way', 'Et uno quidem modo dicitur possibile eo quod verum est ut in actu', '2.12.2', note='Possible because it is actually so.', unsure='"non uno modo dicitur, sed duobus": the count is in the lemma; the ways are of the possible, by which the power is made known.')
p('6.2.2.1.2.1.2.2.1.a2', 'Second way', 'Secundo modo autem possibile dicitur aliquid non ea ratione quia est actualiter, sed quia forsitan aget', '2.12.2', note='Possible because it can act.')
p('6.2.2.1.2.1.2.2.2', 'Comparison of equivocal power with physical power', 'secundo, ponit differentiam et convenientiam inter ipsas et supradictas', '2.12.1', '2.12.3', 'et haec quidem')
p('6.2.2.1.2.1.2.2.2.1', 'Difference: the one in mobile things only, the other in immobile things too', 'assignat differentiam inter utranque potentiam', '2.12.3')
p('6.2.2.1.2.1.2.2.2.2', 'Agreement: "not impossible" as true of both', 'Deinde subdit convenientiam inter utrunque possibile', '2.12.4')
p('6.2.2.1.2.2', 'Application to the possible as following on the necessary', 'secundo, applicat ad propositum', '2.11.3', '2.12.5', 'hoc igitur possibile')
p('6.2.2.1.2.2.1', 'Relation of the physical and the logical possible to the necessary', 'Et primo, concludendo ex dictis, declarat habitudinem utriusque possibilis ad necessarium', '2.12.5')
p('6.2.2.1.2.2.2', 'Reply: the possible as following on the necessary, as whole on part', 'Deinde respondet quaestioni formaliter', '2.12.6', ibi='quare, quoniam partem')
b('6.2.2.2', 'Another order of the modal consequences, with the necessary first', 'secundo, ex determinata quaestione alium ordinem earumdem consequentiarum modalibus statuit', '2.11.1', '2.12.7', 'et est fortasse')
p('6.2.2.2.1', 'The necessary and the not necessary as the beginning of all modal enunciations', 'primo, proponit quod intendit', '2.12.7')
p('6.2.2.2.2', 'Cause of the order that puts the necessary first', 'secundo, assignat causam dicti ordinis', '2.12.7', '2.12.8', 'manifestum est autem')
p('6.2.2.2.2.1', 'Why the necessary is put before the possible: the everlasting prior to the temporal', 'Et primo, assignat causam, quare praeposuerit necessarium possibili', '2.12.8')
p('6.2.2.2.2.2', 'Cause of the whole order: the grades of the universe', 'assignat causam totius ordinis a se inter modales statuti', '2.12.9', ibi='et hae quidem')
Y = 'He counts three grades ("Universi triplex est gradus"), but opens them with "Quaedam ... Alia ... Alia"; the numbers come in 2.12.10.'
p('6.2.2.2.2.2.a1', 'First grade', 'Quaedam sunt actu sine potestate', '2.12.9', unsure=Y, note='Things in act without power, as the first substances.')
p('6.2.2.2.2.2.a2', 'Second grade', 'Alia sunt actu cum possibilitate', '2.12.9', note='Things in act with possibility, as all mobile things.')
p('6.2.2.2.2.2.a3', 'Third grade', 'Alia vero nunquam sunt actu sed potestate tantum', '2.12.9', note='Things never in act but only in power, as motion and time.')

x('2.12.1', 'exposition', 'Aristoteles dividit potentiam in potentias, quae eadem ratione potentiae dicuntur, et in potentias, quae non ea ratione', 'Distinction from _Metaphysics_ V and IX: mathematical and logical powers are so called equivocally.')
x('2.12.2', 'pointer', 'Deinde declarans qualis sit ista potestas aequivoce dicta, subdit divisionem usitatam possibilis', 'The step is not announced or numbered; the two ways are listed under the part it stands in.', 'Division of the possible, by which equivocal power is made known', '6.2.2.1.2.1.2.2.1')
x('2.12.5', 'mismatch', 'Deinde cum dicit: sic igitur possibile et cetera, applicat determinatam veritatem ad propositum', 'The lemma was announced as "hoc igitur possibile" (2.11.3).')
x('2.12.8', 'pointer', 'Deinde subdit maiorem per modum antecedentis conditionalis', 'The premises are taken as they come in the text, with no "primo" or count; the minor comes first.', 'The major premise: the everlasting as prior to the temporal', '6.2.2.2.2.1')
x('2.12.8', 'pointer', 'Ultimo ponit conclusionem: et quae actu sunt omnino, scilicet necessaria, priora sunt potestate', 'As the last.', 'Conclusion: what is wholly in act as prior to what is in power', '6.2.2.2.2.1')
x('2.12.10', 'exposition', 'Nunc haec ideo dicta sint ut, inspecto ordine universi, appareat quod illum imitati sumus in nostro ordine', 'He applies the three grades to the order of the modes: necessary, possible and contingent, impossible.')
x('2.12.11', 'doubt', 'de earum qualitate et quantitate pauca admodum necessaria dicenda sunt', 'His own treatise on the quality and quantity of modal enunciations, 2.12.11-14.')

# ---------------------------------------------------------------- 2.13
b('7', 'Doubt on the opposition of enunciations arising from an addition, and its solution', 'intendit Aristoteles tractare quandam quaestionem circa oppositiones enunciationum provenientes ex eo quod additur aliquid simplici enunciationi', '2.13.1')
b('7.1', "Whether an affirmation has for contrary its negation or the affirmation of the contrary predicate", 'primo, movet quaestionem', '2.13.1')
b('7.2', 'Dependence of this question on another, about opinions', 'secundo, declarat quod haec quaestio dependet ab una alia quaestione praetractanda', '2.13.1', '2.13.5', 'nam si ea, quae sunt in voce')
p('7.2.1', 'Contrariety in vocal enunciations as following contrariety in opinions', 'primo declarat quod haec quaestio dependet ex una alia quaestione', '2.13.5')
p('7.2.2', 'Which false opinion is contrary to the true, as the question to be treated first', 'addit secundum, quod scilicet de hac quaestione prius tractandum est', '2.13.6', ibi='quare considerandum est')
b('7.3', 'Contrariety of opinions', 'tertio, determinat illam aliam quaestionem', '2.13.1', '2.13.8', 'nam arbitrari')
p('7.3.1', 'Contrariety of opinions as not from the contrariety of their matter', 'Primo, declarat quod contrarietas opinionum non attenditur penes contrarietatem materiae', '2.13.8')
p('7.3.1.a1', 'First argument', 'Prima est: opiniones contrariae non sunt eadem opinio', '2.13.8')
p('7.3.1.a2', 'Second argument', 'Secunda est: opiniones contrariae non sunt simul verae', '2.13.8')
p('7.3.2', 'Contrariety of opinions as not from every opposition of true and false', 'secundo, declarat quod non penes quaecunque opposita secundum veritatem et falsitatem est contrarietas opinionum', '2.13.8', '2.13.9', 'si ergo boni')

x('2.13.2', 'exposition', 'Ad evidentiam tituli huius quaestionis, quia hactenus indiscusse ab aliis est relictus', "His own long exposition of the question's title, 2.13.2-4: two contrarieties of enunciations, modal and formal; the question is of the formal.")
x('2.13.7', 'exposition', 'et si est una, secundum quam contraria est, tripliciter legi potest', "Three readings of the lemma; the third is Boethius's.")
x('2.13.8', 'pointer', 'Deinde subdit quod ista quae ad declarationem minorum sumpta sunt', 'After the two arguments; not announced.', 'Good and evil as contraries', '7.3.1')
x('2.13.8', 'pointer', 'Ultimo inducit conclusionem. Sed non in eo quod contrariorum opiniones sunt, contrariae sunt', 'The conclusion of both arguments; not announced as a member.', 'Conclusion: opinions as contrary by stating in a contrary way, truly and falsely', '7.3.1')

# ---------------------------------------------------------------- 2.14
p('7.3.3', 'Contrariety of opinions as from affirmation and negation of the same thing', 'tertio, determinat quod contrarietas opinionum attenditur penes per se primo opposita secundum veritatem et falsitatem tribus rationibus', '2.13.8', '2.14.1', 'sed in quibus primo fallacia')
p('7.3.3.a1', 'First argument', 'Prima est: opiniones in quibus primo est fallacia sunt contrariae', '2.14.2', note='From where error first lies.')
p('7.3.3.a1.1', 'The major premise: contrary opinions as those in which error first lies', 'primo ponitur maior', '2.14.2')
p('7.3.3.a1.2', 'Proof of the minor: error as from the same opposites as generation', 'Deinde subdit probationem minoris', '2.14.2', ibi='haec autem')
p('7.3.3.a1.3', 'Proof of the major: the more false opinion as contrary to the true', 'intendit probare maiorem principalis rationis', '2.14.4', ibi='si ergo quod bonum est')
Z = 'The members are joined by "inchoat ... Deinde ... Deinde", with no number.'
p('7.3.3.a1.3.1', 'The negation as false in virtue of itself, the affirmation of the contrary by accident', 'a probatione minoris inchoat', '2.14.5', unsure=Z)
p('7.3.3.a1.3.2', 'The minor premise: the negation as more false than the affirmation of the contrary', 'Deinde subdit ipsam minorem', '2.14.6', ibi='quare erit magis falsa de bono', unsure=Z)
p('7.3.3.a1.3.3', 'The major premise: a contrary opinion as always the more false', 'Deinde ponit maiorem', '2.14.6', ibi='semper magis falsus circa singula est', unsure=Z)
p('7.3.3.a1.4', 'Application to the question: the affirmation of the contrary as only implying the contrary', 'Ultimo directe applicat ad quaestionem', '2.14.7', ibi='quod si')
p('7.3.3.a2', 'Second argument', 'probat idem, scilicet quod affirmationi contraria est negatio eiusdem, et non affirmatio contrarii secunda ratione', '2.14.14', ibi='amplius si etiam', note='From matters that have no contrary.')
p('7.3.3.a3', 'Third argument', 'probat idem tertia ratione', '2.14.15', ibi='amplius similiter', note='From opinions about the not good.')
p('7.3.4', 'Contrariety of opinions by affirmation and negation in every quantity', 'quarto declarat hanc determinationem inveniri in omnibus veram', '2.13.8', '2.14.16', 'manifestum est igitur')
b('7.4', 'Contrariety of enunciations', 'quarto, redit ad respondendum quaestioni primo motae', '2.13.1', '2.14.17', 'quare si in opinione')
p('7.4.1', 'Answer to the first question: the negation as contrary to the affirmation', 'primo respondet quaestioni', '2.14.17')
p('7.4.1.1', 'The negation of the same, not the affirmation of the contrary, as contrary', 'Primo, directe respondet quaestioni', '2.14.17')
p('7.4.1.2', 'Division of the contrary negation into universal and contradictory', 'Secundo, dividit negationem contrariam affirmationi', '2.14.17', ibi='universalis')
p('7.4.2', 'Proof that no true opinion or enunciation is contrary to a true one', 'secundo, declarat quoddam dictum in praecedenti solutione', '2.14.17', '2.14.21', 'manifestum est autem quoniam')

x('2.14.1', 'exposition', 'Et intendit quod sola oppositio opinionum secundum affirmationem et negationem eiusdem de eodem', 'He sets out the conclusion before the text of the first argument is taken up.')
x('2.14.3', 'doubt', 'Ad evidentiam huius probationis scito quod idem faciunt in processu intellectus cognitio et fallacia seu error', 'Knowledge and error likened to generation and corruption.')
x('2.14.8', 'doubt', 'Primum est quia cum oppositio secundum affirmationem et negationem non constituat contrarietatem sed contradictionem', 'First of three numbered doubts of his own on the rule. Answered in 2.14.9-11.')
x('2.14.8', 'doubt', 'Dubium secundo insurgit circa id quod assumpsit, quod contraria cuiusque verae est per se falsa', 'Second. Answered in 2.14.12.')
x('2.14.8', 'doubt', 'Dubium est tertio circa id quod dixit: magis vero contradictionis est contraria', 'Third. Answered in 2.14.13.')
x('2.14.14', 'pointer', 'Et probat hanc consequentiam subdens: aut enim ubique', 'The steps of the second argument are taken in order, with no "primo" or count.', 'Proof of the consequence: contrariety as taken in one way in every matter', '7.3.3.a2')
x('2.14.14', 'pointer', 'Deinde intendens concludere a positione antecedentis, affirmat antecedens ex sua causa', 'As the last.', 'The antecedent: negation as contrary in matters without a contrary', '7.3.3.a2')
x('2.14.14', 'pointer', 'Deinde affirmando ipsum antecedens formaliter, directe concludit intentum', 'As the last.', 'Conclusion: all other contradictions as contraries too', '7.3.3.a2')
x('2.14.15', 'pointer', 'Unde subdit minorem supradictam', 'The premises of the third argument are taken in order, with no "primo" or count.', 'The minor premise: the only contrary of the true opinion about the not good', '7.3.3.a3')
x('2.14.15', 'pointer', 'Deinde subdit conclusionem intentam: quare et ei opinioni boni', 'As the last.', 'Conclusion: the negation as contrary to the true opinion about the good', '7.3.3.a3')
x('2.14.18', 'doubt', 'Sed est hic dubitatio non dissimulanda', 'Whether one affirmation then has two contraries, the universal and the contradictory negation. Answered in 2.14.19-20.')

# further remarks
x('2.3.10', 'doubt', 'Ubi notandum est quod enunciationes de inesse, in quibus explicite ponitur hoc verbum est', 'His own count: twelve enunciations and six oppositions, forty-eight with the four quantities, and why no more.')
x('2.3.12', 'exposition', 'Considerandum quoque est quod enunciationes, in quibus ponuntur verba adiectiva, quoad significatum aequivalent enunciationibus de tertio adiacente', 'Adjectival enunciations compared with those having "is" as second and as third adjacent, before the text is taken up.')
x('2.7.1', 'doubt', 'Et adverte quod notanter adduxit exemplum de homine albo', 'A remark on the scope of the question: when both parts can be inferred, not one only.')
x('2.10.7', 'doubt', 'Adverte quod, ut infra patebit, istae duae de necessario', 'A remark that the two enunciations are subalternate, where they should be contradictories.')
x('2.12.2', 'doubt', 'Ubi advertendum est quod ex divisione bimembri possibilis divisionem supra positam potentiae declaravit a posteriori', 'A remark on how the division of the possible makes the division of power known.')
x('2.14.2', 'pointer', 'Et subsumit minorem: ex oppositis vero', 'The steps of the proof are taken in order, with no "primo" or count.', 'The minor premise of the proof: generation as from affirmation and negation', '7.3.3.a1.2')
x('2.14.2', 'pointer', 'Et demum concludit: quare etiam fallacia', 'As the last.', 'Conclusion of the proof: error as from affirmation and negation of the same', '7.3.3.a1.2')
_order = {k: i for i, k in enumerate(paras)}
notes.sort(key=lambda n: _order[n['k']])

for name, data in (('Int.json', N), ('Int.notes.json', notes)):
    (HERE / name).write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
for n in notes:
    if len(n['la'].split()) > 20:
        print('long', n['k'], len(n['la'].split()))
from collections import Counter
print(Counter(n['kind'] for n in notes), len(notes))
