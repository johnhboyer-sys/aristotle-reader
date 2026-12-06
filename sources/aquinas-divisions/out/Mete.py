"""Draft division of Aquinas on the Meteora (Mete), books I-II as far as he wrote. python3 -I out/Mete.py -> out/Mete.json"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARAS = json.load(open(HERE.parent / 'in/Mete.json', encoding='utf-8'))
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




pro = n('Prooemium', '1.1.1', 'Sicut in rebus naturalibus nihil est perfectum dum est in potentia', b=True)
pro['id'] = 'pr'

preface = n('Preface: the books before this one, the matters of this book, and those to follow', '1.1.2',
            'In quo tria facit', b=True, kids=[
    n('Enumeration of what was treated in the preceding books of natural science', '1.1.2',
      'primo enim enumerat ea de quibus tractatum est in libris scientiae naturalis praecedentibus hunc librum', '1.1.3', kids=[
        a('First book', '1.1.3', 'Primo ponit de quo sit actum in libro physicorum'),
        a('Second book', '1.1.3', 'Secundus scientiae naturalis liber est liber de caelo et mundo'),
        a('Third book', '1.1.3', 'Tertius liber scientiae naturalis est liber de generatione'),
    ]),
    n('What is to be treated in this book', '1.1.2', 'secundo manifestat de quibus in hoc libro sit agendum', '1.1.4',
      ibi='reliqua autem pars huius', kids=[
        n('The customary name of this teaching: meteorology', '1.1.4', 'primo ponit nomen consuetum huius doctrinae'),
        n('Enumeration of what this teaching contains', '1.1.5', 'enumerat ea de quibus in hac doctrina consideratur',
          ibi='haec autem sunt', kids=[
            n('Things that come about in the highest place, near the heavenly body', '1.1.5', 'et haec primo tangit'),
            n('Things that come about below these: passions common to air and water', '1.1.6',
              'enumerat ea quae sub praedictis fiunt', ibi='et quaecumque ponemus'),
            n('Things in the lowest place: the parts of the earth and the winds', '1.1.7', 'enumerat ea quae in infimo sunt',
              ibi='adhuc autem terrae'),
            n('Things that descend from on high to the lowest: thunderbolts and whirlwinds', '1.1.8',
              'enumerat ea quae ex alto in infimum descendunt', ibi='adhuc autem de fulminum casu'),
        ]),
    ]),
    n('What remains to be treated in the books that follow', '1.1.2',
      'tertio ostendit de quibus in sequentibus libris restat agendum', '1.1.9', ibi='pertranseuntes autem de his'),
])

principles = n('Principles of the transmutations, resumed', '1.2.1',
               'in prima resumit ea quae sunt necessaria ad cognoscendum principia transmutationum', b=True, kids=[
    n('The principles of these transmutations, and their difference', '1.2.1',
      'primo enumerat principia harum transmutationum, et differentiam eorum adinvicem', '1.2.2'),
    n('The principles as related in causing: the lower world ruled by the higher bodies', '1.2.1',
      'secundo ostendit quomodo se habeant adinvicem in causando', '1.2.3', ibi='est autem ex necessitate continuus', kids=[
        a('First argument', '1.2.4', 'Quarum prima talis est'),
        a('Second argument', '1.2.5', 'Secundam rationem ponit ibi', ibi='adhuc autem'),
    ]),
])

fire_air = n('How fire and air are ordered to the first body', '1.3.4',
             'Secundo ostendit quomodo ad illud supremum corpus ordinentur alia corpora secundum positionem', '1.4.1',
             ibi='reliquum est autem', b=True, kids=[
    n('Three questions raised: the order of fire and air, heat from the stars, and clouds', '1.4.1',
      'primo movet hanc quaestionem, et duas alias necessarias ad propositum', kids=[
        a('First question', '1.4.1', 'Dicit ergo primo quod post praedicta relinquitur perscrutari de ordine aeris et ignis'),
        a('Second question', '1.4.2', 'movet secundam quaestionem', ibi='et propter quam causam'),
        a('Third question', '1.4.3', 'movet tertiam dubitationem', ibi='de aere igitur'),
    ]),
    n('Solution to the three questions', '1.4.1', 'secundo solvit eas', '1.4.4', ibi='nos autem dicamus', kids=[
        n('Solution to the question of the order of the elements', '1.4.4', 'et primo eam quae est de ordinatione elementorum', kids=[
            n('The nature of the first body resumed', '1.4.4', 'Primo resumit quod dictum est de natura primi corporis'),
            n('Effect of the higher body on the lower', '1.4.5', 'ostendit effectum quem habet corpus superius in inferiora',
              ibi='lato autem primo elemento'),
            n('The order of the elements', '1.4.6', 'ostendit ordinem elementorum', ibi='in medio quidem igitur'),
        ]),
        n('Solution to the question of the thickening of clouds', '1.4.4', 'secundo eam quae est de generatione nubium', '1.5.1',
          ibi='eius quidem igitur', kids=[
            a('First solution', '1.5.1', 'Quarum primam concludit ex praedictis'),
            a('Second solution', '1.5.2', 'Unde secundam solutionem ponit ibi', ibi='nihil autem prohibet'),
            n('Summary on clouds and on the place between the stars and the earth', '1.5.3', 'recolligit ea quae dicta sunt',
              ibi='de eo quidem igitur'),
        ]),
        n('Solution to the question of the heat caused by the stars', '1.4.4',
          'tertio eam quae est de caliditate a stellis in inferioribus causata', '1.5.4', ibi='de facta autem cali', kids=[
            n('Statement of the intention: heat treated more fully in the books on sense', '1.5.4', 'Primo dicit de quo est intentio'),
            n('The question solved', '1.5.5', 'solvit quaestionem', ibi='videmus itaque', kids=[
                n('Solution to the question of heat', '1.5.5', 'primo ponit quaestionis solutionem', kids=[
                    n('First cause: motion', '1.5.5', 'Prima dividitur in duas, secundum duas causas quas assignat', kids=[
                        n('Heat caused by heavenly bodies that are not hot', '1.5.5', 'Primo assignat causam propter quam a corporibus caelestibus non calidis existentibus'),
                        n('Heat caused more by the motion of the sun than of any other body', '1.5.6',
                          'assignat causam quare calor in istis inferioribus causatur magis ex motu solis', ibi='eius quidem igitur'),
                        n("Heat caused more by the motion of the sun's body than of its sphere", '1.5.7',
                          'assignat causam quare magis generatur calor ex motu ipsius solaris corporis, quam ex motu sphaerae eius',
                          ibi='fieri autem magis'),
                    ]),
                    n("Second cause, proper to the sun: the surrounding air set on fire", '1.5.5', 'secunda incipit ibi', '1.5.8',
                      ibi='et quia ambiens'),
                ]),
                n('Proof that the heavenly bodies are not hot or fiery', '1.5.5',
                  'secundo probat verum esse quod in quaestione supponebatur', '1.5.9', ibi='signum autem sufficiens', kids=[
                    a('First sign', '1.5.9', 'Primum est quia ibi non apparent discursus astrorum'),
                    a('Second sign', '1.5.9', 'Secundum signum est quod sol'),
                ]),
            ]),
        ]),
    ]),
])

order = n('Order of the elements in the world, especially of air', '1.3.2',
          'secundo dicit de ordinatione eorum in mundo, et specialiter de aere', '1.3.3', ibi='primum quidem igitur dubitabit', b=True, kids=[
    n('The question about air: whether all about the earth is air', '1.3.3', 'Primo movet quaestionem'),
    n('Things manifest about the order of the elements', '1.3.3', 'proponit quaedam circa ordinem elementorum manifesta',
      ibi='moles quidem enim', kids=[
        a('First, about earth', '1.3.3', 'Quorum primum est de terra'),
        a('Second, about water', '1.3.3', 'Secundum proponit de aqua', ibi='aquae autem naturam'),
    ]),
    n('The question pursued: what lies between earth and the stars', '1.3.4', 'hic prosequitur quaestionem suam iam motam',
      ibi='intermedium autem terrae', kids=[
        n('A body above besides fire and air', '1.3.4',
          'Primo enim ostendit quod non totum spatium quod est a supremis stellis usque ad terram, est plenum uno aliquo corpore', kids=[
            n('The doubt whether one body or many lies between earth and the fixed stars', '1.3.4', 'Primo dicit quod dubium est'),
            n('The first body resumed from the De caelo', '1.3.5', 'resumit quoddam in libro de caelo determinatum',
              ibi='nobis quidem igitur'),
            n('The body moved in a circle as none of the lower bodies', '1.3.6',
              'ostendit quod non est unum horum corporum inferiorum, corpus quod circulariter movetur', ibi='quicumque autem ignem', kids=[
                n('Not fire', '1.3.6', 'primo ostendit hoc quantum ad ignem'),
                n('Not air', '1.3.6', 'secundo quantum ad aerem', '1.3.7', ibi='at vero neque aere'),
                n('Not both together', '1.3.6', 'tertio quantum ad utrumque', '1.3.8', ibi='et etiam si duobus', kids=[
                    n('The argument', '1.3.8', 'primo ponit rationem'),
                    n("Exclusion of a quibble from Empedocles's opinion", '1.3.8', 'secundo excludit quandam cavillationem', '1.3.9',
                      ibi='differt autem nihil'),
                ]),
            ]),
        ]),
        fire_air,
    ]),
])

prelim = n('Things needed beforehand: the transmutation and order of the elements', '1.3.1',
           'in secunda praemittit quaedam quae sunt necessaria ad subsequentium determinationem', '1.3.2',
           ibi='dicimus itaque ignem et aerem', b=True, kids=[
    n('Transmutation of the elements into one another', '1.3.2',
      'primo praemittit aliquid quod pertinet ad transmutationem elementorum adinvicem'),
    order,
])

falling = n('Falling stars and the like', '1.6.1', 'primo determinat de stellis cadentibus, et his quae similem habent causam', b=True, kids=[
    n('Falling stars and other such things', '1.6.1', 'primo enim determinat de stellis cadentibus et aliis huiusmodi', b=True, kids=[
        n('Statement of the intention', '1.6.1', 'Primo dicit de quo est intentio'),
        n('Falling stars and the like determined', '1.6.2', 'determinat propositum', ibi='principium autem et horum', kids=[
            n('Causes of their generation: the twofold exhalation', '1.6.2', 'Primo praemittit causas generationis praedictorum'),
            n('Generation of these passions', '1.6.3', 'determinat de generatione praedictarum passionum', ibi='oportet autem intelligere', kids=[
                n('Reason for their generation', '1.6.3', 'primo assignat rationem generationis harum passionum', kids=[
                    n('Cause of these passions in common', '1.6.3', 'primo assignat causam praedictarum passionum in communi'),
                    n('Difference of these passions from one another', '1.6.3', 'secundo assignat differentiam earum adinvicem', '1.6.4',
                      ibi='quacumque igitur se habeat maxime', kids=[
                        n('Whence the difference is to be taken', '1.6.4', 'Primo ostendit unde sit accipienda differentia'),
                        n('The difference assigned', '1.6.5', 'assignat differentiam praedictarum passionum', ibi='si quidem enim'),
                    ]),
                    n('Doubt whether falling stars are kindlings or bodies thrown', '1.6.3', 'tertio movet dubitationem circa determinata',
                      '1.7.1', ibi='dubitabit utique quis', kids=[
                        n('The doubt raised', '1.7.1', 'Primo movet dubitationem'),
                        n('Solution to the doubt', '1.7.2', 'solvit propositam dubitationem', ibi='videtur itaque', kids=[
                            n('Falling stars from both causes', '1.7.2', 'Primo dicit quod propter utramque causam'),
                            n('Difference between falling stars from the two causes', '1.7.3',
                              'assignat differentiam inter discursus siderum ex duabus causis provenientes', ibi='quaecumque quidem igitur'),
                        ]),
                    ]),
                ]),
                n('Reason for certain accidents of these passions', '1.6.3', 'secundo assignat rationem quorundam accidentium circa ipsas',
                  '1.7.4', ibi='propter positionem', kids=[
                    n('Their manner of motion', '1.7.4', 'primo assignat rationem de modo motus huiusmodi astrorum cadentium'),
                    n('Their place of generation: below the moon', '1.7.4', 'secundo determinat locum generationis eorum', '1.7.5',
                      ibi='omnia autem haec sub luna'),
                ]),
            ]),
        ]),
    ]),
    n('Other appearances seen in the air at night: chasms, trenches, and blood-red colors', '1.6.1',
      'secundo determinat de quibusdam aliis apparitionibus quae in aere videntur', '1.8.1', ibi='apparent autem aliquando nocte',
      b=True, kids=[
        n('The appearances proposed', '1.8.1', 'Primo proponit illa quorum causas assignare intendit'),
        n('Causes of the appearances', '1.8.2', 'assignat causas horum', ibi='causa autem et in his', kids=[
            n('Why these appear', '1.8.2', 'primo assignat causam quare appareant praedicta', kids=[
                n('Cause of the colors', '1.8.2', 'primo assignat causam colorum'),
                n('Cause of the chasm and trench', '1.8.2', 'secundo assignat causam hiatus et voraginis', '1.8.3', ibi='hiatus autem'),
            ]),
            n('Why many others come about that do not appear', '1.8.2', 'secundo quare multa alia fiunt quae non apparent', '1.8.4',
              ibi='omnino autem in nigro album'),
        ]),
    ]),
])

comets = n('Comets', '1.6.1', 'secundo determinat de cometis', '1.9.1', ibi='de cometis autem', b=True, kids=[
    n('Statement of the intention: objections first, then the truth', '1.9.1', 'Et primo dicit de quo est intentio'),
    n('Comets: the opinions of others and the truth', '1.9.1', 'prosequitur propositum ordine praemisso', ibi='Anaxagoras quidem igitur', kids=[
        n('Opinions of others on comets', '1.9.1', 'Unde primo ponit opiniones aliorum de cometis', '1.9.2', kids=[
            n('The opinions on comets stated', '1.9.1', 'in prima ponit opiniones', '1.9.2', kids=[
                a('First opinion', '1.9.2', 'Primo ergo ponit opinionem Anaxagorae et Democriti'),
                a('Second opinion', '1.9.3', 'Secundam opinionem ponit ibi', ibi='Italicorum autem'),
                a('Third opinion', '1.9.4', 'Tertiam opinionem ponit ibi', ibi='similiter his'),
            ]),
            n('Refutation of the opinions on comets', '1.9.1', 'in secunda improbat eas', '1.10.1', ibi='omnibus autem', kids=[
                n('The manner of refuting: some arguments common, some proper', '1.10.1', 'Et primo ponit modum improbandi'),
                n('Disputation against the opinions on comets', '1.10.1', 'disputat contra positas opiniones', '1.10.2', ibi='primo quidem igitur', kids=[
                    n("Refutation of the Pythagoreans' opinion", '1.10.1', 'et primo contra secundam, quae fuit Pythagoricorum', '1.10.2', kids=[
                        a('First argument', '1.10.2', 'quarum prima talis est'),
                        a('Second argument', '1.10.2', 'Secunda ratio talis est'),
                    ]),
                    n("Refutation of Hippocrates's opinion", '1.10.1', 'secundo contra tertiam, quae fuit Hippocratis', '1.10.3',
                      ibi='adhuc autem si propter', kids=[
                        a('First argument', '1.10.3', 'Circa quarum primam dicit'),
                        a('Second argument', '1.10.4', 'Secundam rationem ponit ibi', ibi='at vero neque hoc verum'),
                        a('Third argument', '1.10.5', 'Tertiam rationem ponit ibi', ibi='sub principe autem'),
                    ]),
                    n("Refutation of Democritus's and Anaxagoras's opinion", '1.10.1', 'tertio contra primam, quae fuit Democriti et Anaxagorae',
                      '1.10.6', ibi='commune autem et his', kids=[
                        a('First argument', '1.10.6', 'Quarum prima est contra omnes praedictas opiniones'),
                        a('Second argument', '1.10.7', 'Secundam rationem ponit ibi', ibi='adhuc autem omnes'),
                        a('Third argument', '1.10.8', 'Tertiam rationem ponit ibi', ibi='adhuc autem et Aegyptii'),
                        a('Fourth argument', '1.10.9', 'Quartam rationem ponit ibi', ibi='adhuc autem et ex ratione'),
                    ]),
                ]),
            ]),
        ]),
        n('The true account of comets', '1.9.1', 'secundo determinat de eis secundum opinionem suam', '1.11.1',
          ibi='quoniam autem de immanifestis', kids=[
            n('The kind of certainty to be sought in this matter', '1.11.1', 'Et primo ostendit modum certitudinis qui est in hac materia exquirendus'),
            n('Cause of comets', '1.11.2', 'incipit assignare causam de apparitione cometae', ibi='supponitur enim nobis', kids=[
                n('Cause of the appearance of comets', '1.11.2', 'primo assignat causam de apparitione cometae', '1.11.3', kids=[
                    n('Cause of the appearance assigned', '1.11.2', 'in prima assignat causam apparitionis cometae', '1.11.3', kids=[
                        n('Comets appearing from two causes', '1.11.2', 'primo ostendit cometas apparere ex duabus causis', '1.11.3', kids=[
                            n('First mode: the dry exhalation kindled by the motion above', '1.11.3', 'Circa primum tria facit', kids=[
                                n('Things said before resumed', '1.11.3', 'Primo resumit quaedam superius dicta'),
                                n('Cause of the appearance of a comet', '1.11.4', 'assignat causam apparitionis cometae', ibi='cum igitur in talem'),
                                n('The comet compared with a falling star', '1.11.5', 'per comparationem ad stellam cadentem', ibi='sicut autem talis latio'),
                            ]),
                            n('Second mode: the exhalation under one of the stars', '1.11.6', 'assignat alium modum apparitionis cometae',
                              ibi='quando autem sub astrorum aliquo'),
                        ]),
                        n('Difference between comets appearing in the two modes', '1.11.2',
                          'secundo ostendit differentiam inter cometas ex diversis causis apparentes', '1.11.7', ibi='quando quidem igitur'),
                    ]),
                    n('Sign of the cause of comets', '1.11.2', 'secundo hoc manifestat per signum', '1.11.8', ibi='de eo autem quod est'),
                ]),
                n('Cause of the place and time of the appearance of comets', '1.11.2', 'secundo de loco et tempore apparitionis', '1.11.9',
                  ibi='eius autem quod est'),
            ]),
        ]),
    ]),
])

galaxy = n('The Milky Way', '1.6.1', 'tertio de lacteo circulo, qui dicitur Galaxia', '1.12.1', ibi='qualiter autem et propter quam causam',
           b=True, kids=[
    n('Statement of the intention', '1.12.1', 'Et primo ostendit de quo est intentio'),
    n('The Milky Way: the opinions of others and the truth', '1.12.1', 'exequitur propositum', ibi='vocatorum quidem igitur', kids=[
        n('Opinions of others on the Milky Way', '1.12.1', 'Et primo ponit opiniones aliorum', '1.12.2', kids=[
            n('The opinion that the Milky Way is the path of a star, and its refutation', '1.12.1',
              'Prima dividitur in tres, secundum tres opiniones quas ponit', '1.12.2', kids=[
                n('The opinion stated', '1.12.2', 'Primo ponit opinionem'),
                n('Refutation of the opinion', '1.12.3', 'improbat hanc opinionem', ibi='inconveniens autem'),
            ]),
            n("Anaxagoras's opinion: the light of stars unseen by the sun, and its refutation", '1.12.1', 'secunda incipit ibi', '1.12.4',
              ibi='qui autem circa Anaxagoram', kids=[
                n("Anaxagoras's opinion stated", '1.12.4', 'ponit secundam opinionem'),
                n("Refutation of Anaxagoras's opinion", '1.12.5', 'reprobat hanc opinionem per duas rationes', ibi='manifestum est autem', kids=[
                    a('First argument', '1.12.5', 'Quarum primam ponit'),
                    a('Second argument', '1.12.6', 'Secundam rationem ponit ibi', ibi='adhuc autem si quemadmodum'),
                ]),
            ]),
            n('The opinion that the Milky Way is a reflection of sight to the sun, and its refutation', '1.12.1', 'tertia ibi', '1.12.7',
              ibi='amplius autem est tertia', kids=[
                n('The opinion recited', '1.12.7', 'Et primo recitat ipsam'),
                n('Refutation of the opinion', '1.12.8', 'improbat hanc opinionem per duas rationes', ibi='impossibile autem', kids=[
                    a('First argument', '1.12.8', 'Quarum primam ponit'),
                    a('Second argument', '1.12.9', 'Secundam rationem ponit ibi', ibi='adhuc autem nocte'),
                ]),
            ]),
        ]),
        n('The true account of the Milky Way', '1.12.1', 'secundo opinionem propriam', '1.13.1', ibi='nos autem dicamus', kids=[
            n('Things said before resumed', '1.13.1', 'primo resumit quaedam superius dicta, quae sunt utilia ad propositum manifestandum', kids=[
                n('The position and kindling of the dry exhalation', '1.13.1', 'primo quidem quod supra dictum est de positione siccae exhalationis'),
                n('One mode of the appearance of comets', '1.13.2', 'resumit quod dictum est supra de uno modo apparitionis cometae',
                  ibi='tale itaque oportet'),
            ]),
            n('The cause of the Milky Way manifested', '1.13.1', 'secundo manifestat propositum', '1.13.3',
              ibi='quod itaque secundum unum astrorum accidit', kids=[
                n('Cause of the appearance of the Milky Way', '1.13.3', 'primo proponit causam apparitionis lactei circuli', kids=[
                    n('Cause of its appearance', '1.13.3', 'Primo ostendit causam apparitionis lactei circuli'),
                    n('Cause of its appearance in this part of the heaven', '1.13.4',
                      'ostendit causam quare in hac determinata parte caeli circuli lactei claritas apparet', ibi='qui quidem igitur animalium'),
                ]),
                n('Sign of the cause: one half-circle doubled', '1.13.3', 'secundo inducit signum eorum quae dicta sunt', '1.13.5', ibi='signum autem'),
                n('Conclusion', '1.13.3', 'tertio concludit propositum', '1.13.7', ibi='quare si quidem'),
            ]),
        ]),
    ]),
])

above_earth = n('Passions from the moist exhalation above the earth: rain, dew, frost, and hail', '1.14.1',
                'Et primo de his quae causantur ex exhalatione humida super terram', b=True, kids=[
    n('Statement of the intention: the place common to water and air', '1.14.2', 'Primo ostendit de quo est intentio'),
    n('Passions from the moist exhalation determined', '1.14.3', 'determinat propositum', ibi='quod quidem igitur', b=True, kids=[
        n('What belongs in common to the cause of all these passions', '1.14.3',
          'primo ponit ea quae communiter pertinent ad causam omnium huiusmodi passionum', kids=[
            n('The effective cause', '1.14.3', 'Primo ponit causam effectivam harum passionum'),
            n('The material cause', '1.14.4', 'ostendit causam materialem harum passionum', ibi='manente autem terra'),
            n('The mode of their generation', '1.14.5', 'ostendit modum generationis horum de quibus intendit', ibi='caliditate autem', kids=[
                n('The mode of generation in common', '1.14.5', 'Primo ponit in communi modum generationis harum passionum'),
                n('The mean in these transmutations: cloud and mist', '1.14.6', 'ostendit quid sit medium in praedictis transmutationibus',
                  ibi='est autem quae quidem'),
                n("Likeness of the first moving cause: the sun's circling", '1.14.7',
                  'ostendit quomodo in praedictis transmutationibus representatur similitudo primae causae moventis', ibi='fit autem circulus iste'),
            ]),
        ]),
        n('The several passions and their differences', '1.14.3', 'secundo determinat de singulis passionibus', '1.14.8',
          ibi='elevato autem humido', kids=[
            n('Passions with a more manifest cause: rain, dew, and frost', '1.14.8',
              'in prima determinat de generatione illorum quae manifestiorem habent causam', '1.14.9', kids=[
                n('Rain', '1.14.9', 'Primo determinat de pluviis'),
                n('Dew and frost', '1.14.10', 'determinat de rore et pruina', ibi='ex eo autem quod de die', kids=[
                    n('Mode of the generation of dew and frost', '1.14.10', 'Primo determinat modum generationis eorum'),
                    n('Difference of dew and frost', '1.14.11', 'ostendit differentiam eorum', ibi='pruina quidem'),
                    n('Disposition of the air in which dew and frost come about', '1.14.12',
                      'ostendit qualiter existente aere disposito, fit ros et pruina', ibi='fiunt autem ambo', kids=[
                        n('The disposition for both', '1.14.12', 'Et primo ostendit hoc communiter quantum ad utrumque', kids=[
                            n('The disposition stated: calm and clear weather', '1.14.12', 'primo ostendit quod proponit'),
                            n('Sign: no frost on mountains', '1.14.12', 'secundo ponit quoddam signum praedictorum', '1.14.13', ibi='signum autem'),
                        ]),
                        n('The disposition for dew in particular: south and north winds', '1.14.12', 'secundo specialiter de rore', '1.14.14',
                          ibi='fit autem ros ubique', kids=[
                            n('The truth stated: dew with south winds, except in Pontus', '1.14.14', 'Primo proponit veritatem'),
                            n('Cause of what commonly happens', '1.14.15', 'assignat causam eius quod communiter accidit', ibi='causa autem similiter'),
                            n('Cause of what happens in Pontus', '1.14.16', 'assignat causam eius quod accidit in Ponto', ibi='in Ponto autem'),
                        ]),
                    ]),
                ]),
            ]),
            n('Hail', '1.14.8', 'in secunda de generatione grandinis, circa quam est maior difficultas', '1.15.1', ibi='ipsa autem aqua', kids=[
                n('Place of the generation of hail', '1.15.1', 'primo ostendit locum generationis grandinis'),
                n('Difficulties about the generation of hail', '1.15.1',
                  'secundo enumerat quaedam accidentia circa grandinem, quae faciunt difficultatem circa generationem ipsius', '1.15.2',
                  ibi='oportet autem accipere', kids=[
                    n('First difficulty: hail most in spring and autumn, least in winter', '1.15.2', 'Et proponit duas difficultates circa generationem grandinis'),
                    n('Second difficulty: no time for water to freeze aloft', '1.15.2', 'secundam ponit ibi', '1.15.3', ibi='inconveniens autem', kids=[
                        n('The difficulty stated', '1.15.3', 'Primo ponit difficultatem'),
                        n('An apparent solution', '1.15.4', 'ponit quandam apparentem solutionem huius difficultatis', ibi='at vero neque quemadmodum'),
                        n('Exclusion of the apparent solution', '1.15.5', 'excludit dictam solutionem', ibi='hoc enim non contingit'),
                    ]),
                ]),
                n('Cause of the generation of hail', '1.15.1', 'tertio assignat causam generationis eius', '1.15.6', ibi='his quidem igitur', kids=[
                    n("Others' opinion on the cause of hail, and objections to it", '1.15.6', 'Et primo ponit opinionem aliorum', kids=[
                        n("Others' opinion: water frozen in the cold upper place", '1.15.6', 'Primo proponit opinionem aliorum'),
                        n("Objections to others' opinion on hail", '1.15.7', 'impugnat praedictam positionem tribus rationibus', ibi='accidit autem', kids=[
                            a('First argument', '1.15.7', 'Quarum prima est'),
                            a('Second argument', '1.15.8', 'Secundam rationem ponit ibi', ibi='adhuc autem saepe'),
                            a('Third argument', '1.15.9', 'Tertiam rationem ponit ibi', ibi='at vero necessarium'),
                        ]),
                    ]),
                    n('The true cause of hail: cold enclosed by heat around it', '1.15.6', 'secundo opinionem propriam', '1.15.10',
                      ibi='sed quoniam videmus', kids=[
                        n('Solution to the first difficulty', '1.15.10', 'In quo primo excludit unam difficultatem superius motam'),
                        n('Solution to the second difficulty', '1.15.10', 'secundo excludit aliam', '1.15.11', ibi='accidit autem hoc', kids=[
                            n('The difficulty solved', '1.15.11', 'primo solvit difficultatem'),
                            n('Reason for the time of the generation of hail', '1.15.11', 'secundo assignat rationem de tempore generationis grandinis',
                              '1.15.12', ibi='minus autem aestate'),
                            n('Something contributing to the speed of the generation of hail', '1.15.11',
                              'tertio ponit quoddam conferens ad celeritatem generationis grandinis', '1.15.13', ibi='confert autem'),
                        ]),
                    ]),
                ]),
            ]),
        ]),
    ]),
])

rivers = n('Passions from the moist exhalation in the earth: springs and rivers', '1.14.1',
           'secundo de his quae causantur ex exhalatione humida in terra', '1.16.1', ibi='de ventis autem', b=True, kids=[
    n('Cause of the generation of rivers', '1.16.1', 'in prima determinat de causa generationis fluviorum', b=True, kids=[
        n('Statement of the intention: winds, rivers, and the sea', '1.16.1', 'Primo dicit de quo est intentio'),
        n("Some philosophers' opinions on the winds", '1.16.2', 'ponit opiniones quorundam de ventis', ibi='sunt autem quidam'),
        n('Like opinions on the generation of rivers', '1.16.3', 'inducit similes opiniones de generatione fluviorum',
          ibi='similiter autem de generatione', kids=[
            n('The false opinion: rivers from water stored under the earth', '1.16.3', 'primo ponit quorundam falsam opinionem'),
            n('Refutation of the opinion that rivers flow from stored water', '1.16.3', 'secundo reprobat eam', '1.16.4', ibi='quamvis manifestum', kids=[
                a('First argument', '1.16.4', 'primo quidem dicens'),
                a('Second argument', '1.16.5', 'ponit secundam rationem', ibi='non solum sed et inconveniens'),
                a('Third: a sign', '1.16.6', 'tertio hoc excludit per quoddam signum', ibi='adhuc autem'),
                a('Fourth: another sign', '1.16.7', 'ponit aliud signum ad idem', ibi='propter quod et rheumata'),
            ]),
            n("Exclusion of the reason for that opinion", '1.16.3', 'tertio excludit quandam rationem ipsorum', '1.16.8',
              ibi='non solum sed et talia'),
        ]),
    ]),
    n('Duration of rivers: land and sea exchanged in turn', '1.16.1', 'in secunda de duratione eorum', '1.17.1',
      ibi='non semper autem eadem loca', b=True, kids=[
        n('Statement of the opinion: the same places not always wet or dry', '1.17.1', 'Primo ponit opinionem suam circa hoc'),
        n('The opinion manifested', '1.17.2', 'manifestat quod dixerat', ibi='principium autem', kids=[
            n('A cause of the change assigned', '1.17.2', 'primo assignat causam unam eius quod dictum est', kids=[
                n('Cause of the change: the aging of the earth in its parts', '1.17.2', 'primo assignat causam praedictae transmutationis'),
                n('Cause why the change is hidden', '1.17.2', 'secundo assignat causam quare praedicta transmutatio lateat', '1.17.3',
                  ibi='sed propterea quod fit'),
            ]),
            n('Exclusion of the cause others held: change of the whole heaven', '1.17.2',
              'secundo excludit quandam causam ab aliis opinatam', '1.17.4', ibi='qui quidem igitur respiciunt', kids=[
                n('The false cause excluded', '1.17.4', 'Primo excludit causam falsam'),
                n('The true cause resumed: a great winter and a great summer', '1.17.5', 'resumit veram causam', ibi='sed horum omnium'),
                n('Cause of the lastingness of rivers', '1.17.6', 'assignat ex praedictis causam diuturnitatis fluviorum',
                  ibi='cum igitur talis factus fuerit'),
            ]),
            n('The opinion manifested by examples', '1.17.7', 'manifestat quod dictum est, per exempla', ibi='manifestat autem quod',
              unsure='no division slot announces this part; placed after the two parts of 1.17.2', kids=[
                n('Three examples: Egypt, the Maeotis, and the Bosphorus', '1.17.7', 'Primo ponit tria exempla'),
                n('Conclusion: neither the Tanais nor the Nile always flowed', '1.17.8', 'inducit conclusionem principaliter intentam',
                  ibi='manifestum igitur'),
                n('Summary', '1.17.8', 'recapitulat quod dixerat', ibi='quia quidem igitur'),
            ]),
        ]),
    ]),
])

above = n('Passions of the elements on high', '1.3.1',
          'in prima enim determinat de transmutationibus seu passionibus elementorum quae in alto accidunt', b=True, kids=[
    n('Statement of the intention', '1.3.1', 'in prima dicit de quo est intentio'),
    prelim,
    n('Passions on high determined', '1.3.1', 'in tertia incipit determinare de principali proposito', '1.6.1', ibi='his autem determinatis', b=True, kids=[
        n('Passions on high from dry matter', '1.6.1', 'incipit primo determinare de his quae in alto ex materia sicca generantur', b=True,
          kids=[falling, comets, galaxy]),
        n('Passions on high from moist matter', '1.6.1', 'secundo de his quae generantur ex materia humida in alto', '1.14.1',
          ibi='de loco autem positione', b=True, kids=[above_earth, rivers]),
    ]),
])

sea = n('The sea', '2.1.1', 'in prima determinat de mari, cuius salsedo ex siccitate causatur', b=True, kids=[
    n('Statement of the intention: the nature, saltness, and generation of the sea', '2.1.2', 'Circa hoc ergo primo manifestat de quo est intentio'),
    n('The sea: opinions of others and the truth', '2.1.3', 'exequitur propositum', ibi='antiqui quidem igitur', b=True, kids=[
        n('Opinions of others on the sea', '2.1.3', 'primo ponit opiniones aliorum de mari', b=True, kids=[
            n('Opinions of the ancient theologians: springs of the sea', '2.1.3', 'primo ponit opiniones antiquorum theologorum'),
            n('Opinions of the natural philosophers', '2.1.3', 'secundo naturalium', '2.1.4', ibi='qui autem sapientiores', kids=[
                a('First opinion', '2.1.4', 'Quarum prima est de generatione maris'),
                a('Second opinion', '2.1.4', 'Secunda opinio est de salsedine maris'),
                a('Third opinion', '2.1.4', 'Tertia opinio est Anaxagorae'),
            ]),
        ]),
        n('Inquiry into the truth of the opinions on the sea', '2.1.3', 'secundo inquirit veritatem', '2.1.5', ibi='quod quidem igitur fontes', b=True, kids=[
            n("Inquiry into the theologizing poets' opinion: whether the sea has springs", '2.1.5',
              'et primo circa opinionem poetarum theologizantium', b=True, kids=[
                n('Proof that the sea has no springs', '2.1.5', 'primo ostendit quod mare non habet fontes, ut illi dixerunt', kids=[
                    a('First argument', '2.1.5', 'Quarum prima est, quod aquarum'),
                    a('Second argument', '2.1.6', 'Secundam rationem ponit ibi', ibi='adhuc autem quoniam plura sunt'),
                ]),
                n('Removal of an apparent contrary: the flowing of the sea', '2.1.5', 'secundo removet quoddam quod videtur suae rationi contrarium',
                  '2.1.7', ibi='fluens autem mare videtur', kids=[
                    n('Why some sea flows', '2.1.7', 'primo ostendit quare aliquod mare fluat', kids=[
                        a('First cause', '2.1.7', 'Quarum prima est, quod mare fluit propter eius angustiam'),
                        a('Second cause', '2.1.7', 'Secunda causa est'),
                        a('Third cause', '2.1.7', 'Tertia ratio fluxus est'),
                    ]),
                    n('Sign that the land is higher toward the north', '2.1.7', 'secundo manifestat quoddam quod supponit, per signum', '2.1.8',
                      ibi='de eo autem'),
                    n('Summary', '2.1.7', 'tertio recapitulat', '2.1.8', ibi='quod quidem igitur'),
                ]),
            ]),
            n("Inquiry into the natural philosophers' opinions", '2.1.5', 'secundo circa opiniones philosophorum naturalium', '2.2.1',
              ibi='de generatione autem ipsius, si factum est', b=True, kids=[
                n('Statement of the intention: the generation and taste of the sea', '2.2.1', 'Et primo ostendit de quo est intentio'),
                n('The nature, generation, and saltness of the sea', '2.2.1', 'exequitur propositum', ibi='causa quidem igitur', b=True, kids=[
                    n('Nature of the sea: whether it is the natural place of water', '2.2.1', 'in prima determinat de natura maris', b=True, kids=[
                        n("The ancients' opinion: the sea as source and body of all water", '2.2.1',
                          'in prima ostendit opinionem antiquorum de natura maris', '2.2.2'),
                        n("Objections to the ancients' opinion on the nature of the sea", '2.2.1', 'in secunda obiicit contra eam', '2.2.3',
                          ibi='opponitur autem', kids=[
                            n('Doubt against the sea as the natural place of water: why rivers are fresh and the sea salt', '2.2.3',
                              'primo unam contra hoc quod mare est locus naturalis aquae', kids=[
                                n('The doubt raised', '2.2.3', 'Primo movet dubitationem'),
                                n('Solution to the doubt', '2.2.4', 'solvit praedictam dubitationem', ibi='causa autem simul', kids=[
                                    n('The sweet water raised by the sun and returned', '2.2.4', 'primo praemittit quoddam, resumens ex praedeterminatis'),
                                    n('Exclusion of the false opinion that the sun is fed by moisture', '2.2.4',
                                      'secundo ex hoc quod propositum est, excludit quandam falsam opinionem', '2.2.5', ibi='propter quod et deridendi', kids=[
                                        n('The opinion stated', '2.2.5', 'Et primo ponit opinionem'),
                                        n('Refutation of the opinion that the sun is fed by moisture', '2.2.6', 'improbat praedictam positionem quinque rationibus',
                                          ibi='tanquam pertingat', kids=[
                                            a('First argument', '2.2.6', 'Quarum prima est, quod vapor'),
                                            a('Second argument', '2.2.6', 'Secundam rationem ponit ibi', ibi='aut ascensus'),
                                            a('Third argument', '2.2.6', 'Tertiam rationem ponit ibi', ibi='adhuc autem'),
                                            a('Fourth argument', '2.2.6', 'Quartam rationem ponit ibi', ibi='inconveniens autem'),
                                            a('Fifth argument', '2.2.6', 'Quintam rationem ponit ibi', ibi='idem autem accidit'),
                                        ]),
                                    ]),
                                    n('The doubt solved', '2.2.4', 'tertio solvit dubitationem', '2.2.7', ibi='potabile quidem igitur'),
                                ]),
                            ]),
                            n('Doubt against the sea as the end of running waters: why it does not grow', '2.2.3',
                              'secundo contra hoc quod dictum est quod mare est terminus aquarum currentium', '2.3.1', ibi='quaerere autem antiquam', kids=[
                                n('The doubt raised', '2.3.1', 'Primo movet dubitationem'),
                                n('Solution to the doubt', '2.3.2', 'solvit dubitationem', ibi='hoc quidem nullum'),
                                n("Exclusion of the false solution in the Phaedo", '2.3.3', 'excludit quandam falsam solutionem praedictae dubitationis',
                                  ibi='quod autem scriptum est in Phaedone', kids=[
                                    n("The Phaedo's solution: rivers and sea from Tartarus", '2.3.3', 'Et primo ponit ipsam solutionem'),
                                    n("Refutation of the Phaedo's solution", '2.3.4', 'improbat praedictam positionem quinque rationibus',
                                      ibi='accidit ergo fluvios', kids=[
                                        a('First argument', '2.3.4', 'Quarum prima est quod, cum quandoque flumina'),
                                        a('Second argument', '2.3.4', 'Secundam rationem ponit ibi', ibi='adhuc quae fit aqua'),
                                        a('Third argument', '2.3.4', 'Tertiam rationem ponit ibi', ibi='quamvis omnes fluvii'),
                                        a('Fourth argument', '2.3.4', 'Quartam rationem ponit ibi', ibi='magni autem fiunt'),
                                        a('Fifth argument', '2.3.4', 'Quintam rationem ponit ibi', ibi='haec itaque'),
                                    ]),
                                    n('Summary', '2.3.5', 'recolligit quae supra dicta sunt', ibi='quod quidem igitur'),
                                ]),
                            ]),
                        ]),
                    ]),
                    n('Generation of the sea: whether it was made', '2.2.1', 'in secunda determinat de generatione eius', '2.4.1',
                      ibi='de salsedine autem', b=True, kids=[
                        n('Statement of the intention', '2.4.1', 'Et primo dicit de quo est intentio'),
                        n("Refutation of others' opinions on the generation of the sea", '2.4.2', 'prosequitur propositum, destruendo opiniones aliorum circa hoc',
                          ibi='etenim sic putant quidam', kids=[
                            n("Refutation of the ancients' opinions", '2.4.2', 'Et primo destruit opiniones antiquorum', kids=[
                                n("Refutation of the ancients' opinions on the beginning of the sea", '2.4.2',
                                  'Primo destruit opiniones antiquorum de incoeptione maris'),
                                n("Refutation of the ancients' opinions on the failing of the sea", '2.4.3',
                                  'destruit opiniones antiquorum de defectu maris', ibi='putare autem minus', kids=[
                                    n("The opinion compared to Aesop's fables", '2.4.3', 'Et primo comparat opinionem istam opinionibus fabulosis'),
                                    n('Refutation of the opinion by reason', '2.4.4', 'improbat praedictam positionem per rationem', ibi='propter quam causam'),
                                ]),
                            ]),
                            n("Exclusion of the reason that moved the ancients", '2.4.2', 'secundo excludit rationem eorum', '2.4.5',
                              ibi='acceperunt autem suspicionem hanc'),
                        ]),
                    ]),
                    n('Saltness of the sea', '2.2.1', 'in tertia determinat de sapore maris, quare scilicet sit salsum', '2.5.1',
                      ibi='de salsedine autem his quidem', b=True, kids=[
                        n('Saltness of the sea in the opinions of others', '2.5.1', 'Et primo inquirit de ea secundum opiniones aliorum', '2.5.2', b=True, kids=[
                            n('Objection to the opinion that the sea was generated once: no cause of saltness', '2.5.1',
                              'prosequitur de salsedine maris secundum tres opiniones philosophorum naturalium', '2.5.2'),
                            n('Objection to the opinion that earth mixed in makes the sea salt', '2.5.3', 'prosequitur secundam opinionem',
                              ibi='at vero et quicumque terram'),
                            n("Refutation of Empedocles's opinion that the sea is the sweat of the earth", '2.5.4', 'improbat tertiam opinionem tribus rationibus',
                              ibi='similiter autem derisibile', kids=[
                                a('First argument', '2.5.4', 'Quarum prima est sumpta'),
                                a('Second argument', '2.5.5', 'Secundam rationem ponit ibi', ibi='omnino autem quomodo possibile'),
                                a('Third argument', '2.5.6', 'Tertiam rationem ponit ibi', ibi='adhuc autem propter quid'),
                            ]),
                        ]),
                        n('The true cause of the saltness of the sea', '2.5.1', 'secundo ponit suam opinionem', '2.6.1', ibi='nos autem dicamus', b=True, kids=[
                            n('Things needed beforehand', '2.6.1', 'primo praemittit quaedam quae sunt necessaria ad propositum manifestandum', kids=[
                                n('The twofold exhalation resumed', '2.6.1', 'Quorum primum resumit ex praedictis'),
                                n('Doubt whether the parts of the sea remain the same', '2.6.1', 'Secundum est, quod movet dubitationem'),
                            ]),
                            n('Cause of the saltness of the sea', '2.6.1', 'secundo assignat causam salsedinis maris', '2.6.2',
                              ibi='his autem sic se habentibus', kids=[
                                n('Whence the salt taste is caused in general', '2.6.2', 'primo ostendit in generali unde causetur sapor salsus'),
                                n('Whence saltness is caused in the sea', '2.6.2', 'secundo unde causetur salsedo in mari', '2.6.3',
                                  ibi='propter quod et mare', kids=[
                                    n('The cause stated: the dry exhalation mixed in', '2.6.3', 'primo facit quod dictum est'),
                                    n('Signs: the south rains and the autumn rains', '2.6.4', 'manifestat quae dixerat per quaedam signa',
                                      ibi='et propter hoc Australes'),
                                    n('Exclusion of objections', '2.6.5', 'excludit quasdam dubitationes circa praedicta', ibi='fit igitur semper alterum', kids=[
                                        n('The doubts excluded', '2.6.5', 'primo excludit dubitationes', kids=[
                                            a('First doubt', '2.6.5', 'Est autem prima dubitatio'),
                                            a('Second doubt', '2.6.6', 'Secundam dubitationem solvit ibi', ibi='quod autem fit vaporans'),
                                        ]),
                                        n('Conclusion: the cause of the saltness of the sea', '2.6.5',
                                          'secundo concludit ex praemissis causam salsedinis maris', '2.6.7', ibi='nunc autem tantum'),
                                    ]),
                                ]),
                            ]),
                            n('Signs of the cause of saltness', '2.6.1', 'tertio manifestat quod dixerat per signa', '2.6.8',
                              ibi='quod autem est in commixtione', kids=[
                                a('First sign', '2.6.8', 'Quorum primum est de vase cereo'),
                                a('Second sign', '2.6.8', 'Aliud signum est'),
                                a('Third sign', '2.6.8', 'Tertium signum est'),
                                a('Fourth sign', '2.6.8', 'Quartum signum est'),
                                a('Fifth sign', '2.6.8', 'Quintum signum est'),
                            ]),
                        ]),
                    ]),
                ]),
            ]),
        ]),
    ]),
])

winds_common = n('Winds in common', '2.7.1', 'in prima determinat de ventis in communi', b=True, kids=[
    n('Generation of winds', '2.7.1', 'in prima determinat de generatione ventorum', b=True, kids=[
        n('Principles of the generation of winds', '2.7.1', 'primo praemittit principia generationis ventorum', '2.7.2', kids=[
            n('Material principle: the dry exhalation', '2.7.2', 'Primo assignat principium materiale ventorum'),
            n("Efficient principle: the sun's motion", '2.7.3', 'ponit principium efficiens', ibi='lato autem sole'),
        ]),
        n('Mode of the generation of winds', '2.7.1', 'secundo ponit modum generationis eorum', '2.7.4', ibi='exhalatione autem sicut'),
        n('The generation of winds manifested', '2.7.1', 'tertio manifestat quod dictum est', '2.7.5', ibi='hoc autem quod isto modo', kids=[
            n('The generation of winds manifested by reason', '2.7.5', 'primo hoc manifestat per rationem'),
            n('Exclusion of false opinions on the winds', '2.7.5', 'secundo ex hoc quod dictum est, excludit falsas opiniones de ventis', '2.7.6',
              ibi='quoniam autem altera', kids=[
                n('Exclusion of the opinion that wind and rain are of one nature', '2.7.6',
                  'Et primo quantum ad hoc, quod dicebant quod eadem natura est venti et pluviae'),
                n('Exclusion of the opinion that wind is nothing but air moved', '2.7.7',
                  'excludit falsam opinionem quantum ad hoc, quod dicebant quod ventus nihil aliud est quam aer motus', ibi='etenim inconveniens'),
            ]),
            n('The generation of winds manifested by signs', '2.7.5', 'tertio hoc manifestat per signa', '2.7.8', ibi='attestantur autem quae fiunt', kids=[
                a('First sign', '2.7.8', 'Et dividitur in partes tres, secundum tria signa quae ponit'),
                a('Second sign', '2.7.9', 'ponit secundum signum', ibi='adhuc autem post imbres'),
                a('Third sign', '2.7.10', 'ponit tertium signum', ibi='adhuc autem fiendi'),
            ]),
        ]),
    ]),
    n('Local motion of winds', '2.7.1', 'in secunda de motu locali eorum', '2.8.1', ibi='latio autem ipsorum', b=True, kids=[
        n('What the motion of winds is like: around the earth, not straight', '2.8.1', 'primo ostendit qualis sit motus eorum'),
        n('Principle of the motion of winds', '2.8.1', 'secundo inquirit de principio motus eorum', '2.8.2', ibi='propter quod et dubitabit', kids=[
            n('Whence winds begin to move', '2.8.2', 'et primo unde incipiant moveri'),
            n('How winds proceed from their principle', '2.8.2', 'secundo qualiter ex illo principio procedant', '2.8.3', ibi='quod autem exhalationibus'),
        ]),
    ]),
    n('Increase and cessation of winds', '2.7.1', 'in tertia de augmento et quietatione ipsorum', '2.9.1', ibi='sol autem et cessare', b=True, kids=[
        n('Diminution of winds', '2.9.1', 'in prima determinat de deminutione ventorum', kids=[
            n('The sun as cause of the diminution of winds', '2.9.1', 'primo ostendit quomodo sol sit causa deminutionis ventorum'),
            n('Causes of the cessation of winds, gathered universally', '2.9.1',
              'secundo universaliter colligit causas ex quibus contingit ventos cessare vel deminui', '2.9.2', ibi='universaliter autem fiunt'),
        ]),
        n('Increase of winds', '2.9.1', 'in secunda de augmento eorum', '2.9.3', ibi='indiscretus autem et difficilis', kids=[
            n('Increase of winds at the rising of Orion', '2.9.3', 'et primo de augmento quod accidit in ortu Orionis'),
            n('Increase of winds after the rising of the Dog: the Etesian winds', '2.9.3',
              'secundo de augmento quod accidit post ortum canis', '2.9.4', ibi='Etesiae autem', kids=[
                n('The Etesian winds proposed', '2.9.4', 'primo proponit propositum'),
                n('Cause of the Etesian winds', '2.9.4', 'secundo assignat causam', '2.9.5', ibi='causa autem', kids=[
                    n('Why the Etesian winds blow by day', '2.9.5', 'Et primo, quare de die flant Etesiae'),
                    n('Why the Etesian winds fail at night', '2.9.6', 'ostendit causam quare nocte deficiunt Etesiae', ibi='nocte autem deficiunt'),
                ]),
                n('Doubt why the south winds do not likewise follow the winter solstice', '2.9.4', 'tertio circa praedicta movet dubitationem', '2.9.7',
                  ibi='dubitant autem quidam', kids=[
                    n('The doubt raised', '2.9.7', 'primo movet dubitationem'),
                    n('Solution to the doubt', '2.9.7', 'secundo solvit', '2.9.8', ibi='habet autem non irrationabiliter'),
                    n('Exclusion of what seems contrary to the solution: the south wind not from the other pole', '2.9.7',
                      'tertio excludit quoddam quod videtur solutioni contrarium', '2.10.1', ibi='Auster autem ab aestiva', kids=[
                        n('Statement: the south wind blows from under the summer tropic', '2.10.1', 'primo proponit quod intendit'),
                        n('Disposition of the habitable earth', '2.10.1', 'secundo manifestat dispositionem terrae habitabilis', '2.10.2',
                          ibi='duabus enim existentibus', kids=[
                            n('Shape of the habitable earth: like a drum', '2.10.2', 'Et primo ostendit quod figura terrae habitabilis est sicut tympani'),
                            n('Exclusion of the opinion that the inhabited earth is circular', '2.10.2', 'secundo autem excludit opinionem contrariam quorundam',
                              '2.10.3', ibi='propter quod et ridicule'),
                        ]),
                        n('Origin of the south wind manifested', '2.10.1', 'tertio manifestat quod proponit', '2.10.4', ibi='quoniam autem similiter', kids=[
                            n('The south wind not from the other pole', '2.10.4', 'primo ostendit quod Auster non flat ab altero polo'),
                            n('The south wind not from the winter tropic but from the summer tropic', '2.10.4',
                              'secundo quod non flat a tropico hiemali, sed aestivo', '2.10.5', ibi='quoniam autem neque ille'),
                            n('Cause of the strength of the south wind', '2.10.4', 'tertio ostendit causam vehementiae Austri', '2.10.6', ibi='ille autem'),
                        ]),
                    ]),
                ]),
            ]),
        ]),
    ]),
])

quake = n('Earthquake', '2.13.1', 'Et primo de terremotu, qui causatur ex uento infra terram generato', b=True, kids=[
    n('Statement of the intention', '2.13.2', 'Primo dicit de quo est intentio'),
    n('Earthquake: the opinions of others and the truth', '2.13.3', 'exequitur propositum', ibi='sunt autem tradita', b=True, kids=[
        n('Earthquake in the opinions of others', '2.13.3', 'Et primo secundum opinionem aliorum', '2.13.4', b=True, kids=[
            n('The opinions and their holders enumerated', '2.13.4', 'Primo enumerat opiniones et opinantes'),
            n('The opinions pursued', '2.13.5', 'prosequitur opiniones', ibi='Anaxagoras quidem igitur', kids=[
                n("Anaxagoras's opinion: ether carried down into the earth, and its refutation", '2.13.5', 'Et primo opinionem Anaxagore', '2.13.6', kids=[
                    n("Anaxagoras's opinion stated", '2.13.6', 'Primo ponit opinionem'),
                    n("Refutation of Anaxagoras's opinion", '2.13.8', 'inprobat hanc opinionem quatuor rationibus', ibi='ad hanc quidem autem causam', kids=[
                        a('First argument', '2.13.8', 'Circa quarum primam dicit'),
                        a('Second argument', '2.13.9', 'Secundam rationem ponit ibi', ibi='et hoc uidentes'),
                        a('Third argument', '2.13.11', 'Terciam rationem ponit ibi', ibi='et dicere quidem'),
                        a('Fourth argument', '2.13.12', 'Quartam rationem ponit ibi', ibi='adhuc autem nullum reddunt'),
                    ]),
                ]),
                n("Democritus's opinion: the earth full of water", '2.13.5', 'secundo opinionem Democriti', '2.13.13', ibi='Democritus autem ait'),
                n("Anaximenes's opinion: the earth broken by drying and wetting, and its refutation", '2.13.5', 'tercio opinionem Anaximenis', '2.13.15',
                  ibi='Anaximenes autem ait', kids=[
                    n("Anaximenes's opinion narrated", '2.13.15', 'Primo narrat eam'),
                    n("Refutation of Anaximenes's opinion", '2.13.16', 'inprobat predictam opinionem tripliciter', ibi='oportebat autem', kids=[
                        a('First argument', '2.13.16', 'Primo quidem quia'),
                        a('Second argument', '2.13.17', 'Secundo ibi: adhuc autem', ibi='adhuc autem'),
                        a('Third argument', '2.13.18', 'Tercio ibi: omnino autem', ibi='omnino autem'),
                    ]),
                ]),
            ]),
        ]),
        n('Earthquake according to the truth', '2.13.3', 'secundo secundum ueritatem', '2.14.1', ibi='set quoniam manifestum', b=True, kids=[
            n('Cause of earthquake', '2.14.2', 'Et primo assignat causam terremotus', '2.14.3', b=True, kids=[
                n('The cause assigned: wind from the dry exhalation held under the earth', '2.14.3', 'primo assignat causam terremotus', '2.14.4'),
                n('The cause shown to be well assigned', '2.14.3', 'secundo ostendit causam esse bene assignatam', '2.14.5', ibi='existit enim terra', kids=[
                    n('The cause shown by reason', '2.14.5', 'Et primo per rationem', '2.14.6', kids=[
                        n('The dry exhalation as causing wind under the earth', '2.14.7', 'Primo manifestat quod exalatio sicca causet uentum infra terram'),
                        n('Wind as most able to move bodies', '2.14.8', 'ostendit quod uentus maxime habet uirtutem ad mouendum corpora',
                          ibi='si itaque hoc'),
                        n('Conclusion: the cause is neither water nor earth but wind', '2.14.9', 'inducit conclusionem principaliter intentam',
                          ibi='non igitur aqua'),
                    ]),
                    n('The cause shown by signs', '2.14.5', 'secundo per signa', '2.14.10', ibi='propter quod fiunt', kids=[
                        n('Signs taken from the winds themselves', '2.14.10', 'Et primo per signa accepta ab ipsis uentis', '2.14.11', kids=[
                            n('The sign from the winds in general: earthquakes in calm', '2.14.11', 'Primo ponit signum a uentis sumptum generaliter'),
                            n('Exclusion of an objection: earthquakes while winds blow', '2.14.12', 'excludit quandam obiectionem', ibi='quosdam autem fieri'),
                            n('The sign pursued in particulars: night and midday', '2.14.13', 'prosequitur istud signum', ibi='nocte autem'),
                        ]),
                        n('Signs taken from lower things', '2.14.10', 'secundo per signa accepta ab inferioribus rebus', '2.14.14', ibi='adhuc autem circa loca', kids=[
                            n('General signs from lower things', '2.14.14', 'Et primo ponit signa generalia', '2.14.15', kids=[
                                n('Signs taken from places', '2.14.15', 'primo ponit signa accepta a locis', '2.14.16'),
                                n('Signs taken from times', '2.14.15', 'secundo signa accepta a temporibus', '2.14.17', ibi='et uere autem et autumpno'),
                                n('Signs taken from our bodies', '2.14.15', 'tercio signa accepta a nostris corporibus', '2.14.21', ibi='oportet enim intelligere'),
                            ]),
                            n('Particular signs from lower things', '2.14.14', 'secundo quedam signa specialia', '2.14.22', ibi='signa autem horum', kids=[
                                a('First sign', '2.14.22', 'Quorum primum est'),
                                a('Second sign', '2.14.23', 'Secundum autem signum particulare ponit ibi', ibi='Argumentum autem est'),
                            ]),
                        ]),
                        n('Signs taken from things on high', '2.14.10', 'tercio a rebus in alto existentibus', '2.14.24', ibi='adhuc solem fieri caliginosum', kids=[
                            a('First sign', '2.14.25', 'Dicit ergo primo quod oportet pro signo accipere'),
                            a('Second sign', '2.14.26', 'ponit aliud signum', ibi='idem autem causa'),
                            a('Third sign', '2.14.27', 'ponit tercium signum', ibi='propter eandem autem'),
                        ]),
                    ]),
                ]),
            ]),
            n('Cause of certain accidents of earthquake', '2.14.2', 'secundo causam quorundam accidencium circa ipsum', '2.15.1',
              ibi='cum autem fortis factus fuerit', b=True, kids=[
                n('Causes of the general accidents of earthquake', '2.15.1', 'primo assignat causam generalium accidencium', '2.15.2', kids=[
                    n('Cause of the duration of earthquakes', '2.15.2', 'primo assignat causam durationis terremotuum', '2.15.3'),
                    n('Cause of certain effects of earthquake', '2.15.2', 'secundo causam quorundam effectuum', '2.15.4', ibi='facit autem et sonos', kids=[
                        n('Sounds in the earth', '2.15.4', 'Et primo sonorum qui causantur in terra', '2.15.5'),
                        n('Waters bursting from the earth', '2.15.4', 'secundo aquarum que erumpunt a terra propter terremotum', '2.15.6',
                          ibi='iam autem et aque'),
                        n('Waves in the sea', '2.15.4', 'tercio fluctuum qui fiunt in mari', '2.15.7', ibi='ubi autem simul'),
                    ]),
                    n("Cause of earthquake's diverse relation to the earth", '2.15.2', 'tercio assignat causam diuersimode habitudinis ipsius ad terram',
                      '2.15.8', ibi='secundum autem partem', kids=[
                        n('Earthquakes in a part of the earth', '2.15.8', 'Et primo quantum ad hoc quod terremotus accidunt secundum partem', '2.15.9'),
                        n('The diverse motions by which the earth is moved', '2.15.8', 'secundum quantum ad diuersos motus quibus terra mouetur', '2.15.10',
                          ibi='quando quidem igitur'),
                    ]),
                ]),
                n('Causes of certain particular accidents: fewer earthquakes in islands of the open sea', '2.15.1',
                  'secundo causam quorundam particularium', '2.15.11', ibi='in insulis autem ponticis'),
            ]),
        ]),
    ]),
])

below = n('Passions of the elements below', '1.3.1', 'in secunda de his quae accidunt in infimo, et hoc in secundo libro', '2.1.1',
          ibi='de mari autem', b=True, kids=[
    n('Principal passions below', '2.1.1', 'in prima determinat de quibusdam principalibus passionibus', b=True, kids=[
        sea,
        n('Winds and what they cause', '2.1.1', 'in secunda determinat de ventis et his quae ex eis causantur', '2.7.1',
          ibi='de spiritibus autem dicamus', b=True, kids=[
            n('The winds themselves', '2.7.1', 'in prima determinat de ipsis ventis', b=True, kids=[winds_common]),
            n('Passions caused by winds', '2.7.1', 'in secunda de quibusdam passionibus ex ventis causatis', '2.13.1',
              ibi='de agitatione autem et motu', b=True, kids=[quake]),
        ]),
    ]),
])

treatise = n('Transmutations of the elements: their principles and the passions themselves', '1.2.1',
             'hic incipit procedere ad suum propositum ostendendum', b=True, kids=[
    principles,
    n('Transmutations of the elements, in themselves and in the mixed body', '1.2.1', 'in secunda incipit de eis tractare', '1.3.1', ibi='resumentes igitur eas', b=True, kids=[
        n('Transmutations of the elements in themselves', '1.3.1',
          'in prima determinat de particularibus transmutationibus elementorum quibus secundum se transmutantur', b=True, kids=[above, below]),
    ]),
])

for top in [pro, preface, treatise]:
    up(top)
out = flatten([pro, preface, treatise], 'W', [])
(HERE / 'Mete.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print(len(out), 'nodes')
