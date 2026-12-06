"""Draft division of Aquinas on the Peri hermeneias (Int). python3 -I out/Int.py -> out/Int.json"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARAS = json.load(open(HERE.parent / 'in/Int.json', encoding='utf-8'))
LECT = {p['k']: p['lectio'] for p in PARAS}


def n(en, said, la, first=None, ibi=None, b=False, kids=(), unsure=None):
    return dict(en=en, said=said, la=la, first=first or said, ibi=ibi, broad=b, kids=list(kids), unsure=unsure)


def a(en, said, la, first=None, ibi=None):
    d = n(en, said, la, first, ibi)
    d['arg'] = True
    return d


def up(d):  # a part with a broad part inside it is broad
    d['broad'] = any([up(k) for k in d['kids']]) or d['broad']
    return d['broad']


def flatten(nodes, parent, out):
    if any(d['broad'] for d in nodes):  # no gaps: siblings of a broad part are broad
        for d in nodes:
            d['broad'] = d['broad'] or not d.get('arg')
    i = j = 0
    for d in nodes:
        if 'id' in d:
            nid = d['id']
        elif d.get('arg'):
            j += 1
            nid = f'{parent}.a{j}' if parent != 'W' else f'a{j}'
        else:
            i += 1
            nid = f'{parent}.{i}' if parent != 'W' else str(i)
        row = dict(id=d.get('id', nid), parent=parent, en=d['en'], la=d['la'], said=d['said'], first=d['first'],
                   ibi=d['ibi'], lectio=LECT[d['first']], broad=d['broad'])
        if d.get('arg'):
            row['arg'] = True
        if d['unsure']:
            row['unsure'] = d['unsure']
        out.append(row)
        flatten(d['kids'], row['id'], out)
    return out


pro = n('Prooemium', 'pr.0', 'Dilecto sibi praeposito Lovaniensi frater Thomas de Aquino salutem', b=True)
pro['id'] = 'pr'

preface = n('Preface: noun, verb, negation, affirmation, enunciation, and speech as the matters of this book', '1.1.1',
            'Praemittit autem huic operi philosophus prooemium, in quo sigillatim exponit ea, quae in hoc libro sunt tractanda',
            b=True)

signification = n('Signification of vocal sounds', '1.2.1', 'ideo praemittit tractatum de significatione vocum', b=True, kids=[
    n('What kind of signification vocal sounds have', '1.2.1', 'primo, determinat qualis sit significatio vocum', b=True, kids=[
        n('Order of signification: writing, vocal sounds, and passions of the soul', '1.2.1',
          'primo quidem, praemittit ordinem significationis vocum', '1.2.2', kids=[
            n('Signification of vocal sounds: signs of the passions of the soul', '1.2.3',
              'quarum primo significationem exponens, dicit'),
            n('Signification of writing: signs of vocal sounds', '1.2.7',
              'Secundo, cum dicit: et ea quae scribuntur et cetera, agit de significatione Scripturae',
              ibi='et ea quae scribuntur'),
        ]),
        n('Signification by nature or by imposition', '1.2.1',
          'secundo, ostendit qualis sit vocum significatio, utrum sit ex natura vel ex impositione', '1.2.8',
          ibi='et quemadmodum nec litterae', kids=[
            n('Sign that neither vocal sounds nor letters signify by nature', '1.2.8',
              'Primo enim, ponit quoddam signum, quo manifestatur quod nec voces nec litterae naturaliter significant'),
            n('Passions of the soul as natural, being the same for all', '1.2.9',
              'ostendit passiones animae naturaliter esse, sicut et res, per hoc quod eaedem sunt apud omnes',
              ibi='quorum autem'),
            n('Fuller consideration of the passions of the soul left to the De anima', '1.2.12',
              'excusat se a diligentiori harum consideratione', ibi='de his itaque'),
        ]),
    ]),
    n('Difference between the signification of complex and incomplex vocal sounds', '1.2.1',
      'secundo, ostendit differentiam significationum vocum complexarum et incomplexarum', '1.3.1',
      ibi='est autem quemadmodum', b=True, kids=[
        n('Statement of the difference: sounds signifying the true or false, and sounds not', '1.3.1',
          'primo, praemittit differentiam', '1.3.2'),
        n('Manifestation of the difference', '1.3.1', 'secundo, manifestat eam', '1.3.3', ibi='circa compositionem enim', kids=[
            n('The difference as to the intellect: truth and falsity in composition and division', '1.3.3',
              'Et primo, quantum ad id quod dixerat de intellectu'),
            n('The difference as to vocal sounds: nouns and verbs like the intellect without composition', '1.3.3',
              'secundo, quantum ad id quod dixerat de assimilatione vocum ad intellectum', '1.3.11',
              ibi='nomina igitur ipsa et verba', kids=[
                n('Nouns and verbs as signifying neither true nor false', '1.3.11', 'Et primo, manifestat propositum'),
                n('Sign from the composite noun goat-stag', '1.3.11', 'secundo, probat per signum', '1.3.13',
                  ibi='huius autem signum'),
            ]),
        ]),
    ]),
])

noun = n('The noun', '1.4.1', 'primo, determinat de nomine, quod significat rei substantiam', b=True, kids=[
    n('Definition of the noun', '1.4.1', 'primo, definit nomen', '1.4.2', kids=[
        a('First, the genus', '1.4.3', 'Primo, ponitur vox per modum generis'),
        a('Second, the first difference', '1.4.3', 'Additur autem prima differentia, scilicet significativa'),
        a('Third, the second difference', '1.4.6', 'Tertio, ponit secundam differentiam'),
        a('Fourth, the third difference', '1.4.7', 'Quarto, ponit tertiam differentiam'),
        a('Fifth, the fourth difference', '1.4.8', 'Quinto, ponit quartam differentiam'),
    ]),
    n('Exposition of the definition of the noun', '1.4.1', 'secundo, definitionem exponit', '1.4.9',
      ibi='in nomine enim quod est equiferus', kids=[
        n('Exposition as to the last particle: no part signifying separately', '1.4.9',
          'Et primo, quantum ad ultimam particulam', kids=[
            n('The last particle shown in composite nouns', '1.4.9', 'primo, manifestat propositum per nomina composita'),
            n('Difference between simple and composite nouns as to their parts', '1.4.9',
              'secundo, ostendit circa hoc differentiam inter nomina simplicia et composita', '1.4.10',
              ibi='at vero non quemadmodum'),
        ]),
        n('Exposition as to the third particle: signifying by convention', '1.4.9', 'secundo, quantum ad tertiam', '1.4.11',
          ibi='secundum vero placitum'),
    ]),
    n('Exclusion of what lacks the full notion of a noun', '1.4.1',
      'tertio, excludit quaedam, quae perfecte rationem nominis non habent', '1.4.13', ibi='non homo vero non est nomen', kids=[
        n('Exclusion of the infinite noun', '1.4.13', 'Et primo, nomen infinitum'),
        n('Exclusion of the cases of the noun', '1.4.13', 'secundo, casus nominum', '1.4.14', ibi='Catonis autem vel Catoni'),
    ]),
])

verb = n('The verb', '1.4.1', 'secundo, determinat de verbo, quod significat actionem vel passionem procedentem a re', '1.5.1',
         ibi='verbum autem est quod consignificat tempus', b=True, kids=[
    n('Definition of the verb', '1.5.1', 'primo, definit verbum', '1.5.2', kids=[
        n('Statement of the definition of the verb', '1.5.1', 'primo, ponit definitionem verbi', '1.5.2', kids=[
            a('First particle', '1.5.2', 'Ponit autem tres particulas in definitione verbi: quarum prima distinguit verbum a nomine'),
            a('Second particle', '1.5.2', 'Secunda vero particula est'),
            a('Third particle', '1.5.4', 'Tertia vero particula est'),
        ]),
        n('Exposition of the definition of the verb', '1.5.1', 'secundo exponit eam', '1.5.7',
          ibi='dico autem quoniam consignificat', kids=[
            n('Exposition as to signifying with time', '1.5.7', 'Et primo, quantum ad hoc quod dixerat quod consignificat tempus'),
            n('Exposition as to being a sign of what is predicated of another', '1.5.7',
              'secundo, quantum ad hoc quod dixerat quod est nota eorum quae de altero praedicantur', '1.5.8',
              ibi='et semper est'),
        ]),
    ]),
    n('Exclusion of certain things from the notion of the verb', '1.5.1', 'secundo, excludit quaedam a ratione verbi', '1.5.10',
      ibi='non currit autem, et non laborat', kids=[
        n('Exclusion of the infinite verb', '1.5.10', 'Et primo, verbum infinitum'),
        n('Exclusion of verbs of past and future time', '1.5.10', 'secundo, verba praeteriti temporis vel futuri', '1.5.12',
          ibi='similiter autem curret vel currebat'),
    ]),
    n('Agreement of the verb with the noun', '1.5.1', 'tertio, ostendit convenientiam verbi ad nomen', '1.5.15',
      ibi='ipsa quidem secundum se dicta verba', kids=[
        n('Statement that verbs said by themselves are nouns', '1.5.15', 'primo, proponit quod intendit'),
        n('Proof that verbs said by themselves are nouns', '1.5.15', 'secundo, manifestat propositum', '1.5.16',
          ibi='et significant aliquid', kids=[
            n('Proof from verbs signifying something, as nouns do', '1.5.16',
              'Et primo, per hoc quod verba significant aliquid, sicut et nomina'),
            n('Proof from verbs not signifying the true or false, as nouns do not', '1.5.16',
              'secundo, per hoc quod non significant verum vel falsum, sicut nec nomina', '1.5.18',
              ibi='sed si est, aut non est'),
        ]),
    ]),
])

speech = n('Formal principle of the enunciation: speech', '1.4.1',
           'secundo, determinat principium formale, scilicet orationem, quae est enunciationis genus', '1.6.1',
           ibi='oratio autem est vox significativa', b=True, kids=[
    n('Definition of speech', '1.6.1', 'primo enim, proponit definitionem orationis', '1.6.2', kids=[
        a('First, what speech shares with noun and verb', '1.6.2', 'primo ponit illud in quo oratio convenit cum nomine et verbo'),
        a('Second, what distinguishes speech from them', '1.6.3', 'Secundo autem ponit id, in quo oratio differt a nomine et verbo'),
    ]),
    n('Exposition of the definition of speech', '1.6.1', 'secundo, exponit eam', '1.6.5', ibi='dico autem ut homo', kids=[
        n('The true sense of the definition of speech', '1.6.5', 'Et primo, manifestat verum esse quod dicitur'),
        n('Exclusion of a false understanding of the definition of speech', '1.6.5', 'secundo, excludit falsum intellectum',
          '1.6.6', ibi='sed non una hominis syllaba'),
    ]),
    n('Exclusion of the error that speech signifies by nature', '1.6.1', 'tertio, excludit errorem', '1.6.7',
      ibi='est autem oratio omnis'),
])

principles = n('Principles of the enunciation', '1.4.1', 'ideo primo, determinat de principiis enunciationis', b=True, kids=[
    n('Material principles of the enunciation: noun and verb', '1.4.1',
      'primo enim, determinat principia quasi materialia enunciationis, scilicet partes integrales ipsius', b=True,
      kids=[noun, verb]),
    speech,
])

definition = n('Definition of the enunciation', '1.7.1', 'In prima, definit enunciationem', b=True, kids=[
    n('Statement of the definition of the enunciation', '1.7.1', 'primo, ponit definitionem enunciationis', '1.7.2'),
    n('Difference of the enunciation from the other species of speech', '1.7.1',
      'secundo, ostendit quod per hanc definitionem differt enunciatio ab aliis speciebus orationis', '1.7.4',
      ibi='non autem in omnibus'),
    n('The enunciation alone as the matter of this treatise', '1.7.1',
      'tertio, ostendit quod de sola enunciatione est tractandum', '1.7.6', ibi='et caeterae quidem relinquantur'),
])

division = n('Division of the enunciation', '1.7.1', 'in secunda, dividit eam', '1.8.1', ibi='est autem una prima oratio', b=True, kids=[
    n('Statement of the division of the enunciation', '1.8.1', 'in prima, ponit divisionem enunciationis', '1.8.2', kids=[
        a('First division', '1.8.2', 'Quarum una est quod enunciationum quaedam est una simplex, quaedam est coniunctione una'),
        a('Second division', '1.8.3', 'Alia vero subdivisio enunciationis est'),
    ]),
    n('Manifestation of the division of the enunciation', '1.8.1', 'in secunda, manifestat eam', '1.8.7',
      ibi='necesse est autem', kids=[
        n('Manifestation of the first division: one _simpliciter_ or one by conjunction', '1.8.7',
          'Et primo, manifestat primam, scilicet quod enunciatio vel est una simpliciter vel coniunctione una', kids=[
            n('What is needed to manifest the first division', '1.8.7',
              'primo, praemittit quaedam, quae sunt necessaria ad propositum manifestandum', '1.8.8', kids=[
                n('Every enunciative speech as having a verb or a case of a verb', '1.8.8',
                  'primo, dicit quod omnem orationem enunciativam oportet constare ex verbo'),
                n('The definition as one and not many', '1.8.10',
                  'Secundo; ibi: quare autem et cetera, ostendit aliud quod est necessarium ad manifestationem propositi',
                  ibi='quare autem'),
            ]),
            n('The first division itself manifested', '1.8.7', 'secundo, manifestat propositum', '1.8.12',
              ibi='est autem una oratio', kids=[
                n('The one enunciation as the common term divided', '1.8.12',
                  'Et primo, manifestat ipsum commune quod dividitur, quod est enunciatio una', kids=[
                    n('Division of the one enunciation, and the modes of plurality', '1.8.12',
                      'primo, manifestat ipsam divisionem', '1.8.13', kids=[
                        a('First mode of plurality', '1.8.16', 'Primus est, quod plures dicuntur enunciationes quae plura significant'),
                        a('Second mode of plurality', '1.8.16', 'Secundus modus pluralitatis est'),
                    ]),
                    n('Noun and verb excluded from both members of the division', '1.8.12',
                      'secundo, concludit quod ab utroque membro divisionis nomen et verbum excluduntur', '1.8.17',
                      ibi='nomen ergo et verbum'),
                ]),
                n('The members of the division according to their proper notions', '1.8.12',
                  'secundo, manifestat partes divisionis secundum proprias rationes', '1.8.18', ibi='harum autem haec simplex'),
            ]),
        ]),
        n('Manifestation of the second division: affirmation and negation', '1.8.7',
          'secundo, manifestat secundam, scilicet quod enunciatio simpliciter una vel est affirmativa vel negativa', '1.8.19',
          ibi='est autem simplex enunciatio'),
    ]),
])

absolute_opp = n('Opposition of affirmation and negation absolutely', '1.9.1',
                 'in prima, determinat de oppositione affirmationis et negationis absolute', b=True, kids=[
    n('A negation opposed to every affirmation, and an affirmation to every negation', '1.9.1',
      'primo, ostendit quod omni affirmationi est negatio opposita et e converso', '1.9.2', kids=[
        a('First, the false negation', '1.9.3', 'inter quas negativam praemittit affirmativae'),
        a('Second, the false affirmation', '1.9.3', 'Secundo autem, ponit affirmativam falsam'),
        a('Third, the true affirmation', '1.9.3', 'Tertio autem, ponit affirmativam veram'),
        a('Fourth, the true negation', '1.9.3', 'Quarto autem, ponit negativam veram'),
    ]),
    n('Contradiction: the opposition of affirmation and negation absolutely', '1.9.1',
      'secundo, manifestat oppositionem affirmationis et negationis absolute', '1.9.7', ibi='et sit hoc contradictio', kids=[
        n('Contradiction made known by its name', '1.9.7', 'Et primo, manifestat eam per nomen'),
        n('Definition of contradiction', '1.9.7', 'secundo, per definitionem', '1.9.8', ibi='dico autem'),
    ]),
])

by_subject = n('Opposition of enunciations as varied by the subject', '1.9.1',
               'in secunda, ostendit quomodo huiusmodi oppositio diversificatur ex parte subiecti', '1.10.1',
               ibi='quoniam autem sunt', b=True, kids=[
    n('Division of enunciations by their subject, universal or singular', '1.10.1',
      'primo, praemittit quamdam divisionem enunciationum necessariam ad praedictam differentiam oppositionum assignandam',
      '1.10.2', b=True, kids=[
        n('Division of the subject of enunciations', '1.10.1', 'primo, dividit subiectum enunciationum', '1.10.2'),
        n('Conclusion of the division of enunciations', '1.10.1', 'secundo, concludit divisionem enunciationum', '1.10.8',
          ibi='necesse est enunciare'),
    ]),
    n('Diverse oppositions of enunciations according to diversity of subject', '1.10.1', 'secundo, manifestat propositum',
      '1.10.11', ibi='si ergo universaliter', b=True, kids=[
        n('Modes of opposition among enunciations', '1.10.11',
          'primo, distinguit diversos modos oppositionum in ipsis enunciationibus', '1.10.12', kids=[
            n('Opposition according to the difference of universal and indefinite enunciations', '1.10.17',
              'Et primo, secundum differentiam universalium ad indefinitas', '1.10.18', kids=[
                n('Opposition of universal enunciations to one another: contraries', '1.10.17',
                  'primo, agit de oppositione propositionum universalium adinvicem', '1.10.18'),
                n('Opposition of indefinite enunciations', '1.10.17', 'secundo, de oppositione indefinitarum', '1.10.19',
                  ibi='quando autem in universalibus', kids=[
                    n('Statement that indefinite enunciations are not contraries', '1.10.19', 'Et primo, proponit quod intendit'),
                    n('Indefinite enunciations shown by examples', '1.10.19', 'secundo, manifestat propositum per exempla',
                      ibi='dico autem non universaliter'),
                    n('Reason for the examples of indefinite enunciations', '1.10.19',
                      'tertio, assignat rationem manifestationis', ibi='cum enim universale sit homo'),
                ]),
                n('Removal of a doubt: the universal not predicated universally', '1.10.17', 'tertio, excludit dubitationem',
                  '1.10.23', ibi='in eo vero quod'),
            ]),
            n('Opposition according to the difference of universal and particular enunciations', '1.10.17',
              'secundo, secundum differentiam universalium ad particulares', '1.11.1', ibi='opponi autem affirmationem', kids=[
                n('Opposition of universal to particular: contradictories', '1.11.1',
                  'una quidem universalis ad particularem, et hanc primo tangit', '1.11.2'),
                n('Opposition of universal to universal: contraries', '1.11.1',
                  'alia vero universalis ad universalem, et hanc tangit secundo', '1.11.5', ibi='contrariae vero'),
            ]),
        ]),
        n('Opposed enunciations as related to the true and false', '1.10.11',
          'secundo, ostendit quomodo diversae oppositiones diversimode se habent ad verum et falsum', '1.11.6',
          ibi='quocirca, has quidem impossibile est', kids=[
            n('The true and false in contraries', '1.11.6', 'Et primo, quantum ad contrarias'),
            n('The true and false in contradictories', '1.11.6', 'secundo, quantum ad contradictorias', '1.11.7',
              ibi='quaecumque igitur contradictiones'),
            n('The true and false in what seem contradictories and are not: indefinites', '1.11.6',
              'tertio, quantum ad ea quae videntur contradictoria, et non sunt', '1.11.8', ibi='quaecumque autem in universalibus', kids=[
                n('Statement that indefinite affirmation and negation are not contradictories', '1.11.8',
                  'primo proponit quod intendit'),
                n('Proof that indefinite affirmation and negation are not contradictories', '1.11.8',
                  'secundo, probat propositum', '1.11.10', ibi='si enim turpis non probus'),
                n('Removal of a doubt: the indefinite negation as seeming universal', '1.11.8',
                  'tertio, excludit id quod facere posset dubitationem', '1.11.11', ibi='videbitur autem subito inconveniens'),
            ]),
        ]),
    ]),
])

one_to_one = n('One negation opposed to one affirmation', '1.9.1', 'secundo, ostendit quod tantum una opponitur uni', '1.12.1',
               ibi='manifestum est', b=True, kids=[
    n('Proof that one negation is opposed to one affirmation', '1.12.1',
      'primo, ostendit quod uni affirmationi una negatio opponitur', '1.12.2', kids=[
        n('Statement that one negation is opposed to one affirmation', '1.12.1', 'primo, proponit quod intendit', '1.12.2'),
        n('Manifestation that one negation is opposed to one affirmation', '1.12.1', 'secundo, manifestat propositum', '1.12.3',
          ibi='hoc enim idem', kids=[
            n('Manifestation by reason', '1.12.3', 'et primo, per rationem'),
            n('Manifestation by examples', '1.12.3', 'secundo, per exempla', '1.12.4', ibi='dico autem, ut est Socrates albus', kids=[
                a('First example', '1.12.4', 'Et primo, in singularibus'),
                a('Second example', '1.12.4', 'Secundo, manifestat idem quando subiectum affirmationis est universale universaliter sumptum'),
                a('Third example', '1.12.4', 'Tertio, ponit exemplum'),
                a('Fourth example', '1.12.4', 'Quarto, ponit exemplum'),
            ]),
        ]),
        n('Summary: one negation to one affirmation, contraries and contradictories', '1.12.1', 'tertio, epilogat quae dicta sunt',
          '1.12.6', ibi='manifestum est ergo'),
    ]),
    n('What one affirmation or negation is', '1.12.1', 'secundo, ostendit quae sit una affirmatio vel negatio', '1.12.7',
      ibi='una autem affirmatio', kids=[
        n('Unity of the enunciation not hindered by the multitude under one universal', '1.12.7',
          'primo, ostendit quod unitas enunciationis non impeditur per multitudinem, quae continetur sub universali'),
        n('Unity of the enunciation hindered by a multitude under one name only', '1.12.7',
          'secundo, ostendit quod impeditur unitas enunciationis per multitudinem, quae continetur sub sola nominis unitate',
          '1.12.8', ibi='si vero duobus', kids=[
            n('Statement that one name alone does not make one enunciation', '1.12.8', 'primo, proponit quod intendit'),
            n('Example of one name imposed on man and horse', '1.12.8', 'secundo, exemplificat', '1.12.9', ibi='ut si quis ponat'),
            n('Proof that one name alone does not make one enunciation', '1.12.8', 'tertio, probat', '1.12.9',
              ibi='nihil enim differt'),
            n('Corollary: neither opposite need be true with an equivocal subject', '1.12.8', 'quarto, infert corollarium ex dictis',
              '1.12.10', ibi='quare nec in his'),
        ]),
    ]),
])

future = n('Doubt about opposed enunciations on singular future contingents, and its solution', '1.9.1',
           'secundo, movet quamdam dubitationem circa praedeterminata et solvit', '1.13.1',
           ibi='in his ergo quae sunt et quae facta sunt', b=True, kids=[
    n('Statement of the dissimilarity in singular future contingents', '1.13.1', 'primo, proponit dissimilitudinem', '1.13.2', b=True),
    n('Proof of the dissimilarity in singular future contingents', '1.13.1', 'secundo, probat eam', '1.13.7',
      ibi='nam si omnis affirmatio', b=True, kids=[
        n('Proof of the dissimilarity by leading to the impossible', '1.13.7', 'primo, probat propositum ducendo ad inconveniens',
          b=True, kids=[
            n('Truth not always determinately in one of the opposites', '1.13.7',
              'primo, ostendit quod in singularibus et futuris non semper potest determinate attribui veritas alteri oppositorum', kids=[
                a('First argument', '1.13.7', 'Circa primum ponit duas rationes, in quarum prima ponit quamdam consequentiam'),
                a('Second argument', '1.13.10', 'ponit secundam rationem ad ostendendum praedictam dissimilitudinem'),
            ]),
            n('Truth not lacking to both of the opposites', '1.13.7',
              'secundo, ostendit quod non potest esse quod utraque veritate careat', '1.13.12', ibi='at vero neque quoniam', kids=[
                n('Statement that truth is not lacking to both of the opposites', '1.13.12', 'primo, proponit quod intendit'),
                n('Proof that truth is not lacking to both of the opposites', '1.13.12', 'probat propositum duabus rationibus',
                  ibi='primum enim cum sit', kids=[
                    a('First argument', '1.13.12', 'Quarum prima talis est'),
                    a('Second argument', '1.13.12', 'Secundam rationem ponit', ibi='ad haec si verum est'),
                ]),
            ]),
        ]),
        n('The consequences shown impossible, and the truth concluded', '1.13.7',
          'secundo, ostendit illa esse impossibilia quae sequuntur', '1.14.1', ibi='quare ergo contingunt inconvenientia', b=True, kids=[
            n('Impossibility of the consequences', '1.14.1', 'primo, ostendit impossibilia ea quae sequebantur', b=True, kids=[
                n('The absurd consequences: nothing contingent, all by necessity', '1.14.2', 'primo, ponit inconvenientia quae sequuntur'),
                n('The absurd consequences shown to follow from the position', '1.14.2',
                  'secundo, ostendit haec inconvenientia ex praedicta positione sequi', '1.14.3', ibi='nihil enim prohibet', kids=[
                    n('The absurd consequences following on a possible supposition', '1.14.3',
                      'primo, ostendit praedicta inconvenientia sequi, quodam possibili posito'),
                    n('The absurd consequences following without that supposition', '1.14.3',
                      'secundo, ostendit quod eadem inconvenientia sequantur etiam si illud non ponatur', '1.14.4',
                      ibi='at nec hoc differt'),
                ]),
                n('The absurd consequences shown impossible', '1.14.2', 'tertio, ostendit esse impossibilia inconvenientia memorata',
                  '1.14.5', ibi='quod si haec possibilia non sunt', kids=[
                    n('Impossibility shown by reason', '1.14.5', 'et primo, per rationem', kids=[
                        n('Impossibility shown in human affairs: man as deliberating principle of future things', '1.14.5',
                          'primo, ostendit propositum in rebus humanis'),
                        n('Impossibility shown in other things', '1.14.5', 'secundo, etiam in aliis rebus', '1.14.6',
                          ibi='et quoniam est omnino'),
                    ]),
                    n('Impossibility shown by sensible examples', '1.14.5', 'secundo, per exempla sensibilia', '1.14.7',
                      ibi='et multa nobis manifesta'),
                ]),
            ]),
            n('Conclusion of the truth about singular future contingents', '1.14.1',
              'secundo, concludit quomodo circa haec se veritas habeat', '1.15.1', ibi='igitur esse quod est', b=True, kids=[
                n('The truth in things', '1.15.1', 'primo ostendit qualiter se habeat veritas circa res', '1.15.2', kids=[
                    n('Truth and necessity in things absolutely considered', '1.15.1',
                      'primo, ostendit qualiter se habeant veritas et necessitas circa res absolute consideratas', '1.15.2'),
                    n('Truth and necessity in things compared to their opposites', '1.15.1',
                      'secundo, qualiter se habeant circa eas per comparationem ad sua opposita', '1.15.3',
                      ibi='et in contradictione eadem ratio est'),
                ]),
                n('The truth in enunciations', '1.15.1', 'secundo, qualiter se habeat veritas circa enunciationes', '1.15.4',
                  ibi='quare quoniam orationes verae sunt', kids=[
                    n('Truth in enunciations as conforming to things', '1.15.4',
                      'Et primo, ostendit quomodo uniformiter se habet in veritate orationum, sicut circa esse rerum et non esse'),
                    n('Final conclusion of the whole doubt', '1.15.4', 'secundo, finaliter concludit veritatem totius dubitationis',
                      '1.15.5', ibi='quare manifestum'),
                ]),
            ]),
        ]),
    ]),
])

opposition = n('Opposition of the parts of the enunciation: affirmation and negation', '1.7.1',
               'in tertia, agit de oppositione partium eius ad invicem', '1.9.1', ibi='quoniam autem est enunciare', b=True, kids=[
    n('How enunciations are opposed', '1.9.1', 'primo, ostendit qualiter enunciationes ad invicem opponantur', b=True, kids=[
        n('How one enunciation is opposed to another', '1.9.1', 'primo, ostendit qualiter una enunciatio opponatur alteri', b=True,
          kids=[absolute_opp, by_subject]),
        one_to_one,
    ]),
    future,
])

added = n('The enunciation as varied by something added', '1.7.1',
          'in secunda, de diversitate enunciationum, quae provenit secundum ea quae simplici enunciationi adduntur', '2.1.1',
          ibi='quoniam autem est de aliquo affirmatio', b=True, kids=[
    n('Additions to the terms in subject or predicate', '2.1.1',
      'in prima, ostendit quid accidat enunciationi ex hoc quod aliquid additur ad dictiones in subiecto vel praedicato positas',
      b=True, kids=[
        n('Addition of the negation that makes a term infinite', '2.1.1',
          'primo, ostendit quid accidat enunciationibus ex additione negationis infinitantis dictionem', b=True, kids=[
            n('Enunciations with a finite or infinite noun in the subject only', '2.1.1',
              'primo, determinat de enunciationibus simplicissimis, in quibus nomen finitum vel infinitum ponitur tantum ex parte subiecti',
              b=True, kids=[
                n('Grounds for distinguishing such enunciations', '2.1.1', 'primo, proponit rationes quasdam distinguendi tales enunciationes',
                  '2.1.2', kids=[
                    n('Grounds of distinction on the side of the nouns', '2.1.1',
                      'primo, ponit rationes distinguendi enunciationes ex parte nominum', '2.1.2', kids=[
                        n('The grounds of distinction proposed', '2.1.1', 'primo, proponit rationes distinguendi enunciationes', '2.1.2'),
                        n('The grounds of distinction explained: noun and infinite noun', '2.1.1', 'secundo, exponit quod dixerat',
                          '2.1.3', ibi='nomen autem dictum est'),
                        n('Conclusion: two modes of affirmation', '2.1.1', 'tertio, concludit intentum', '2.1.4',
                          ibi='erit omnis affirmatio'),
                    ]),
                    n('No like ground of distinction on the side of the verbs', '2.1.1',
                      'secundo, ostendit quod non potest esse eadem ratio distinguendi ex parte verborum', '2.1.5',
                      ibi='praeter verbum autem'),
                ]),
                n('Distinction and order of such enunciations', '2.1.1', 'secundo, ponit earum distinctionem et ordinem', '2.1.6',
                  ibi='quare prima est affirmatio'),
            ]),
            n('Enunciations with a finite or infinite noun in the predicate as well', '2.1.1',
              'secundo, determinat de enunciationibus, in quibus nomen finitum vel infinitum ponitur non solum ex parte subiecti, sed etiam ex parte praedicati',
              '2.2.1', ibi='quando autem est tertium adiacens', b=True, kids=[
                n('Distinction of enunciations with a finite or infinite predicate', '2.2.1', 'primo, distinguit huiusmodi enunciationes',
                  '2.2.2', kids=[
                    n('Enunciations predicating a noun with "is"', '2.2.1',
                      'primo, agit de enunciationibus in quibus nomen praedicatur cum hoc verbo, est', '2.2.2', kids=[
                        n('Enunciations with a finite subject not taken universally', '2.2.1',
                          'primo namque, agit de enunciationibus in quibus subiicitur nomen finitum non universaliter sumptum', '2.2.2', kids=[
                            n('The twofold opposition of such enunciations', '2.2.1',
                              'primo, proponit diversitatem oppositionis talium enunciationum', '2.2.2', kids=[
                                n('The twofold opposition proposed', '2.2.1', 'primo, proponit quod intendit', '2.2.2'),
                                n('"Is" predicated as third adjacent, explained', '2.2.1', 'secundo, exponit quoddam quod dixerat', '2.2.4',
                                  ibi='dico autem'),
                            ]),
                            n('Number and relation of such enunciations', '2.2.1', 'secundo, concludit earum numerum et ponit earum habitudinem',
                              '2.2.5', ibi='quare quatuor', kids=[
                                n('Their number: four', '2.2.5', 'Et primo, ponit conclusionem numeri'),
                                n('Their relation, as privations to affirmation and negation', '2.2.5', 'secundo, ponit earum habitudinem',
                                  ibi='quarum duae quidem'),
                                n('Reason for the number', '2.2.5', 'tertio, rationem numeri explicat', '2.2.13', ibi='dico autem quoniam est'),
                            ]),
                            n('Such enunciations illustrated by a figure', '2.2.1', 'tertio, exemplificat', '2.2.14', ibi='intelligimus vero'),
                        ]),
                    ]),
                ]),
            ]),
        ]),
    ]),
])

enunciation = n('The enunciation itself', '1.4.1', 'secundo, de ipsa enunciatione', '1.7.1', ibi='enunciativa vero non omnis', b=True, kids=[
    n('The enunciation absolutely', '1.7.1', 'in prima, determinat de enunciatione absolute', b=True,
      kids=[definition, division, opposition]),
    added,
])

treatise = n('Significant vocal sounds: their signification, and the sounds themselves', '1.2.1',
             'Praemisso prooemio, philosophus accedit ad propositum exequendum', b=True, kids=[
    signification,
    n('The significant vocal sounds themselves', '1.2.1',
      'et deinde de vocibus significativis determinat de quibus in prooemio se dicturum promiserat', '1.4.1',
      ibi='nomen ergo est vox significativa', b=True, kids=[principles, enunciation]),
])

for top in [pro, preface, treatise]:
    up(top)
out = flatten([pro, preface, treatise], 'W', [])
(HERE / 'Int.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print(len(out), 'nodes')
