"""Draft division of Aquinas on the De generatione (GC), Book I as far as he wrote. python3 -I out/GC.py -> out/GC.json"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARAS = json.load(open(HERE.parent / 'in/GC.json', encoding='utf-8'))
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



pro = n('Prooemium', 'pr.1', 'Sicut tradit philosophus in III de anima, scientiae secantur quemadmodum et res', b=True)
pro['id'] = 'pr'

preface = n('Preface: generation and corruption, alteration and augmentation, and their comparison', '1.1.1',
            'In hoc igitur libro philosophus primo ponit prooemium, demonstrans suam intentionem', b=True, kids=[
    n('Generation and corruption as the principal intention', '1.1.1', 'Primo enim ponit id quod principaliter intendit'),
    n('Alteration and augmentation, the motions that follow', '1.1.1',
      'promittit se determinaturum de aliis motibus consequentibus, scilicet de alteratione et augmentatione', ibi='amplius'),
    n('Comparison of alteration and generation: whether one nature or distinct', '1.1.1',
      'promittit se determinaturum de comparatione praedictorum adinvicem', ibi='et utrum'),
])

ancients = n("Whether generation differs from alteration: the ancients' opinions", '1.1.2',
             'primo inquirit utrum generatio differat ab alteratione', b=True, kids=[
    n("The ancients' diverse opinions on generation and alteration", '1.1.2',
      'primo ponit diversas sententias antiquorum circa differentiam generationis et alterationis'),
    n('Reason for the diversity of opinions', '1.1.2', 'secundo rationem diversitatis assignat', '1.1.3', ibi='quicumque igitur', kids=[
        n('Reason why some held generation _simpliciter_ the same as alteration', '1.1.3',
          'Primo assignat rationem quare quidam posuerunt generationem simplicem esse idem quod alterationem'),
        n('Reason why some held generation and alteration to differ', '1.1.4',
          'assignat rationem quare quidam posuerunt differre generationem et alterationem', ibi='quicumque autem'),
        n('Anaxagoras excepted, as ignorant of his own word', '1.1.5', 'excipit ab his Anaxagoram', ibi='sed tamen Anaxagoras'),
    ]),
    n('The reason manifested', '1.1.2', 'tertio rationem assignatam manifestat', '1.1.6', ibi='Empedocles quidem enim', kids=[
        n('Philosophers who posited many principles, and their differences', '1.1.6',
          'Et primo ostendendo quomodo quidam ponebant plura principia', kids=[
            a('First difference', '1.1.6', 'et primo Empedoclis ad omnes alios'),
            a('Second difference', '1.1.7', 'ponit differentiam Anaxagorae a Democrito et Leucippo', ibi='hic quidem'),
            a('Third difference', '1.1.8', 'ponit differentiam Anaxagorae ab Empedocle', ibi='contrarie autem'),
        ]),
        n('Why one principle meant no difference of generation from alteration, and many principles a difference', '1.1.6',
          'Secundo manifestat quare illi qui ponebant unum principium, negabant differentiam generationis et alterationis, quam adstruebant ponentes plura principia',
          '1.2.1', ibi='his quidem igitur',
          unsure='1.2.1 divides this part itself: the reason manifested, then objections to it (necesse est autem); nested here', kids=[
            n('The reason manifested for one principle and for many', '1.2.1', 'primo manifestat ipsam rationem', '1.2.2', kids=[
                n('The reason as to those positing one principle', '1.2.1',
                  'primo manifestat praedictam rationem quantum ad ponentes unum principium', '1.2.2'),
                n('The reason as to those positing many principles', '1.2.1', 'secundo quantum ad ponentes plura principia', '1.2.3',
                  ibi='his autem qui genera multa'),
            ]),
            n('Objections to those positing many principles', '1.2.1', 'secundo obiicit contra eam', '1.2.4', ibi='necesse est autem', kids=[
                n('Objections common to all who posit many principles', '1.2.4', 'primo obiicit communiter contra omnes', kids=[
                    n('Statement that for them generation cannot be other than alteration', '1.2.4', 'Primo proponit quod intendit'),
                    n('Proof by two arguments', '1.2.4', 'manifestat propositum duabus rationibus', ibi='quemadmodum enim', kids=[
                        a('First argument', '1.2.4', 'Circa quarum primam proponit quandam similitudinem'),
                        a('Second argument', '1.2.5', 'Secundam rationem ponit ibi', ibi='amplius autem'),
                    ]),
                ]),
                n("Objections to Empedocles's opinion in particular", '1.2.4', 'secundo specialiter contra Empedoclem', '1.2.6',
                  ibi='Empedocles quidem igitur', kids=[
                    a('First argument', '1.2.6', 'Primo quidem ex natura ipsarum passionum'),
                    a('Second argument', '1.2.7', 'Secundam rationem ponit ibi', ibi='incertum autem'),
                ]),
            ]),
        ]),
    ]),
])

democritus = n('Opinions of others on generation and alteration: Democritus', '1.3.3',
               'primo ponit opiniones aliorum de generatione et alteratione', b=True, kids=[
    n("Democritus's opinion on generation and alteration, and its reason", '1.3.3', 'primo recitat opinionem Democriti', b=True, kids=[
        n("Democritus's opinion", '1.3.3', 'primo ponit opinionem Democriti'),
        n("Reason for Democritus's opinion", '1.3.3', 'secundo ponit rationem ipsius', '1.3.4', ibi='quoniam autem existimabant'),
    ]),
    n("Inquiry into the truth of Democritus's opinion", '1.3.3', 'secundo inquirit de veritate ipsius', '1.3.5',
      ibi='quoniam autem videtur omnibus', b=True, kids=[
        n('The difficulty: whether generation is aggregation', '1.3.5', 'Et primo ostendit difficultatem circa haec existentem', b=True),
        n('Solution to the difficulty: the questions of indivisible magnitudes', '1.3.5', 'secundo incipit inquirere veritatem', '1.3.6',
          ibi='principium autem', b=True, kids=[
            n('Two questions proposed: whether there are indivisible magnitudes, and whether bodies or planes', '1.3.6',
              'Et primo praemittit duas quaestiones, quae necessariae sunt ad solvendum praedictam difficultatem', b=True),
            n('The two questions pursued', '1.3.6', 'secundo eas prosequitur', '1.3.7', ibi='hoc quidem igitur', b=True, kids=[
                n('The second question: indivisible bodies more reasonable than planes', '1.3.7', 'Et primo prosequitur secundam, quam brevius pertransit',
                  b=True, kids=[
                    n('Democritus as positing more fittingly than Plato', '1.3.7',
                      'primo ostendit convenientius posuisse, quantum ad ea quae considerantur in scientia naturali, Democritum quam Platonem'),
                    n("Cause of Plato's greater failure: considering logically, not physically", '1.3.7', 'secundo causam huius assignat', '1.3.8',
                      ibi='causa autem'),
                ]),
                n('The first question: whether there are indivisible magnitudes', '1.3.7', 'secundo prosequitur primam', '1.4.1',
                  ibi='habet autem quaestionem', b=True, kids=[
                    n("Democritus's argument for indivisible magnitudes", '1.4.1', 'Et primo ponit eam', b=True, kids=[
                        n('Argument leading to the impossible: a body divided throughout', '1.4.1',
                          'primo ponit rationem Democriti, ducentem ad hoc impossibile', '1.4.2', kids=[
                            n('The argument leading to the impossible', '1.4.1', 'primo ponit rationem ducentem ad hoc impossibile', '1.4.2'),
                            n('Necessity of the argument', '1.4.1', 'secundo manifestat necessitatem dictae rationis', '1.4.3',
                              ibi='quapropter et secundum medium'),
                        ]),
                        n('Proof that a body divided throughout is impossible', '1.4.1', 'secundo ostendit hoc esse impossibile', '1.4.4',
                          ibi='quid ergo erit', kids=[
                            n('Nothing assignable as remaining from the division as principal part', '1.4.4',
                              'Primo ergo ostendit quod non erit dare quid remaneat ex divisione, quae est principalis pars'),
                            n('Nothing assignable as slipping away from the division', '1.4.4',
                              'secundo quod non erit dare quid remaneat, quod ex incidenti sit elapsum', '1.4.5', ibi='sed et si qua', kids=[
                                n('What slips away not a body', '1.4.5', 'Et primo ostendit quod tale aliquid non potest esse corpus'),
                                n('What slips away not anything incorporeal', '1.4.5',
                                  'secundo ostendit quod non potest esse quodcumque incorporeum', '1.4.6', ibi='si autem non est corpus', kids=[
                                    a('First argument', '1.4.6', 'Circa quarum primam dicit'),
                                    a('Second argument', '1.4.7', 'Secundam rationem ponit ibi', ibi='amplius autem'),
                                    a('Third argument', '1.4.8', 'Tertiam rationem ponit ibi', ibi='amplius si'),
                                ]),
                            ]),
                        ]),
                    ]),
                    n("Solution to Democritus's argument", '1.4.1', 'secundo solvit', '1.5.1', ibi='sed et haec tentandum est solvere', b=True, kids=[
                        n('Intention to solve, the question restated', '1.5.1', 'Et primo exponit de quo est intentio'),
                        n("The solution pursued", '1.5.1', 'prosequitur intentum', ibi='omne quidem igitur', kids=[
                            n('The truth: a sensible body divisible and not divisible at every point', '1.5.1', 'Et primo ponit veritatem', '1.5.2'),
                            n("Democritus's objections to the truth", '1.5.1', 'secundo ponit obiectiones Democriti contra veritatem', '1.5.3',
                              ibi='esse autem potestate simul', kids=[
                                a('First argument', '1.5.3', 'Circa quarum primam dicit'),
                                a('Second argument', '1.5.4', 'Secundam rationem ponit ibi', ibi='et aliter'),
                            ]),
                            n("Solution to Democritus's objections", '1.5.1', 'tertio solvit', '1.5.5', ibi='quoniam autem latet', kids=[
                                n("Solution to Democritus's first argument", '1.5.5', 'et primo primam'),
                                n("Solution to Democritus's second argument, by denying it", '1.5.5', 'secundo secundam', '1.5.7',
                                  ibi='sed non simplex', kids=[
                                    n('Generation _simpliciter_ not aggregation, nor corruption segregation', '1.5.7',
                                      'Et primo interimit generationem simplicem et corruptionem esse congregationem et segregationem'),
                                    n("How far Democritus's saying holds true", '1.5.7',
                                      'secundo ostendit quantum ad quid potest verificari dictum Democriti', '1.5.8', ibi='segregata autem'),
                                ]),
                            ]),
                        ]),
                    ]),
                ]),
            ]),
        ]),
    ]),
])

simpliciter = n('Whether there is generation _simpliciter_', '1.6.1',
                'Et primo inquirit utrum sit aliqua simplex generatio, secundum quam aliquid dicitur simpliciter generari', b=True, kids=[
    n('Statement of the question whether anything is generated _simpliciter_', '1.6.1', 'Primo dicit de quo est intentio'),
    n('Generation _simpliciter_: the doubt, its solution, and an objection', '1.6.2', 'exequitur propositum', ibi='si enim simpliciter',
      b=True, kids=[
        n('The doubt whether there is generation _simpliciter_', '1.6.2', 'Et primo proponit dubitationem', b=True, kids=[
            n('The doubt stated: generation from non-being _simpliciter_', '1.6.2', 'primo ponit dubitationem', kids=[
                n('The consequence: generation _simpliciter_ from non-being _simpliciter_', '1.6.2', 'Primo proponit quandam consequentiam'),
                n('The consequent shown impossible', '1.6.3', 'ostendit consequens esse impossibile', ibi='quapropter verum erit'),
                n('Necessity of the first consequence', '1.6.4', 'ostendit necessitatem primae consequentiae', ibi='quaedam enim generatio'),
            ]),
            n('Exclusion of an answer distinguishing being _simpliciter_', '1.6.2', 'secundo excludit quandam responsionem', '1.6.5',
              ibi='simpliciter autem', kids=[
                n('The distinction of being _simpliciter_', '1.6.5', 'Unde primo ponit ipsam distinctionem'),
                n('Something unfitting following on either sense', '1.6.6', 'ostendit quod secundum utrumque sensum sequitur inconveniens',
                  ibi='si quidem primum'),
            ]),
        ]),
        n('Solution to the doubt whether there is generation _simpliciter_', '1.6.2', 'secundo solvit eam', '1.6.7', ibi='de his quidem', b=True),
        n('Objection against the solution, and its solution', '1.6.2', 'tertio obiicit contra solutionem', '1.6.8',
          ibi='quod autem et his determinatis', b=True, kids=[
            n('The objection: from what substance is generated', '1.6.8', 'primo ponit obiectionem', b=True, kids=[
                n('Statement of the intention: how generation _simpliciter_ comes about', '1.6.8', 'Primo dicit de quo est intentio'),
                n('The question whether generation _simpliciter_ belongs to substance alone', '1.6.9', 'movet quandam quaestionem',
                  ibi='quaeret enim quis'),
                n('The doubt pursued: whether that from which substance comes is actually anything', '1.6.10', 'prosequitur dubitationem',
                  ibi='si enim quid generabitur'),
            ]),
            n('Another question introduced and solved: the cause of perpetual generation', '1.6.8',
              'secundo huius occasione introducit aliam quaestionem, et solvit eam', '1.7.1', ibi='de his autem quantum', b=True,
              unsure='1.7.1 makes 1.8 the second part of this one (ibi propter quid autem); followed 1.6.8, which makes it a third part', kids=[
                n('The question proposed', '1.7.1', 'primo proponit quaestionem', kids=[
                    n('The question introduced: the cause why generation is always', '1.7.1', 'Primo introducit quaestionem'),
                    n('The question explained: the material cause to be given', '1.7.2', 'exponit introductam quaestionem', ibi='existente autem'),
                ]),
                n('The question pursued', '1.7.1', 'secundo prosequitur eam', '1.7.3', ibi='habet autem dubitationem', kids=[
                    n('Objection against perpetual generation', '1.7.3', 'Et primo obiicit ad excludendum perpetuitatem generationis'),
                    n('Exclusion of certain answers', '1.7.3', 'secundo excludit quasdam responsiones', '1.7.4', ibi='non enim utique', kids=[
                        a('First answer', '1.7.4', 'Quarum prima fuit antiquorum naturalium'),
                        a('Second answer', '1.7.5', 'Secundam obviationem ponit et excludit ibi', ibi='potestate autem'),
                    ]),
                ]),
                n('Solution: the corruption of one is the generation of another', '1.7.1', 'tertio solvit eam', '1.7.6', ibi='quocirca propter huius'),
            ]),
            n('Solution to the objection: why some things are generated _simpliciter_ and some in a certain respect', '1.6.8',
              'tertio solvit dubitationem praedictam', '1.8.1', ibi='propter quid', b=True, kids=[
                n('The question why some are generated _simpliciter_ and some in a certain respect', '1.8.1', 'primo movet quaestionem'),
                n('Solution to the question', '1.8.1', 'secundo solvit eam', '1.8.2', ibi='quemadmodum enim determinavimus', kids=[
                    n('Solution in things generated from one another', '1.8.2', 'et primo in his quae generantur adinvicem', kids=[
                        n('Solution by three modes', '1.8.2', 'primo solvit quaestionem', kids=[
                            n('First mode: as the terms are being and non-being', '1.8.2', 'Circa primum, proponit tres modos',
                              unsure='a counted series of three modes; made parts, not listed, because the third is itself divided'),
                            n('Second mode: as the differences signify substance or privation', '1.8.4', 'ponit secundum modum', ibi='alio autem modo'),
                            n('Third mode: as the terms are more or less sensible', '1.8.6', 'Tertium modum ponit ibi', ibi='videtur autem', kids=[
                                n('The third mode stated, as some assign it', '1.8.6',
                                  'primo ponit secundum quem modum aliqui assignant differentiam generationis et corruptionis simplicis et secundum quid'),
                                n('Falsity of the third mode', '1.8.6', 'secundo ostendit huius falsitatem', '1.8.7', ibi='quemadmodum igitur'),
                                n('Comparison of the third mode with the second', '1.8.6', 'tertio comparat hunc modum secundo', '1.8.8',
                                  ibi='contingit itaque'),
                            ]),
                        ]),
                        n('Summary of the solution', '1.8.2', 'secundo epilogat', '1.8.9', ibi='esse quidem igitur'),
                    ]),
                    n('Solution in things not generated from one another', '1.8.2', 'secundo in his quae non generantur adinvicem', '1.9.1',
                      ibi='dicuntur autem haec quidem', kids=[
                        n('The principal question determined', '1.9.1', 'Et primo determinat quaestionem principaliter intentam', kids=[
                            n('The question raised', '1.9.1', 'primo movet quaestionem'),
                            n('The question solved', '1.9.1', 'secundo solvit eam', '1.9.2', ibi='haec autem distincta sunt'),
                            n('Summary', '1.9.1', 'tertio epilogat quae dicta sunt', '1.9.3', ibi='de generari igitur'),
                        ]),
                        n('Questions that follow', '1.9.1', 'secundo determinat quasdam quaestiones consequentes', '1.9.4',
                          ibi='sed nunc quaerere oportet', kids=[
                            a('First question', '1.9.4', 'Quarum prima est'),
                            a('Second question', '1.9.5', 'Secundam quaestionem ponit ibi', ibi='sed hoc non ens'),
                            a('Third question', '1.9.6', 'Tertiam quaestionem ponit ibi', ibi='et an alia utriusque'),
                        ]),
                    ]),
                ]),
            ]),
        ]),
    ]),
])

alteration = n('Difference of alteration from generation _simpliciter_', '1.6.1',
               'secundo de differentia alterationis ad simplicem generationem', '1.10.1', ibi='de generatione autem et alteratione', b=True, kids=[
    n('Statement of the intention: how generation and alteration differ', '1.10.1', 'Et primo exponit suam intentionem'),
    n('The difference of generation and alteration pursued', '1.10.1', 'exequitur propositum', '1.10.2',
      ibi='quoniam igitur est aliud subiectum', kids=[
        n('Difference of generation and alteration as changes', '1.10.1',
          'Et primo ostendit differentiam generationis et alterationis, quantum ad id secundum quod utrumque est transmutatio', '1.10.2', kids=[
            n('The difference shown', '1.10.1', 'primo ostendit differentiam generationis et alterationis', '1.10.2', kids=[
                n('In what alteration is: passions of a subject that remains', '1.10.1', 'primo ostendit in quibus sit alteratio', '1.10.2', kids=[
                    a('First supposition', '1.10.2', 'Quorum primum est'),
                    a('Second supposition', '1.10.2', 'Secundum est'),
                ]),
                n('In what generation is', '1.10.1', 'secundo in quibus sit generatio', '1.10.3', ibi='quando autem totum', kids=[
                    n('When there is generation', '1.10.3', 'primo assignat quando est generatio'),
                    n('When there is generation most of all', '1.10.3', 'secundo quando magis est generatio', '1.10.4', ibi='maxime autem generabitur'),
                ]),
            ]),
            n('Removal of a doubt: a passion remaining in generated and corrupted', '1.10.1', 'secundo removet quandam dubitationem', '1.10.5',
              ibi='in his autem si aliqua'),
        ]),
        n('Difference of generation and alteration as to their subject', '1.10.1', 'secundo quantum ad subiectum utriusque', '1.10.7',
          ibi='quando quidem igitur', kids=[
            n('The changes compared as to a subject that is a being in act', '1.10.7',
              'Et primo ostendit qualiter se habeant ad subiectum quod est ens in actu'),
            n('The changes compared as to a subject that is a being in potency: matter', '1.10.7',
              'secundo qualiter se habeant ad subiectum quod est ens in potentia', '1.10.9', ibi='est autem hyle'),
        ]),
    ]),
])

subject = n('Mode of augmentation as to the subject that grows: not matter without magnitude', '1.12.1',
            'Et primo quantum ad subiectum quod augetur', b=True, kids=[
    n('The question about the subject of augmentation', '1.12.1', 'primo movet quaestionem', kids=[
        n('Augmentation as concerning magnitude', '1.12.1', 'Primo proponit quid ex praedictis sit manifestum circa augmentum'),
        n('What remains to be inquired: whether magnitude comes to be from what is only potentially magnitude', '1.12.1',
          'ostendit quid restet inquirendum', ibi='et qualiter'),
    ]),
    n('Inquiry into the truth of the question', '1.12.1', 'secundo inquirit quaestionis veritatem', '1.12.2', ibi='aut impossibile', kids=[
        n('Answer by reason taken from the matter', '1.12.2', 'Et primo ratione accepta ex parte materiae vel subiecti', kids=[
            n('Matter in the true account', '1.12.2',
              'primo determinat praedictam quaestionem, ratione sumpta ex parte materiae, secundum quod ab ipso consideratur', kids=[
                n('Refutation of matter without quantity existing separate by itself', '1.12.2',
                  'primo excludit primum membrum secundae divisionis'),
                n('Refutation of matter without magnitude existing in some body', '1.12.2', 'secundo excludit secundum membrum secundae divisionis',
                  '1.12.3', ibi='sed si in aliquo existit', kids=[
                    a('First argument', '1.12.3', 'Quarum prima est', ibi='infinitas enim'),
                    a('Second argument', '1.12.3', 'Secundam rationem ponit ibi', ibi='amplius neque'),
                ]),
                n('Conclusion: one matter in all, inseparable from them', '1.12.2', 'tertio concludit propositum', '1.12.4', ibi='melius ergo'),
            ]),
            n('Matter as considered by the Platonists: points, lines, and planes', '1.12.2', 'secundo secundum quod consideratur a Platonicis',
              '1.13.1', ibi='sed neque puncta', kids=[
                n('Refutation of points and lines as matter, from the reasons given before', '1.13.1', 'Primo quidem propter rationes praemissas'),
                n("Refutation from the Platonists' own position", '1.13.2', 'improbat hoc per ipsam positionem Platonicorum', ibi='illud autem'),
                n('Refutation in common: matter not without form and passion', '1.13.3', 'ostendit communiter quod nihil horum potest esse materia corporum',
                  ibi='quam nunquam', kids=[
                    n('The middle term: matter neither without passion nor without form', '1.13.3', 'Primo ergo proponit medium suae rationis'),
                    n('Proof of what was supposed', '1.13.4', 'probat quod supposuerat', ibi='generatur quidem', kids=[
                        n('Matter not without form', '1.13.4', 'et primo quod materia non possit esse sine forma'),
                        n('Matter not without passion', '1.13.4', 'secundo quod non possit esse sine passione', '1.13.5', ibi='quoniam autem est'),
                    ]),
                ]),
            ]),
        ]),
        n('Answer by reason taken from augmentation', '1.12.2', 'secundo ratione accepta ex parte augmenti', '1.13.6', ibi='amplius autem talis'),
    ]),
])

by_which = n('Mode of augmentation as to that by which a thing grows', '1.12.1', 'secundo quantum ad id quo aliquid augetur', '1.14.1',
             ibi='suscipiendum itaque', b=True, kids=[
    n('Statement of the intention: of what kind that is by which a thing grows', '1.14.1', 'Et primo proponit de quo est intentio'),
    n('That by which a thing grows: the doubt, a further question, and the solution', '1.14.1', 'exequitur propositum', ibi='videtur itaque eius',
      b=True, kids=[
        n('The principal doubt proposed', '1.14.1', 'Et primo proponit dubitationem principaliter intentam', '1.14.2', b=True, kids=[
            n('Two suppositions', '1.14.1', 'primo proponit duas suppositiones', '1.14.2', kids=[
                a('First supposition', '1.14.2', 'Prima ergo suppositio'),
                a('Second supposition', '1.14.2', 'Secunda suppositio est'),
            ]),
            n('The doubt: whether what is added is corporeal or incorporeal', '1.14.1', 'secundo movet dubitationem', '1.14.3',
              ibi='necesse autem augmentari'),
            n('Exclusion of an answer: that the common body grows', '1.14.1', 'tertio excludit quandam obviationem', '1.14.4',
              ibi='sed nec sic contingit'),
        ]),
        n('Another question interposed: which grows, what is added or that to which it is added', '1.14.1',
          'secundo inquirendo interponit aliam quaestionem', '1.14.6', ibi='quaeret autem aliquis', b=True, kids=[
            n('The question proposed', '1.14.6', 'Et primo proponit eam'),
            n('The question solved', '1.14.6', 'secundo solvit eam', '1.14.7', ibi='aut quoniam huius'),
        ]),
        n('Solution to the principal doubt', '1.14.1', 'tertio solvit quaestionem principalem', '1.15.1',
          ibi='quoniam autem de his quaesitum est', b=True, kids=[
            n('The doubt solved', '1.15.1', 'Et primo solvit dubitationem', b=True, kids=[
                n('What the solution must be', '1.15.1', 'primo ostendit qualis debeat esse solutio', kids=[
                    n('What belongs to the notion of augmentation, to be saved', '1.15.1',
                      'primo ostendit quomodo intendit salvare omnia quae sunt de ratione augmenti'),
                    n('Three impossibilities to be avoided', '1.15.1', 'Secundo ostendit quomodo intendit tria impossibilia vitare', kids=[
                        a('First impossibility', '1.15.1', 'primo quidem ut non ponamus corpus quod augetur esse vacuum'),
                        a('Second impossibility', '1.15.1', 'secundo ut non ponamus duas magnitudines'),
                        a('Third impossibility', '1.15.1', 'tertio ut non ponamus augmentum fieri per additionem alicuius incorporei'),
                    ]),
                ]),
                n('The solution given', '1.15.1', 'secundo ponit solutionem', '1.15.2', ibi='suscipienda', kids=[
                    n('What is needed for the solution', '1.15.2', 'Et primo praemittit quaedam necessaria ad quaestionis solutionem', kids=[
                        a('First thing premised', '1.15.2', 'Circa quorum primum dicit'),
                        a('Second thing premised', '1.15.2', 'Secundo ponit quod caro et os'),
                    ]),
                    n('The solution: every part grows as to species, not as to matter', '1.15.2', 'secundo ponit solutionem', '1.15.3',
                      ibi='quamlibet igitur partem', kids=[
                        n('The solution stated', '1.15.3', 'Et primo ponit eam'),
                        n('The solution shown by example', '1.15.3', 'secundo manifestat per exemplum', '1.15.4', ibi='oportet autem intelligere', kids=[
                            n('The example of water measured by the same measure', '1.15.4', 'Et primo ponit manifestationem'),
                            n('Parts in which the solution is more manifest: the unlike parts', '1.15.4',
                              'secundo ostendit in quibus partibus dicta solutio sit magis manifesta', '1.15.5', ibi='in anomoeomeris'),
                        ]),
                        n('Summary of the solution', '1.15.3', 'tertio concludit epilogando summam solutionis', '1.15.6', ibi='quapropter est quidem'),
                    ]),
                ]),
            ]),
            n('How augmentation and diminution come about, the doubt removed', '1.15.1',
              'secundo ostendit, dubitatione remota, quomodo fiat augmentum', '1.16.1', ibi='maius autem totum', b=True, kids=[
                n('How augmentation comes about', '1.16.1', 'Et primo determinat qualiter fiat augmentum', kids=[
                    n('What is added, as related to what grows: unlike at first, like at the end', '1.16.1',
                      'primo ostendit qualiter se habeat id quod advenit, ad id quod augetur eo adveniente'),
                    n('Augmentation compared with the other works of the vegetative soul', '1.16.1',
                      'secundo comparat augmentum aliis operationibus animae vegetabilis', '1.16.2', ibi='quaeret autem aliquis', kids=[
                        n('Augmentation compared with generation', '1.16.2', 'Primo ergo comparat augmentum generationi', kids=[
                            n('Likeness of augmentation and generation', '1.16.2', 'primo ostendit similitudinem augmenti et generationis'),
                            n('Difference of augmentation and generation', '1.16.2', 'secundo differentiam', '1.16.3', ibi='non igitur hoc ipsum'),
                        ]),
                        n('Augmentation compared with nutrition', '1.16.2', 'secundo nutrimento', '1.17.1', ibi='quantum autem universale', kids=[
                            n('What makes grow, as related to what nourishes', '1.17.1',
                              'Et primo ostendit quomodo se habet id quod auget ad illud quod nutrit', kids=[
                                n('What grows: a determinate quantity', '1.17.1', 'Primo ostendit quid sit id quod augetur'),
                                n('What makes grow: something that comes to it', '1.17.2', 'ostendit quid sit illud quod auget', ibi='adveniente quidem'),
                                n('Difference of what makes grow and what nourishes', '1.17.3',
                                  'concludit differentiam eius quod auget et eius quod nutrit', ibi='secundum id igitur', kids=[
                                    n('The difference stated', '1.17.3', 'Et primo ponit differentiam'),
                                    n('Corollary: nourishment as long as life is kept', '1.17.4', 'infert quoddam corollarium', ibi='ideo nutritur'),
                                ]),
                            ]),
                            n('Augmentation as related to nutrition', '1.17.1', 'secundo quomodo se habet augmentum ad nutrimentum', '1.17.5',
                              ibi='et nutrimentum'),
                        ]),
                    ]),
                ]),
                n('How diminution comes about', '1.16.1', 'secundo determinat qualiter fiat deminutio', '1.17.6', ibi='hoc autem species sine materia'),
            ]),
        ]),
    ]),
])

augmentation = n('Augmentation and diminution', '1.3.3', 'secundo determinat de augmentatione', '1.11.1', ibi='de augmentatione autem', b=True, kids=[
    n('Statement of the intention: the difference of augmentation and its mode', '1.11.1', 'Et primo exponit suam intentionem'),
    n('Augmentation: its difference from the other changes, and its mode', '1.11.1', 'prosequitur suam intentionem', '1.11.2',
      ibi='scrutandum itaque primum', b=True, kids=[
        n('Difference of augmentation from generation and alteration', '1.11.1',
          'Et primo ostendit differentiam augmentationis a generatione et alteratione', '1.11.2', b=True, kids=[
            n('One difference supposed: in that about which the change is', '1.11.1', 'primo supponit unam differentiam', '1.11.2'),
            n('Another difference: in the mode of the change, by change of place', '1.11.1', 'secundo inquirit de alia', '1.11.3',
              ibi='aut etiam modus', kids=[
                n('The difference stated', '1.11.3', 'Et primo ponit differentiam'),
                n('The difference explained', '1.11.3', 'secundo exponit', '1.11.4', ibi='alio autem modo', kids=[
                    n('The difference explained by contrast with straight local motion', '1.11.4',
                      'Et primo manifestat hoc per differentiam ad motum localem rectum'),
                    n('The difference explained by contrast with the motion of a sphere', '1.11.4',
                      'secundo per differentiam ad motum localem sphaericum', '1.11.5', ibi='non quemadmodum quae sphaerae'),
                ]),
            ]),
        ]),
        n('The mode of augmentation', '1.11.1', 'secundo inquirit de modo augmentationis', '1.12.1', ibi='circa quid autem est transmutatio',
          b=True, kids=[subject, by_which]),
    ]),
])

treatise = n('Generation and corruption, in common and in the elements', '1.1.1', 'secundo prosequitur propositum', '1.1.2',
             ibi='antiquorum quidem igitur', b=True, kids=[
    n('Generation and corruption in common, and the motions that follow', '1.1.2',
      'Et primo determinat de generatione et corruptione in communi, et etiam de consequentibus motibus', b=True, kids=[
        n('Generation and the motions that follow, in themselves', '1.1.2',
          'in prima determinat de generatione et corruptione in communi, et aliis motibus consequentibus', b=True, kids=[
            ancients,
            n('Generation and the motions that follow, determined', '1.1.2', 'Secundo determinat de generatione et consequentibus motibus',
              '1.3.1', ibi='universaliter itaque de generatione', b=True, kids=[
                n('Statement of the intention and its reason', '1.3.1', 'primo dicit de quo est intentio', kids=[
                    n('The intention: generation _simpliciter_, alteration, and augmentation', '1.3.1', 'primo ponit suam intentionem'),
                    n('Reason for the intention: the insufficient treatment of others', '1.3.1', 'secundo suae intentionis rationem assignat',
                      '1.3.2', ibi='Plato igitur'),
                ]),
                n('Generation, alteration, and augmentation pursued', '1.3.1', 'secundo incipit prosequi suam intentionem', '1.3.3',
                  ibi='Democritus autem et Leucippus', b=True, kids=[
                    n('Generation and alteration', '1.3.3', 'Et primo determinat de generatione et alteratione', b=True, kids=[
                        democritus,
                        n('Generation and alteration determined in truth', '1.3.3', 'secundo determinat de his secundum propriam opinionem', '1.6.1',
                          ibi='determinatis autem his', b=True, kids=[simpliciter, alteration]),
                    ]),
                    augmentation,
                ]),
            ]),
        ]),
    ]),
])

for top in [pro, preface, treatise]:
    up(top)
out = flatten([pro, preface, treatise], 'W', [])
(HERE / 'GC.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print(len(out), 'nodes')
