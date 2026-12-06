"""Draft division of Aquinas on the De sensu et sensato (Sens), tractate 1. python3 -I out/Sens.py -> out/Sens.json"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARAS = json.load(open(HERE.parent / 'in/Sens.json', encoding='utf-8'))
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
        row = dict(id=nid, parent=parent, en=d['en'], la=d['la'], said=d['said'], first=d['first'],
                   ibi=d['ibi'], lectio=LECT[d['first']], broad=d['broad'])
        if d.get('arg'):
            row['arg'] = True
        if d['unsure']:
            row['unsure'] = d['unsure']
        out.append(row)
        flatten(d['kids'], nid, out)
    return out


# Aquinas's own opening (1.1.1-1.1.6): the order of the books on living things.
pro = n('Prooemium', '1.1.1', 'Sicut philosophus dicit in tertio de anima, sicut separabiles sunt res a materia, sic et quae circa intellectum sunt', b=True)
pro['id'] = 'pr'

preface = n('Preface: the matters to be treated and the need to treat them', '1.1.7',
            'Hic igitur liber, qui de sensu et sensato inscribitur, primo quidem in duas partes dividitur, in prooemium et tractatum',
            b=True, kids=[
    n('The intention: the works of living things, common and proper', '1.1.7',
      'Primo manifestat suam intentionem, ostendens de quibus sit tractandum.'),
    n('Need for this consideration', '1.1.7', 'Secundo assignat rationem, quare necessarium est de his tractari', '1.1.8',
      ibi='videntur autem maxime', kids=[
        n('The chief things in living things as common to soul and body', '1.1.8', 'Primo proponit quod intendit.'),
        n('Enumeration of the things intended', '1.1.8', 'Secundo numerat ea, de quibus est intentio', '1.1.9', ibi='puta sensus', kids=[
            n('Things of the sensitive part: sense and memory', '1.1.9',
              'et primo ponit ea quae pertinent ad sensitivum, scilicet sensum et memoriam'),
            n('Things of the motive part: anger, desire, appetite, joy, and sorrow', '1.1.10',
              'Secundo ponit illa quae pertinent ad motivum.'),
            n('Things belonging in some way to life', '1.1.13', 'Deinde ponit ea quae pertinent aliqualiter ad rationem vitae', kids=[
                a('First pair', '1.1.13', 'Primam quidem coniugationem ponit vigiliam et somnum'),
                a('Second pair', '1.1.13', 'Secundam autem ponit iuventutem et senectutem'),
                a('Third pair', '1.1.13', 'Tertiam ponit respirationem et expirationem'),
                a('Fourth pair', '1.1.13', 'Quartam ponit vitam et mortem'),
            ]),
            n('Things less chief: health and sickness', '1.1.13',
              'subiungit de quibusdam quae non sunt ita praecipua, sicut sanitas et aegritudo', kids=[
                n('Proof that health and sickness belong to the natural philosopher', '1.1.14',
                  'Et quod haec consideratio pertineat ad naturalem probat', ibi='nec enim sanitatem', kids=[
                    n('Proof by reason', '1.1.15', 'Primo quidem per rationem.'),
                    n('Proof by sign or example', '1.1.16', 'Secundo probat idem per signum sive exemplum'),
                ]),
            ]),
        ]),
        n('Proof that all these are common to soul and body', '1.1.8', 'Tertio probat propositum', '1.1.17',
          ibi='quod autem omnia dicta'),
    ]),
])

# ---- 2.1.1 Suppositions from the De anima (lect. 2)
suppositions = n('Suppositions from the De anima on sense', '1.2.1',
                 'Primo resumit quaedam, quae de sensu dicta sunt in libro de anima, quibus utendum est tamquam suppositionibus',
                 b=True, kids=[
    n('What the De anima said of sense', '1.2.1', 'Dicit enim primo, quid circa sensum in libro de anima dictum sit.', '1.2.2'),
    n('Three things assumed from the De anima', '1.2.1', 'Secundo assumit quaedam eorum', '1.2.3',
      ibi='anima autem secundum quod animal', kids=[
        n('Sense in general: every animal has sense', '1.2.3', 'quorum primum pertinet ad sensum in communi'),
        n('Senses common to all animals: touch and taste', '1.2.3',
          'secundum pertinet ad sensus qui sunt communes omnibus animalibus', '1.2.4', ibi='proprie autem secundum unumquodque'),
        n('Senses of the perfect animals: smell, hearing, and sight', '1.2.3',
          'tertium pertinet ad alios sensus, qui inveniuntur in animalibus perfectis', '1.2.6',
          ibi='sensus autem qui per exteriora', kids=[
            n('Common cause of these senses: safety', '1.2.6',
              'Et primo assignat causam, propter quam communiter huiusmodi sensus insunt omnibus talibus animalibus.'),
            n('Special cause in the more perfect animals: prudence', '1.2.6',
              'Secundo assignat causam, propter quam specialiter insunt quibusdam perfectioribus eorum', '1.2.8',
              ibi='et habentibus autem prudentiam', kids=[
                n('Prudence as the special cause', '1.2.8', 'Et primo proponit hanc causam.'),
                n('Comparison of sight and hearing as to these causes', '1.2.8',
                  'Secundo circa has causas comparat sensus adinvicem', '1.2.10', ibi='horum autem ipsorum', kids=[
                    n('The comparison stated', '1.2.10', 'Et primo ponit comparationem.'),
                    n('Proof of the comparison', '1.2.10', 'Secundo probat', '1.2.11', ibi='multas quidem', kids=[
                        n('Sight as better per se', '1.2.11', 'Et primo quod visus sit secundum se melior.'),
                        n('Hearing as better per accidens', '1.2.11', 'Secundo quod auditus sit melior per accidens', '1.2.14',
                          ibi='secundum vero accidens'),
                    ]),
                ]),
            ]),
        ]),
    ]),
])

# ---- 2.1.2.1 The sense organs (lect. 3-5)
sight_fire = n('The organ of sight, assigned to fire', '1.3.1',
               'Secundo descendit specialiter ad organum visus, circa quod a pluribus errabatur', '1.3.3',
               ibi='faciunt autem omnes visum', kids=[
    n('Refutation of the cause for assigning sight to fire', '1.3.3', 'Et primo improbat causam positionis.', kids=[
        n('The cause: fire seen to shine in the pressed and moved eye', '1.3.3',
          'Primo ponit causam, ex qua quidem movebantur ad attribuendum organum visus igni.'),
        n('A doubt about this appearance', '1.3.3', 'Secundo movet quamdam dubitationem', '1.3.4', ibi='habet autem dubitationem'),
        n('The truth on both: why the moved eye seems to shine', '1.3.3', 'Tertio determinat veritatem circa utrumque', '1.3.5',
          ibi='causa utique huiusmodi'),
    ]),
    n('Refutation of the position that sight is fire', '1.3.3', 'Secundo ipsam positionem', '1.3.9',
      ibi='quoniam autem si ignis esset', kids=[
        n('Objections to assigning sight to fire', '1.3.9', 'Et primo quantum ad hoc quod visum attribuebant igni.', kids=[
            n("Objections to Plato's opinion", '1.3.9', 'Primo proponit opinionem Platonis.', kids=[
                n("Objection to Plato's opinion: no sight in the dark", '1.3.9', 'Primo obiicit contra Platonem.'),
                n("Refutation of Plato's reply that the light is quenched in the dark", '1.3.9',
                  'Secundo removet eius responsionem', '1.3.10', ibi='dicere autem quod extinguatur'),
            ]),
            n("Empedocles's opinion: seeing by light going out", '1.3.9', 'Secundo Empedoclis', '1.3.14',
              ibi='Empedocles autem videtur'),
            n("Democritus's opinion: the organ of sight as water", '1.3.9', 'Tertio opinionem Democriti', '1.4.1',
              ibi='Democritus autem quoniam', kids=[
                n('What Democritus said well and what badly', '1.4.1',
                  'Primo ostendit in quo Democritus bene dixerit et in quo male.'),
                n('Objection to what Democritus said badly: seeing as an image appearing in the eye', '1.4.1',
                  'Secundo prosequitur illud in quo male dixit', '1.4.5', ibi='incongruum autem est'),
                n('What Democritus said well: the organ of sight as of water', '1.4.1',
                  'Tertio prosequitur illud, in quo bene dixit', '1.4.6', ibi='quod visus namque', kids=[
                    n('Necessity of the organ of sight being of water', '1.4.6', 'Et primo proponit necessitatem.'),
                    n('Signs that the organ of sight is of water', '1.4.6', 'Secundo manifestat per signa', '1.4.7',
                      ibi='et hoc est et ipsis operibus', kids=[
                        a('First sign', '1.4.7', 'quorum primum est, quod si oculi destruantur'),
                        a('Second sign', '1.4.7', 'Secundum est, quod in oculis embryonum'),
                        a('Third sign', '1.4.7', 'Tertium signum est'),
                    ]),
                ]),
            ]),
        ]),
        n('Objections to seeing by sending something out', '1.3.9',
          'Secundo quantum ad hoc quod ponebant visum videre extramittendo', '1.4.8', ibi='irrationale vero omnino est', kids=[
            n('Two opinions that we see by sending something out', '1.4.8',
              'Primo proponit duas opiniones ponentium quod videmus extramittendo.'),
            n('Refutation of the second opinion: inner light joined to outer light', '1.4.8', 'Secundo improbat alteram illarum',
              '1.4.10', ibi='isto enim melius est', kids=[
                a('First argument', '1.4.10', 'Primo quidem, quia inutiliter et vane aliquid ponitur.'),
                a('Second argument', '1.4.11', 'Deinde cum dicit sed hoc improbat coniunctionem luminis interioris ad exterius',
                  ibi='sed hoc'),
            ]),
        ]),
    ]),
])

organs = n('The sense organs', '1.3.1', 'Et primo quantum ad organum sensuum.', b=True, kids=[
    n("Refutation of other philosophers' accounts of the sense organs", '1.3.1',
      'Primo attribuit organum sensuum elementis, improbando sermones aliorum.', b=True, kids=[
        n("The ancients' assignment of the sense organs to the elements, in general", '1.3.1',
          'Primo tangit in generali, quomodo antiqui attribuebant organa sensuum elementis.'),
        sight_fire,
    ]),
    n('What is truer about the sense organs', '1.3.1', 'Secundo determinando id quod verius esse potest', '1.5.1',
      ibi='quod quidem igitur', b=True, kids=[
        n('The truth on vision and its organ', '1.5.1', 'hic determinat veritatem', kids=[
            n('How vision comes about', '1.5.1', 'Primo manifestat qualiter visio fiat secundum suam sententiam.'),
            n('Cause of the organ of sight being of water', '1.5.1',
              'Secundo ex hoc reddit causam eius quod supra positum est de organo visus', '1.5.5', ibi='et rationabiliter'),
            n('A sign of this cause', '1.5.1', 'Tertio manifestat causam illam per signum', '1.5.7',
              ibi='et hoc etiam ab accidentibus'),
        ]),
        n('Assignment of the sense organs to the elements', '1.5.8', 'accedit ad principale propositum', ibi='igitur si',
          unsure='1.3.1 announces only "determinando id quod verius"; this second part rests on 1.5.8 "accedit ad principale propositum" alone',
          kids=[
            n('Organs of the senses not necessary to the animal', '1.5.8',
              'Et primo quantum ad organa sensuum non necessariorum.', kids=[
                n('These organs fitted to the elements', '1.5.8', 'Primo adaptat organa sensuum elementis.'),
                n('Proof about the organ of smell', '1.5.8', 'Secundo manifestat quod dixerat', '1.5.10',
                  ibi='quod enim actu odoratur', kids=[
                    n('The organ of smell as in potency to what odour is in act', '1.5.10',
                      'Primo ostendit odorativum esse in actu ignis.'),
                    n('Place of the organ of smell: about the brain', '1.5.10',
                      'Secundo concludit quale debeat esse organum odoratus', '1.5.11', ibi='propter quod et circa cerebrum'),
                    n('Likeness of the organ of smell to the organ of sight', '1.5.10',
                      'Tertio ostendit similitudinem organi odoratus ad organum visus', '1.5.12', ibi='oculi autem generatio'),
                ]),
            ]),
            n('Organs of the necessary senses: touch and taste', '1.5.8',
              'Secundo quantum ad organa sensuum necessariorum', '1.5.15', ibi='tactivum autem', kids=[
                n('Element of the organs of touch and taste: earth', '1.5.15',
                  'Et primo ostendit quae cuique elemento sunt attribuenda.'),
                n('Place of the organs of touch and taste: near the heart', '1.5.15', 'Secundo in quo loco sint sita', '1.5.16',
                  ibi='et ideo iuxta cor'),
            ]),
        ]),
    ]),
])

# ---- 2.1.2.2 The sensibles (lect. 6-14)
colour = n('Colour', '1.6.4', 'Et primo de colore.', b=True, kids=[
    n('What colour is', '1.6.4', 'Prima autem pars dividitur in duas partes.', b=True, kids=[
        n('Principles of colour', '1.6.4', 'Primo proponit principia coloris.', kids=[
            n('The formal principle: light', '1.6.4', 'Primo ergo tangit principium formale, scilicet lumen.'),
            n('The material principle: the transparent', '1.6.4', 'Secundo principium materiale, scilicet perspicuum', '1.6.6',
              ibi='quod autem dicimus'),
        ]),
        n('Definition of colour from its principles', '1.6.4', 'Secundo investigat coloris definitionem ex huiusmodi principiis',
          '1.6.11', ibi='quemadmodum ergo et corporum', kids=[
            n('The genus of colour', '1.6.11', 'Et primo investigat genus.'),
            n('The difference of colour', '1.6.11', 'Secundo differentiam', '1.6.14', ibi='sed eamdem naturam'),
            n('Definition of colour concluded', '1.6.11', 'Tertio definitionem concludit', '1.6.17', ibi='quare color utique etiam', kids=[
                n('Definition of colour in bodies coloured from within', '1.6.17',
                  'Et primo in his quae per se colorantur interius.'),
                n('Definition of colour in bodies coloured from without', '1.6.17', 'Secundo in his quae colorantur ab exteriori',
                  '1.6.18', ibi='et ipsorum autem perspicuorum'),
            ]),
        ]),
    ]),
    n('Species of colours', '1.6.4', 'In secunda parte determinat de differentiis colorum', '1.7.1',
      ibi='est ergo inesse perspicuo', b=True, kids=[
        n('The extreme colours: white and black', '1.7.1', 'Et primo quantum ad colores extremos.'),
        n('The intermediate colours', '1.7.1', 'Secundo quantum ad colores medios', '1.7.2', ibi='de aliis autem coloribus', kids=[
            n('Generation of intermediate colours in appearance', '1.7.2',
              'In prima ponit quosdam modos generationis distinctionis colorum mediorum, non secundum ipsorum existentiam, sed secundum apparentiam.',
              kids=[
                n('Two ways of generation in appearance', '1.7.2',
                  'Primo ponit duos modos generationis et distinctionis mediorum colorum secundum apparentiam.', kids=[
                    n('First way: white and black set side by side', '1.7.2',
                      'Prima pars dividitur in duas, secundum duos modos, quos ponit.', kids=[
                        n('Generation of intermediate colours from white and black side by side', '1.7.2',
                          'Primo ponit generationem colorum mediorum.', '1.7.3'),
                        n('Distinction of these colours by proportion', '1.7.2', 'Secundo assignat distinctionem ipsorum', '1.7.4',
                          ibi='multos autem proportione', kids=[
                            n('Cause of the distinction: diverse proportion of white and black', '1.7.4',
                              'Et primo assignat causam distinctionis mediorum colorum ex diversa proportione albi et nigri.'),
                            n('Cause why some intermediate colours are pleasant and some not', '1.7.4',
                              'Secundo assignat causam quare quidam colores medii sunt delectabiles, et quidam non', '1.7.7',
                              ibi='et eodem itaque modo', kids=[
                                a('First reason', '1.7.7', 'Dicit ergo primo, quod ex quo medii colores distinguuntur'),
                                a('Second reason', '1.7.7', 'Secundam ponit, ibi, vel etiam omnes colores', '1.7.8',
                                  ibi='vel etiam omnes colores'),
                            ]),
                        ]),
                    ]),
                    n('Second way: one colour seen through another', '1.7.2', 'Secunda pars incipit ibi, unus autem apparere', '1.7.9',
                      ibi='unus autem apparere', kids=[
                        n('Generation of intermediate colours by one seen through another', '1.7.9',
                          'Et primo assignat generationem colorum mediorum.'),
                        n('Distinction of these colours', '1.7.9', 'Secundo distinctionem ipsorum', '1.7.10',
                          ibi='multi autem et sic erunt'),
                    ]),
                ]),
                n('Comparison of the two ways', '1.7.2', 'Secundo comparat illos modos adinvicem', '1.8.1',
                  ibi='dicere autem sicut antiqui', kids=[
                    n("Refutation of the ancients' position that colour is an outflow", '1.8.1',
                      'Primo excludit quamdam positionem, ex qua procedebat unus praedictorum modorum.'),
                    n('The two ways compared', '1.8.1', 'Secundo comparat praedictos modos adinvicem', '1.8.4',
                      ibi='in his autem quae secus invicem'),
                    n('How far each way may be upheld: as to appearance', '1.8.1',
                      'Tertio ostendit quantum ad quid utrique praedictorum modorum sustineri possint', '1.8.8',
                      ibi='quare si non contingit'),
                ]),
            ]),
            n('True generation of intermediate colours by mixture', '1.7.2',
              'Secundo assignat veram generationem mediorum colorum secundum suam naturam', '1.8.9',
              ibi='si autem commixtio est corporum', kids=[
                n('Generation of intermediate colours by mixture', '1.8.9', 'Et primo determinat generationem mediorum colorum.', kids=[
                    n('Mixture of bodies', '1.8.9', 'praemittit primo de mixtione corporum adinvicem'),
                    n('Mixture of colours', '1.8.9', 'subiungit secundo de mixtione colorum', '1.8.11',
                      ibi='simul autem quae sit necessitas'),
                ]),
                n('Distinction of intermediate colours by mixture', '1.8.9',
                  'Secundo assignat rationem distinctionis ipsorum secundum istum modum generationis', '1.8.12',
                  ibi='multi autem erunt'),
            ]),
        ]),
    ]),
])

savour = n('Savour', '1.6.4', 'Secundo de sapore', '1.9.1', ibi='de odore vero et sapore', b=True, kids=[
    n('The intention: odour and savour', '1.9.1', 'Et primo dicit de quo est intentio.', b=True, kids=[
        n('Why odour and savour are treated together', '1.9.1', 'Prima quidem, quare coniunctim de eis sit agendum'),
        n('Why savour is treated before odour', '1.9.2',
          'Deinde cum dicit manifestius autem assignat causam, quare prius dicendum est de sapore quam de odore.',
          ibi='manifestius autem'),
    ]),
    n('Savour determined', '1.9.1', 'Secundo exequitur propositum', '1.9.4', ibi='igitur aquae natura', b=True, kids=[
        n('The truth on savour', '1.9.4', 'Et primo determinat de sapore secundum veritatem.', b=True, kids=[
            n('The nature of savour', '1.9.4', 'In prima determinat quae sit natura saporis.', b=True, kids=[
                n('Refutation of opinions on the generation of savours', '1.9.4',
                  'Primo excludit opiniones quasdam circa generationem saporum.', b=True, kids=[
                    n('Three opinions on the generation of savours', '1.9.4', 'Primo ponit tres opiniones circa generationem saporum.',
                      '1.9.5', kids=[
                        a('First opinion', '1.9.6', 'Empedocles enim dixit, quod omnes sapores sunt actu in ipsa aqua'),
                        a('Second opinion', '1.9.6', 'Secunda opinio fuit Democriti et Anaxagorae'),
                        a('Third opinion', '1.9.6', 'Tertia opinio est dicentium'),
                    ]),
                    n('Refutation of the three opinions', '1.9.4', 'Secundo improbat eas', '1.9.7', ibi='horum autem, sicut Empedocles', kids=[
                        n("Refutation of Empedocles's opinion", '1.9.7', 'Et primo opinionem Empedoclis'),
                        n("Refutation of Democritus's and Anaxagoras's opinion", '1.9.8',
                          'Secundo cum dicit similiter autem improbat secundam opinionem Democriti et Anaxagorae.', ibi='similiter autem'),
                        n('Refutation of the opinion that savours come from heat alone', '1.9.9',
                          'improbat tertiam opinionem dicentium, quod sapores causantur ex mutatione aquae a solo calido', ibi='quod quidem'),
                    ]),
                ]),
                n('The truth on the generation of savours', '1.9.4', 'Secundo determinat veritatem', '1.10.1',
                  ibi='apparent autem sapores', b=True, kids=[
                    n('Cause of the generation of savours', '1.10.1', 'Primo assignat causam generationis saporum.', kids=[
                        n('Savour as of earth, not of water alone', '1.10.1',
                          'Primo ostendit quod sapor est terrae et non solum aquae, ut antiqui ponebant.', kids=[
                            n('The point stated: the savours in fruits are in the earth', '1.10.1', 'Primo proponit quod intendit.'),
                            n('Signs that savour is of earth', '1.10.1', 'Secundo manifestat propositum', '1.10.2',
                              ibi='quare multi antiquorum', kids=[
                                a('First sign', '1.10.2', 'Quorum primum sumitur secundum dictum'),
                                a('Second sign', '1.10.4', 'Secundum signum ponit ibi rationabiliter itaque', ibi='rationabiliter itaque'),
                            ]),
                        ]),
                        n('The moist of water changed to savours by the earthy dry', '1.10.1',
                          'Secundo ostendit quod aqua immutatur a sicco terrestri ad sapores', '1.10.5', ibi='pati enim', kids=[
                            n('Proof that the moist is acted on by the earthy dry', '1.10.5', 'Et primo probat propositum.'),
                            n('Answer to an objection: action and passion by contrariety', '1.10.5',
                              'Secundo excludit quamdam obiectionem', '1.10.7', ibi='qua quidem igitur'),
                        ]),
                        n('Conclusion: the cause of the generation of savours', '1.10.1',
                          'Tertio concludit causam generationis saporum', '1.10.12', ibi='quemadmodum igitur qui lavant'),
                    ]),
                    n('Definition of savour', '1.10.1', 'Secundo definit saporem', '1.10.13', ibi='et hoc est sapor'),
                    n('Savour as in neither the moist nor the dry alone', '1.10.1', 'Tertio manifestat quod dixerat', '1.10.15',
                      ibi='quoniam autem non omnis sicci', kids=[
                        n('Savour founded in the moist and the dry together', '1.10.15',
                          'Primo ostendit quod sapor fundatur simul in humido et sicco.'),
                        n('Proof that savour is an affection of nourishment', '1.10.15', 'Secundo probat quoddam quod supposuerat',
                          '1.10.16', ibi='et sunt oblati cibi'),
                        n('Confirmation of the proof', '1.10.15', 'Tertio probationem manifestat', '1.10.18', ibi='oportet quidem', kids=[
                            n('All things nourished by the sweet', '1.10.18',
                              'Et primo quantum ad hoc, quod dixit omnia nutriri dulci.'),
                            n('Other savours mixed into nourishment', '1.10.18',
                              'Secundo quantum ad hoc quod dixerat de commixtione aliorum', '1.10.19', ibi='commiscetur autem'),
                        ]),
                    ]),
                ]),
            ]),
            n('Species of savours', '1.9.4', 'In secunda determinat de speciebus saporum', '1.11.1',
              ibi='quemadmodum autem colores', b=True, kids=[
                n('Generation of intermediate savours in general', '1.11.1',
                  'Primo ostendit in communi generationem mediorum saporum.'),
                n('Diversity of intermediate savours', '1.11.1', 'Secundo ostendit quomodo medii sapores diversificantur', '1.11.2',
                  ibi='et secundum proportionem', kids=[
                    n('Intermediate savours as pleasant and unpleasant', '1.11.2',
                      'Et primo quantum ad differentiam delectabilis et indelectabilis.'),
                    n('Names of the intermediate savours', '1.11.2', 'Secundo quantum ad nomina', '1.11.3', ibi='qui quidem ergo pinguis'),
                    n('Number of the intermediate savours, by likeness to colours', '1.11.2',
                      'Tertio quantum ad numerum, per similitudinem ad colores', '1.11.5', ibi='fere enim aequales'),
                ]),
                n('Bitter and sweet compared, as black and white', '1.11.1',
                  'Tertio ostendit quomodo album et nigrum se habeant adinvicem', '1.11.6', ibi='et quemadmodum nigrum',
                  unsure='the division names white and black; 1.11.6 has him compare bitter to sweet'),
            ]),
        ]),
        n('Refutation of false positions on the nature of savour', '1.9.4',
          'Secundo excludit falsas positiones quorumdam de natura saporis', '1.11.7', ibi='Democritus autem', b=True, kids=[
            n('Refutation in general, as to all sensibles', '1.11.7', 'Primo in generali quantum ad omnia sensibilia.', kids=[
                n("Objection to the ancients' reducing all sensibles to tangible qualities", '1.11.7',
                  'Primo improbat opinionem antiquorum, quantum ad hoc quod reducebant omnia sensibilia ad qualitates tangibiles'),
                n('Objection to their using common sensibles as proper ones', '1.11.7',
                  'secundo quantum ad hoc quod reducebant sensibilia propria ad sensibilia communia', '1.11.8',
                  ibi='amplius autem communibus'),
            ]),
            n('Refutation in particular, as to savours', '1.11.7', 'Secundo in speciali, quantum ad sapores', '1.11.9',
              ibi='quidam autem proprie', kids=[
                n("Democritus's opinion: savours reduced to figures", '1.11.9', 'Et primo narrat eas.'),
                n("Refutation of Democritus's opinion on savours", '1.11.9', 'Secundo improbat', '1.11.10', ibi='quamvis autem nullius', kids=[
                    a('First argument', '1.11.10', 'improbat praedictam opinionem de saporibus tribus rationibus'),
                    a('Second argument', '1.11.11', 'Secundam rationem ponit ibi amplius sensibilia', ibi='amplius sensibilia'),
                    a('Third argument', '1.11.13', 'Tertiam rationem ponit ibi amplius et quae', ibi='amplius et quae'),
                ]),
            ]),
        ]),
    ]),
])

odour = n('Odour', '1.6.4', 'Tertio de odore', '1.12.1', ibi='eodem autem modo oportet intelligere', b=True, kids=[
    n('Odour in itself', '1.12.1', 'In prima determinat de odoribus.', b=True, kids=[
        n('Generation and nature of odour', '1.12.1', 'Primo determinat generationem et naturam odoris.', b=True, kids=[
            n('The passive in the generation of odour', '1.12.1', 'Primo manifestat quid sit passivum in generationem odorum.', kids=[
                n('The point stated: a passive and an active in odour as in savour', '1.12.1', 'Primo proponit quod intendit.'),
                n('The genus common to air and water, receptive of odour', '1.12.1', 'Secundo exponit quod dixerat', '1.12.2',
                  ibi='commune autem his'),
                n('Proof that water as well as air receives odour', '1.12.1', 'Tertio probat', '1.12.3', ibi='non enim solum', kids=[
                    n('Proof from animals that smell in water', '1.12.3', 'Et primo inducit huius probationem.'),
                    n('The proper recipient of odour concluded', '1.12.3', 'Secundo concludit quid sit proprium susceptivum odoris',
                      '1.12.4', ibi='si quis ergo'),
                ]),
            ]),
            n('The active in the generation of odour: the savoury dry', '1.12.1', 'Secundo quid sit activum', '1.12.5',
              ibi='quoniam vero ab enchymo', kids=[
                n('Proof from things that have and lack odour', '1.12.5',
                  'Primo quidem per ea quae habent vel non habent odorem.', kids=[
                    a('First instance', '1.12.5', 'Primo enim elementa omnia, scilicet ignis, aqua, terra, carent odore'),
                    a('Second instance', '1.12.6', 'Secundo manifestat idem in lapidibus et lignis'),
                    a('Third instance', '1.12.7', 'Tertio manifestat idem in metallis'),
                ]),
                n("Proof from others' opinions on odour", '1.12.5', 'Secundo per diversas opiniones quorumdam de odore', '1.12.8',
                  ibi='videtur autem quibusdam', kids=[
                    n("Others' opinions: odour as smoky exhalation or vapour", '1.12.8',
                      'ostendit quod enchymum sit activum odoris per opiniones aliorum'),
                    n('Refutation of odour as smoke or vapour', '1.12.8', 'Secundo excludit eas', '1.12.10', ibi='sed neutrum horum', kids=[
                        a('First argument', '1.12.10', 'excludit praedictas positiones duabus rationibus'),
                        a('Second argument', '1.12.11', 'Secundam rationem ponit ibi amplius evaporatio', ibi='amplius evaporatio'),
                    ]),
                    n('Conclusion: odour as the moist affected by the savoury dry', '1.12.8', 'Tertio concludit propositum', '1.12.12',
                      ibi='quoniam ergo'),
                ]),
                n('Proof from the affinity of odour to savour', '1.12.5', 'Tertio per affinitatem odoris ad saporem', '1.12.13',
                  ibi='adhuc autem siquidem', kids=[
                    n('Odours proportioned to savours', '1.12.13', 'Primo proponit dicens'),
                    n('Odours named as savours are', '1.12.14', 'sed adhuc manifestat propositum adaptando odores saporibus',
                      ibi='sed adhuc'),
                    n('The affinity proved from what impedes both', '1.12.15',
                      'Probat praedictam affinitatem per impedimenta saporis et odoris', ibi='et propter'),
                ]),
            ]),
        ]),
        n('Species of odour', '1.12.1', 'Secundo determinat species ipsius', '1.13.1', ibi='species autem odorabilis', b=True, kids=[
            n('The diverse species of odour', '1.13.1', 'Primo determinat diversas species odoris.', kids=[
                n('Two species of odour', '1.13.1', 'Primo proponit esse aliquas species odoris.'),
                n('Odours following the species of savours', '1.13.1',
                  'Secundo determinat de speciebus odoris per convenientiam ad species saporum', '1.13.2',
                  ibi='hoc quidem enim est secundum sapores'),
                n('Odours of themselves pleasant or unpleasant', '1.13.1', 'Tertio determinat species, quae sunt odoris secundum se',
                  '1.13.4', ibi='quidam autem secundum ipsos', kids=[
                    n('This species of odour', '1.13.4', 'Et primo ponit huiusmodi species odoris.', kids=[
                        n('Odours pleasant of themselves, as of flowers', '1.13.4', 'Primo proponit quid intendit.'),
                        n('Proof that such odours please of themselves', '1.13.4', 'Secundo probat propositum', '1.13.5',
                          ibi='nihil enim magis'),
                        n('Answer to an objection from their mixing with food', '1.13.4', 'Tertio excludit obiectionem contrariam',
                          '1.13.7', ibi='qui autem nunc commiscent'),
                    ]),
                    n('Animals perceiving this species: man alone', '1.13.4',
                      'Secundo ostendit a quibus animalibus percipiantur', '1.13.8', ibi='hoc quidem igitur odorabile', kids=[
                        n('This odour as proper to man', '1.13.8', 'Primo proponit quid intendit.'),
                        n("Cause: the size and moisture of man's brain", '1.13.8', 'Secundo assignat causam dictorum', '1.13.9',
                          ibi='causa autem est'),
                        n('Answer to an objection from food', '1.13.8', 'Tertio excludit obiectionem', '1.13.10', ibi='cibus'),
                    ]),
                ]),
            ]),
            n('The manner of smelling', '1.13.1', 'Secundo determinat modum odorandi', '1.13.11',
              ibi='et propter hoc fit per respirationem', kids=[
                n('Smelling in breathing animals', '1.13.11', 'Et primo in hominibus et in aliis animalibus respirantibus.', kids=[
                    n('Smelling by breathing, stated', '1.13.11', 'Primo proponit quod intendit.'),
                    n('Cause of smelling by breathing in men', '1.13.11', 'Secundo assignat causam propositam quantum ad homines',
                      '1.13.12', ibi='ascendentibus namque'),
                    n('Cause of smelling by breathing in other animals', '1.13.11', 'Tertio quantum ad alia animalia', '1.13.14',
                      ibi='aliis vero'),
                ]),
                n('Smelling in animals that do not breathe', '1.13.11', 'Secundo in animalibus non respirantibus', '1.14.1',
                  ibi='quae vero non respirant', kids=[
                    n('What is manifest: that they smell', '1.14.1',
                      'Primo ostendit quid circa huiusmodi animalia sit manifestum.'),
                    n('What is doubtful: how they smell', '1.14.1', 'Secundo quid circa ea sit dubium', '1.14.3', ibi='quomodo autem', kids=[
                        n('The doubt raised', '1.14.3', 'Primo movet dubitationem.'),
                        n('Solution to the doubt: the same sense, but not in the same way', '1.14.3', 'Secundo solvit', '1.14.5',
                          ibi='sed non forte eodem'),
                        n('The solution shown by a likeness', '1.14.3', 'Tertio manifestat solutionem magis per simile', '1.14.7',
                          ibi='similiter autem et aliorum'),
                    ]),
                ]),
            ]),
        ]),
    ]),
    n('Comparison of smell with the other senses', '1.12.1', 'In secunda comparat sensum odoratus ad alios sensus', '1.14.10',
      ibi='videtur autem sensus, qui est odorandi', b=True, kids=[
        n('The truth: smell as a mean between the other senses', '1.14.10', 'Et primo determinat veritatem.'),
        n('Refutation of an error: animals nourished by odours', '1.14.10', 'Secundo excludit errorem', '1.14.12',
          ibi='quod autem quidam', kids=[
            n("Some Pythagoreans' opinion that some animals are nourished by odours", '1.14.12',
              'Primo narrat erroneam opinionem.'),
            n("Refutation of the Pythagoreans' opinion", '1.14.12', 'Secundo improbat eam', '1.14.13', ibi='primum quidem enim', kids=[
                a('First argument', '1.14.13', 'improbat praedictam opinionem duabus rationibus'),
                a('Second argument', '1.14.15', 'Secundam rationem ponit ibi, cum his', ibi='cum his'),
            ]),
            n('Reply to a tacit objection', '1.14.12', 'Tertio respondet tacitae obiectioni', '1.14.16', ibi='quod quidem igitur'),
        ]),
    ]),
])

sensibles = n('The sensibles', '1.3.1', 'Secundo, quantum ad sensibilia', '1.6.1', ibi='de sensibilibus autem his', b=True, kids=[
    n('The intention: what each proper sensible is in itself', '1.6.1', 'Et primo dicit de quo est intentio.', b=True, kids=[
        n('The proper sensibles as the matter intended', '1.6.1', 'Primo proponit intentum'),
        n('The intention explained: the sensible in act and in potency', '1.6.1', 'secundo manifestat quod dixerat', '1.6.3',
          ibi='est quidem igitur unumquodque'),
    ]),
    n('The proper sensibles determined: colour, savour, and odour', '1.6.1', 'Secundo exequitur propositum', '1.6.4',
      ibi='quemadmodum igitur dictum est de lumine', b=True, kids=[colour, savour, odour]),
])

# ---- 2.1.3 Questions (lect. 15-19)
q1 = n('Whether sensible qualities are divided to infinity', '1.15.1',
       'primo movet quamdam quaestionem circa ipsa sensibilia', b=True, kids=[
    n('Statement of the question on the division of sensible qualities', '1.15.1', 'Primo movet quaestionem'),
    n('Arguments on the division of sensible qualities', '1.15.2', 'Deinde cum dicit aut impossibile obiicit ad quaestionem motam.',
      ibi='aut impossibile',
      unsure='1.15.1 drops the second member ("Primo movet quaestionem, ibi, aut impossibile"); this part rests on 1.15.2', kids=[
        n('Argument that sensible qualities are not divided to infinity', '1.15.2',
          'Et primo ad ostendendum quod qualitates sensibiles non dividuntur in infinitum.'),
        n('Arguments that sensible qualities are divided to infinity', '1.15.2', 'Secundo ad oppositum', '1.15.4',
          ibi='si enim non sic', kids=[
            a('First argument', '1.15.4', 'obiicit ad oppositum duabus rationibus'),
            a('Second argument', '1.15.5', 'Secundam rationem ponit ibi, amplius quoniam', ibi='amplius quoniam'),
        ]),
        n('Refutation of a solution by indivisible magnitudes', '1.15.2', 'Tertio excludit quamdam solutionem', '1.15.7',
          ibi='sed si haec habent sic'),
    ]),
    n('Solution to the question on the division of sensible qualities', '1.15.1', 'Tertio solvit', '1.15.8',
      ibi='de solutione autem eorum', kids=[
        n('Formal division of sensible qualities: finite species', '1.15.8',
          'Et primo agit de formali divisione earum quae est generis in species.'),
        n('Quantitative division of sensible qualities', '1.15.8', 'Secundo de divisione quantitativa', '1.15.9',
          ibi='continuum quidem igitur', kids=[
            n('Suppositions for the solution', '1.15.9', 'Et primo praesupponit quaedam.', kids=[
                a('First supposition', '1.15.9', 'Quorum primum est quod continuum quodammodo dividitur in infinita'),
                a('Second supposition', '1.15.9', 'Secunda suppositio est quod id quod non est secundum se continuum'),
            ]),
            n('The solution as to sensing and as to the sensibles', '1.15.9', 'Secundo procedit ad solvendum', '1.15.10',
              ibi='quoniam igitur passiones', kids=[
                n('Division to infinity as to sensing', '1.15.10',
                  'primo inquirit de divisione in infinitum quantum ad ipsum sentire', kids=[
                    n('Sensing of parts existing in the whole', '1.15.10',
                      'Primo inquirit utrum sentire procedat in infinitum secundum partes existentes in toto.'),
                    n('Sensing of separated parts', '1.15.10', 'Secundo, utrum secundum partes separatas', '1.15.13',
                      ibi='separatae', kids=[
                        n('Separated parts not sensible to infinity, on the side of the parts', '1.15.13',
                          'Et primo ex parte ipsarum partium.'),
                        n('Separated parts not sensible to infinity, on the side of the sense', '1.15.13',
                          'Secundo ex parte ipsius sensus', '1.15.14', ibi='quinimmo'),
                    ]),
                ]),
                n('Conclusion as to the sensibles: parts finite in number', '1.15.10',
                  'Secundo excludit propositum, quantum ad ipsa sensibilia', '1.15.16', ibi='cum autem utique'),
            ]),
        ]),
    ]),
])

q2 = n('Whether the sensible reaches the medium before the sense', '1.15.1',
       'Secundo movet aliam circa immutationem sensus a sensibili', '1.16.1', ibi='obiiciet utique aliquis', b=True, kids=[
    n("Statement of the question on the sensible's passage through the medium", '1.16.1', 'Primo movet quaestionem.'),
    n("Arguments on the sensible's passage through the medium", '1.16.1', 'Secundo argumentatur ad ipsam', '1.16.3',
      ibi='quemadmodum et Empedocles', kids=[
        n('Arguments for the false side: the sensible reaches the medium first', '1.16.3',
          'Et primo argumentatur ad partem falsam quaestionis.', kids=[
            n("Argument from Empedocles's authority", '1.16.3', 'primo per auctoritatem Empedoclis'),
            n('Argument from reason', '1.16.4', 'argumentatur ad idem per rationem', ibi='putabitur autem'),
        ]),
        n('Refutation of an insufficient solution: sensing as without becoming', '1.16.3',
          'Secundo excludit quamdam falsam solutionem', '1.16.5', ibi='et si omne simul'),
    ]),
    n("Solution to the question on the sensible's passage through the medium", '1.16.1', 'Tertio solvit', '1.16.13',
      ibi='vel circa sonum', kids=[
        n('Differences of sight from hearing and smell', '1.16.13',
          'Primo namque assignat differentiam visus ad auditum et odoratum.', kids=[
            a('First difference', '1.16.13', 'Dicit ergo primo, quod rationabile est hoc accidere circa sonum et odorem'),
            a('Second difference', '1.16.13', 'Secunda incipit, ibi, omnino autem, nec similiter', '1.16.21',
              ibi='omnino autem, nec similiter'),
        ]),
        n('Answer to an objection: illumination as sudden', '1.16.13', 'Secundo excludit obiectionem', '1.16.29',
          ibi='rationabiliter autem'),
    ]),
])

q3 = n('Whether two senses can sense at once', '1.15.1', 'Tertio movet tertiam circa ipsum sensum', '1.17.1',
       ibi='est autem quaedam obiectio', b=True, kids=[
    n('Statement of the question on sensing at once', '1.17.1', 'Primo movet quaestionem.', b=True),
    n('Objections for the false side: that two senses cannot sense at once', '1.17.1', 'Secundo obiicit ad partem falsam', '1.17.2',
      ibi='si autem semper', b=True, kids=[
        n('Arguments that two senses cannot sense at once', '1.17.2', 'Et primo ponit rationes ad hoc ostendendum.', kids=[
            a('First argument', '1.17.2', 'quarum prima accipitur ex immutationibus sensibilium'),
            a('Second argument', '1.17.2', 'secunda ex parte ipsius sensus', '1.17.6', ibi='adhuc si magis'),
            a('Third argument', '1.17.2', 'tertia ex contrarietate sensibilium', '1.18.1', ibi='amplius contrariorum'),
        ]),
        n('Refutation of a false solution: an imperceptible time', '1.17.2',
          'Secundo excludit quamdam falsam solutionem, per quam hoc sustinebatur', '1.18.5', ibi='quod autem dicunt', kids=[
            n('The false solution: consonant sounds reaching the hearing in an imperceptible time', '1.18.5', 'Et primo narrat eam.'),
            n('Refutation of the false solution', '1.18.5', 'Secundo improbat', '1.18.6', ibi='aut hoc non est verum', kids=[
                n('Denial of its supposition: no time is imperceptible', '1.18.6',
                  'Primo interimit id quod praedicta solutio supponit.'),
                n('Proof that no time is imperceptible', '1.18.7', 'Deinde cum dicit si enim probat quod dixerat duabus rationibus.',
                  ibi='si enim', kids=[
                    a('First argument', '1.18.7', 'Circa quarum primam considerandum est'),
                    a('Second argument', '1.18.8', 'Secundam rationem ponit ibi, amplius nec', ibi='amplius nec'),
                ]),
                n('The truth: all things sensible, though not seen as great as they are', '1.18.14',
                  'Consequenter cum dicit omnia quidem ostendit quid sit verum circa praedicta.', ibi='omnia quidem',
                  unsure='1.18.6 announces three parts but its text runs "Secundo probat quod dixerat, ibi, omnia quidem igitur"; '
                         'the proof taken from 1.18.7 ("si enim") and this third part from 1.18.14'),
            ]),
        ]),
    ]),
    n('The truth on sensing at once', '1.17.1', 'Tertio determinat veritatem', '1.19.1', ibi='de prius autem dicta obiectione',
      b=True, kids=[
        n('Inquiry into the truth on sensing at once', '1.19.1', 'Primo inquirit veritatem praedictae quaestionis.', kids=[
            n('The question resumed: whether diverse things are sensed at once', '1.19.1', 'Primo proponit quod intendit.'),
            n('How the animal senses diverse sensibles at once', '1.19.1', 'Secundo exequitur propositum', '1.19.2',
              ibi='primum quidem igitur', kids=[
                n('A false way: sensing by diverse parts of the soul', '1.19.2', 'Primo proponit quemdam modum falsum.'),
                n('Refutation of the false way', '1.19.2', 'Secundo improbat ipsum', '1.19.3', ibi='vel quoniam primum', kids=[
                    n('Its consequence: one sense divided into parts of one species', '1.19.3',
                      'Primo ostendit quod sequeretur etiam quod unus sensus, puta visus, dividatur in plures partes.'),
                    n('Impossibility of one sense so divided', '1.19.3', 'Secundo ostendit hoc esse impossibile', '1.19.4',
                      ibi='si autem quemadmodum', kids=[
                        a('First argument', '1.19.4', 'improbat quod dictum est duabus rationibus'),
                        a('Second argument', '1.19.5', 'Secundam rationem ponit ibi, amplius et', ibi='amplius et'),
                    ]),
                    n('Impossibility of the false way as to diverse senses', '1.19.3',
                      'Tertio ostendit quia etiam non est possibile quantum ad diversos sensus', '1.19.6', ibi='si autem hoc'),
                ]),
                n('The true way: one indivisible part of the soul', '1.19.2', 'Tertio proponit modum verum', '1.19.8',
                  ibi='igitur secundum quod indivisibile', kids=[
                    a('First way', '1.19.8', 'Quorum primum breviter et obscure ponit'),
                    a('Second way', '1.19.9', 'Secundum modum ponit ibi, vel quemadmodum', ibi='vel quemadmodum'),
                ]),
            ]),
        ]),
        n('Proof of a supposition: everything sensible is a magnitude', '1.19.1',
          'Secundo probat quoddam, quod in praecedentibus supposuerat', '1.19.14', ibi='quod autem sensibile omne'),
        n('Summary of the book, joined to what follows', '1.19.1', 'Tertio epilogat quae in hoc libro dicta sunt', '1.19.17',
          ibi='de sensitivis quidem igitur'),
    ]),
])

external = n('What belongs to the external sense', '1.2.1', 'Et primo determinat ea quae pertinent ad sensum exteriorem.',
             b=True, kids=[
    suppositions,
    n('Sense applied to bodily things: the organs and the sensibles', '1.2.1',
      'Secundo determinat veritatem, quam intendit circa opera sensuum et sensibilia', '1.3.1',
      ibi='in quibus autem habent fieri', b=True, kids=[organs, sensibles]),
    n('Questions about sense and the sensibles', '1.2.1', 'Tertio solvit quasdam dubitationes circa praemissa', '1.15.1',
      ibi='obiiciet autem aliquis si omne corpus', b=True, kids=[q1, q2, q3]),
])

# The second part of the treatise, "de memoria et reminiscentia" (1.2.1), is out/Mem.json.
treatise = n('Sensitive cognition: the external sense, and memory and recollection', '1.1.7',
             'tractatum, quod incipit, ibi, sed de sensu et sentire', '1.2.1', ibi='sed de sensu et sentire', b=True,
             kids=[external])

for top in [pro, preface, treatise]:
    up(top)
out = flatten([pro, preface, treatise], 'W', [])
(HERE / 'Sens.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print(len(out), 'nodes')
