"""Draft division of Aquinas on the Politics (Pol): prooemium, Books I, II, and III to lect. 6 (his whole part).
python3 -I out/Pol.py -> out/Pol.json"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARAS = json.load(open(HERE.parent / 'in/Pol.json', encoding='utf-8'))
LECT = {p['k']: p['lectio'] for p in PARAS}


def n(en, said, la, first=None, ibi=None, b=False, kids=(), unsure=None):
    return dict(en=en, said=said, la=la, first=first or said, ibi=ibi, broad=b, kids=list(kids), unsure=unsure)


def a(en, said, la, first=None, ibi=None, unsure=None):
    d = n(en, said, la, first, ibi, unsure=unsure)
    d['arg'] = True
    return d


ORD = ['First', 'Second', 'Third', 'Fourth', 'Fifth', 'Sixth', 'Seventh', 'Eighth', 'Ninth', 'Tenth']


def series(word, *rows):
    """rows: (said, la, first, ibi) per member; headed 'First <word>' ..."""
    out = []
    for i, r in enumerate(rows):
        said, la = r[0], r[1]
        first = r[2] if len(r) > 2 else None
        ibi = r[3] if len(r) > 3 else None
        out.append(a(f'{ORD[i]} {word}', said, la, first, ibi))
    return out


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


# ---------------------------------------------------------------- prooemium (Aquinas's own)
pro = n('Prooemium', 'pr.1', 'Sicut philosophus docet in secundo physicorum, ars imitatur naturam', b=True)
pro['id'] = 'pr'

# ---------------------------------------------------------------- Book I, lect. 1: Aristotle's preface
preface = n("Preface: the city's dignity and its comparison with other communities", '1.1.1',
            'Aristoteles in hoc libro praemittit quoddam prooemium, in quo manifestat intentionem huius scientiae',
            b=True, kids=[
    n("The city's dignity from its end", '1.1.1',
      'Primo ostendit dignitatem civitatis, de qua est politica, ex eius fine', '1.1.2', kids=[
        n('The city as ordered to some good as its end', '1.1.2',
          'Quorum primum est, quod civitas ordinetur ad aliquod bonum, sicut ad finem'),
        n("The city's good as the most principal of human goods", '1.1.2',
          'Secundo, quod bonum ad quod ordinatur civitas, sit principalissimum inter bona humana', '1.1.3',
          ibi='maxime autem principalissimum omnium'),
    ]),
    n('Comparison of the city with other communities', '1.1.1',
      'secundo ostendit comparationem civitatis ad alias communitates', '1.1.4', ibi='quicumque quidem igitur', kids=[
        n("Some men's false opinion on the city and the other communities", '1.1.4',
          'Primo ponit quorumdam falsam opinionem', '1.1.5', kids=[
            n('The false opinion stated', '1.1.4', 'Primo ponit falsam opinionem', '1.1.5'),
            n('Reason for the false opinion', '1.1.4', 'Secundo inducit eorum rationem', '1.1.6',
              ibi='multitudine enim et paucitate'),
        ]),
        n("The way to make the opinion's falsity known: resolution into the simplest parts", '1.1.4',
          'Secundo ostendit quomodo positae opinionis falsitas innotescere possit', '1.1.8',
          ibi='haec autem non sunt vera'),
        n('The true comparison of the city with other communities', '1.1.4',
          'Tertio secundum assignatum modum ponit veram comparationem civitatis ad alias communitates', '1.1.9',
          ibi='necesse itaque primum combinare', kids=[
            n('The communities ordered to the city', '1.1.9',
              'Primo agit de aliis communitatibus quae ordinantur ad civitatem', kids=[
                n('The community of person with person', '1.1.9', 'Primo proponit communitatem personae ad personam',
                  kids=[
                    n('The two personal communities', '1.1.9', 'Primo ponit duas communicationes personales', kids=[
                        n('The community of male and female', '1.1.9',
                          'primo ponit eam quae est maris et feminae'),
                        n('The community of ruler and subject', '1.1.11',
                          'ponit secundam communicationem personarum, scilicet principantis et subiecti',
                          ibi='principans autem'),
                    ]),
                    n('Comparison of the two personal communities', '1.1.9', 'Secundo comparat eas adinvicem', '1.1.12',
                      ibi='natura quidem igitur', kids=[
                        n('The comparison according to the truth: woman and slave distinct by nature', '1.1.12',
                          'Et primo secundum veritatem'),
                        n("The barbarians' contrary error", '1.1.12', 'Secundo excludit errorem', '1.1.14',
                          ibi='inter barbaros autem', kids=[
                            n('The error stated', '1.1.14', 'Et primo ponit errorem'),
                            n('Cause of the error', '1.1.14', 'Secundo ostendit causam erroris', '1.1.16',
                              ibi='causa autem quia natura'),
                        ]),
                    ]),
                ]),
                n('The community of the household', '1.1.9',
                  'Secundo ponit communitatem domus quae complectitur diversas personarum communicationes', '1.1.17',
                  ibi='ex his quidem igitur duabus', kids=[
                    n('Constituents of the household', '1.1.17',
                      'Primo ostendit ex quibus consistit ista communitas'),
                    n('End of the household', '1.1.17', 'Secundo ostendit ad quid sit', '1.1.18',
                      ibi='in omnem quidem igitur'),
                    n('Names of those who share in the household', '1.1.17',
                      'Tertio ostendit quomodo nominantur qui in hac communitate sunt', '1.1.18',
                      ibi='quos Charondas quidem'),
                ]),
                n('The community of the village', '1.1.9',
                  'Tertio ponit communitatem vici, quae est ex pluribus multitudinibus', '1.1.19',
                  ibi='ex pluribus autem domibus', kids=[
                    n('Constituents and purpose of the village', '1.1.19',
                      'Et primo ostendit ex quibus sit ista communitas et propter quid'),
                    n('The village as natural', '1.1.19', 'Secundo ostendit quod sit naturalis', '1.1.20',
                      ibi='maxime autem videtur', kids=[
                        n('The village as natural, by reason', '1.1.20', 'Et primo ostendit propositum per rationem'),
                        n('The village as natural, by signs', '1.1.20', 'Secundo per quaedam signa', '1.1.21',
                          ibi='propter quod et primum', kids=series('sign',
                            ('1.1.21', 'Et primo secundum ea quae videmus in hominibus'),
                            ('1.1.21', 'Secundo secundum ea quae dicebantur de diis', '1.1.22', 'et deos autem'))),
                    ]),
                ]),
            ]),
            n('The community of the city', '1.1.9', 'Secundo de communitate civitatis', '1.1.23',
              ibi='quae autem ex pluribus vicis', kids=[
                n("Condition of the city's community", '1.1.23', 'In prima ostendit qualis sit civitatis communitas',
                  kids=[
                    n('Constituents of the city', '1.1.23', 'Primo ostendit ex quibus sit civitas'),
                    n('The city as a perfect community', '1.1.23', 'Secundo dicit, quod civitas est communitas perfecta'),
                    n('End of the city', '1.1.23', 'Tertio ostendit ad quid est civitas ordinata'),
                ]),
                n("The city's community as natural", '1.1.23', 'Secundo ostendit, quod est naturalis', '1.1.24',
                  ibi='propter quod omnis civitas', kids=[
                    n('The city as natural', '1.1.24', 'Primo ostendit, quod civitas est naturalis', kids=series(
                        'argument',
                        ('1.1.24', 'Circa primum ponit duas rationes: quarum prima talis est'),
                        ('1.1.25', 'Secundam rationem ponit'))),
                    n('Man as naturally a civil animal', '1.1.24',
                      'Secundo, quod homo est naturaliter animal civile', '1.1.26', ibi='ex his igitur manifestum',
                      kids=[
                        n("Man as civil animal, concluded from the city's being natural", '1.1.26',
                          'Et primo concludit hoc ex naturalitate civitatis', kids=[
                            n('The conclusion stated', '1.1.26', 'Primo ostendit propositum'),
                            n('Exclusion of a doubt: men who live outside the city', '1.1.26',
                              'Secundo excludit dubitationem', '1.1.27', ibi='et qui incivilis'),
                        ]),
                        n("Man as civil animal, proved from speech, his proper operation", '1.1.26',
                          'Secundo probat hoc per operationem propriam ipsius', '1.1.28', ibi='quod autem civile'),
                    ]),
                    n('The city as prior by nature to the household and the single man', '1.1.24',
                      'Tertio ostendit, quid sit prius secundum naturam, utrum unus homo, aut domus, vel civitas',
                      '1.1.30', ibi='et prius itaque civitas'),
                ]),
                n('Institution of the city', '1.1.23', 'Tertio agit de institutione civitatis', '1.1.32',
                  ibi='natura igitur quidem'),
            ]),
        ]),
    ]),
])

# ---------------------------------------------------------------- Book I, lect. 2-11: the household
intention = n('Intention: what is to be determined about the household, and in what order', '1.2.1',
              'Primo dicit de quo est intentio', '1.2.2', b=True, kids=[
    n('What is to be determined: the household and what belongs to it', '1.2.1',
      'Primo dicit de quibus determinare intendit', '1.2.2', kids=[
        n('The household as the matter to be determined', '1.2.1',
          'Primo dicit quod est determinandum de his quae pertinent ad domum', '1.2.2'),
        n('Enumeration of what belongs to the household', '1.2.1', 'Secundo enumerat ea quae ad domum pertinent',
          '1.2.3', ibi='domus autem partes', kids=[
            n('The parts of the household: the three combinations', '1.2.3',
              'Et primo ea quae pertinent ad ipsam sicut partes'),
            n('What is necessary to the parts: money-making', '1.2.3',
              'Secundo ea quae pertinent sicut necessaria partibus', '1.2.5', ibi='est autem quaedam pars'),
        ]),
    ]),
    n('Order of the treatment: master and slave first', '1.2.1', 'Secundo quo ordine', '1.2.6',
      ibi='primum autem de despota', kids=series('reason',
        ('1.2.6', 'Primo quidem ut possimus cognoscere ea quae sunt opportuna in talibus'),
        ('1.2.6', 'Secundo valet ad scientiam'))),
])

master_slave = n('The combination of master and slave', '1.2.7',
                 'Prima dividitur in duas. In prima determinat de combinatione domini et servi', '1.2.8', b=True, kids=[
    n('Opinions on mastery and slavery', '1.2.7', 'Primo narrat opiniones quorumdam de dominio et servitute', '1.2.8',
      b=True, kids=series('opinion',
        ('1.2.8', 'quarum una est, quod despotia, id est dominativa, est quaedam scientia'),
        ('1.2.8', 'Alia opinio est, quod habere servum sit praeter naturam'))),
    n('The truth on mastery and slavery', '1.2.7', 'Secundo determinat veritatem de eis', '1.2.9',
      ibi='quoniam igitur possessio', kids=[
        n('The notion of slavery', '1.2.9', 'Et primo determinat rationem servitutis', '1.2.10', b=True, kids=[
            n('Premises needed to know the notion of slavery', '1.2.9',
              'Primo praemittit quaedam necessaria ad cognoscendum rationem servitutis', '1.2.10', kids=[
                n('Possession as part of the household, and the possessive art as part of household management',
                  '1.2.10', 'quorum primum est, quod possessio sit quaedam pars domus'),
                n('Division of instruments into animate and inanimate', '1.2.11',
                  'Ponit unam divisionem instrumentorum', ibi='organorum autem quidem'),
                n('Division of instruments into productive and active', '1.2.12', 'ponit secundam divisionem organorum',
                  ibi='quae quidem dicuntur organa', kids=series('argument',
                    ('1.2.12', 'Primo quidem, quia organa factiva dicuntur'),
                    ('1.2.12', 'Secundam rationem ponit', None, 'adhuc quoniam differunt'))),
                n("The slave's relation to the master", '1.2.13', 'ostendit qualiter servus se habet ad dominum',
                  ibi='res possessa autem'),
            ]),
            n('Definition of the slave', '1.2.9', 'Secundo concludit ex praemissis definitionem servi', '1.2.14',
              ibi='quae quidem igitur natura servi'),
        ]),
        n('Inquiry into the opinions on mastery and slavery', '1.2.9', 'Secundo inquirit de opinionibus praemissis',
          '1.3.1', ibi='utrum autem est aliquis natura talis', kids=[
            n('Whether slavery is natural', '1.3.1', 'Et primo inquirit, utrum servitus sit naturalis', '1.3.2', kids=[
                n('The doubt whether anyone is a slave by nature', '1.3.1', 'Primo movet dubitationem', '1.3.2', b=True),
                n('Determination of the doubt: some men slaves by nature', '1.3.1',
                  'Secundo determinat eam approbando unam partem', '1.3.3', ibi='non difficile autem', kids=[
                    n('The way of showing it: from what happens and from reason', '1.3.3',
                      'Primo enim proponit modum quo haec ostendenda sunt'),
                    n('Proof that some men are slaves by nature', '1.3.3',
                      'Secundum duos praemissos modos ostendit propositum', '1.3.4', ibi='principari enim et subici',
                      kids=[
                        n('Proof from what happens', '1.3.3', 'Et primo ex his quae fiunt', '1.3.4', kids=series(
                            'point',
                            ('1.3.4', 'Quorum primum est, quod principari et subiici'),
                            ('1.3.4', 'Secundum est quod in hominibus ex ipsa nativitate'),
                            ('1.3.4', 'Tertium est quod sunt multae species'),
                            ('1.3.4', 'Et quartum est quod semper est melior principatus'))),
                        n('Proof from reason', '1.3.3', 'Secundo ex ratione', '1.3.5',
                          ibi='quaecumque enim ex pluribus constituta sunt', kids=[
                            n('The argument that some men are slaves by nature', '1.3.5',
                              'Et ponit rationem ad ostendendum quod aliqui sunt naturaliter servi quibus expedit servire',
                              kids=[
                                n('The major: ruler and subject in whatever is constituted of many', '1.3.6',
                                  'Primo ponit maiorem'),
                                n('Proof of the major', '1.3.6', 'Secundo probat eam', '1.3.7', ibi='et hoc ex omni natura',
                                  kids=series('proof',
                                    ('1.3.7', 'Primo quidem in rebus inanimatis'),
                                    ('1.3.7', 'Secundo in partibus hominis', '1.3.8', 'animal autem primum'),
                                    ('1.3.7', 'Tertio in genere animalium', '1.3.10', 'iterum in homine'),
                                    ('1.3.7', 'Quarto in differentia sexuum', '1.3.11', 'adhuc autem masculinum'))),
                                n('Conclusion: the same among men', '1.3.6', 'Tertio infert conclusionem', '1.3.12',
                                  ibi='eodem autem modo'),
                            ]),
                            n('Those who are by nature rulers and subjects', '1.3.5', 'Secundo ostendit qui sint tales',
                              '1.3.13', ibi='quicumque quidem igitur', kids=[
                                n('Natural rulers and subjects as to the soul', '1.3.13',
                                  'Et primo quales sunt secundum animam', kids=[
                                    n('Natural rulers and subjects as to the soul, shown', '1.3.13',
                                      'Primo ostendit quales sunt secundum animam qui naturaliter principantur vel subiiciuntur'),
                                    n('Comparison of natural slaves with brute animals', '1.3.13',
                                      'Secundo ponit comparationem inter homines, qui naturaliter sunt servi, et bruta animalia',
                                      '1.3.14', ibi='et communicant ratione'),
                                ]),
                                n('Natural rulers and subjects as to the body', '1.3.13', 'Secundo quales secundum corpus',
                                  '1.3.15', ibi='vult quidem igitur natura', kids=[
                                    n("Nature's inclination to make the bodies of free men and slaves differ", '1.3.15',
                                      'Et primo proponit quod intendit'),
                                    n("Proof of nature's inclination", '1.3.15', 'Secundo probat propositum', '1.3.17',
                                      ibi='quoniam et hoc manifestum', kids=[
                                        n("Proof of nature's inclination as to the body", '1.3.17',
                                          'Et primo quantum ad corpus'),
                                        n("Proof of nature's inclination as to the soul", '1.3.17',
                                          'Secundo quantum ad animam', '1.3.18', ibi='si autem in corpore'),
                                    ]),
                                ]),
                            ]),
                        ]),
                    ]),
                ]),
                n('The truth in the contrary side: slavery by law', '1.3.1',
                  'Tertio ostendit quomodo etiam alia pars dubitationis habet aliqualiter veritatem', '1.4.1',
                  ibi='quod autem et qui contraria dicunt', kids=[
                    n('Slavery by law, the mode some deny to be natural and just', '1.4.1',
                      'Primo ponit modum servitutis, secundum quem negatur a quibusdam servitus esse naturalis et iusta'),
                    n('The doubt about slavery by law, raised and solved', '1.4.1',
                      'Secundo super hoc dubitationem movet et solvit', '1.4.2', ibi='hoc itaque iustum', kids=[
                        n('Diverse opinions on slavery by law', '1.4.2', 'Primo ponit diversas opiniones'),
                        n('Cause of the diversity of opinions', '1.4.2', 'Secundo assignat rationes diversitatis', '1.4.3',
                          ibi='causa autem huius dubitationis', kids=[
                            n('What is manifest: virtue with success able to use force', '1.4.3',
                              'Et primo proponit quiddam quod est manifestum'),
                            n('What remains in doubt: only the just', '1.4.3', 'Secundo de quo sit dubitatio', '1.4.4',
                              ibi='sed de iusto solum'),
                        ]),
                        n('Solution to the doubt about slavery by law', '1.4.2', 'Tertio solvit dubitationem', '1.4.5',
                          ibi='totaliter autem attendentes', kids=[
                            n('How serving is just', '1.4.5', 'Et primo ostendit quo modo sit iustum servire', kids=[
                                n('The solution stated: slavery from war just only according to law', '1.4.5',
                                  'Primo ponit solutionem'),
                                n('The solution made manifest', '1.4.5', 'Secundo manifestat eam', '1.4.7',
                                  ibi='principium enim contingit', kids=[
                                    n('The solution made manifest by arguments', '1.4.7', 'Et primo per rationes',
                                      kids=series('argument',
                                        ('1.4.7', 'Illud quod provenit ex principio iniusto'),
                                        ('1.4.7', 'Secundam rationem ponit', None, 'et indignum servire'))),
                                    n('The solution made manifest by what is commonly said', '1.4.7',
                                      'Secundo per ea quae communiter dicuntur', '1.4.8',
                                      ibi='propter quod ipsos non volunt', kids=[
                                        n('Common sayings on slavery', '1.4.8',
                                          'Et primo per ea quae communiter dicuntur de servitute', kids=[
                                            n('The common saying on slavery stated', '1.4.8',
                                              'Primo proponit dictum commune'),
                                            n('How the saying on slavery is to be understood', '1.4.8',
                                              'Secundo ostendit qualiter intelligatur', '1.4.9',
                                              ibi='et quidem cum hoc dicunt'),
                                        ]),
                                        n('Common sayings on freedom', '1.4.8',
                                          'Secundo per ea quae communiter dicuntur de libertate', '1.4.10',
                                          ibi='eodem autem modo', kids=[
                                            n('The common saying on freedom stated', '1.4.10', 'Et primo ponit dictum'),
                                            n('How the saying on freedom is to be understood', '1.4.10',
                                              'Secundo ostendit quomodo sit intelligendum', '1.4.11',
                                              ibi='cum autem hoc dicant'),
                                        ]),
                                    ]),
                                ]),
                            ]),
                            n('How serving is expedient', '1.4.5', 'Et secundo quomodo sit expediens', '1.4.14',
                              ibi='quod quidem igitur habet'),
                        ]),
                    ]),
                ]),
            ]),
            n('Whether mastery is the same as political rule, and a science', '1.3.1',
              'Secundo utrum dominativa sit idem quod politica', '1.5.1', ibi='manifestum autem et ex his', kids=[
                n('Refutation of the opinion that mastery is the same as political rule', '1.5.1',
                  'Et primo excludit primum modum', kids=[
                    n('Mastery as not the same as political rule', '1.5.1',
                      'Primo ostendit quod despotia, id est dominativa, non est idem quod politica'),
                    n('Household management as not the same as political rule', '1.5.1',
                      'Secundo, quod oeconomica non est idem quod politica', '1.5.2', ibi='et oeconomica quidem'),
                ]),
                n('Refutation of the opinion that mastery is a science', '1.5.1', 'Secundo secundum', '1.5.3',
                  ibi='despotes quidem igitur', kids=[
                    n('Mastery as not a science', '1.5.3', 'Et primo ostendit, quod non est scientia'),
                    n('The science joined to mastery', '1.5.3', 'Secundo, quod habet quamdam scientiam adiunctam', '1.5.4',
                      ibi='scientia autem utique erit', kids=[
                        n('The two sciences proposed: the master\'s and the slave\'s', '1.5.4',
                          'Primo proponit quod intendit'),
                        n("The master's and the slave's sciences made manifest", '1.5.4',
                          'manifestat de utraque', '1.5.4', ibi='servilis quidem', kids=[
                            n("The slave's science", '1.5.4', 'Et primo de servili'),
                            n("The master's science", '1.5.4', 'Secundo de despotica', '1.5.5', ibi='despotica autem',
                              kids=[
                                n("The master's science as the use of slaves", '1.5.5', 'Primo manifestat propositum'),
                                n("Condition of the master's science: of no great account", '1.5.5',
                                  'Secundo ostendit conditionem despoticae scientiae', '1.5.6',
                                  ibi='est autem haec scientia', kids=series('proof',
                                    ('1.5.6', 'Et hoc probat primo per rationem'),
                                    ('1.5.6', 'Secundo manifestat idem per consuetudinem humanam'))),
                                n('A kindred science: the acquiring of slaves', '1.5.5',
                                  'Tertio agit de quadam scientia affini', '1.5.7', ibi='acquisitiva autem'),
                            ]),
                        ]),
                    ]),
                ]),
            ]),
        ]),
    ]),
])

possession = n('Possession and the money-making art', '1.2.7',
               'in secunda parte determinat de alia parte oeconomiae, quae est pecuniativa vel possessiva', '1.6.1',
               ibi='totaliter autem de omni possessione', b=True, kids=[
    n('The money-making art as to knowledge', '1.6.1', 'In prima determinat de ea quantum ad scientiam', b=True, kids=[
        n('Intention: all possession and the art of money', '1.6.1', 'Primo dicit de quo est intentio'),
        n('Doubts on money-making and household management, raised and solved', '1.6.1', 'Secundo movet dubitationes',
          '1.6.2', ibi='primum quidem igitur', kids=[
            n('The doubts raised', '1.6.2', 'Primo movet eas', kids=series('doubt',
                ('1.6.2', 'Prima autem dubitatio dividitur in duas'),
                ('1.6.3', 'Et ideo movet secundam dubitationem'))),
            n('Solution to the doubts', '1.6.2', 'Secundo incipit eas solvere', '1.6.4', ibi='quod quidem igitur', kids=[
                n('Money-making as not the same as household management', '1.6.4',
                  'Et primo ostendit, quod pecuniativa non est eadem oeconomicae'),
                n('Whether money-making is a part of household management or foreign to it', '1.6.4',
                  'Secundo inquirit, utrum sit pars eius, aut subministrativa vel potius sit aliquid extraneum ab ea',
                  '1.6.5', ibi='utrum autem pars ipsius', kids=[
                    n('The doubt stated: a part of household management, or another kind', '1.6.5', 'In prima movet dubitationem'),
                    n('The doubt pursued', '1.6.5', 'In secunda prosequitur eam', '1.6.6', ibi='si enim est pecuniativae',
                      kids=[
                        n('Difference of money-making from the other possessive art', '1.6.6',
                          'Et primo ostendit differentiam pecuniativae ad aliam possessivam', kids=[
                            n('The doubt about the difference', '1.6.6',
                              'Primo movet dubitationem de differentia pecuniativae ad alias possessivas'),
                            n('The other possessive art: the acquisition of food', '1.6.6',
                              'Secundo determinat de alia possessiva', '1.6.7', ibi='insuper species multae ciborum', kids=[
                                n('Division of the acquisition of food', '1.6.7',
                                  'Et primo dividit acquisitionem ciborum in multas partes', kids=[
                                    n('Diversity of foods among animals', '1.6.7',
                                      'Primo ostendit diversitatem ciborum in animalibus'),
                                    n('Diversity of foods among men', '1.6.7', 'Secundo in hominibus', '1.6.8',
                                      ibi='similiter autem et hominum'),
                                ]),
                                n('Character of the acquisition of food', '1.6.7', 'Secundo ostendit qualis sit', '1.6.9',
                                  ibi='talis quidem igitur acquisitio', kids=[
                                    n('The acquisition of food as natural', '1.6.9',
                                      'Et primo ostendit quod est naturalis'),
                                    n('The acquisition of food as part of household management', '1.6.9',
                                      'Secundo quod est pars oeconomicae', '1.6.11', ibi='una quidem igitur species'),
                                    n('The acquisition of food as not infinite', '1.6.9', 'Tertio quod non est infinita',
                                      '1.6.12', ibi='et videntur verae divitiae'),
                                ]),
                            ]),
                            n('Money-making proper', '1.6.6', 'Tertio determinat de pecuniativa', '1.7.1',
                              ibi='est autem genus aliud', kids=[
                                n('Condition of money-making', '1.7.1', 'Primo proponit conditionem ipsius'),
                                n('Nature of money-making', '1.7.1', 'Secundo determinat de ea', '1.7.2',
                                  ibi='sumamus autem de ipsa', kids=[
                                    n('Exchange in relation to the things exchanged', '1.7.2',
                                      'Primo ostendit quomodo commutatio se habeat ad res commutatas'),
                                    n('Natural exchange', '1.7.2', 'Secundo determinat de commutatione naturali', '1.7.3',
                                      ibi='est enim permutativa omnium', kids=[
                                        n('The things of natural exchange', '1.7.3',
                                          'Primo ostendit quorum sit ista commutatio'),
                                        n('How natural exchange was introduced', '1.7.3', 'Secundo quomodo est introducta',
                                          '1.7.4', ibi='in prima igitur communitate'),
                                        n('Natural exchange as not against nature', '1.7.3',
                                          'Tertio quomodo se habet ad naturam', '1.7.5',
                                          ibi='talis quidem igitur commutativa'),
                                    ]),
                                    n('Exchange by money', '1.7.2', 'Tertio determinat de commutatione pecuniaria', '1.7.6',
                                      ibi='ex hac tamen facta est illa', kids=[
                                        n('Exchange by money as found by reason, not by nature', '1.7.6',
                                          'Primo ostendit quomodo haec commutatio est per rationem inventa', kids=[
                                            n('First invention of exchange by money', '1.7.6',
                                              'Primo determinat de prima inventione pecuniariae commutationis'),
                                            n('Exchange of money for money: money-changing', '1.7.6',
                                              'Secundo de quadam commutatione pecuniaria superveniente', '1.7.7',
                                              ibi='facto igitur iam numismate'),
                                            n('The money-making art concerned with these exchanges', '1.7.6',
                                              'Tertio determinat de pecuniativa quae est circa huiusmodi commutationes',
                                              '1.7.8', ibi='propter quod videtur pecuniativa', kids=[
                                                n('Matter and act of the money-making art', '1.7.8',
                                                  'Primo concludit ex praemissis quae sit materia et actus huius artis'),
                                                n('The doubt whether riches and money are the same', '1.7.8',
                                                  'Secundo determinat quamdam dubitationem', '1.7.9',
                                                  ibi='etenim divitias', kids=[
                                                    n('The opinion that riches are a store of money', '1.7.9',
                                                      'Primo ponit quorumdam opinionem'),
                                                    n('Arguments for the contrary', '1.7.9',
                                                      'Secundo inducit rationes in contrarium', '1.7.10',
                                                      ibi='aliquando autem rursus', kids=series('argument',
                                                        ('1.7.10', 'quarum prima est, quia non sunt verae divitiae'),
                                                        ('1.7.10', 'Secundam rationem ponit', None,
                                                         'et numismate dives'))),
                                                    n('The truth determined: riches other than money', '1.7.9',
                                                      'Tertio concludit determinationem veritatis', '1.7.11',
                                                      ibi='propter quod quaerunt'),
                                                ]),
                                            ]),
                                        ]),
                                        n('Money-making as infinite', '1.7.6', 'Secundo ostendit quod sit infinita', '1.8.1',
                                          ibi='et infinitae utique divitiae', kids=[
                                            n('Infinity of the riches from money-making', '1.8.1',
                                              'et circa hoc duo facit. Primo ostendit propositum', '1.8.2', kids=[
                                                n("The infinity of money-making's riches shown", '1.8.1',
                                                  'Circa primum duo facit. Primo ostendit propositum', '1.8.2'),
                                                n('A doubt solved: whether riches have a limit in household management',
                                                  '1.8.1', 'Secundo solvit ex hoc quamdam dubitationem', '1.8.3',
                                                  ibi='propter quod sic quidem', kids=[
                                                    n('The doubt raised: a limit of riches in household management', '1.8.3', 'Primo movet eam'),
                                                    n('Solution to the doubt: the nearness of the two money-making arts',
                                                      '1.8.3', 'Secundo solvit', '1.8.4', ibi='causa autem'),
                                                ]),
                                            ]),
                                            n('Cause of seeking money without limit, and the abuses that follow', '1.8.1',
                                              'Secundo assignat causam praemissorum', '1.8.5',
                                              ibi='causa autem huius dispositionis', kids=series('abuse',
                                                ('1.8.5', 'Dicit ergo primo, quod causa huius dispositionis'),
                                                ('1.8.5', 'Secunda pars incipit ibi, et altera species', '1.8.6',
                                                 'et altera species'),
                                                ('1.8.5', 'Tertia ibi, et si pro non per pecuniativam', '1.8.7',
                                                 'et si pro non per pecuniativam'))),
                                        ]),
                                    ]),
                                ]),
                            ]),
                        ]),
                        n("Determination of the question: money-making's relation to household management", '1.6.6',
                          'Secundo determinat propositam quaestionem', '1.8.9', ibi='palam autem et quod dubitabant', kids=[
                            n('Money-making as serving household management', '1.8.9',
                              'Primo ostendit, quod pecuniativa subservit oeconomicae', '1.8.10', kids=[
                                n('Solution to the question raised before', '1.8.9', 'Primo solvit superius motam quaestionem', '1.8.10'),
                                n('Another question: why medicine is not part of household management', '1.8.9',
                                  'Secundo movet aliam dubitationem', '1.8.11', ibi='etenim dubitabit'),
                                n('Nature as giver of what is necessary', '1.8.9', 'Tertio manifestat quiddam, quod dixerat',
                                  '1.8.12', ibi='maxime autem'),
                            ]),
                            n('Praiseworthy and blameworthy money-making', '1.8.9',
                              'Secundo ostendit, quomodo pecuniativa quaedam est laudabilis, et quaedam vituperabilis',
                              '1.8.13', ibi='duplici autem existente'),
                        ]),
                    ]),
                ]),
            ]),
        ]),
    ]),
    n('The money-making art as to use', '1.6.1', 'In secunda quantum ad usum', '1.9.1',
      ibi='quoniam autem quae ad scientiam', kids=[
        n('Intention: the use of money-making, briefly', '1.9.1', 'Et primo dicit de quo est intentio'),
        n('What belongs to the use of money-making', '1.9.1', 'Secundo exequitur propositum', '1.9.2',
          ibi='sunt autem pecuniativae', kids=[
            n('The parts of money-making', '1.9.2', 'Primo distinguit partes ipsius', kids=[
                n('Parts of the necessary money-making', '1.9.2',
                  'Primo assignat partes pecuniativae, quae est necessaria ad vitam humanam', '1.9.3', kids=series('part',
                    ('1.9.3', 'Quarum prima est secundum quam homo ex emptione et venditione'),
                    ('1.9.4', 'Secunda autem pars huius possessivae est'))),
                n('Parts of the money-making that is not necessary', '1.9.2',
                  'Secundo partes pecuniativae non necessariae', '1.9.5', ibi='translativae autem', kids=[
                    n('The parts of transferred money-making distinguished', '1.9.5',
                      'Primo distinguit partes huius pecuniativae', kids=series('part',
                        ('1.9.5', 'quarum prima et maxima est mercativa'),
                        ('1.9.6', 'Secunda autem pars principalis huius translativae pecuniativae est'),
                        ('1.9.7', 'Tertia autem pars est mistarina'),
                        ('1.9.8', 'Quarta autem pars est media'))),
                    n('Excuse from a more careful treatment of the parts', '1.9.5',
                      'Secundo excusat se a diligentiori consideratione harum partium', '1.9.9',
                      ibi='de unaquaque autem'),
                    n('Exposition of the most artful, base, and servile works', '1.9.5',
                      'Tertio manifestat quaedam quae dixerat', '1.9.10', ibi='sunt autem maxime'),
                ]),
            ]),
            n('Useful lessons for money-making', '1.9.2', 'Secundo ponit quaedam documenta utilia pecuniativae',
              '1.9.11', ibi='quoniam autem a quibusdam', kids=[
                n('Lessons from writings', '1.9.11', 'Et primo docet huiusmodi documenta considerare ex Scripturis'),
                n('Lessons from examples', '1.9.11', 'Secundo ex exemplis', '1.9.12', ibi='adhuc autem et dicta', kids=[
                    n('Examples as to be considered', '1.9.12', 'Et primo proponit quod intendit'),
                    n('The examples given', '1.9.12', 'Secundo subiungit exempla', '1.9.13', ibi='puta quod et Thaleo',
                      kids=[
                        n("Thales's example", '1.9.13', 'subiungit duo exempla', kids=[
                            n("Thales's example stated", '1.9.13', 'Primo proponit exemplum'),
                            n("Use of Thales's example: monopoly", '1.9.13', 'Secundo ostendit ad quid est utile',
                              '1.9.14', ibi='est autem quemadmodum diximus'),
                        ]),
                        n('The example from Sicily', '1.9.13', 'quorum secundum incipit ibi, in Sicilia autem', '1.9.15',
                          ibi='in Sicilia autem', kids=[
                            n('The deed in Sicily narrated', '1.9.15', 'primo narrat factum'),
                            n("The Sicilian example as the same as Thales's", '1.9.15',
                              'secundo ostendit quod redit in idem cum primo', '1.9.16'),
                        ]),
                    ]),
                ]),
            ]),
        ]),
    ]),
])

conjugal = n('The other two combinations: husband and wife, father and children', '1.2.7',
             'In secunda de aliis duabus combinationibus', '1.10.1', ibi='quoniam autem tres partes yconomicae',
             b=True, kids=[
    n('Determinations on the conjugal and paternal combinations', '1.10.1',
      'In prima determinat quaedam de huiusmodi coniugationibus', '1.10.2', kids=[
        n('The two combinations compared with other rules', '1.10.1',
          'Primo determinat de praedictis coniugationibus, comparans eas aliis principatibus', '1.10.2', kids=[
            n('Comparison of the conjugal and paternal combinations with other rules', '1.10.1',
              'Primo ponit comparationem praedictarum coniugationum ad alios principatus', '1.10.2', kids=series('point',
                ('1.10.2', 'Primo quidem, quod in utraque harum coniugationum est quaedam praelatio'),
                ('1.10.2', 'Secundum est, quod hi duo principatus non sunt uniusmodi'),
                ('1.10.2', 'Tertio autem manifestat hos duos principatus esse secundum naturam'))),
            n('The comparison made manifest', '1.10.1', 'Secundo comparationem praedictam manifestat', '1.10.3',
              ibi='in politicis quidem', kids=[
                n('Conjugal rule compared with political rule', '1.10.3', 'Et primo nuptialis principatus ad politicum'),
                n('Paternal rule compared with royal rule', '1.10.3', 'Secundo paterni ad regalem', '1.10.4',
                  ibi='puerorum autem principatus'),
            ]),
            n("Household management's chief care: free persons rather than slaves and possessions", '1.10.1',
              'Tertio ostendit quod solicitudo oeconomiae maxime circa huiusmodi coniugationes versatur', '1.10.5',
              ibi='manifestum igitur'),
        ]),
        n('A question common to all the combinations: the virtue of those ruled', '1.10.1',
          'Secundo movet quamdam quaestionem communem de omnibus', '1.10.6', ibi='primo igitur quidem de servis', kids=[
            n('The question of the virtue of the ruled raised', '1.10.6', 'Primo movet. Secundo solvit', kids=[
                n("The question about the slave's virtue", '1.10.6', 'Primo movet quaestionem circa dominum et servum'),
                n('The same question in the other rules', '1.10.6', 'Secundo circa alios principatus', '1.10.7',
                  ibi='fere autem idem est quod quaeritur'),
            ]),
            n('Solution to the question', '1.10.6', 'Secundo solvit eam', '1.10.8', ibi='manifestum quia necesse', kids=[
                n('The solution in general: ruler and subject both share in virtue, but differently', '1.10.8',
                  'Et primo proponit solutionem in generali'),
                n('The solution in particular', '1.10.8', 'Secundo in speciali', '1.10.11', ibi='palam autem hoc'),
            ]),
            n('A further question from the solution: the virtue of the slave and of the artisan', '1.10.6',
              'Tertio ex solutione movet iterum aliam quaestionem', '1.11.1', ibi='dubitabit autem utique aliquis', kids=[
                n('The doubt raised: whether artisans also need virtue', '1.11.1', 'Primo movet dubitationem'),
                n('Solution to the doubt: the slave and the artisan differ', '1.11.1', 'Secundo solvit eam', '1.11.2',
                  ibi='aut differt ab his', kids=series('argument',
                    ('1.11.2', 'Quarum prima est, quia servus in aliquo est particeps vitae'),
                    ('1.11.3', 'Secundam rationem ponit', None, 'et servus quidem'))),
                n("Corollary: the master as cause of the slave's virtue", '1.11.1',
                  'Tertio inducit quoddam corollarium ex solutione posita', '1.11.4', ibi='manifestum igitur'),
            ]),
        ]),
    ]),
    n('Excuse from a fuller treatment of husband and wife, father and children', '1.10.1',
      'In secunda excusat se a diligentiori horum consideratione', '1.11.5', ibi='de mulieris autem et viri', kids=[
        n('The excuse stated: these belong to the treatment of polities', '1.11.5', 'Primo exponit excusationem'),
        n('Reasons for the excuse', '1.11.5', 'Secundo assignat rationem dictorum', '1.11.6',
          ibi='quoniam enim domus quidem', kids=series('argument',
            ('1.11.6', 'quarum prima est, quia dispositionem partis oportet considerare'),
            ('1.11.6', 'Secundam rationem ponit', None, 'si quidem aliquid differt'))),
        n('Connection of what was said with what follows', '1.11.5', 'Tertio continuat praedicta dicendis', '1.11.7',
          ibi='quare, quoniam de his'),
    ]),
])

# ---------------------------------------------------------------- Book II: others' teachings
wives = n("Objections to Socrates's law of community of wives and children", '2.1.8',
          'Primo improbat legem Socratis quantum ad communitatem uxorum et filiorum', '2.1.9', b=True, kids=[
    n("Grounds on which Socrates's position appears unfitting", '2.1.8',
      'Primo proponit ea secundum quae potest apparere positio Socratis de communitate uxorum inconveniens', '2.1.9',
      b=True, kids=series('point',
        ('2.1.9', 'quorum primum est quod ista ordinatio de communitate mulierum habet multas alias difficultates'),
        ('2.1.9', 'Secundum est quod causa propter quam Socrates dixit'),
        ('2.1.9', 'Tertium est quod per istam legem non posset perveniri ad finem'),
        ('2.1.9', 'Quartum est quod insufficienter tradidit'))),
    n('The grounds pursued', '2.1.8', 'Secundo prosequitur illa', '2.1.10', ibi='dico autem unam esse civitatem', kids=[
        n("Unreasonableness of the law's cause: the greatest unity of the city", '2.1.10',
          'Primo enim ostendit causam huius ordinationis a Socrate assignatam esse irrationabilem', b=True, kids=[
            n("The law's cause, as Socrates assigned it", '2.1.10', 'Primo proponit causam legis quam Socrates assignabat'),
            n("Refutation of the law's cause", '2.1.10', 'Secundo improbat eam', '2.1.11', ibi='quamvis manifestum sit',
              kids=series('argument',
                ('2.1.11', 'circa quarum primam dicit'),
                ('2.1.14', 'Secundam rationem ponit', None, 'simul autem'),
                ('2.1.16', 'Tertiam rationem ponit', None, 'est autem et per alium modum'))),
        ]),
        n('Failure of the law to reach its end: the greatest unity not attained by it', '2.1.10',
          'Secundo ostendit quod per hanc legem civitas non posset consequi finem, quem Socrates intendebat', '2.2.1',
          ibi='at vero neque si hoc optimum', kids=series('argument',
            ('2.2.1', 'Circa quarum primam dicit'),
            ('2.2.2', 'Secundam rationem ponit', None, 'ad haec autem'),
            ('2.2.3', 'Tertiam rationem ponit', None, 'adhuc sic unusquisque'),
            ('2.2.4', 'Quartam rationem ponit', None, 'quinimo, sed neque diffugere'))),
        n('Difficulties that follow from the law', '2.1.10', 'Tertio ostendit quod haec lex habet multas difficultates',
          '2.3.1', ibi='adhuc autem et tales difficultates', kids=series('argument',
            ('2.3.1', 'Circa quarum primam dicit'),
            ('2.3.2', 'Secundam rationem ponit', None, 'inconveniens autem'),
            ('2.3.4', 'Tertiam rationem ponit', None, 'videtur autem magis'),
            ('2.3.5', 'Quartam rationem ponit', None, 'totaliter autem'),
            ('2.3.6', 'Quintam rationem ponit', None, 'at vero et de eo quod est'),
            ('2.3.7', 'Sextam rationem ponit', None, 'adhuc autem'))),
    ]),
])

possessions = n("Objections to Socrates's law of community of possessions", '2.1.8',
                'Secundo quantum ad communitatem possessionum', '2.4.1', ibi='habitum autem his est', kids=[
    n('The question of community of possessions proposed', '2.4.1', 'Primo proponit quod intendit', kids=[
        n('Connection with the foregoing: whether possessions should be common', '2.4.1',
          'Primo continuat se ad praecedentia'),
        n('The question as to be considered apart from community of wives', '2.4.1', 'Secundo, ibi, hoc autem utique',
          ibi='hoc autem utique'),
        n('The ways in which possessions might be common', '2.4.1', 'Tertio, ibi, puta campos seorsum',
          ibi='puta campos seorsum'),
    ]),
    n('The truth on community of possessions', '2.4.1', 'Secundo ostendit propositum', '2.4.2',
      ibi='alteris quidem igitur', kids=[
        n('Evils that would follow from community of possessions', '2.4.2',
          'Et primo improbat legem Socratis de communitate possessionum, ostendens quae mala ex ea sequerentur',
          kids=series('argument',
            ('2.4.2', 'quarum prima est, quia si possessiones essent communes omnium civium'),
            ('2.4.3', 'Secundam rationem ponit', None, 'omnino autem convivere'),
            ('2.4.4', 'Tertiam rationem ponit', None, 'adhuc autem famulantium'))),
        n('Goods that community of possessions would take away', '2.4.2', 'Secundo ostendit quae bona per eam tollentur',
          '2.4.5', ibi='eo autem modo', kids=series('argument',
            ('2.4.5', 'circa quarum primam dicit'),
            ('2.4.7', 'Secundam rationem ponit', None, 'adhuc'),
            ('2.4.8', 'Tertiam rationem ponit', None, 'at vero et largiri'))),
    ]),
])

both = n('Objections to community of wives and of possessions together', '2.1.8',
         'Tertio communiter quantum ad utrumque', '2.4.9', ibi='et ad haec interimunt', kids=series('argument',
    ('2.4.9', 'quarum prima est quod illi qui volunt sic nimis unire civitatem'),
    ('2.4.10', 'Secundam rationem ponit', None, 'bonae faciei quidem igitur'),
    ('2.4.11', 'Tertiam rationem ponit', None, 'adhuc autem iustum')))

insufficiency = n("Insufficiency of Socrates's position", '2.1.8', 'Secundo ostendit eius insufficientiam', '2.5.1',
                  ibi='causa autem deviationis', kids=[
    n("Insufficiency of Socrates's motive", '2.5.1', 'Primo ostendit quod non habuit sufficiens motivum', '2.5.2', kids=[
        n('The motive insufficient from a false supposition', '2.5.1',
          'Primo ostendit motivum esse insufficiens propter falsam suppositionem', '2.5.2'),
        n('The motive insufficient from lack of experience', '2.5.1',
          'Secundo propter defectum experientiae quae requiritur in legibus condendis', '2.5.4',
          ibi='oportet autem non hoc ipsum ignorare'),
    ]),
    n("Insufficiency of what Socrates's law laid down", '2.5.1',
      'Secundo ostendit quod id quod ponebatur, insufficiens erat', '2.5.5', ibi='quinimmo sed neque modus', kids=[
        n('Insufficiency as to the things the law concerns', '2.5.5',
          'Primo ostendit insufficientiam praedictae legis quantum ad ea de quibus est', kids=series('argument',
            ('2.5.5', 'quarum prima ostendit insufficientiam praedictae legis'),
            ('2.5.8', 'Secundam rationem ponit', None, 'accusationes autem'),
            ('2.5.9', 'Tertiam rationem ponit', None, 'adhuc autem dominos facit'))),
        n('Insufficiency as to what follows from the law', '2.5.5', 'Secundo quantum ad quaedam consequentia', '2.5.10',
          ibi='sed sive necessaria', kids=[
            n('Insufficiency as to what follows, in general', '2.5.10', 'Et primo in generali'),
            n('Insufficiency as to what follows, in particular', '2.5.10', 'Secundo in speciali', '2.5.11',
              ibi='at vero si uxores', kids=[
                n('Insufficiency as to the women', '2.5.11', 'Et primo quantum ad mulieres', kids=series('point',
                    ('2.5.11', 'Primo, quod non potest sufficienter ordinari de mulieribus'),
                    ('2.5.12', 'Secundo circa mulieres dicit'))),
                n('Insufficiency as to the rulers', '2.5.11', 'Secundo quantum ad principes', '2.5.13',
                  ibi='insecurum autem'),
                n("Insufficiency as to the city's common happiness", '2.5.11',
                  'Tertio quantum ad communem civitatis felicitatem', '2.5.15',
                  ibi='adhuc autem et felicitatem auferens'),
            ]),
        ]),
    ]),
])

community = n('The question of community, which Plato held most useful to the city', '2.1.4',
              'Primo pertractat quamdam quaestionem de quadam ordinatione, quam Plato dixit esse utilissimam civitati',
              '2.1.5', b=True, kids=[
    n('The question of community raised', '2.1.4', 'Circa primum duo facit. Primo movet quaestionem', '2.1.5', b=True, kids=[
        n('A three-membered question: whether citizens share in all, in nothing, or in some things', '2.1.4',
          'Primo movet quamdam quaestionem trimembrem', '2.1.5'),
        n('One member excluded: that citizens share in nothing', '2.1.4', 'Secundo excludit unum membrum ipsius',
          '2.1.6', ibi='nullo quidem igitur', kids=series('argument',
            ('2.1.6', 'Primo quidem, quia civitas est quaedam communicatio'),
            ('2.1.6', 'Secundo, quia manifestum est quod omnes cives necesse est communicare'))),
        n("The other two members left in doubt: Socrates's law of community", '2.1.4',
          'Tertio quaerit de aliis duobus', '2.1.7', ibi='sed utrum quibuscumque'),
    ]),
    n('The question of community pursued', '2.1.4', 'Secundo prosequitur eam', '2.1.8', ibi='habet itaque difficultates', kids=[
        n('Unfittingness of the position on community of wives and possessions', '2.1.8',
          'Et primo ostendit inconvenientiam praedictae positionis de communitate uxorum et possessionum', '2.1.9',
          kids=[wives, possessions, both]),
        insufficiency,
    ]),
])

socrates_other = n("Socrates's ordering as to other things", '2.1.4',
                   'Secundo prosequitur de ordinatione ipsius quantum ad alia', '2.6.1',
                   ibi='fere autem similiter et quae circa leges', kids=[
    n("Narration of Socrates's other laws", '2.6.1', 'Et primo narrat eas', b=True, kids=[
        n('Intention: the laws that follow on community', '2.6.1', 'Primo dicit de quo est intentio'),
        n('The other laws narrated', '2.6.1', 'Secundo prosequitur intentum', '2.6.2',
          ibi='dividitur autem in duas partes', kids=[
            n("Socrates's laws as to the parts of the city", '2.6.2', 'Et primo quantum ad partes civitatis',
              kids=series('point',
                ('2.6.2', 'Quorum primum est quod Socrates totam multitudinem'),
                ('2.6.2', 'Secundo dicit quod Socrates omisit dicere de agricolis'),
                ('2.6.2', 'Tertio dicit, quod Socrates existimavit quod oportebat mulieres bellare'),
                ('2.6.2', 'Quarto dicit quod alias quidem partes suae politicae implevit'))),
            n("Socrates's laws as to the citizens' training", '2.6.2', 'Secundo quantum ad disciplinam civium', '2.6.3',
              ibi='et de disciplina qualem quamdam', kids=[
                n('Training of the citizens, in common', '2.6.3',
                  'Primo dicit in communi quod Socrates dixit de disciplina civitatis'),
                n('Laws shared with other polities', '2.6.4', 'Ponit ea in quibus conveniebat cum aliis politiis',
                  ibi='legum autem'),
                n("Socrates's own laws", '2.6.5', 'narrat quaedam propria quae Socrates ponebat',
                  ibi='verum tamen in hac inquit'),
            ]),
        ]),
    ]),
    n("Disputation against Socrates's other laws", '2.6.1', 'Secundo disputat contra eas', '2.6.6',
      ibi='superfluum quidem igitur', kids=[
        n("Objections to Socrates's teaching of the laws", '2.6.6', 'Et primo obiicit contra disciplinam legum',
          b=True, kids=[
            n("Socrates's discourses as superfluous and slight", '2.6.6', 'Primo proponit quod intendit'),
            n('The objection made manifest', '2.6.6', 'Secundo manifestat propositum', '2.6.7',
              ibi='quoniam et nunc dictam', kids=[
                n('Objections as to the measure set on the city', '2.6.7',
                  'Et primo improbat dicta Socratis quantum ad mensuram quam civitati imponebat', kids=[
                    n('Objection as to the number of warriors', '2.6.7',
                      'Primo improbat dictum eius quantum ad numerum bellatorum'),
                    n('Objections as to the amount of possession', '2.6.7',
                      'Secundo quantum ad quantitatem possessionis quam taxabat', '2.6.8',
                      ibi='et multitudinem autem possessionis', kids=[
                        n('The measure of possessions in itself', '2.6.8',
                          'Primo improbat mensuram possessionum a Socrate positam secundum se', kids=series('argument',
                            ('2.6.8', 'Dicit ergo primo, quod oportet considerare'),
                            ('2.6.9', 'Secundam rationem ponit', None, 'adhuc autem est temperate quidem'))),
                        n('The omission of a measure for begetting children', '2.6.8',
                          'Secundo quantum ad hoc quod praetermisit mensurare generationem', '2.6.10',
                          ibi='inconveniens autem et possessiones', kids=[
                            n('The omission as unfitting', '2.6.10',
                              'Primo quidem proponit esse inconveniens id quod Socrates dicebat'),
                            n("Socrates's reason: sterility keeps the number constant", '2.6.11',
                              'ponit rationem quae movebat Socratem', ibi='tamquam sufficienter'),
                            n("Insufficiency of Socrates's reason", '2.6.12',
                              'ostendit Aristoteles hanc rationem esse insufficientem', ibi='nunc quidem enim'),
                            n('Begetting of children as more to be limited than substance', '2.6.13',
                              'Proponit quod oportet determinare multitudinem circa generationem filiorum',
                              ibi='magis autem suspicabitur'),
                            n('What is to be observed in setting the limit', '2.6.14',
                              'ostendit quid debeat observari in tali determinatione', ibi='hanc autem multitudinem'),
                            n('Why the number of children must be limited', '2.6.15',
                              'ostendit quomodo oportet determinari multitudinem generatorum', ibi='sinere autem'),
                        ]),
                    ]),
                ]),
                n('Objections as to the distinctions made in the city', '2.6.7', 'Secundo quantum ad distinctionem',
                  '2.6.16', ibi='Fidon quidem igitur', kids=[
                    n('Disagreement with other lawgivers on distinction', '2.6.16',
                      'Primo ostendit quomodo circa distinctionem discordabat ab aliis legislatoribus'),
                    n('Objection as to the distinction of rulers', '2.6.17',
                      'improbat legem Socratis quantum ad distinctionem principum', ibi='derelictum autem est'),
                    n('Objection as to the distinction of possessions', '2.6.18',
                      'improbat positionem Socratis quantum ad distinctionem possessionum',
                      ibi='quoniam autem omnem substantiam'),
                    n('Objection as to the houses', '2.6.19', 'improbat distinctionem Socratis quantum ad domos',
                      ibi='et domiciliorum autem'),
                ]),
            ]),
        ]),
        n("Objections to Socrates's ordering of the parts of the city", '2.6.6',
          'Secundo contra ordinem partium civitatis', '2.7.1', ibi='coordinatio autem tota vult', kids=[
            n("Socrates's ordering as to the people: a polity between democracy and oligarchy", '2.7.1',
              'Et primo quantum ad populum', '2.7.2'),
            n("Objections to Socrates's ordering as to the rulers", '2.7.1', 'Secundo quantum ad principes', '2.7.4',
              ibi='quidam quidem igitur dicunt', kids=[
                n("Socrates's position on the rulers: a mixed regime", '2.7.4', 'Primo ponit positionem eius', kids=[
                    n('The mixing of regimes as expedient', '2.7.4',
                      'Primo proponit quod expedit in civitatibus commisceri praedicta regimina'),
                    n('How Socrates mixed the regimes', '2.7.4', 'Secundo ostendit qualiter Socrates commiscebat',
                      '2.7.5', ibi='in legibus autem iis dictum est'),
                ]),
                n("Refutation of Socrates's mixed regime", '2.7.4', 'Secundo improbat eam', '2.7.6',
                  ibi='quas aut omnino', kids=[
                    n('The mixture as unfitting in itself', '2.7.6',
                      'Et primo ostendit hanc ordinationem secundum se inconvenientem esse'),
                    n("Socrates's statutes as unfitting to the mixture", '2.7.6',
                      'Secundo ostendit, quod ea, quae statuebat, non erant convenientia huic commixtioni', '2.7.7',
                      ibi='deinde neque habens videtur', kids=[
                        n('Statutes not agreeing with the mixture', '2.7.7',
                          'Primo ostendit, quod ea quae statuebat Socrates, non conveniebant praedictae commixtioni',
                          kids=[
                            n("The point proposed: nothing monarchic in Socrates's statutes", '2.7.7', 'Primo proponit quod intendit'),
                            n('Proof that the statutes do not fit the mixture', '2.7.7', 'Secundo manifestat propositum', '2.7.8',
                              ibi='palam autem ex principantium', kids=[
                                n('Election of rulers: nothing monarchic', '2.7.8',
                                  'Et primo circa electionem principum'),
                                n('Election of councillors: a leaning toward oligarchy', '2.7.8',
                                  'Secundo circa electionem consiliorum', '2.7.9', ibi='oligarchicam autem'),
                            ]),
                            n('How the mixture could be made', '2.7.7',
                              'Tertio ostendit quomodo praedicta commixtio fieri posset', '2.7.10',
                              ibi='quomodo quidem igitur'),
                        ]),
                        n('The election of rulers as dangerous', '2.7.7', 'Secundo, quod erant secundum se periculosa',
                          '2.7.11', ibi='habet autem, et circa electionem'),
                    ]),
                ]),
            ]),
        ]),
    ]),
])

phaleas = n("Phaleas's ordering of the city", '2.1.4',
            'In secunda ponit ordinationem civitatis traditam a quodam qui Felleas dicebatur', '2.8.1',
            ibi='sunt autem quaedam', kids=[
    n("Narration of Phaleas's ordering", '2.8.1', 'Primo narrat eius ordinationem', b=True, kids=[
        n("Comparison of Phaleas's and the following polities with Socrates's", '2.8.1',
          'Primo comparat istam politiam et sequentes ad praecedentem ordinationem Socratis vel Platonis'),
        n("Phaleas's ordering narrated", '2.8.1', 'Secundo enarrat huius politiae ordinationem', '2.8.2',
          ibi='videtur enim quibusdam', kids=[
            n("The lawgivers' aim: the ordering of possessions", '2.8.2',
              'Primo ostendit ad quid plurimi legislatorum intenderunt'),
            n("Phaleas's ordinance: equal possessions", '2.8.3', 'ostendit quid circa hoc Phaleas ordinaverit',
              ibi='propter quod Felleas'),
            n("Plato's different ordinance in the Laws", '2.8.4',
              'ostendit quomodo diversimode circa hoc Plato ordinavit', ibi='Plato autem leges'),
            n('The common defect: the number of children unregulated', '2.8.5',
              'ostendit in quo omnes huiusmodi deficiebant', ibi='oportet autem neque hoc latere'),
        ]),
    ]),
    n("Approval of Phaleas's measure of substance", '2.8.1', 'Secundo approbat eam quantum ad id quod bene dicebat',
      '2.8.6', ibi='quia quidem igitur habet', kids=series('argument',
        ('2.8.6', 'Primo quidem per auctoritatem antiquorum legislatorum'),
        ('2.8.7', 'ostendit idem per inconvenientia quae sequuntur', None, 'hoc autem solutum'))),
    n("Objections to Phaleas's ordering", '2.8.1', 'Tertio improbat eam quantum ad id in quo deficiebat', '2.8.8',
      ibi='sed est aequalitatem', kids=[
        n("Objections to Phaleas's omissions", '2.8.8', 'Et primo quantum ad hoc, quod aliqua praetermisit', kids=[
            n("Omission of the citizens' training", '2.8.8',
              'Primo ostendit, quod praetermisit ea quae pertinent ad disciplinam civium', '2.8.9', kids=[
                n('First argument', '2.8.9', 'quarum, prima est, quod contingit esse aequalitatem substantiae'),
                n('Second argument', '2.8.10', 'Secundam rationem ponit', ibi='adhuc autem si quis',
                  unsure='a listed argument with its own two parts, so kept as a part', kids=[
                    n('The argument stated: desires to be regulated more than possessions', '2.8.10',
                      'Primo ponit rationem'),
                    n("Exclusion of Phaleas's reply", '2.8.11', 'excludit responsionem Phaleae',
                      ibi='sed forte utique dicet'),
                ]),
            ]),
            n("Omission of what belongs to the city's peace", '2.8.8',
              'Secundo, quod praetermisit ea quae pertinent ad pacem civitatis', '2.8.12', ibi='adhuc dissident',
              kids=series('argument',
                ('2.8.12', 'Et circa hoc ponit tres rationes'),
                ('2.8.13', 'Secundam rationem ponit', None, 'non solum autem homines'),
                ('2.8.14', 'Tertiam rationem ponit', None, 'iniuriantur'))),
            n('Omission of what belongs to civil life', '2.8.8',
              'Tertio ex hoc, quod praetermisit ea, quae pertinent ad civilem conversationem', '2.8.15',
              ibi='adhuc multa opus est'),
        ]),
        n("Objections to Phaleas's regulation of substance", '2.8.8',
          'Secundo quantum ad hoc, quod substantias non convenienter regulavit', '2.9.1',
          ibi='similiter autem et de possessione', kids=series('argument',
            ('2.9.1', 'Et circa hoc ponit quatuor rationes'),
            ('2.9.3', 'Secundam rationem ponit', None, 'est quidem igitur aliquid'),
            ('2.9.4', 'Tertiam rationem ponit', None, 'adhuc autem malitia hominum'),
            ('2.9.6', 'Quartam rationem ponit', None, 'non bene autem'))),
        n("Objection to Phaleas's ordinance on artisans", '2.8.8',
          'Tertio, quantum ad hoc, quod de artificibus inconvenienter assignavit', '2.9.7',
          ibi='videtur autem ex legislatione'),
    ]),
])

hippodamus = n("Hippodamus's ordering of the city", '2.1.4', 'In tertia ponit ordinationem Hyppodami', '2.10.1',
               ibi='Hyppodamus autem', kids=[
    n('Condition of the lawgiver Hippodamus', '2.10.1', 'Primo exponit conditionem legislatoris', b=True, kids=[
        n("Hippodamus's discovery in the political art", '2.10.1',
          'Primo dicit quid in arte politica Hippodamus adinvenit'),
        n("Hippodamus's manner of life", '2.10.1', 'Secundo exponit conversationem ipsius'),
        n("Hippodamus's studies", '2.10.1', 'Tertio exponit studium ipsius'),
    ]),
    n("Narration of Hippodamus's polity", '2.10.1', 'Secundo narrat politiam ipsius, quam ipse instituit', '2.10.2',
      ibi='construxit autem civitatem', kids=[
        n("Hippodamus's divisions", '2.10.2', 'Et primo quantum ad divisiones quas adinvenit', kids=[
            n('Division of the multitude of citizens', '2.10.2', 'Primo ostendit quomodo divisit civium multitudinem'),
            n("Division of the city's possessions", '2.10.2', 'Secundo quomodo divisit civitatis possessiones', '2.10.3',
              ibi='dividebat autem in tres partes'),
        ]),
        n("Hippodamus's ordering of judgments", '2.10.2', 'Secundo quantum ad iudicia', '2.10.4',
          ibi='putavit autem et species legum', kids=[
            n('Three kinds of law of judgment', '2.10.4',
              'Primo dicit quod putavit leges iudiciorum esse solummodo tres'),
            n('A chief court of appeal', '2.10.4', 'Secundo ibi, lege autem statuit', ibi='lege autem statuit'),
            n('The manner of judging: each judge by himself', '2.10.4', 'Ponit modum quem in iudicando volebat observari',
              ibi='iudicia autem'),
        ]),
        n("Hippodamus's ordering of the citizens' training", '2.10.2', 'Tertio quantum ad civium disciplinam', '2.10.5',
          ibi='adhuc autem legem', kids=series('law',
            ('2.10.5', 'quarum prima est quod illi qui invenerunt aliquid ordinandum'),
            ('2.10.5', 'Secundam legem ponit', None, 'et pueris eorum'),
            ('2.10.5', 'Tertiam legem ponit', None, 'principes autem'),
            ('2.10.5', 'Quartam legem ponit de officio principum', None, 'electos autem'))),
    ]),
    n("Objections to Hippodamus's polity", '2.10.1', 'Tertio improbat eam quantum ad aliqua', '2.11.1',
      ibi='dubitabit autem utique aliquis', kids=[
        n("Objections to Hippodamus's division", '2.11.1', 'Et primo quantum ad divisionem quam instituit', '2.11.2',
          b=True, kids=[
            n('Objections to the division of the parts of the city', '2.11.1',
              'Primo improbat divisionem institutam ab Hippodamo quantum ad partes civitatis', '2.11.2', kids=[
                n('Objection as to the artisans', '2.11.1', 'Primo improbat divisionem partium civitatis quantum ad artifices',
                  '2.11.2'),
                n('Objection as to the warriors', '2.11.1', 'Secundo quantum ad bellatores', '2.11.3', ibi='sed oportet'),
                n('Objection as to the farmers', '2.11.1', 'Tertio quantum ad agricolas', '2.11.4',
                  ibi='adhuc agricolae'),
            ]),
            n('Objection to the division of possessions', '2.11.1', 'Secundo quantum ad possessiones', '2.11.5',
              ibi='adhuc autem communem'),
        ]),
        n("Objections to Hippodamus's law of judgment", '2.11.1', 'Secundo quantum ad ea quae de iudicio dixit',
          '2.11.6', ibi='non bene autem neque de iudicio', kids=[
            n('Objections to the statute itself', '2.11.6', 'Primo improbat statutum', kids=series('argument',
                ('2.11.6', 'circa quarum primam dicit'),
                ('2.11.7', 'Secundam rationem ponit', None, 'deinde quomodo non erit plenum turbatione'))),
            n("Objection to the statute's reason: avoiding perjury", '2.11.6', 'Secundo rationem statuti', '2.11.8',
              ibi='adhuc nullus degerare cogit'),
        ]),
        n("Objections to Hippodamus's law of honours for discoverers", '2.11.1',
          'Tertio quantum ad ea quae instituit de disciplina civium', '2.12.1', ibi='de eo autem quod invenientibus',
          kids=[
            n('Objection to the statute', '2.12.1', 'Primo improbat statutum'),
            n('Questions on changing the laws', '2.12.1', 'Secundo movet quasdam quaestiones', '2.12.2',
              ibi='quoniam autem fecimus', kids=[
                n('Whether laws should be changed', '2.12.2', 'Et primo, utrum oportet leges mutare', kids=[
                    n('Arguments that laws should be changed', '2.12.2',
                      'Primo inducit rationes ad ostendendum quod oportet leges mutare', kids=series('argument',
                        ('2.12.2', 'Circa quarum primam dicit'),
                        ('2.12.3', 'Secundam rationem ponit', None, 'signum autem'),
                        ('2.12.4', 'Tertiam rationem ponit', None, 'verisimileque'),
                        ('2.12.5', 'Quartam rationem ponit', None, 'ad haec autem'))),
                    n('The contrary', '2.12.2', 'Secundo inducit ad contrarium', '2.12.6',
                      ibi='alio autem modo considerantibus', kids=[
                        n('The truth of the question: old laws not lightly changed', '2.12.6',
                          'Et primo ostendit veritatem quaestionis'),
                        n('Solution to one of the arguments: the likeness of law to art', '2.12.6',
                          'Secundo solvit quamdam inductarum rationum', '2.12.7', ibi='mendax quoque'),
                    ]),
                ]),
                n('By whom and how laws are to be changed', '2.12.2',
                  'Secundo si sunt mutandae, a quibus et quomodo', '2.12.8', ibi='adhuc autem si mutandae'),
            ]),
        ]),
    ]),
])

lacedaemon = n('The Lacedaemonian polity', '2.13.1', 'Et primo de politia Lacedaemoniorum sive Lachosensium', kids=[
    n('The manner of considering these polities', '2.13.1',
      'Primo ponit modum considerationis necessariae circa has politias', b=True),
    n('The Lacedaemonian polity considered', '2.13.1', 'Secundo agit de politia Lacedaemoniorum', '2.13.2',
      ibi='quod quidem igitur oportet', kids=[
        n('The Lacedaemonian polity as to what the citizens have', '2.13.2',
          'Et primo quantum ad ea quae habentur a civibus', b=True, kids=[
            n('The Lacedaemonian polity as to slaves', '2.13.2', 'Primo prosequitur ea quae pertinent ad servos'),
            n('The Lacedaemonian polity as to women', '2.13.2', 'Secundo ea quae pertinent ad mulieres', '2.13.5',
              ibi='adhuc autem ad mulieres', kids=[
                n("Necessity of the women's good training", '2.13.5',
                  'Primo ostendit, necessarium esse, quod mulieres in civitate bene disciplinentur', kids=series('harm',
                    ('2.13.5', 'Primo quidem ad electionem politiae'),
                    ('2.13.5', 'Secundo ad felicitatem civitatis'))),
                n('What the Lacedaemonians observed about women', '2.13.5',
                  'Secundo ostendit quid circa hoc Lacedaemonii observarent', '2.13.6', ibi='quod quidem ibi accidit'),
                n('Ill consequences of that observance', '2.13.5',
                  'Tertio ostendit, quae inconvenientia ex hac observantia sequerentur', '2.13.7', ibi='itaque necessarium',
                  kids=series('ill consequence',
                    ('2.13.7', 'quorum primum est, quod necessarium est in tali politia'),
                    ('2.13.7', 'Secundum inconveniens ponit', None, 'aliterque si existant'),
                    ('2.13.7', 'Tertio inconveniens ponit', None, 'et multa dispensabantur'),
                    ('2.13.7', 'Quartum inconveniens ponit', None, 'utili autem existente'))),
                n('Cause of that observance', '2.13.5', 'Quarto ostendit, quae fuerit causa huius observantiae',
                  '2.13.8', ibi='a principio quidem igitur'),
            ]),
            n('The Lacedaemonian polity as to possessions', '2.13.2', 'Tertio ea quae pertinent ad possessiones',
              '2.13.9', ibi='post ea enim quae nunc dicta sunt', kids=[
                n('Unequal possessions as harmful to the city', '2.13.9',
                  'Et primo improbat politiam ipsorum circa possessiones, ostendens eam esse nocivam civitati', kids=[
                    n('The inequality of possessions among them', '2.13.9',
                      'Primo proponit quod apud eos erat irregularitas possessionum'),
                    n('Source of the inequality', '2.13.9', 'Secundo ostendit unde provenerat', '2.13.10',
                      ibi='hoc autem et per leges'),
                    n('Harm that followed from it', '2.13.9', 'Tertio ostendit nocumentum quod ex hoc est secutum',
                      '2.13.11', ibi='igitur cum possit regio'),
                ]),
                n("Unequal possessions as contrary to the lawgiver's intention", '2.13.9',
                  'Secundo ostendens eam esse contrariam legislatoris intentioni', '2.13.12', ibi='contraria autem'),
            ]),
        ]),
        n('Objections to the Lacedaemonian polity as to the order of the citizens', '2.13.2',
          'Secundo quantum ad ordinem ipsorum civium', '2.14.1', ibi='at vero et quae circa efforiam', kids=[
            n('Objections as to the rulers', '2.14.1', 'Et primo quantum ad principes', kids=[
                n('Objections to the ephorate', '2.14.1', 'et de his primo tractat', kids=[
                    n('Objection to the ephorate as to the persons appointed', '2.14.1',
                      'Primo quidem quantum ad conditionem personarum quae in hoc principatu constituebantur'),
                    n('Objection to the ephorate as to its great power', '2.14.2',
                      'improbat praedictum principatum quantum ad magnam potestatem quam habebat',
                      ibi='et propter principatum esse'),
                    n('Objection to the ephorate as to election', '2.14.3',
                      'improbat hunc principatum quantum ad electionem', ibi='sed eligibilem'),
                    n('Objection to the ephorate as to its discretion in judging', '2.14.4',
                      'improbat praedictum principatum quantum ad arbitrium quod habebat',
                      ibi='adhuc autem et iudiciorum'),
                    n("Objection to the ephorate as to the ephors' manner of life", '2.14.5',
                      'improbat praedictum principatum quantum ad eorum conversationem', ibi='est autem et dieta'),
                ]),
                n('Objections to the rule of the elders', '2.14.1', 'Et iterum seniores quidam, et de his tractat secundo',
                  '2.14.6', ibi='habent autem et quae circa seniorum', kids=[
                    n("Objection as to the elders' power", '2.14.6', 'Et primo quantum ad potestatem ipsorum'),
                    n("Objections as to the elders' election", '2.14.6', 'Secundo quantum ad electionem eorum', '2.14.7',
                      ibi='adhuc autem et electionem', kids=series('argument',
                        ('2.14.7', 'Circa quarum primam dicit'),
                        ('2.14.7', 'Secundam rationem ponit', None, 'nunc autem'))),
                ]),
                n('Objection as to the kingship', '2.14.1', 'Erat etiam rex in civitate, et de hoc tractat tertio',
                  '2.14.8', ibi='de regno autem siquidem melius est'),
            ]),
            n('Objection as to the people: the common meals', '2.14.1', 'Secundo quantum ad populum', '2.14.9',
              ibi='non bene autem neque circa convivia'),
            n('Objections as to the warriors', '2.14.1', 'Tertio quantum ad bellatores viros', '2.14.10',
              ibi='eam autem quae circa navigii', kids=[
                n('Objection as to the warriors at sea', '2.14.10', 'Et primo quantum ad bellatores belli navalis'),
                n('Objection as to all the warriors in common: the supposition of the laws', '2.14.10',
                  'Secundo communiter quantum ad omnes', '2.14.11', ibi='et hoc autem suppositionem'),
                n("Objection as to the soldiers' pay and the public treasury", '2.14.10',
                  'Tertio quantum ad ipsorum stipendia', '2.14.12', ibi='prave autem habet'),
            ]),
        ]),
    ]),
])

crete = n('The Cretan polity', '2.13.1', 'Secundo de politia Cretensium', '2.15.1', ibi='Cretensium autem politia', kids=[
    n('Comparison of the Cretan polity with the Lacedaemonian', '2.15.1',
      'Et primo comparat hanc politiam ad praecedentem', kids=[
        n('The comparison in common', '2.15.1', 'Primo ponit in communi comparationem istarum politiarum'),
        n('Reason for the comparison', '2.15.1', 'Secundo assignat rationem positae comparationis', '2.15.2',
          ibi='et enim videtur', kids=[
            n('The Lacedaemonian polity as taken from the Cretan', '2.15.2',
              'Et primo ostendit huius causam esse ex hoc quod Lacedaemonica sumpta est a Cretensi'),
            n('Why the Cretan polity was earlier: the island\'s position', '2.15.2',
              'Secundo assignat causam quare Cretensis fuit prior', '2.15.3', ibi='videtur autem insula'),
        ]),
        n('The comparison in particular', '2.15.1', 'Tertio explicat praedictam comparationem in speciali', '2.15.4',
          ibi='habet autem proportionaliter', kids=[
            n('Points of agreement of the two polities', '2.15.4', 'Et primo ostendit in quibus conveniunt ambae politiae',
              kids=series('point',
                ('2.15.4', 'Primo quidem in agricultura'),
                ('2.15.4', 'Secundo quantum ad convivia publica'),
                ('2.15.4', 'Tertio quantum ad ordinem politiae'))),
            n('Where the Cretan polity is better: the common meals', '2.15.4',
              'Secundo in quibus politia Cretensis habet melius', '2.15.5', ibi='quod quidem igitur conviviorum'),
            n('Where the Cretan polity is worse: the cosmi', '2.15.4', 'Tertio in quibus habet peius', '2.15.6',
              ibi='quae autem circa cosmos'),
        ]),
    ]),
    n('Objections to the Cretan polity', '2.15.1', 'Secundo improbat eam', '2.15.7', ibi='de quibus eosdem utique dicet',
      kids=[
        n('Objections as to the Cretan statutes', '2.15.7', 'Et primo quantum ad statuta quae ponebant', kids=[
            n('The statutes refuted', '2.15.7', 'Primo improbat eorum statuta'),
            n('Exclusion of a reply: the absence of sedition', '2.15.7', 'Secundo excludit quamdam responsionem',
              '2.15.8', ibi='quiescere'),
        ]),
        n('Objections as to the Cretan remedies', '2.15.7', 'Secundo quantum ad remedia quae adhibebant', '2.15.9',
          ibi='quam autem faciunt', kids=[
            n('The remedies set out', '2.15.9', 'Et primo ponit ea', kids=[
                n('Remedies against the persons of bad rulers', '2.15.9',
                  'Primo ponit remedia, quae erant contra personas male principantium'),
                n('The remedy against the office itself', '2.15.9', 'Secundo remedium, quod erat contra ipsum principatum',
                  '2.15.10', ibi='omnium autem pessimum'),
            ]),
            n('The remedies refuted', '2.15.9', 'Secundo improbat', '2.15.11', ibi='aut et palam', kids=series('sign',
                ('2.15.12', 'quorum unum est, quod status incolarum perseverat'),
                ('2.15.12', 'Secundum signum est'))),
        ]),
    ]),
])

carthage = n('The Carthaginian polity', '2.13.1', 'Tertio de politia Calchedoniorum', '2.16.1',
             ibi='politizare autem videntes', unsure="Aquinas's 'Calchedonii' (Moerbeke's rendering) are Aristotle's Carthaginians",
             kids=[
    n('Commendation of the Carthaginian polity with the foregoing', '2.16.1',
      'Primo commendat huiusmodi politiam simul cum praemissis'),
    n('Likeness of the Carthaginian polity to the Lacedaemonian', '2.16.1',
      'Secundo ostendit convenientiam huius politiae ad praemissas', '2.16.2', ibi='habet autem similia',
      kids=series('point',
        ('2.16.2', 'Et primo quidem quantum ad hoc, quod apud ipsos fiebant convivia societatum'),
        ('2.16.2', 'Secundo quantum ad regimen civitatis'))),
    n('Objections to the Carthaginian polity', '2.16.1', 'Tertio improbat quaedam circa ipsam', '2.16.3',
      ibi='et melius autem reges', kids=[
        n('Objection to what was not well established: kings from one family', '2.16.3',
          'Et primo quidem quantum ad hoc, quod non erat apud eos bene statutum'),
        n("Objections to its departure from the lawgiver's intention", '2.16.3',
          'Secundo quantum ad hoc, quod non concordabat intentioni legislatoris', '2.16.4',
          ibi='eorum autem quae ad suppositionem', kids=[
            n('Leanings toward democracy and toward oligarchy', '2.16.4',
              'Primo ostendit, quod in quibusdam divertebat ad democratiam, in quibusdam ad oligarchiam'),
            n('The greater leaning toward oligarchy', '2.16.4', 'Secundo ostendit, quod magis divertebat ad oligarchiam',
              '2.16.5', ibi='transgreditur autem aristocratiae', kids=[
                n('Election of rulers for wealth', '2.16.5', 'Et hoc quantum ad duo', kids=[
                    n('Where the polity leaned toward oligarchy', '2.16.5',
                      'Primo ostendit in quo declinabat ad oligarchiam'),
                    n('Refutation of election for wealth', '2.16.5', 'Secundo improbat', '2.16.6',
                      ibi='oportet autem putare', kids=[
                        n('Refutation of the reason for it', '2.16.6', 'Et primo rationem qua movebantur'),
                        n('Refutation of the ordinance itself', '2.16.6', 'Secundo ipsam ordinationem', '2.16.7',
                          ibi='si autem oportet', kids=series('argument',
                            ('2.16.7', 'Primo quidem ostendens eam esse periculosam'),
                            ('2.16.7', 'Secundo, ibi, dignius', None, 'dignius'))),
                    ]),
                ]),
                n('Many offices held by one man', '2.16.5', 'quorum secundum ponit ibi, pravum autem utique', '2.16.8',
                  ibi='pravum autem utique'),
            ]),
            n('Objection to the remedy for the leaning toward oligarchy', '2.16.4',
              'Tertio improbat remedium, quod contra hoc apponebant', '2.16.9', ibi='oligarchia autem'),
        ]),
    ]),
])

pronounced = n('Those who pronounced on polities', '2.1.4',
               'Secundo ostendit qui fuerunt et quales, qui de huiusmodi se intromiserunt', '2.17.1',
               ibi='eorum autem qui pronuntiaverunt', b=True, kids=[
    n('Difference between those who pronounced on polities', '2.17.1', 'Primo determinat eorum differentiam adinvicem'),
    n('Founders of polities: Solon', '2.17.1', 'Secundo determinat de quibusdam qui instituerunt politias', '2.17.2',
      ibi='de ea quidem igitur', kids=[
        n("Solon's institution", '2.17.2', 'Primo ostendit quid Solon instituit'),
        n('Reproach of Solon by some', '2.17.2', 'Secundo quomodo a quibusdam reprehendebatur', '2.17.3',
          ibi='propter quod et quidam'),
        n('Excuse of Solon', '2.17.2', 'Tertio excusat ipsum', '2.17.4', ibi='videtur autem hoc'),
    ]),
    n('Lawgivers', '2.17.1', 'In tertia determinat de quibusdam, qui fuerunt legislatores', '2.17.5',
      ibi='legislatores autem', kids=[
        n('Who the lawgivers were, and for whom they made laws', '2.17.5',
          'Et primo ostendit qui fuerint, et quibus leges imposuerint', kids=[
            n('Lawgivers in Italy', '2.17.5', 'Primo agit de quibusdam legislatoribus in Italia'),
            n('Lawgivers in Greece', '2.17.5', 'Secundo de quibusdam legislatoribus Graeciae', '2.17.6',
              ibi='fuit autem et Philolaus'),
        ]),
        n('What laws they made', '2.17.5', 'Secundo, quas leges tulerint', '2.17.7', ibi='legislator autem fuit'),
    ]),
])

others = n("Others' teachings on the political community", '2.1.1',
           'Primo enim ponit ea quae ab aliis dicta sunt de politica communicatione', b=True, kids=[
    n('Intention: the best political community', '2.1.1', 'Primo dicit de quo est intentio', b=True, kids=[
        n('The intention stated', '2.1.1', 'Primo proponit suam intentionem'),
        n('Excuse for the inquiry: others have not spoken well', '2.1.1', 'Secundo excusat eam', '2.1.3',
          ibi='adhuc autem quaerere'),
    ]),
    n("The intention pursued: others' orderings of the city", '2.1.1', 'Secundo prosequitur suam intentionem', '2.1.4',
      ibi='principium autem primo faciendum', kids=[
        n('Orderings of the city handed down by diverse men', '2.1.4',
          'Et primo ponit diversas ordinationes civitatum traditas a diversis', b=True, kids=[
            n('Orderings handed down by certain wise men', '2.1.4',
              'In prima enim ponit ordinationes civitatis quae sunt ab aliquibus sapientibus traditae', b=True, kids=[
                n('The ordering of the city handed down by Socrates or Plato', '2.1.4',
                  'Primo ponit ordinationem civitatis, quam tradidit Socrates vel Plato discipulus eius', '2.1.5',
                  b=True, kids=[community, socrates_other]),
                phaleas,
                hippodamus,
            ]),
            n('Polities observed in certain well-ordered cities', '2.1.4',
              'In secunda ponit eas quae in quibusdam civitatibus ordinate viventibus observantur', '2.13.1',
              ibi='de ea autem quae Lacedaemoniorum', kids=[lacedaemon, crete, carthage]),
        ]),
        pronounced,
    ]),
])

# ---------------------------------------------------------------- Book III, lect. 1-6: the proper teaching
what_citizen = n('What a citizen is', '3.1.4', 'In prima ostendit quid sit civis', '3.1.5', b=True, kids=[
    n('Determination of the citizen', '3.1.4', 'Primo determinat quid sit civis', '3.1.5', b=True, kids=[
        n('The citizen according to the truth of the thing', '3.1.4',
          'Primo ostendit, quid sit civis secundum rei veritatem', '3.1.5', kids=[
            n('Ways of being a citizen in a qualified sense, not _simpliciter_', '3.1.4',
              'Primo ponit quosdam modos secundum quos aliqui sunt cives secundum quid et non simpliciter', '3.1.5',
              kids=series('way',
                ('3.1.5', 'Et primus quidem modus est secundum habitationem'),
                ('3.1.5', 'Secundus modus est'),
                ('3.1.5', 'Sicut etiam tertio modo dicimus pueros cives'))),
            n('The citizen _simpliciter_', '3.1.4', 'Secundo ostendit quid sit civis simpliciter', '3.1.6',
              ibi='civis autem simpliciter', kids=[
                n('A determination of the citizen: one who shares in judgment and rule', '3.1.6',
                  'Primo ponit quamdam determinationem civis'),
                n('The determination as not common to every polity', '3.1.6',
                  'Secundo ostendit quod illa determinatio non est communis in qualibet politia', '3.1.7',
                  ibi='oportet autem non latere'),
                n('Correction of the determination to make it common', '3.1.6',
                  'Tertio ostendit quomodo possit corrigi ut sit communis', '3.1.8', ibi='sed habet directionem'),
            ]),
        ]),
        n('Exclusion of a false determination of the citizen: by birth from citizens', '3.1.4',
          'Secundo excludit quandam falsam determinationem', '3.1.9', ibi='determinant etiam secundum usum'),
    ]),
    n('Doubts about the citizen', '3.1.4', 'Secundo movet circa hoc quasdam dubitationes', '3.2.1',
      ibi='sed forte illi magis', kids=[
        n('First doubt', '3.2.1', 'Est autem prima dubitatio de his qui facta mutatione politiae assumuntur',
          unsure='doubts kept as parts, not listed: the fourth has parts of its own'),
        n('Second doubt', '3.2.2', 'Secundam dubitationem movet', ibi='equidem cum hoc'),
        n('Third doubt', '3.2.3', 'Tertiam dubitationem ponit', ibi='de eo autem quod est iuste'),
        n('Fourth doubt', '3.2.4', 'Quartam dubitationem ponit', ibi='videtur autem sermo', kids=[
            n('The fourth doubt in general: when a city is the same', '3.2.4',
              'Et primo ponit hanc dubitationem in generali'),
            n('The fourth doubt divided: as to place and as to men', '3.2.4',
              'dividit praedictam dubitationem in duas partes', ibi='superficialis quidem igitur', kids=[
                n('Sameness of the city as to place', '3.2.4', 'circa locum civitatis'),
                n('Sameness of the city as to the same men in the same place', '3.2.5',
                  'Sed tunc remanet alia dubitatio, quam tangit ibi', ibi='similiter autem et hominum', kids=[
                    n('Walls excluded as the ground of unity', '3.2.5', 'Et primo excludit unam rationem unitatis'),
                    n('Succession of the same race as ground of unity', '3.2.7', 'inquirit de alia ratione unitatis',
                      ibi='sed et eisdem', unsure='announced only by "Et primo" in 3.2.5 and "Deinde" here'),
                    n("The true ground of the city's unity: the polity", '3.2.8',
                      'solvens hanc dubitationem ostendit veram rationem unitatis civitatis', ibi='aut homines quidem'),
                ]),
            ]),
        ]),
    ]),
])

virtue = n('The virtue that makes a good citizen', '3.1.4', 'In secunda ostendit quae sit virtus, quae facit bonum civem',
           '3.3.1', ibi='his autem quae dicta sunt', kids=[
    n('Whether the virtue of the good citizen and of the good man are the same', '3.3.1',
      'In prima ostendit, quod non est simpliciter eadem virtus civis, et virtus boni viri', b=True, kids=[
        n("The good citizen's virtue as not _simpliciter_ the good man's", '3.3.1',
          'Primo ostendit, quod non est eadem simpliciter virtus civis, et boni viri', kids=[
            n('Intention: the virtue of the citizen to be shown in outline', '3.3.1', 'Primo dicit de quo est intentio'),
            n('Proof that the two virtues are not the same', '3.3.2',
              'ostendit, quod non sit eadem virtus civis et boni viri, tribus rationibus', ibi='sicut igitur nauta',
              kids=series('argument',
                ('3.3.2', 'In quarum prima praemittit similitudinem'),
                ('3.3.3', 'Secundam rationem ponit', None, 'quinimmo et secundum alium modum'),
                ('3.3.4', 'Tertiam rationem ponit', None, 'adhuc quoniam et ex dissimilibus'))),
        ]),
        n("Some citizen's virtue as the same as the good man's: the ruler's", '3.3.1',
          'In secunda ostendit, quod alicuius civis est eadem virtus, quae et boni viri', '3.3.5',
          ibi='sed forte erit alicuius', kids=[
            n("The good ruler's virtue as the good man's: prudence", '3.3.5', 'Primo ostendit propositum'),
            n("Conclusion: the good citizen's virtue _simpliciter_ not the good man's", '3.3.5',
              'Secundo ex hoc concludit conclusionem probatam in praemissis', '3.3.6', ibi='et disciplinam autem'),
            n('A doubt: the citizen praised for knowing how to rule and be ruled', '3.3.5',
              'Tertio movet quamdam dubitationem circa praemissa, et solvit', '3.3.7', ibi='at vero laudatur', kids=[
                n('The objection', '3.3.7', 'Primo obiicit contra praemissa'),
                n('Solution to the doubt', '3.3.7', 'Secundo solvit', '3.3.8', ibi='quoniam igitur aliquando videtur',
                  kids=[
                    n("How the ruler's and the subject's training are the same and how not", '3.3.8',
                      'Et primo ponit, quomodo est eadem disciplina principis et subiecti, et quomodo non', kids=[
                        n('The point proposed', '3.3.8', 'Primo proponit quod intendit'),
                        n('Despotic rule: the ruler need not learn the work of the ruled', '3.3.9',
                          'Ponit unum modum principatus', ibi='est enim principatus'),
                        n('Civil rule: the ruler learns by being ruled', '3.3.10', 'Ponit alium principatum',
                          ibi='sed est quidam principatus'),
                    ]),
                    n("How the ruler's and the subject's virtue are the same and how not", '3.3.8',
                      'Secundo ostendit, quomodo sit eadem virtus utriusque', '3.3.11', ibi='horum autem virtus'),
                ]),
            ]),
        ]),
    ]),
    n('The doubt whether artisans are citizens', '3.3.1', 'In secunda parte movet circa hoc quasdam dubitationes',
      '3.4.1', ibi='circa civem autem', kids=[
        n('The doubt raised: whether only one who can share in rule is a citizen', '3.4.1', 'Primo movet dubitationem'),
        n('Solution to the doubt: not all necessary to the city are citizens', '3.4.1', 'Secundo solvit eam', '3.4.2',
          ibi='aut propter hanc quidem rationem'),
        n('The solution made manifest', '3.4.1', 'Tertio solutionem manifestat', '3.4.4',
          ibi='manifestum autem hinc parum', kids=[
            n('The citizen as differing in diverse polities', '3.4.4',
              'Primo ostendit, quomodo aliquis diversimode in diversis politiis est civis'),
            n('The citizen in the fullest sense: one who can share in rule', '3.4.4',
              'Secundo ostendit, quod maxime civis est in qualibet politia, qui potest participare principatu', '3.4.6',
              ibi='quod dicitur maxime civis'),
            n("Summary on the citizen's virtue", '3.4.4',
              'Tertio epilogando colligit ea quae dicta sunt de virtute civis', '3.4.7'),
        ]),
    ]),
])

common = n('What belongs to polity in common: the city and the citizen', '3.1.1',
           'In prima parte determinat id, quod pertinet ad politiam in communi', b=True, kids=[
    n('Intention: the city, and so the citizen, to be considered first', '3.1.1', 'In prima dicit de quo est intentio',
      '3.1.2', b=True, kids=[
        n('The city as to be considered first', '3.1.1',
          'Primo ostendit, quod ad tractandum de politiis, necesse est primo considerare de civitate', '3.1.2',
          kids=series('argument',
            ('3.1.2', 'quarum prima est, quia de hoc potest esse dubitatio'),
            ('3.1.2', 'Secunda ratio est, quia tota intentio eorum'))),
        n('What a citizen is, as to be considered', '3.1.1',
          'Secundo ostendit, quod ad tractandum de civitate, necesse est considerare quid sit civis', '3.1.3',
          ibi='quoniam autem civitas', kids=series('argument',
            ('3.1.3', 'quarum prima talis est'),
            ('3.1.3', 'Secunda ratio est, quod de hoc etiam contingit dubitationem esse'))),
    ]),
    n('The citizen', '3.1.1', 'In secunda prosequitur propositum', '3.1.4', ibi='eos quidem igitur qui aliter qualiter',
      kids=[what_citizen, virtue]),
])

division = n('The division of polities', '3.1.1', 'In secunda dividit politias', '3.5.1',
             ibi='quoniam autem haec determinata sunt', kids=[
    n('The number and kinds of polities', '3.5.1', 'In prima distinguit politias', b=True,
      unsure="3.5.1 announces two more parts not reached: what is just in each polity ('sumendum autem') and which is better ('habet autem dubitationem')",
      kids=[
        n('Intention: whether there is one polity or many', '3.5.1', 'Primo dicit de quo est intentio', b=True),
        n('What a polity is: the order of the city as to its offices', '3.5.1', 'Secundo ostendit quid sit politia',
          '3.5.2', ibi='est autem politia'),
        n('Division of the polities', '3.5.1', 'Tertio dividit politias', '3.5.3', ibi='supponendum itaque primo', kids=[
            n('Right polities distinguished from unjust', '3.5.3',
              'Et primo ostendit quomodo distinguantur rectae politiae ab iniustis', b=True, kids=[
                n('End for which the city is ordered', '3.5.3', 'Primo ostendit ad quid sit civitas ordinata', kids=[
                    n('Intention: two things to be premised', '3.5.3', 'Primo dicit de quo est intentio'),
                    n("The city's end: living well, and living", '3.5.3', 'Secundo incipit exequi propositum', '3.5.4',
                      ibi='dictum est autem'),
                ]),
                n('The kinds of rule distinguished', '3.5.3', 'Secundo ostendit quomodo distinguantur principatus adinvicem',
                  '3.5.5', ibi='at vero et principatus', kids=[
                    n('Kinds of rule in the household', '3.5.5', 'Et primo in oeconomicis'),
                    n('Kinds of political rule', '3.5.5', 'Secundo in politicis', '3.5.6', ibi='propter quod et politicos'),
                ]),
                n('Conclusion: right polities aim at the common good, unjust ones at the rulers\' own', '3.5.3',
                  'tertio concludit differentiam rectarum politiarum et iniquarum', '3.5.7', ibi='manifestum igitur'),
            ]),
            n('Each kind of polity distinguished in itself', '3.5.3',
              'Secundo quomodo distinguantur utraeque politiae in seipsis', '3.6.1', ibi='determinatis autem his', kids=[
                n('Intention: how many polities, right ones first', '3.6.1', 'Primo dicit de quo est intentio'),
                n('The polities distinguished', '3.6.1', 'Secundo exequitur propositum', '3.6.2',
                  ibi='quoniam autem politia', kids=[
                    n('Basis of the distinction: who has dominion in the city', '3.6.2',
                      'Primo ostendit secundum quid accipienda sit politiarum distinctio'),
                    n('The polities named', '3.6.2', 'Secundo distinguit politias', '3.6.3',
                      ibi='vocare autem consuevimus', kids=[
                        n('The right polities: kingship, aristocracy, polity', '3.6.3', 'Et primo rectas'),
                        n('The corrupt polities: tyranny, oligarchy, democracy', '3.6.3', 'Secundo vitiosas', '3.6.4',
                          ibi='transgressiones autem'),
                    ]),
                    n('Objection to the distinction of democracy and oligarchy', '3.6.2',
                      'Tertio obiicit contra praedicta', '3.6.5', ibi='oportet autem paulo', kids=[
                        n('Intention: what each polity is, to be discussed more deeply', '3.6.5',
                          'Primo dicit de quo est intentio'),
                        n('The doubt: rule of the many rich, or of the few poor', '3.6.5', 'Secundo movet dubitationem',
                          '3.6.6', ibi='prima autem dubitatio est', kids=[
                            n('The doubt stated', '3.6.6', 'Et primo ponit dubitationem'),
                            n('Exclusion of a reply: joining number to wealth', '3.6.6',
                              'secundo excludit quamdam responsionem', '3.6.7', ibi='at vero siquis'),
                        ]),
                        n('Solution to the doubt: wealth and poverty, not number, make oligarchy and democracy', '3.6.5',
                          'Tertio ponit solutionem', '3.6.8', ibi='videtur igitur ratio'),
                    ]),
                ]),
            ]),
        ]),
    ]),
])

proper = n('The proper teaching on polities', '2.1.1',
           'Secundo incipit determinare de ea secundum propriam sententiam in tertio libro', '3.1.1',
           ibi='ei qui de politia considerat', b=True,
           unsure="3.1.1 announces two parts not reached: each polity in particular (Book IV) and the institution of the best polity (Book VII)",
           kids=[
    n('The diversity of polities', '3.1.1', 'In prima manifestat diversitatem politiarum', b=True, kids=[
        n('The distinction of polities', '3.1.1', 'In prima distinguit politias', b=True, kids=[common, division]),
    ]),
])

# ---------------------------------------------------------------- the whole
treatise = n('The first parts of the city and the city itself', '1.1.1',
             'et deinde accedit ad propositum manifestandum', '1.2.1', ibi='quoniam autem manifestum ex quibus partibus',
             b=True, kids=[
    n('The first parts of the city: the household', '1.2.1',
      'Et primo secundum praeassignatum modum determinat ea quae pertinent ad primas partes civitatis', '1.2.2',
      b=True, kids=[
        intention,
        n('The parts of the household determined', '1.2.1', 'Secundo exequitur propositum', '1.2.7',
          ibi='hiis quidem enim', b=True, kids=[
            n('The combination of master and slave, and the possessive art', '1.2.7',
              'In prima determinat de combinatione domini et servi', '1.2.8', b=True, kids=[master_slave, possession]),
            conjugal,
        ]),
    ]),
    n('The city itself', '1.2.1', 'Secundo determinat ea quae pertinent ad ipsam civitatem, in secundo libro', '2.1.1',
      ibi='quia considerare volumus de communione', b=True, kids=[others, proper]),
])

ROOT = [pro, preface, treatise]

if __name__ == '__main__':
    for d in ROOT:
        up(d)
    out = flatten(ROOT, 'W', [])
    (HERE / 'Pol.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(len(out), 'nodes')
