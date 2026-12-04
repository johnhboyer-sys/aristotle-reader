"""Writes out-2.json: the Book II draft's checked fields, new headings, broad flags,
restored parts, and numbered arguments listed as children (arg: true)."""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
load = lambda f: json.load(open(os.path.join(here, f)))
draft = load('current-book2.json')
argfile = {a['id']: a for a in load('arguments-book2.json')}
KEEP = ('id', 'parent', 'en', 'la', 'said', 'first', 'ibi', 'from', 'greek', 'lectio', 'book')

D = 'II.2.1.1.1'          # first definition
M = 'II.2.1.1.2'          # its clarification
P = 'II.2.1.2'            # definition as principle
Q = 'II.2.2.1'            # powers in general
V = 'II.2.2.2.1.1'        # vegetative part
S = 'II.2.2.2.1.2.1'      # exterior senses
R = S + '.1.2'            # sense in potency and act
K = S + '.2.1.2'          # proper sensibles of each sense
VI = K + '.1'             # visible
AU = K + '.2'             # audible
OD = K + '.3'             # odorable
TA = K + '.4'             # tasteable
TO = K + '.5'             # tangible
SE = S + '.2.2'           # sense universally

EN = {
 'II': 'The nature of the soul according to the truth',
 'II.1': 'Intention: the most common account of the soul',
 'II.2': 'The definition and the powers of the soul',
 'II.2.1': 'The definition of the soul',
 'II.2.1.1': 'The definition of the soul as conclusion of a demonstration',
 D: 'The first definition of the soul',
 D+'.1': 'Divisions that open the way to the definition of the soul',
 D+'.1.1': 'Three divisions toward the soul’s essence',
 D+'.1.2': 'Three divisions toward the soul’s subject',
 D+'.2': 'Investigation of the definition of the soul',
 D+'.2.1': 'The parts of the soul’s definition',
 D+'.2.1.1': 'Parts of the soul’s definition belonging to its essence',
 D+'.2.1.1.1': 'The soul as act',
 D+'.2.1.1.2': 'The soul as first act',
 D+'.2.1.2': 'Parts of the soul’s definition belonging to its subject',
 D+'.2.2': 'The soul’s definition gathered from its parts',
 D+'.2.3': 'Exclusion of the doubt whether soul and body are one',
 M: 'Clarification of the first definition of the soul',
 M+'.1': 'Clarification of the definition of the soul',
 M+'.1.1': 'Clarification as to the soul itself',
 M+'.1.1.1': 'Clarification from the likeness of artificial things',
 M+'.1.1.2': 'Clarification from the parts of soul and body',
 M+'.1.2': 'Clarification as to the subject: body potentially having life',
 M+'.2': 'Inseparability of the soul, or of some of its parts, from the body',
 P: 'The definition of the soul as principle of a demonstration',
 P+'.1': 'The way of demonstrating the definition of the soul',
 P+'.1.1': 'Demonstration from what is better known to us',
 P+'.1.2': 'Definitions as demonstrable',
 P+'.2': 'Demonstration of the definition of the soul',
 P+'.2.1': 'The soul as principle of life',
 P+'.2.1.1': 'The four modes of living',
 P+'.2.1.2': 'The soul as principle of living in each mode',
 P+'.2.1.2.1': 'The soul as principle of life in plants',
 P+'.2.1.2.1.1': 'Plants as living by the soul',
 P+'.2.1.2.1.2': 'The vegetative principle as first and separable from the others',
 P+'.2.1.2.2': 'The soul as principle of life in animals',
 P+'.2.1.2.2.1': 'Sense as first making the animal',
 P+'.2.1.2.2.2': 'Touch as the first sense in animals',
 P+'.2.1.2.3': 'Summary of the soul as principle of life, and what remains',
 P+'.2.1.3': 'The parts of the soul in relation to one another',
 P+'.2.1.3.1': 'Statement of two questions on the parts of the soul',
 P+'.2.1.3.2': 'Solution to the questions on the parts of the soul',
 P+'.2.1.3.2.1': 'Solution to the second question: separation of the parts',
 P+'.2.1.3.2.1.1': 'The parts of the soul as to separation in place',
 P+'.2.1.3.2.1.2': 'The parts of the soul as to separation in account',
 P+'.2.1.3.2.2': 'Solution to the first question: the parts as differing among animals',
 P+'.2.2': 'The soul as form of the living body',
 P+'.2.2.1': 'Demonstration that the soul is form of the living body',
 P+'.2.2.1.1': 'Major premise: that by which we live is said in two ways, as form and as matter',
 P+'.2.2.1.2': 'Minor premise: the soul as that by which we first live',
 P+'.2.2.1.3': 'Conclusion: the soul as form, not matter',
 P+'.2.2.1.4': 'The conclusion as following from the threefold sense of substance',
 P+'.2.2.2': 'Conclusions from the demonstration that the soul is form',
 'II.2.2': 'The powers of the soul',
 Q: 'The powers of the soul in general',
 Q+'.1': 'Distinction of the powers of the soul',
 Q+'.1.1': 'The powers of the soul distinguished from one another',
 Q+'.1.1.1': 'Enumeration of the powers of the soul',
 Q+'.1.1.2': 'Order of the powers of the soul, with two arguments for appetite in all animals',
 Q+'.1.2': 'The common definition of the soul in relation to the powers',
 Q+'.2': 'Subjects and order of the remaining treatment of the powers',
 Q+'.2.1': 'Subjects remaining in the treatment of the powers',
 Q+'.2.1.1': 'The soul proper to each kind of living thing',
 Q+'.2.1.2': 'The cause of the order among the parts of the soul',
 Q+'.2.2': 'Order of the remaining treatment of the powers',
 Q+'.2.2.1': 'What each part is, before its consequents',
 Q+'.2.2.2': 'Acts before powers, and objects before acts',
 'II.2.2.2': 'The powers of the soul in particular',
 'II.2.2.2.1': 'The nature of each part of the soul',
 V: 'The vegetative part of the soul',
 V+'.1': 'Preliminaries to the vegetative part: generation, and the soul as cause',
 V+'.1.1': 'Intention: food and generation to be treated first',
 V+'.1.2': 'Things presupposed to knowledge of the vegetative part',
 V+'.1.2.1': 'Generation as belonging to the vegetative part',
 V+'.1.2.2': 'The works of the vegetative part as from the soul',
 V+'.1.2.2.1': 'The soul as cause of the living body in three ways',
 V+'.1.2.2.1.1': 'The soul as cause in three ways, proposed',
 V+'.1.2.2.1.2': 'Proof that the soul is cause in three ways',
 V+'.1.2.2.1.2.1': 'The soul as cause by way of form: two arguments',
 V+'.1.2.2.1.2.2': 'The soul as cause by way of end',
 V+'.1.2.2.1.2.3': 'The soul as cause by way of source of motion',
 V+'.1.2.2.2': 'Exclusion of two errors on the cause of growth',
 V+'.1.2.2.2.1': 'The error of Empedocles on growth',
 V+'.1.2.2.2.1.1': 'Empedocles’s opinion: growth from the motion of the elements',
 V+'.1.2.2.2.1.2': 'Objections to Empedocles’s opinion on growth',
 V+'.1.2.2.2.1.2.1': 'Objection from up and down',
 V+'.1.2.2.2.1.2.2': 'Objection from what holds fire and earth together',
 V+'.1.2.2.2.2': 'The error that fire is the cause of growth',
 V+'.1.2.2.2.2.1': 'The opinion that fire is the cause of growth',
 V+'.1.2.2.2.2.2': 'Objections to the opinion that fire is the cause of growth',
 V+'.2': 'Food and the definition of the vegetative powers',
 V+'.2.1': 'Food considered in itself',
 V+'.2.1.1': 'Intention: food first, as the object of the vegetative part',
 V+'.2.1.2': 'Food as it first appears: contrary nourished by contrary',
 V+'.2.1.3': 'The doubt whether food is like or contrary',
 V+'.2.1.3.1': 'Arguments on both sides of the doubt about food',
 V+'.2.1.3.2': 'Solution to the doubt whether food is like or contrary',
 V+'.2.2': 'Food as fitting the vegetative operations',
 V+'.2.2.1': 'Food as fitting nutrition',
 V+'.2.2.2': 'Food as fitting growth',
 V+'.2.2.3': 'Food as fitting generation',
 V+'.2.3': 'Definitions of the nutritive power and of the vegetative soul',
 V+'.2.3.1': 'The nutritive power',
 V+'.2.3.1.1': 'Definition of the nutritive power',
 V+'.2.3.1.2': 'Soul and food as principles of nutrition in different ways',
 V+'.2.3.2': 'The vegetative soul',
 V+'.2.3.2.1': 'Definition of the vegetative soul: generative of its like',
 V+'.2.3.2.2': 'Heat as a further instrument of the vegetative soul',
 'II.2.2.2.1.2': 'The sensitive part of the soul',
 S: 'The exterior senses',
 S+'.1': 'The relation of sense to the sensible: potency and act',
 S+'.1.1': 'Resumption of earlier teaching on sense',
 R: 'Sense in potency and in act',
 R+'.1': 'Sense as in potency',
 R+'.2': 'Sense as sometimes in act',
 R+'.2.1': 'Two ways of saying that one senses',
 R+'.2.2': 'Sensing in act as a kind of motion',
 R+'.2.3': 'Refutation of the ancients’ position that like is sensed by like',
 R+'.3': 'Sense as brought from potency to act',
 R+'.3.1': 'Potency and act exemplified in the intellect',
 R+'.3.1.1': 'Intention: the ways of potency and act',
 R+'.3.1.2': 'Potency and act distinguished in the knower',
 R+'.3.1.3': 'Passage of the knower from each potency to act',
 R+'.3.1.3.1': 'Passage to act from first and from second potency',
 R+'.3.1.3.2': 'Passage to act and being acted upon',
 R+'.3.1.3.2.1': 'The ways of being acted upon',
 R+'.3.1.3.2.2': 'Being acted upon in coming to know',
 R+'.3.1.3.2.2.1': 'Being acted upon in passing from habit to act',
 R+'.3.1.3.2.2.2': 'Being acted upon in passing from first potency to habit',
 R+'.3.2': 'Potency and act applied to sense',
 R+'.3.2.1': 'Passage of sense from potency to act',
 R+'.3.2.2': 'Difference between sensing and considering',
 R+'.3.2.3': 'Summary of what was said of sense',
 S+'.2': 'The sensibles and sense',
 S+'.2.1': 'The sensibles',
 S+'.2.1.1': 'Division of the sensibles: proper, common, and by accident',
 S+'.2.1.1.1': 'Statement of the division of sensibles',
 S+'.2.1.1.2': 'Exposition of the members of the division',
 S+'.2.1.1.2.1': 'Proper sensibles',
 S+'.2.1.1.2.2': 'Common sensibles',
 S+'.2.1.1.2.3': 'Sensibles by accident',
 K: 'The proper sensibles of each sense',
 VI: 'The proper sensible of sight: the visible',
 VI+'.1': 'The visible in itself',
 VI+'.1.1': 'Division of the visible into color and a nameless visible',
 VI+'.1.2': 'Color and the nameless visible',
 VI+'.1.2.1': 'Color',
 VI+'.1.2.1.1': 'Color as visible in itself',
 VI+'.1.2.1.2': 'Things required for color to be seen',
 VI+'.1.2.1.2.1': 'The transparent',
 VI+'.1.2.1.2.2': 'Light',
 VI+'.1.2.1.2.2.1': 'Light as the act of the transparent',
 VI+'.1.2.1.2.2.2': 'Exclusion of the false opinion that light is a body',
 VI+'.1.2.1.2.2.2.1': 'Light as not a body',
 VI+'.1.2.1.2.2.2.1.1': 'Light as neither fire nor body, proposed',
 VI+'.1.2.1.2.2.2.1.2': 'Proof that light is not a body',
 VI+'.1.2.1.2.2.2.1.3': 'Proof that light is together with the transparent',
 VI+'.1.2.1.2.2.2.2': 'Refutation of Empedocles’s reply: light as moving unnoticed',
 VI+'.1.2.1.2.3': 'The transparent as receptive of color: the colorless',
 VI+'.1.2.2': 'The nameless visible: things seen in darkness',
 VI+'.2': 'The visible as seen through a medium',
 VI+'.2.1': 'The medium needed for sight to be moved by color',
 VI+'.2.1.1': 'Color as moving sight only through a transparent medium in act',
 VI+'.2.1.2': 'Refutation of Democritus on seeing through a void',
 VI+'.2.2': 'The like need of a medium in the other senses',
 AU: 'The proper sensible of hearing: sound',
 AU+'.1': 'Sound in general',
 AU+'.1.1': 'Sound in itself',
 AU+'.1.1.1': 'Generation of sound and the change in hearing',
 AU+'.1.1.1.1': 'Generation of sound',
 AU+'.1.1.1.1.1': 'The first generation of sound',
 AU+'.1.1.1.1.1.1': 'Sound in act and in potency',
 AU+'.1.1.1.1.1.2': 'The making of sound in act',
 AU+'.1.1.1.1.1.2.1': 'Things concurring in sound in act: striker, struck, and medium',
 AU+'.1.1.1.1.1.2.2': 'Qualities required in what concurs in sound',
 AU+'.1.1.1.1.1.2.2.1': 'Qualities required in striker and struck',
 AU+'.1.1.1.1.1.2.2.2': 'Qualities required in the medium',
 AU+'.1.1.1.1.2': 'The second generation of sound: echo',
 AU+'.1.1.1.1.2.1': 'Generation of echo',
 AU+'.1.1.1.1.2.2': 'Diversity in the generation of echo',
 AU+'.1.1.1.2': 'The change in hearing from sound',
 AU+'.1.1.1.2.2': 'The change in the organ of hearing',
 AU+'.1.1.1.2.2.1': 'Air as proper to the organ of hearing',
 AU+'.1.1.1.2.2.2': 'The kind of air proper to the organ of hearing',
 AU+'.1.1.1.2.2.3': 'Two impediments to hearing from the organ',
 AU+'.1.1.2': 'The doubt whether the striker or the struck sounds',
 AU+'.1.2': 'Differences of sounds',
 AU+'.1.2.1': 'Perception of the differences of sounds',
 AU+'.1.2.2': 'Names of the differences of sounds',
 AU+'.1.2.2.1': 'Source of the names of sounds: likeness to tangibles',
 AU+'.1.2.2.2': 'Meaning of the names sharp and heavy',
 AU+'.1.2.2.3': 'Sharp and heavy compared with swift and slow',
 AU+'.1.2.2.4': 'Likeness of sharp and heavy sounds to sharp and blunt tangibles',
 AU+'.2': 'Voice',
 AU+'.2.1': 'Prerequisites to the definition of voice',
 AU+'.2.1.1': 'Things having voice',
 AU+'.2.1.1.1': 'Voice as belonging only to living things',
 AU+'.2.1.1.2': 'The animals having voice',
 AU+'.2.1.2': 'The organ of voice',
 AU+'.2.1.2.1': 'One organ for voice and breathing',
 AU+'.2.1.2.2': 'The twofold use of breathing',
 AU+'.2.1.2.3': 'The organ of breathing',
 AU+'.2.2': 'Definition of voice',
 AU+'.2.2.1': 'Statement of the definition of voice',
 AU+'.2.2.2': 'Clarification of the definition of voice',
 AU+'.2.2.2.1': 'Voice as a stroke from the soul',
 AU+'.2.2.2.2': 'Voice as a stroke of breathed air: two signs',
 OD: 'The proper sensible of smell: odor',
 OD+'.1': 'Odor as such: the odorable and the inodorous',
 OD+'.1.1': 'The odorable in itself',
 OD+'.1.1.1': 'Difficulty of determining odor',
 OD+'.1.1.2': 'Knowledge of odors through flavors',
 OD+'.1.1.2.1': 'Differences of odors known by comparison with flavors',
 OD+'.1.1.2.2': 'Kinds of odor corresponding to kinds of flavor',
 OD+'.1.2': 'The inodorous as perceived by smell',
 OD+'.2': 'Odor as changing the sense of smell',
 OD+'.2.1': 'The medium of smell',
 OD+'.2.1.1': 'Air and water as the medium of smell',
 OD+'.2.1.2': 'The doubt whether animals that do not breathe smell',
 OD+'.2.1.2.1': 'Argument on one side: a sense other than smell',
 OD+'.2.1.2.2': 'Two arguments on the other side: the same sense of smell',
 OD+'.2.1.2.3': 'Solution to the doubt whether animals that do not breathe smell',
 OD+'.2.2': 'The organ of smell',
 TA: 'The proper sensible of taste: the tasteable',
 TA+'.1': 'The tasteable in general',
 TA+'.1.1': 'The tasteable and the medium',
 TA+'.1.1.1': 'No extraneous medium for the tasteable',
 TA+'.1.1.2': 'Exclusion of an objection from tasting in water',
 TA+'.1.1.3': 'Moisture as required for tasting',
 TA+'.1.2': 'The object of taste: the tasteable and the untasteable',
 TA+'.1.3': 'The organ of taste',
 TA+'.1.3.1': 'The organ of taste as potentially moist',
 TA+'.1.3.2': 'Sign of the organ of taste: the tongue neither dry nor too moist',
 TA+'.2': 'The species of flavor',
 TO: 'The proper sensible of touch: the tangible',
 TO+'.1': 'Doubts about the sense of touch',
 TO+'.1.1': 'Statement of the doubts about touch',
 TO+'.1.2': 'Solution to the doubts about touch',
 TO+'.1.2.1': 'Solution to the first doubt: touch as one sense or many',
 TO+'.1.2.1.1': 'Touch as many senses',
 TO+'.1.2.1.2': 'An apparent solution: many contrarieties in one sense',
 TO+'.1.2.1.3': 'Refutation of the apparent solution',
 TO+'.1.2.2': 'Solution to the second doubt: the organ of touch',
 TO+'.1.2.2.1': 'Flesh as not the organ of touch but a connatural medium',
 TO+'.1.2.2.2': 'Flesh as a connatural medium, bearing on the first doubt',
 TO+'.1.2.2.3': 'The doubt whether touch needs an extraneous medium',
 TO+'.1.2.2.3.1': 'Touch as not without an extraneous medium',
 TO+'.1.2.2.3.2': 'Difference of touch and taste from the other senses',
 TO+'.1.2.2.3.2.1': 'Exclusion of a supposed difference: contact',
 TO+'.1.2.2.3.2.2': 'The true difference: moved together with the medium',
 TO+'.2': 'The truth about the sense of touch',
 TO+'.2.1': 'The medium of touch: flesh and tongue',
 TO+'.2.2': 'The organ of touch: a mean among tangible qualities',
 TO+'.2.3': 'The object of touch: the tangible and the intangible',
 SE: 'Sense universally considered',
 SE+'.1': 'Sense and the sense organ',
 SE+'.1.1': 'Sense as receptive of sensible forms without matter',
 SE+'.1.2': 'The sense organ',
 SE+'.2': 'Solution to two questions from the definition of sense: excessive sensibles and plants',
 SE+'.3': 'Doubts on being acted upon by sensibles',
 SE+'.3.1': 'The doubt whether what cannot sense is acted upon by sensibles',
 SE+'.3.2': 'Two arguments that only what can sense is acted upon by sensibles',
 SE+'.3.3': 'Tangibles and flavors as acting on bodies without sense',
 SE+'.3.4': 'Other sensibles as acting on some inanimate things',
 SE+'.3.5': 'Solution to the argument: smelling as more than being acted upon',
}

# Parts the draft had moved to the arguments file that are real parts ("dividitur in partes duas",
# "Circa primum duo facit ... ibi"): restored under their old ids, before the given sibling.
RESTORE = {
    D+'.1.2': [D+'.1.1'],
    AU+'.2.2': [AU+'.2.1', AU+'.2.1.1', AU+'.2.1.1.1', AU+'.2.1.1.2',
                AU+'.2.1.2', AU+'.2.1.2.1', AU+'.2.1.2.2', AU+'.2.1.2.3'],
}

def arg(src, **over):
    n = {k: src[k] for k in KEEP if k in src}
    n.update(over)
    return n

def new(said, la, frm, greek, ibi=None, first=None):
    return {'la': la, 'said': said, 'first': first or said, 'ibi': ibi, 'from': frm, 'greek': greek}

B = {p['n']: p for p in load('book2.json')}
draft_by = {n['id']: n for n in draft}

# Listed arguments, by parent: each a dict of checked fields (old node or new). Headings come from WORD.
ARGS = {
    # n.214 "Circa primum innuit tres divisiones: quarum prima ... Secunda divisio ... Tertia divisio"
    D+'.1.1': ['division', argfile[D+'.1.1.1'], argfile[D+'.1.1.2'], argfile[D+'.1.1.3']],
    # n.217 "Et innuit tres divisiones. Quarum prima ... Secunda divisio ... Tertia divisio"
    D+'.1.2': ['division', argfile[D+'.1.2.1'], draft_by[D+'.1.2.2'], draft_by[D+'.1.2.3']],
    # n.276-277 "inducit quasdam conclusiones ex praemissis: quarum prima ... Secundam conclusionem"
    P+'.2.2.2': ['conclusion', argfile[P+'.2.2.2.1'], draft_by[P+'.2.2.2.2']],
    # n.289-290 "probat duplici ratione. Quarum prima ... Secundam rationem ... ponit ibi adhuc autem"
    Q+'.1.1.2': ['argument',
        new(289, 'Quarum prima est, quod omnia animalia habent ad minus unum sensum, scilicet tactum',
            '414b3', 'τὰ δὲ ζῷα πάντ’ ἔχουσι μίαν γε τῶν αἰσθήσεων'),
        new(290, 'Secundam rationem ad idem ostendendum ponit ibi adhuc autem',
            '414b6', 'ἔτι δὲ τῆς τροφῆς αἴσθησιν ἔχουσιν', ibi='adhuc autem')],
    # n.319-320 "hoc duplici ratione: quarum prima ... Secundam rationem ponit ibi amplius autem"
    V+'.1.2.2.1.2.1': ['argument', argfile[V+'.1.2.2.1.2.1.1'], argfile[V+'.1.2.2.1.2.1.2']],
    # n.455, 458 "Ponit autem duo impedimenta ... Secundum autem impedimentum auditus, ponit ibi sed signum"
    AU+'.1.1.1.2.2.3': ['impediment',
        dict(draft_by[AU+'.1.1.1.2.2.3.1'], la='Primum ergo impedimentum est ex hoc quod ipse aer corrumpitur'),
        draft_by[AU+'.1.1.1.2.2.3.2']],
    # n.478 "signum huius est duplex. Unum ... Aliud signum"
    AU+'.2.2.2.2': ['sign',
        new(478, 'Unum, quia animal non potest formare vocem', '421a1', 'σημεῖον'),
        new(478, 'Aliud signum est, quod pisces non habent vocem', '421a3', 'φανερὸν δὲ')],
    # n.497-498 "obiicit in contrarium duabus rationibus. Prima ratio ... Alia ratio"
    OD+'.2.1.2.2': ['argument',
        new(497, 'Prima ratio est, quia sensus distinguuntur secundum sensibilia',
            '421b21', 'ἀλλ’ ἀδύνατον, εἴπερ τῆς ὀσμῆς'),
        new(498, 'Alia ratio est, quia eiusdem sensus eadem sunt corruptiva',
            '421b23', 'ἔτι δὲ καὶ φθειρόμενα φαίνεται')],
    # n.559-560 "inducit duas rationes ... quarum prima ... Secundam rationem ponit cum dicit simul autem"
    SE+'.3.2': ['argument', argfile[SE+'.3.2.1'], argfile[SE+'.3.2.2']],
}
ORD = ['First', 'Second', 'Third', 'Fourth', 'Fifth', 'Sixth']
DROP = {a['id'] for _, *items in ARGS.values() for a in items if 'id' in a}   # draft nodes now listed as arguments

BROAD = {'II', 'II.1', 'II.2', 'II.2.1', 'II.2.1.1', D, M, P, P+'.1', P+'.2', P+'.2.1', P+'.2.2',
         'II.2.2', Q, Q+'.1', Q+'.2', 'II.2.2.2', 'II.2.2.2.1', V, V+'.1', V+'.2',
         'II.2.2.2.1.2', S, S+'.1', S+'.2', S+'.2.1', S+'.2.1.1', K, VI, AU, AU+'.1', AU+'.2',
         OD, OD+'.1', OD+'.2', TA, TO, SE}

out, depth = [], {'T': 1}
def emit(src, nid=None, en=None, is_arg=False):
    m = {k: src.get(k) for k in KEEP}
    m['id'] = nid or src['id']
    if is_arg:
        m['parent'] = src['parent_']
    m['book'] = 2
    m['lectio'] = B[m['first']]['lectio']
    m['en'] = en or EN[m['id']]
    m['depth'] = depth[m['parent']] + 1
    depth[m['id']] = m['depth']
    m['broad'] = m['id'] in BROAD
    if is_arg:
        m['arg'] = True
    out.append(m)
    if m['id'] in ARGS:
        word, *items = ARGS[m['id']]
        for i, a in enumerate(items):
            emit(dict(a, parent_=m['id']), f"{m['id']}.a{i+1}", f'{ORD[i]} {word}', True)

for n in draft:
    if n['id'] in DROP:
        continue
    for r in RESTORE.get(n['id'], []):
        emit(argfile[r])
    emit(n)

ids = [n['id'] for n in out]
assert len(ids) == len(set(ids))
assert set(EN) == {n['id'] for n in out if not n.get('arg')}, set(EN) ^ {n['id'] for n in out if not n.get('arg')}
byid = {n['id']: n for n in out}
for n in out:
    assert not n['broad'] or n['parent'] == 'T' or byid[n['parent']]['broad'], n['id']
    d = draft_by.get(n['id'])
    if d and not n.get('arg'):
        assert d['depth'] == n['depth'], (n['id'], d['depth'], n['depth'])
json.dump(out, open(os.path.join(here, 'out-2.json'), 'w'), ensure_ascii=False, indent=1)
print(len(out), 'nodes;', sum(n['broad'] for n in out), 'broad;',
      sum(1 for n in out if n.get('arg')), 'arguments')
