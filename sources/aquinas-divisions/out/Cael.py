"""Draft division of Aquinas on the De caelo (Cael): prooemium, Books I-II, Book III to lect. 8 (as far as he wrote).
python3 -I out/Cael.py -> out/Cael.json"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARAS = json.load(open(HERE.parent / 'in/Cael.json', encoding='utf-8'))
LECT = {p['k']: p['lectio'] for p in PARAS}


def n(en, said, la, first=None, ibi=None, b=False, kids=(), unsure=None):
    return dict(en=en, said=said, la=la, first=first or said, ibi=ibi, broad=b, kids=list(kids), unsure=unsure)


def a(en, said, la, first=None, ibi=None):
    d = n(en, said, la, first, ibi)
    d['arg'] = True
    return d


ORD = ['First', 'Second', 'Third', 'Fourth', 'Fifth', 'Sixth', 'Seventh', 'Eighth', 'Ninth', 'Tenth']


def series(word, items):
    """items: (said, la, ibi) or (said, la, ibi, first)"""
    out = []
    for i, it in enumerate(items):
        said, la, ibi = it[:3]
        first = it[3] if len(it) > 3 else None
        out.append(a(f'{ORD[i]} {word}', said, la, first, ibi))
    return out


def up(d):  # a part with a broad part inside it is broad
    d['broad'] = any([up(k) for k in d['kids']]) or d['broad']
    return d['broad']


def flatten(nodes, parent, out):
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


# ---------------------------------------------------------------- prooemium, preface
pro = n('Prooemium', 'pr.1', 'Sicut philosophus dicit in I Physic.', b=True)
pro['id'] = 'pr'

preface = n('Preface: bodies and magnitudes as belonging to natural science', '1.1.1',
            'primo prooemialiter ostendit quod ad scientiam naturalem pertinet determinare de corporibus et magnitudinibus',
            b=True)

# ---------------------------------------------------------------- Book I: the corporeal universe
body_perfect = n('Perfection of the universe as body', '1.2.1',
                 'primo ostendit perfectionem universi quam habet secundum communem rationem sui generis, inquantum scilicet est corpus', kids=[
    n('Definitions of the continuous and of body', '1.2.1', 'primo manifestat definitionem corporis, qua utitur ad propositum ostendendum', kids=[
        n('Definition of the continuous, the genus of body', '1.2.1', 'primo definit continuum, quod est genus corporis', '1.2.2'),
        n('Definition of body as divisible every way', '1.2.1', 'secundo manifestat corporis definitionem', '1.2.3', ibi='corpus autem', kids=[
            n('Statement of the definition of body', '1.2.3', 'Et primo proponit definitionem'),
            n('Proof of the definition of body', '1.2.3', 'probat propositam definitionem tali ratione', ibi='magnitudinis autem', kids=[
                n('The minor: body as divisible in three dimensions', '1.2.3', 'Primo ergo manifestat minorem'),
                n('The major: three dimensions as all the dimensions', '1.2.3', 'Maiorem propositionem ponit', ibi='et praeter has', kids=[
                    n('Statement of the major', '1.2.3', 'Et primo ponit eam'),
                    n('Proof of the major', '1.2.4', 'probat quod dixerat tripliciter', ibi='quemadmodum enim', kids=series('argument', [
                        ('1.2.4', 'Primo quidem secundum rationem Pythagoricorum', None),
                        ('1.2.5', 'probat idem per ea quae in cultu divino observantur', 'propter quod a natura'),
                        ('1.2.6', 'probat idem per communem usum loquendi', 'assignamus autem'),
                    ])),
                ]),
            ]),
        ]),
    ]),
    n('Proof that body is the perfect magnitude', '1.2.1', 'secundo probat propositum', '1.2.8', ibi='itaque quoniam omne et totum'),
    n('What is manifest from the premises, and what not', '1.2.1', 'tertio ostendit quid ex praemissis possit esse manifestum', '1.2.9',
      ibi='quaecumque quidem igitur'),
])

proper_perfect = n('Perfection proper to the universe', '1.2.1', 'secundo probat perfectionem propriam ipsius', '1.2.10',
                   ibi='partialium quidem igitur corporum', kids=[
    n('Particular bodies as to perfection', '1.2.10', 'Et primo ponit qualiter particularia corpora se habeant ad perfectionem'),
    n('The universe as to perfection', '1.2.11', 'ostendit quomodo universum se habeat ad perfectionem', ibi='totum autem'),
])

simple_motions = n('Distinction of local motions', '1.3.2', 'secundo ponit distinctionem motuum localium', '1.3.5', ibi='omnis autem', kids=[
    n('Local motions in common, simple and composite', '1.3.5', 'Et primo distinguit communiter motus locales tam compositos quam simplices', kids=[
        n('Statement: every local motion circular, straight, or mixed', '1.3.5', 'Primo proponit quod intendit'),
        n('Proof: only two simple magnitudes, straight and circular', '1.3.5',
          'probat quod dixerat, per hoc quod motus simplices non sunt nisi duo', ibi='simplices enim'),
    ]),
    n('The simple motions', '1.3.5', 'secundo distinguit motus simplices', '1.3.7', ibi='circulatio quidem igitur', kids=[
        n('Circular motion', '1.3.7', 'Et primo ponit unum, scilicet circularem'),
        n('The two straight motions, up and down', '1.3.7', 'secundo ponit duos rectos', '1.3.8', ibi='rectus autem'),
        n('Conclusion: three simple motions', '1.3.7', 'tertio concludit numerum ternarium simplicium motuum', '1.3.9', ibi='itaque necesse', kids=[
            n('The conclusion drawn', '1.3.9', 'Et primo inducit conclusionem intentam'),
            n('Agreement of the conclusion with what was said of the dimensions', '1.3.10',
              'ostendit hanc conclusionem supra dictis congruere', ibi='et videtur sequi'),
        ]),
    ]),
])

fifth_body = n('A simple body beyond the four elements', '1.3.2',
               'Et primo ostendit quod praeter quatuor elementa, necesse est esse aliud corpus simplex', b=True, kids=[
    n('Existence of a fifth body', '1.3.2', 'primo ostendit esse quintum corpus praeter quatuor elementa', b=True, kids=[
        n('Preliminaries for proving a fifth body', '1.3.2', 'primo praemittit quaedam quae sunt necessaria ad propositum ostendendum', kids=[
            n('Preliminaries on motions', '1.3.2', 'primo praemittit quaedam quae pertinent ad motus', kids=[
                n('Local motion as belonging to natural bodies', '1.3.2',
                  'primo praemittit continuitatem motus localis ad corpora naturalia', '1.3.3'),
                simple_motions,
            ]),
            n('Preliminaries on mobile bodies: simple and mixed', '1.3.2', 'secundo ponit quaedam quae pertinent ad corpora mobilia', '1.3.11',
              ibi='quoniam autem corporum haec quidem'),
        ]),
        n('Arguments for a fifth body moved circularly', '1.3.2', 'secundo argumentatur ad propositum', '1.4.1',
          ibi='si quidem igitur est simplex motus', kids=series('argument', [
            ('1.4.1', 'Quarum prima talis est', None),
            ('1.4.6', 'Secundam rationem ponit', 'adhuc si qui praeter naturam'),
            ('1.4.9', 'Tertiam rationem ponit', 'sed adhuc et primam'),
            ('1.4.14', 'Quartam rationem ponit', 'et utique si quis'),
            ('1.4.17', 'Quintam rationem ponit', 'adhuc autem'),
        ])),
    ]),
    n('Difference of the fifth body from the four elements', '1.3.2', 'secundo ostendit differentiam eius ad quatuor elementa', '1.5.1',
      ibi='quoniam autem haec quidem supponuntur', b=True, kids=[
        n('The fifth body as neither heavy nor light', '1.5.1', 'Et primo per comparationem ad motum localem', b=True, kids=[
            n('Statement: the body moved circularly as without heaviness or lightness', '1.5.1', 'primo proponit quod intendit'),
            n('Proof that the fifth body is neither heavy nor light', '1.5.1', 'secundo ostendit propositum', '1.5.2',
              ibi='oportet autem supponere', kids=[
                n('Definitions of the heavy and the light', '1.5.2', 'primo supponit definitiones gravis et levis', kids=[
                    n('The heavy and the light', '1.5.2', 'primo describit quid est grave et quid est leve'),
                    n('The heaviest and the lightest', '1.5.2', 'secundo describit quid est gravissimum et quid levissimum', '1.5.4',
                      ibi='gravissimum autem'),
                ]),
                n('Argument from the definitions', '1.5.2', 'secundo ex his argumentatur ad propositum', '1.5.5', ibi='necesse autem'),
            ]),
            n('Exclusion of an objection: the elements moved circularly in their own places', '1.5.1', 'tertio excludit quandam obviationem',
              '1.5.6', ibi='quoniam autem in idem feruntur'),
        ]),
        n('The fifth body as ungenerated, incorruptible, without growth, and unalterable', '1.5.1', 'secundo secundum alios motus', '1.6.1',
          ibi='similiter autem rationabile', b=True, kids=[
            n('The fifth body as subject to no other motion, shown by reason', '1.6.1', 'Et primo ostendit hoc per rationem', kids=[
                n('Statement of the intention', '1.6.1', 'Primo proponit quod intendit'),
                n('Proof that the fifth body is subject to no other motion', '1.6.1', 'probat propositum: et primo ostendit corpus caeleste',
                  ibi='propter fieri quidem', kids=[
                    n('The heavenly body as ungenerated and incorruptible', '1.6.1',
                      'primo ostendit corpus caeleste esse ingenerabile et incorruptibile', '1.6.2'),
                    n('The heavenly body as without growth', '1.6.1', 'secundo quod est inaugmentabile', '1.7.1', ibi='at vero et augmentabile'),
                    n('The heavenly body as unalterable', '1.6.1', 'tertio quod non est alterabile', '1.7.2',
                      ibi='si autem est et inaugmentabile'),
                ]),
            ]),
            n('The fifth body as subject to no other motion, shown by signs', '1.6.1', 'secundo per signa', '1.7.5',
              ibi='videtur autem et ratio', kids=series('sign', [
                ('1.7.5', 'Et ponit tria signa', None),
                ('1.7.6', 'Secundum signum ponit', 'accidit autem hoc et per sensum'),
                ('1.7.7', 'Tertium signum ponit', 'videtur autem'),
            ])),
        ]),
    ]),
])

no_sixth = n('No simple body beyond the five', '1.3.2', 'secundo ostendit quod praeter quinque corpora simplicia non est aliud corpus', '1.8.1',
             ibi='manifestum autem ex dictis', b=True, kids=[
    n('Proof that there is no other simple body', '1.8.1', 'Et primo ostendit propositum'),
    n('Proof that no motion is contrary to circular motion', '1.8.1', 'secundo probat quoddam quod supposuerat', '1.8.2',
      ibi='quod autem non est circulationi', kids=[
        n('Statement that no motion is contrary to circular motion', '1.8.2', 'Circa hoc ergo primo proponit quod intendit'),
        n('Proof that no motion is contrary to circular motion', '1.8.3', 'ostendit propositum', ibi='primum quidem', kids=[
            n('Straight motion as not contrary to circular', '1.8.3', 'Primo ergo ostendit quod motui circulari non contrariatur motus rectus', '1.8.4'),
            n('No contrariety in the parts of circular motion', '1.8.3', 'secundo ostendit quod non sit contrarietas in partibus motus circularis',
              '1.8.6', ibi='deinde si quis existimat', kids=[
                n('Parts of circular motion as not contrary', '1.8.6', 'Et primo excludit contrarietatem a partibus huius motus', kids=[
                    n('Parts on different arcs between two points', '1.8.6',
                      'primo ostendit quod non est contrarietas in partibus motus circularis quae accipiuntur secundum diversas portiones circuli'),
                    n('Parts on the same semicircle', '1.8.6',
                      'secundo ostendit quod non est contrarietas in partibus motus circularis quae accipiuntur secundum eundem semicirculum', '1.8.8',
                      ibi='similiter autem et quae in semicirculo'),
                    n('Parts on two semicircles', '1.8.6',
                      'tertio ostendit quod non est contrarietas in partibus motus circularis quae accipiuntur secundum duos semicirculos', '1.8.10',
                      ibi='similiter autem et utique'),
                ]),
                n('Contrariety of parts as not enough for contrariety of the whole', '1.8.6',
                  'secundo ostendit quod contrarietas partium non sufficeret ad contrarietatem totius', '1.8.11', ibi='si autem et istae contrariae'),
            ]),
            n('No contrariety of one whole circular motion to another', '1.8.3', 'tertio quod non sit contrarietas in toto motu circulari', '1.8.12',
              ibi='at vero neque quae ab a', kids=series('argument', [
                ('1.8.12', 'et hoc duabus rationibus', None),
                ('1.8.14', 'Secundam rationem ponit', 'si autem et esset'),
            ])),
        ]),
    ]),
])

perfection = n('Perfection of the universe, and the parts that make it whole', '1.2.1',
               'Circa primum duo facit: primo ostendit perfectionem universi; secundo determinat', b=True, kids=[
    n('Perfection of the universe in itself', '1.2.1', 'primo ostendit perfectionem universi; secundo ostendit ex quibus partibus', b=True,
      kids=[body_perfect, proper_perfect]),
    n('Parts that make the perfection of the universe whole', '1.2.1', 'secundo ostendit ex quibus partibus eius perfectio integretur',
      '1.3.1', ibi='de totius quidem igitur natura', b=True, kids=[
        n('Statement of the intention', '1.3.1', 'Et primo dicit de quo est intentio'),
        n('The simple bodies as the principal parts of the universe', '1.3.1', 'secundo ostendit propositum', '1.3.2',
          ibi='omnia enim physica corpora', b=True, kids=[fifth_body, no_sixth]),
    ]),
])

# --- infinity in magnitude
circular_finite = n('The body moved circularly as finite', '1.9.6', 'primo ostendit propositum in corpore quod circulariter movetur', b=True, kids=[
    n('Statement: every body borne circularly as finite', '1.9.6', 'Primo proponit quod intendit'),
    n('Proof that the body moved circularly is finite', '1.9.7', 'probat propositum sex rationibus', ibi='si enim infinitum', kids=series('argument', [
        ('1.9.7', 'quarum prima talis est', None),
        ('1.10.1', 'hic ponit secundam rationem', None),
        ('1.10.3', 'Tertiam rationem ponit', 'adhuc autem et ex his'),
        ('1.11.1', 'hic ponit quartam', None),
        ('1.11.2', 'Quintam rationem ponit', 'adhuc autem si g'),
        ('1.11.3', 'Sextam rationem ponit', 'adhuc si quidem'),
    ])),
])

straight_finite = n('Bodies moved straight as finite', '1.9.6', 'secundo in corporibus quae moventur motu recto', '1.12.1',
                    ibi='sed adhuc neque quod ad medium', b=True, kids=[
    n('Statement: bodies moved from or to the middle as finite', '1.12.1', 'Et primo proponit quod intendit'),
    n('Proof that bodies moved straight are finite', '1.12.1', 'ostendit propositum: et primo ex parte locorum', ibi='contrariae enim lationes', kids=[
        n('Proof from the proper places', '1.12.1', 'et primo ex parte locorum quae sunt huiusmodi corporibus propria', kids=[
            n('The extreme bodies, earth and fire', '1.12.1', 'primo ostendit propositum quantum ad corpora extrema', '1.12.2'),
            n('The middle bodies, air and water', '1.12.1', 'secundo quantum ad corpora media, quae sunt aer et aqua', '1.12.3', ibi='adhuc si sursum',
              kids=series('argument', [
                ('1.12.3', 'Et hoc probat duplici ratione', None),
                ('1.12.4', 'Secundam rationem ponit', 'sed et adhuc'),
            ])),
        ]),
        n('Proof from heaviness and lightness', '1.12.1', 'secundo ex parte gravitatis et levitatis', '1.12.5', ibi='et adhuc si gravitas', kids=[
            n('The conditional: an infinite body as having infinite heaviness', '1.12.5', 'primo probat conditionalem', kids=[
                n('Statement of the conditional', '1.12.5', 'Primo proponit quod intendit, dicens'),
                n('Proof of the conditional', '1.12.6', 'probat quod supposuerat', ibi='palam autem', kids=[
                    n('Proof leading to the impossible: finite heaviness in an infinite body', '1.12.6', 'et primo ponit probationem',
                      kids=series('absurdity', [
                        ('1.12.6', 'argumentatur ducendo ad tria inconvenientia', None),
                        ('1.12.6', 'ducit ad aliud inconveniens', 'adhuc autem si maioris'),
                        ('1.12.6', 'ducit ad tertium inconveniens', 'et inaequalium'),
                    ])),
                    n('Exclusion of two objections to the proof', '1.12.6', 'secundo excludit obviationes quasdam', '1.12.7',
                      ibi='nihil autem differt gravitates', kids=[
                        n('First objection: the lesser heaviness as not measuring the greater', '1.12.7', 'primo primam', kids=series('exclusion', [
                            ('1.12.7', 'Primo quidem quia nihil differt ad propositum', None),
                            ('1.12.8', 'excludit eandem obviationem alio modo', 'adhuc autem etiam contingit'),
                        ])),
                        n('Second objection: the parts taken as unequal in magnitude', '1.12.7', 'secundo secundam', '1.12.9',
                          ibi='nec utique magnitudinem'),
                    ]),
                ]),
            ]),
            n('Destruction of the consequent: no infinite heaviness', '1.12.5', 'secundo probat destructionem consequentis', '1.12.10',
              ibi='sed adhuc quoniam infinitam', kids=[
                n('Statement: infinite heaviness as impossible', '1.12.10', 'Primo proponit quod intendit'),
                n('Proof that infinite heaviness is impossible', '1.12.11', 'probat propositum', ibi='si enim tanta', kids=[
                    n('Suppositions', '1.12.11', 'Et primo praemittit quasdam suppositiones', kids=series('supposition', [
                        ('1.12.11', 'Ponit autem primo tres suppositiones', None),
                        ('1.12.11', 'Secundam suppositionem ponit', 'et analogiam'),
                        ('1.12.11', 'Tertiam suppositionem ponit', 'adhuc finita'),
                    ])),
                    n('Argument from the suppositions', '1.12.11', 'secundo ex his argumentatur ad propositum', '1.12.12', ibi='necesse igitur ex his'),
                    n('Exclusion of an objection: a least time', '1.12.11', 'tertio excludit quandam obiectionem', '1.12.13', ibi='neque si esset', kids=[
                        n('Infinite heaviness moving in a least time', '1.12.13', 'et primo ostendit quod inconveniens sequatur si ponatur minimum tempus'),
                        n('Infinite heaviness moving in any time', '1.12.13',
                          'secundo ostendit idem inconveniens sequi si in quocumque tempore', '1.12.14', ibi='sed adhuc necesse'),
                    ]),
                ]),
            ]),
        ]),
    ]),
])

common_args = n('Common arguments that no body is infinite', '1.9.6', 'secundo tribus communibus rationibus de omnibus', '1.13.1',
                ibi='quod quidem igitur non est infinitum corpus', b=True, kids=[
    n('Statement of the intention', '1.13.1', 'primo dicit de quo est intentio', '1.13.2', kids=[
        n('What was said before: no infinite body by proper arguments', '1.13.2', 'Primo ostendit quasi epilogando quid prius sit dictum'),
        n('What remains to be said at once: common arguments', '1.13.3', 'ostendit quid immediate restet dicendum', ibi='et universaliter intendentibus'),
        n('What is to be determined after these', '1.13.4', 'ostendit quid sit determinandum immediate post ista', ibi='post haec autem intendendum'),
    ]),
    n('Common proof, by natural and by logical arguments', '1.13.1', 'secundo ostendit propositum', '1.13.5', ibi='necesse itaque corpus omne', b=True, kids=[
        n('Proof by natural demonstrative arguments', '1.13.5', 'et primo per rationes naturales demonstrativas', b=True, kids=[
            n('Proof from local motion', '1.13.5', 'Primo ergo ostendit nullum corpus esse infinitum, ex parte motus localis', b=True, kids=[
                n('Divisions set down first', '1.13.5', 'primo praemittit quasdam divisiones', '1.13.6'),
                n('The members of the divisions pursued', '1.13.5', 'secundo prosequitur singula membra', '1.13.7', ibi='quod quidem igitur', kids=[
                    n('No infinite body of unlike parts infinite in species', '1.13.7',
                      'primo ostendit quod non est possibile corporis dissimilium partium esse infinitas species partium eius'),
                    n('No infinite body of unlike parts finite in species', '1.13.7',
                      'secundo ostendit quod non est possibile esse corpus infinitum dissimilium partium, ita quod species partium sint finitae',
                      '1.13.8', ibi='sed tamen si quidem', kids=series('argument', [
                        ('1.13.8', 'Et ad hoc inducit quatuor rationes', None),
                        ('1.13.9', 'Secundam rationem ponit', 'adhuc necessarium'),
                        ('1.13.10', 'Tertiam rationem ponit', 'adhuc si et discerpta'),
                        ('1.13.11', 'Quartam rationem ponit', 'sed corpus est'),
                    ])),
                    n('No infinite body of like parts', '1.13.7',
                      'tertio ostendit quod non est possibile esse aliquod corpus infinitum similium partium', '1.13.12',
                      ibi='sed adhuc neque totum', kids=series('argument', [
                        ('1.13.12', 'et hoc duabus rationibus', None),
                        ('1.13.13', 'Secundam rationem ponit', 'sed adhuc neque omnino'),
                    ])),
                ]),
            ]),
            n('Proof from action and passion', '1.13.5', 'secundo universaliter ex parte actionis et passionis', '1.14.1',
              ibi='quod autem omnino impossibile', b=True, kids=[
                n('Proof that no sensible body is infinite, from action and passion', '1.14.1', 'primo ostendit propositum', kids=[
                    n('The major: the infinite as neither acting nor acted upon', '1.14.2', 'primo probat maiorem', kids=[
                        n('Statement of the major', '1.14.2', 'primo proponit quod intendit'),
                        n('Proof of the major', '1.14.2', 'probat propositum', ibi='sit enim infinitum', kids=[
                            n('The infinite as not acted upon by the finite', '1.14.2', 'Et primo ostendit quod infinitum non patitur a finito', '1.14.3'),
                            n('The finite as not acted upon by the infinite', '1.14.2', 'secundo ostendit quod finitum non patitur ab infinito', '1.14.4',
                              ibi='sed adhuc neque infinitum', kids=[
                                n('The finite not moved by the infinite in a finite time', '1.14.4', 'et primo ostendit quod non movet in tempore finito'),
                                n('The finite not moved by the infinite in an infinite time', '1.14.4', 'secundo quod non movet in tempore infinito',
                                  '1.14.5', ibi='sed adhuc in infinito'),
                            ]),
                            n('The infinite as not acted upon by the infinite', '1.14.2', 'tertio ostendit quod infinitum non patitur ab infinito', '1.14.6',
                              ibi='neque infinitum utique'),
                        ]),
                    ]),
                    n('The minor and the conclusion', '1.14.2', 'secundo ponit minorem et conclusionem', '1.14.7', ibi='si igitur omne corpus'),
                ]),
                n('Exclusion of an objection: an infinite intelligible body outside the heaven', '1.14.1', 'secundo excludit quandam obviationem',
                  '1.14.8', ibi='sed tamen et quaecumque'),
            ]),
        ]),
        n('Proof by logical arguments', '1.13.5', 'secundo per rationes logicas', '1.15.1', ibi='rationabilius autem', b=True, kids=[
            n('The infinite continuous body', '1.15.1', 'Primo autem ostendit propositum de corpore infinito continuo', '1.15.2', kids=[
                n('The infinite continuous body as not moved circularly', '1.15.2',
                  'Primo ostendit quod corpus infinitum, similium partium existens, non potest moveri circulariter'),
                n('The infinite continuous body as not moved straight', '1.15.3',
                  'Secundo ostendit tribus rationibus quod non est possibile quod tale corpus infinitum moveatur motu recto', kids=series('argument', [
                    ('1.15.3', 'Quarum prima talis est', None),
                    ('1.15.4', 'Secundam rationem ponit', 'adhuc sive natura habet'),
                    ('1.15.5', 'Tertiam rationem ponit', 'adhuc movens'),
                ])),
            ]),
            n('The infinite not continuous, divided by the void', '1.15.1', 'secundo de infinito non continuo', '1.15.6', ibi='si autem non continuum',
              kids=series('argument', [
                ('1.15.6', 'Et hoc ostendit tribus rationibus', None),
                ('1.15.7', 'Secundam rationem ponit', 'adhuc si gravitatem'),
                ('1.15.9', 'Tertiam rationem ponit', 'adhuc si ubi'),
            ])),
        ]),
    ]),
])

magnitude = n('Infinity of the universe in magnitude', '1.9.1', 'Primo igitur inquirit utrum universum sit infinitum secundum magnitudinem', b=True, kids=[
    n('Preface to the question of an infinite body', '1.9.1', 'primo dicit prooemialiter de quo est intentio', b=True, kids=[
        n('The question: whether some body is infinite in act', '1.9.1', 'primo dicit de quo est intentio', '1.9.2'),
        n('Reason for the question: the diversity that follows from it', '1.9.1', 'secundo assignat rationem suae intentionis', '1.9.3',
          ibi='sic enim aut illo modo', kids=[
            n('The diversity that follows from the opinion of an infinite body', '1.9.3', 'Et primo proponit hanc diversitatem consequentem'),
            n('Cause of so great a diversity: the infinite as a principle', '1.9.4', 'assignat causam quare tanta diversitas ex hoc sequatur',
              ibi='siquidem qui modicum'),
        ]),
        n('Order of proceeding', '1.9.1', 'tertio determinat modum agendi', '1.9.5', ibi='necesse itaque'),
    ]),
    n('Proof that no body is infinite', '1.9.1', 'secundo exequitur propositum', '1.9.6', ibi='quod quidem igitur necesse', b=True, kids=[
        n('Proper arguments about each body', '1.9.6', 'et primo propriis rationibus de singulis corporibus', b=True,
          kids=[circular_finite, straight_finite]),
        common_args,
    ]),
])

# --- infinity in number
one_world_lower = n('One world shown from the lower bodies', '1.16.2',
                    'primo ostendit esse tantummodo unum mundum, ratione sumpta ex inferioribus corporibus', b=True, kids=[
    n('Arguments for one world from the natural motion of the lower bodies', '1.16.2', 'primo inducit rationes ad propositum ostendendum', b=True, kids=[
        n('First argument: from natural and violent motion and rest', '1.16.2', 'Circa primum ponit tres rationes', '1.16.3', kids=[
            n('Three suppositions', '1.16.3', 'Primo praemittit tres suppositiones'),
            n('Argument from the suppositions', '1.16.4', 'ex praedictis suppositionibus argumentatur ad propositum', ibi='ad medium itaque', kids=[
                n('Argument from motion', '1.16.4', 'Primo quidem ex parte motus'),
                n('Argument from rest', '1.16.5', 'argumentatur ad idem ex parte quietis', ibi='et si manet'),
            ]),
        ]),
        n('Second argument: from the same nature of the bodies in every world', '1.16.2', 'secunda incipit ibi', '1.16.6', ibi='adhuc necesse', kids=[
            n('Earth in another world as of the same nature as earth here', '1.16.6', 'Primo ergo Aristoteles hoc excludit', kids=[
                n('Sameness of nature shown from the world', '1.16.6', 'primo quidem ratione accepta ex parte mundi', '1.16.7'),
                n('Sameness of nature shown from motion', '1.16.6', 'secundo ratione accepta ex parte motus', '1.16.8', ibi='quod autem necesse sit'),
            ]),
            n('Argument from this sameness to one world', '1.16.6', 'secundo ex hoc argumentatur ad propositum', '1.16.9', ibi='natae sunt igitur ferri'),
            n('Exclusion of an objection from distance', '1.16.6', 'tertio excludit quandam obviationem', '1.16.10', ibi='dignificare autem'),
        ]),
        n('Third argument: from motion to places one in number', '1.16.2', 'tertia ibi', '1.17.1', ibi='sed adhuc', kids=[
            n('The argument stated', '1.17.1', 'primo ponit rationem', '1.17.2'),
            n('Exclusion of an objection: places one only in species', '1.17.1', 'secundo excludit quandam obviationem', '1.17.3',
              ibi='si autem ad specie eadem'),
            n('The principal conclusion: one world', '1.17.1', 'tertio infert principalem conclusionem', '1.17.6', ibi='itaque necessarium'),
        ]),
    ]),
    n('Proof that natural bodies have determinate places', '1.16.2', 'secundo probat quoddam quod supposuerat', '1.17.7',
      ibi='quod autem est aliquid', b=True, kids=[
        n('Determinate natural places shown', '1.17.7', 'Et primo ostendit propositum', kids=[
            n('Determinate natural places shown by natural reason', '1.17.7', 'primo ostendit propositum per rationem naturalem', kids=[
                n('Statement: a determinate place to which earth is borne', '1.17.7', 'Primo proponit quod intendit'),
                n('The reason: every motion from a determinate term to a determinate term', '1.17.8', 'ponit rationem',
                  ibi='omnino enim quod movetur'),
                n('Exclusion of an objection from circular motion', '1.17.9', 'excludit quandam obviationem', ibi='quoniam autem et qui in circuitu'),
            ]),
            n('Determinate natural places shown by a sign', '1.17.7', 'secundo per signum', '1.17.10', ibi='argumentum autem'),
        ]),
        n('Refutation of the opinion that natural bodies are moved by another', '1.17.7', 'secundo destruit opinionem contrariam', '1.18.1',
          ibi='sed adhuc neque ab alio', kids=[
            n('Statement of the intention', '1.18.1', 'Et primo proponit quod intendit'),
            n('Proof against an external mover', '1.18.2', 'probat propositum tribus rationibus', ibi='tardius enim', kids=series('argument', [
                ('1.18.2', 'Quarum prima principaliter inducitur', None),
                ('1.18.3', 'Secundam rationem ponit', 'neque velocius'),
                ('1.18.4', 'Tertiam rationem ponit', 'et unde vi'),
            ])),
        ]),
    ]),
])

not_many = n('Proof that there cannot be many worlds', '1.16.2', 'secundo inquirit an possibile sit esse plures mundos', '1.19.1',
             ibi='quod autem non solum unus', b=True, kids=[
    n('Objection that there can be many worlds', '1.19.1', 'primo ponit obiectionem', b=True, kids=[
        n('Intention and order of proceeding', '1.19.1', 'primo dicit de quo est intentio, et quo ordine sit agendum', '1.19.2'),
        n('The objection stated: form by itself and form in matter', '1.19.1', 'secundo incipit exequi propositum', '1.19.3',
          ibi='videbitur enim utique', kids=[
            n('First syllogism: the heaven as a form in matter', '1.19.3', 'quorum primum primo ponit', kids=[
                n('Major of the first syllogism', '1.19.3', 'Primo ergo ponit maiorem', '1.19.4'),
                n('Minor of the first syllogism', '1.19.3', 'secundo minorem', '1.19.5', ibi='quoniam igitur est caelum'),
                n('Conclusion of the first syllogism', '1.19.3', 'tertio infert conclusionem', '1.19.6', ibi='si autem singularium'),
            ]),
            n('Second syllogism: a form in matter as found in many', '1.19.3', 'secundo secundum', '1.19.7', ibi='quorum autem est forma quaedam', kids=[
                n('Major of the second syllogism', '1.19.7', 'primo ponit maiorem'),
                n('Major of the second syllogism made plain', '1.19.7', 'secundo manifestat eam', '1.19.8', ibi='sive enim sint species'),
                n('Conclusion of the second syllogism: many heavens', '1.19.7', 'tertio infert conclusionem', '1.19.9', ibi='itaque aut sunt'),
            ]),
        ]),
    ]),
    n('Solution to the objection', '1.19.1', 'secundo solvit eam', '1.19.11', ibi='considerandum autem iterum', b=True, kids=[
        n('The solution stated: this world made of all its matter', '1.19.11', 'Et primo ponit solutionem'),
        n('The solution made plain', '1.19.11', 'secundo manifestat eam', '1.19.12', ibi='sic autem forte', kids=[
            n('Examples of a form in all its matter', '1.19.12', 'Et primo ponit exempla'),
            n('The examples applied to the heaven', '1.19.12', 'secundo adaptat ad propositum', '1.19.13', ibi='caelum autem est quidem singularium'),
        ]),
    ]),
    n('Proof that the world consists of all its matter', '1.19.1', 'tertio probat quod in solutione supposuerat', '1.20.1',
      ibi='hoc ipsum igitur restat ostendere', b=True, kids=[
        n('Intention and order of proceeding', '1.20.1', 'Et primo dicit de quo est intentio, et quo ordine sit procedendum'),
        n('Proof that the world consists of all its matter, pursued', '1.20.2', 'exequitur propositum', ibi='uno quidem igitur modo', kids=[
            n('How many ways heaven is said', '1.20.2', 'et primo ostendit quot modis dicatur caelum'),
            n('Nothing outside the heaven', '1.20.2', 'secundo ostendit principale propositum', '1.20.3', ibi='tripliciter autem', kids=[
                n('No sensible body outside the heaven', '1.20.3', 'Et primo ostendit quod non est aliquod corpus sensibile extra caelum', kids=[
                    n('Statement: no sensible body outside the heaven', '1.20.3', 'primo proponit quod intendit'),
                    n('Proof that no sensible body is outside the heaven', '1.20.3', 'secundo probat propositum', '1.20.4', ibi='si enim est', kids=[
                        n('No body outside the heaven in fact', '1.20.4', 'Et primo ostendit quod nullum corpus est extra caelum', kids=[
                            n('Division of the bodies that might be there', '1.20.4', 'primo praemittit quandam divisionem'),
                            n('Each member of the division excluded', '1.20.4', 'secundo excludit singula membra divisionis', '1.20.5',
                              ibi='simplicium quidem igitur', kids=[
                                n('No simple body there according to nature', '1.20.5',
                                  'Et primo ostendit quod extra extremam sphaeram non est aliquod corpus simplex secundum naturam'),
                                n('No simple body there against nature', '1.20.6',
                                  'ostendit quod nullum corpus simplex est extra caelum praeter naturam', ibi='praeter naturam autem'),
                                n('No mixed body there', '1.20.7', 'probat quod non est ibi aliquod corpus mixtum', ibi='si autem non simplicium'),
                            ]),
                        ]),
                        n('No body able to come to be outside the heaven', '1.20.4', 'secundo quod nullum potest ibi esse', '1.20.8',
                          ibi='sed et neque factum esse'),
                    ]),
                    n('Conclusion: the world made of all its matter', '1.20.3', 'tertio concludit principale intentum', '1.20.9',
                      ibi='manifestum igitur ex dictis'),
                ]),
                n('Nothing that follows on natural bodies outside the heaven', '1.20.3',
                  'secundo ostendit quod non est extra ipsum aliquid eorum quae consequuntur ad corpora naturalia', '1.21.1',
                  ibi='simul autem manifestum', kids=[
                    n('No place, void, or time outside the heaven', '1.21.1', 'Et primo ostendit propositum', kids=[
                        n('Statement: no place, void, or time outside the heaven', '1.21.1', 'primo proponit quod intendit'),
                        n('Proof that there is no place, void, or time outside the heaven', '1.21.1', 'secundo probat propositum', '1.21.2',
                          ibi='in omni enim loco', kids=[
                            n('No place outside the heaven', '1.21.2', 'Primo quidem quantum ad locum'),
                            n('No void outside the heaven', '1.21.2', 'probat quod extra caelum non est vacuum', ibi='vacuum autem'),
                            n('No time outside the heaven', '1.21.5', 'probat quod extra caelum non sit tempus', ibi='est autem tempus'),
                        ]),
                        n('Conclusion: neither place, nor void, nor time outside the world', '1.21.1', 'tertio infert conclusionem intentam', '1.21.6',
                          ibi='manifestum igitur'),
                    ]),
                    n('The beings outside the heaven', '1.21.1', 'secundo ostendit qualia sint quae extra caelum nata sunt esse', '1.21.7',
                      ibi='propter quod quidem neque in loco', kids=[
                        n('Their condition concluded from the premises', '1.21.7', 'primo concludit ex praemissis eorum qualitatem', kids=[
                            n('Conditions of the things here removed from them', '1.21.7', 'primo removet ab eis conditionem eorum quae sunt hic'),
                            n('Their proper condition', '1.21.7', 'secundo ostendit propriam conditionem eorum', '1.21.8', ibi='sed inalterabilia', kids=[
                                n('Their condition: unalterable, impassible, the best and most self-sufficient life', '1.21.8',
                                  'Et primo ostendit eorum conditionem'),
                                n('The name "aeon" explained', '1.21.8', 'secundo exponit quoddam nomen quo usus fuerat', '1.21.9', ibi='etenim hoc nomen'),
                                n('Their influence on other things', '1.21.8', 'tertio ostendit influentiam eorum in alia', '1.21.10', ibi='unde et aliis'),
                            ]),
                        ]),
                        n('Their condition shown from what is commonly said', '1.21.7', 'secundo ostendit idem ex his quae communiter dicuntur', '1.21.11',
                          ibi='etenim quemadmodum in encycliis', kids=[
                            n('Statement: the divine as unchangeable, first, and highest', '1.21.11', 'Et primo proponit quod intendit'),
                            n('Arguments that the first and highest is unchangeable', '1.21.11', 'secundo inducit rationes', '1.21.12',
                              ibi='neque enim aliud', kids=[
                                n('Proof that the first and highest is unchangeable', '1.21.12', 'Et primo ostendit propositum', kids=series('argument', [
                                    ('1.21.12', 'Circa primum ponit duas rationes', None),
                                    ('1.21.13', 'Secundam rationem ponit', 'neque habet pravum'),
                                ])),
                                n('Conclusion: its unceasing motion', '1.21.12', 'secundo infert quandam conclusionem ex dictis', '1.21.14',
                                  ibi='et incessabili itaque'),
                            ]),
                        ]),
                    ]),
                ]),
            ]),
        ]),
    ]),
])

number = n('Infinity of the universe in number: one world or many', '1.9.1', 'secundo utrum sit infinitum secundum multitudinem', '1.16.1',
           ibi='quia autem neque plures', b=True, kids=[
    n('Statement of the intention', '1.16.1', 'Et primo dicit de quo est intentio'),
    n('Unity of the world shown', '1.16.1', 'secundo exequitur propositum', '1.16.2', ibi='omnia enim et manent', b=True, kids=[
        n('Proof that there is only one world', '1.16.2', 'et primo ostendit quod sit tantum unus mundus', b=True, kids=[
            one_world_lower,
            n('One world shown from the higher bodies, and from both', '1.16.2',
              'secundo ostendit idem communiter ex utrisque corporibus, tam inferioribus quam caelestibus', '1.18.5', ibi='adhuc autem et per eas',
              b=True, unsure='1.16.2 calls this part common to both kinds of body; 1.18.5 splits it into higher bodies, then both', kids=[
                n('One world shown from the higher bodies moved circularly', '1.18.5', 'et primo specialiter per corpora superiora'),
                n('One world shown from the higher and lower bodies together', '1.18.5', 'secundo communiter per superiora et inferiora', '1.18.7',
                  ibi='palam autem utique'),
            ]),
        ]),
        not_many,
    ]),
])

# --- infinity in duration
duration = n('Infinity of the universe in duration: whether the world is generated and corruptible', '1.9.1',
             'tertio utrum sit infinitum duratione', '1.22.1', ibi='his autem determinatis', b=True, kids=[
    n("Other philosophers' opinions on the world's generation", '1.22.1', 'Et primo ponit opiniones aliorum', b=True, kids=[
        n('Statement of the intention', '1.22.1', 'primo dicit de quo est intentio', '1.22.2', kids=[
            n('Intention and order of proceeding', '1.22.2', 'primo dicit de quo est intentio, et quo ordine sit agendum'),
            n("Reasons for treating others' opinions", '1.22.3', 'assignat rationes tres quare hic et alibi aliorum opiniones pertractet',
              ibi='contrariorum enim', kids=series('reason', [
                ('1.22.3', 'Quarum prima est quia demonstrationes', None),
                ('1.22.4', 'Secundam rationem ponit', 'simul autem'),
                ('1.22.5', 'Tertiam rationem ponit', 'gratis enim condemnare'),
            ])),
        ]),
        n('The opinions stated', '1.22.1', 'secundo ponit opiniones', '1.22.6', ibi='genitum quidem igitur', kids=[
            n('Agreement of all: the world generated', '1.22.6', 'Et primo ponit in quo omnes conveniunt'),
            n('Difference among them', '1.22.7', 'ponit in quo differunt', ibi='sed genitum', kids=series('opinion', [
                ('1.22.7', 'Et tangit tres opiniones', None),
                ('1.22.7', 'Secunda opinio fuit quorundam aliorum', None),
                ('1.22.7', 'Tertia opinio est dicentium', None),
            ])),
        ]),
        n('Refutation of the opinions', '1.22.1', 'tertio improbat eas', '1.22.9', ibi='factum esse quidem', kids=[
            n("Refutation of Plato's opinion that the world is generated and everlasting", '1.22.9', 'et primo primam', kids=[
                n("Arguments against Plato's opinion", '1.22.9', 'primo improbat positionem', kids=series('argument', [
                    ('1.22.9', 'Circa primum ponit duas rationes', None),
                    ('1.22.10', 'Secundam rationem ponit', 'adhuc autem'),
                ])),
                n("Refutation of the Platonists' excuse", '1.22.9', 'secundo excludit quandam excusationem', '1.23.1', ibi='auxilium autem', kids=[
                    n("The Platonists' excuse: generation as in a diagram", '1.23.1', 'primo proponit excusationem'),
                    n('The excuse excluded', '1.23.1', 'secundo excludit eam', '1.23.2', ibi='hoc autem est, quemadmodum dicimus'),
                ]),
            ]),
            n("Refutation of Empedocles's opinion that the world is generated and corrupted by turns", '1.22.9', 'secundo tertiam', '1.23.4',
              ibi='vicissim autem'),
            n("Refutation of Democritus's opinion that the world is generated and corruptible", '1.22.9', 'tertio secundam', '1.23.5',
              ibi='totaliter autem factum', kids=[
                n("How Democritus's opinion stands", '1.23.5', 'Et primo dicit qualiter se habeat ista opinio'),
                n("What will be made plain later about Democritus's opinion", '1.23.5', 'secundo ostendit quid circa hanc postmodum erit manifestum',
                  '1.23.6', ibi='sed tamen'),
            ]),
        ]),
    ]),
    n("The question determined by Aristotle's own opinion", '1.22.1', 'secundo determinat propositum secundum propriam opinionem', '1.24.1',
      ibi='primum autem dividendum', b=True, kids=[
        n('Senses of the terms used in the question', '1.24.1', 'Et primo praemittit quaedam quae sunt necessaria ad investigationem propositi',
          b=True, kids=[
            n('Senses of generated and ungenerated, corruptible and incorruptible', '1.24.1', 'primo distinguit multiplicitatem horum nominum',
              b=True, kids=[
                n('Statement of the intention and its reason', '1.24.1', 'primo dicit de quo est intentio; secundo propositum prosequitur', kids=[
                    n('The intention: to distinguish the senses of these names', '1.24.1', 'Primo dicit de quo est intentio: et dicit'),
                    n('Reason for the intention: the many senses of a name', '1.24.2', 'assignat rationem suae intentionis', ibi='multipliciter enim dictis'),
                ]),
                n('The senses distinguished', '1.24.1', 'secundo propositum prosequitur', '1.24.3', ibi='dicitur autem ingenitum', kids=[
                    n('Senses of ungenerated and generated', '1.24.3', 'et primo ingenitum et genitum', kids=[
                        n('Senses of ungenerated', '1.24.3', 'primo distinguit hoc nomen ingenitum'),
                        n('Senses of generated', '1.24.3', 'secundo hoc nomen genitum', '1.24.5', ibi='eodem autem modo'),
                    ]),
                    n('Senses of corruptible and incorruptible', '1.24.3', 'secundo corruptibile et incorruptibile', '1.24.7',
                      ibi='et corruptibile autem', kids=[
                        n('Senses of corruptible', '1.24.7', 'et primo corruptibilis'),
                        n('Senses of incorruptible', '1.24.7', 'secundo incorruptibilis', '1.24.9', ibi='et de incorruptibili'),
                    ]),
                ]),
            ]),
            n('Senses of possible and impossible', '1.24.1', 'secundo distinguit multiplicitatem quorundam nominum', '1.25.1',
              ibi='si itaque haec sic habent', b=True, kids=[
                n('Statement of the intention and its reason', '1.25.1', 'Et primo dicit de quo est intentio', kids=[
                    n('The intention: how a thing is said possible and impossible', '1.25.1', 'Primo dicit de quo est intentio: et dicit'),
                    n('Reason: possible and impossible as included in the terms of the question', '1.25.2', 'assignat rationem suae intentionis',
                      ibi='propriissime enim'),
                ]),
                n('The possible and the impossible explained', '1.25.1', 'secundo exequitur propositum', '1.25.3', ibi='si itaque aliquid potest', kids=[
                    n('How a thing is called possible or impossible', '1.25.3',
                      'Primo ergo ostendit quomodo dicatur aliquid esse possibile vel impossibile', kids=[
                        n('The possible, named from the most it can do', '1.25.3', 'primo manifestat quomodo dicatur aliquid esse possibile', '1.25.4'),
                        n('The impossible', '1.25.3', 'secundo ostendit quomodo dicatur aliquid esse impossibile', '1.25.5', ibi='et utique si quid'),
                    ]),
                    n('Exclusion of an objection', '1.25.3', 'secundo excludit obiectionem', '1.25.6', ibi='nihil autem nos turbet', kids=[
                        n('The objection raised', '1.25.6', 'Et primo movet eam'),
                        n('Solution to the objection', '1.25.6', 'secundo solvit', '1.25.7', ibi='sed nihil differt'),
                    ]),
                ]),
            ]),
        ]),
        n('The question pursued: whether anything is generated and incorruptible, or ungenerated and corruptible', '1.24.1',
          'secundo prosequitur propositam quaestionem', '1.26.1', ibi='determinatis autem his', b=True, kids=[
            n('Proof by common arguments', '1.26.1', 'Et primo ostendit hoc esse impossibile per rationes communes', b=True, kids=[
                n('What follows from the premises: possibility as to a determinate time', '1.26.1',
                  'primo ostendit quid sequitur ex praemissis circa propositum', '1.26.2'),
                n('Argument to the question', '1.26.1', 'secundo incipit argumentari ad propositum ostendendum', '1.26.3',
                  ibi='principium autem sit hinc', b=True,
                  unsure='1.26.3 repeats the split into common and natural arguments already made in 1.26.1; read as one division', kids=[
                    n('The truth: ungenerated and incorruptible, generated and corruptible, following each other', '1.26.3',
                      'primo ostendit veritatem', b=True, kids=[
                        n('The everlasting compared to ungenerated and incorruptible, generated and corruptible', '1.26.3',
                          'primo ostendit propositum, ostendendo quomodo se habeat sempiternum', b=True, kids=[
                            n('Every everlasting thing as incorruptible and ungenerated', '1.26.3',
                              'primo ostendit quod omne sempiternum est incorruptibile et ingenitum', kids=[
                                n('Principles set down first', '1.26.3', 'primo praemittit quaedam necessaria', '1.26.4', kids=series('principle', [
                                    ('1.26.4', 'oportet hinc sumere principium', None),
                                    ('1.26.4', 'Secundum ponit', 'non autem idem'),
                                    ('1.26.4', 'Tertium ponit', 'non itaque'),
                                    ('1.26.4', 'Quartum ponit', 'hoc quidem igitur'),
                                ])),
                                n('Argument from the principles', '1.26.3', 'secundo argumentatur ad propositum', '1.26.5', ibi='si itaque aliquid', kids=[
                                    n('Every everlasting thing as incorruptible', '1.26.5', 'Et primo ostendit quod omne sempiternum sit incorruptibile'),
                                    n('Every everlasting thing as ungenerated', '1.26.5', 'secundo quod omne sempiternum sit ingenitum', '1.26.7',
                                      ibi='similiter autem et ingenitum'),
                                ]),
                            ]),
                            n('Nothing everlasting as generated or corruptible, nor the converse', '1.26.3',
                              'secundo ostendit quod nullum sempiternum est genitum vel corruptibile', '1.27.1', ibi='quoniam autem negatio', kids=[
                                n('Premises of the argument', '1.27.1', 'Et primo praemittit quaedam ex quibus procedit ratio', kids=[
                                    n('Opposition of always being and always not being', '1.27.1', 'Primo quidem declarat oppositionem'),
                                    n('The negations of both in the same subject', '1.27.2', 'concludit ex praedicto modo oppositionis', ibi='necesse negationes'),
                                    n('Proof that this conclusion follows', '1.27.3', 'probat hanc conclusionem sequi ex praemissis',
                                      ibi='utriusque enim negatio', kids=[
                                        n('Proof by a proper argument', '1.27.3', 'Et primo ratione propria'),
                                        n('Proof by a common argument', '1.27.4', 'probat idem ratione communi', ibi='ratio autem'),
                                    ]),
                                ]),
                                n('Argument from the premises', '1.27.1', 'secundo ex illis argumentatur ad propositum', '1.27.5',
                                  ibi='neque itaque semper existens'),
                            ]),
                            n('Every ungenerated and incorruptible thing as everlasting', '1.26.3',
                              'tertio concludit quod omne ingenitum et incorruptibile est sempiternum', '1.27.6', ibi='igitur si et ingenitum', kids=[
                                n('Concluded from the premises', '1.27.6', 'Et primo concludit hoc ex praemissis'),
                                n('Proved from what will be shown later', '1.27.7', 'probat idem ex his quae infra ostendentur', ibi='aut si quidem'),
                            ]),
                        ]),
                        n('Generated, ungenerated, corruptible, and incorruptible compared to each other', '1.26.3',
                          'secundo quomodo ista se habeant ad invicem', '1.28.1', ibi='palam autem et ex determinatione', b=True, kids=[
                            n('Proof from a supposition', '1.28.1', 'Et primo probat propositum ex suppositione', kids=[
                                n('Generated and corruptible as convertible, supposing ungenerated and incorruptible convertible', '1.28.1',
                                  'primo ex suppositione huius quod ingenitum et incorruptibile convertantur', '1.28.2', kids=[
                                    n('The corruptible as generated', '1.28.2', 'Et primo ostendit quod genitum sequatur ad corruptibile'),
                                    n('The generated as corruptible', '1.28.3', 'probat eodem modo', ibi='et si genitum autem'),
                                ]),
                                n('Ground of the supposition', '1.28.1', 'secundo ostendit unde sit supponenda conversio ingeniti et incorruptibilis',
                                  '1.28.4', ibi='si autem non consequuntur'),
                            ]),
                            n('Proof from necessity', '1.28.1', 'secundo ex necessitate', '1.28.5', ibi='quod autem necesse consequi', kids=[
                                n('Generated and corruptible as convertible', '1.28.5', 'Et primo ostendit quod genitum et corruptibile convertantur', kids=[
                                    n('Statement: generated and corruptible following each other', '1.28.5', 'Primo proponit quod intendit'),
                                    n('The argument', '1.28.6', 'inducit rationem ad hoc ostendendum', ibi='palam autem'),
                                    n('The argument set out in terms', '1.28.7', 'manifestat praemissam rationem in terminis', ibi='sit enim a'),
                                ]),
                                n('Ungenerated and incorruptible as convertible', '1.28.5',
                                  'secundo ex hoc ulterius ostendit quod etiam ingenitum et incorruptibile convertantur', '1.28.9',
                                  ibi='sit itaque in quo est e'),
                            ]),
                        ]),
                    ]),
                    n('Refutation of the opinion that something generated is incorruptible, or something ungenerated corruptible', '1.26.3',
                      'secundo improbat positionem contrariam', '1.29.1', ibi='dicere itaque nihil', b=True, kids=[
                        n('The opinion as destroying the principle that every power is for a determinate time', '1.29.1',
                          'Et primo ostendit quomodo per hanc positionem destruitur id quod suppositum est', '1.29.2'),
                        n('The opinion as destroying the principle that the same cannot be and not be', '1.29.1',
                          'secundo ostendit quod per hanc positionem destruitur quod suppositum est', '1.29.4', ibi='adhuc quid magis', kids=[
                            n('Shown from the potency of what is held generated or corrupted', '1.29.4', 'primo ostendit propositum ex parte potentiae', kids=[
                                n('Against an ungenerated thing corrupted, or a generated thing incorruptible', '1.29.4',
                                  'primo ostendit quod ponentibus aliquod ingenitum corrumpi', kids=series('argument', [
                                    ('1.29.4', 'Circa primum ponit tres rationes', None),
                                    ('1.29.6', 'Secundam rationem ponit', 'adhuc autem et hoc'),
                                    ('1.29.7', 'Tertiam rationem ponit', 'adhuc si prius'),
                                ])),
                                n('Against a corruptible thing never corrupted', '1.29.4',
                                  'secundo ostendit quod idem inconveniens sequitur ponentibus aliquid esse corruptibile quod non corrumpitur', '1.29.8',
                                  ibi='manifestum autem et aliter'),
                            ]),
                            n('Shown from the cause of what is held ungenerated or incorruptible', '1.29.4', 'secundo ex parte causae ipsius', '1.29.9',
                              ibi='est autem et sic videre', kids=[
                                n('The argument from the cause', '1.29.9', 'Et primo ponit rationem'),
                                n('Exclusion of an objection: potency to not being as to past time', '1.29.9', 'secundo excludit quandam obviationem',
                                  '1.29.10', ibi='sed adhuc neque verum'),
                            ]),
                        ]),
                    ]),
                ]),
            ]),
            n('Proof by the argument proper to natural science', '1.26.1', 'secundo per rationem propriam scientiae naturalis', '1.29.11',
              ibi='et naturaliter', b=True),
        ]),
    ]),
])

properties = n('Properties of the universe: whether infinite in magnitude, number, or duration', '1.2.1',
               'secundo determinat quasdam conditiones seu proprietates ipsius', '1.9.1', ibi='sed quoniam manifestum de his', b=True,
               kids=[magnitude, number, duration])

universe = n('The corporeal universe', '1.2.1', 'in prima determinat de universo corporeo', b=True, kids=[perfection, properties])

# ---------------------------------------------------------------- Book II: the heavenly body
everlasting = n('Everlastingness of the heaven', '2.1.1', 'primo determinat de duratione caeli', b=True, kids=[
    n('Conclusion drawn from Book I: the whole heaven neither made nor corruptible', '2.1.1',
      'primo infert conclusionem in praecedentibus manifestatam', '2.1.2'),
    n('Everlastingness of the heavenly body argued from that conclusion', '2.1.1', 'secundo ex illa conclusione arguit ad propositum', '2.1.3',
      ibi='propter quod bene se habet', kids=[
        n('The conclusion in general', '2.1.3', 'primo infert conclusionem in generali', kids=[
            n('The conclusion drawn: the heavenly body everlasting', '2.1.3', 'primo infert conclusionem intentam'),
            n('Reason for the conclusion: the motion of the heaven as the end of other motions', '2.1.3', 'secundo ponit rationem ipsius', '2.1.4',
              ibi='etenim finis'),
        ]),
        n('The conclusion made plain in particular', '2.1.3', 'secundo manifestat eam in speciali', '2.1.5', ibi='caelum autem', kids=[
            n('Everlastingness of the heaven made plain', '2.1.5', 'et primo quantum ad sempiternitatem caeli', kids=[
                n('Everlastingness of the heaven from the sayings of the ancients', '2.1.5', 'Primo quidem secundum dicta antiquorum'),
                n('Everlastingness of the heaven from the argument given before', '2.1.6', 'manifestat idem per rationem supra positam',
                  ibi='nunc autem testificatur'),
            ]),
            n('Quality of its motion: without labor', '2.1.5', 'secundo quantum ad qualitatem motus eius', '2.1.7', ibi='adhuc autem sine labore'),
        ]),
        n('Exclusion of contrary opinions', '2.1.3', 'tertio ex veritate manifestata excludit contrarias opiniones', '2.1.8', ibi='propter quod quidem', kids=[
            n('Errors excluded', '2.1.8', 'Et primo excludit errores', kids=[
                n('Exclusion of the fable of Atlas holding up the heaven', '2.1.8', 'Quarum prima est fabularis'),
                n("Exclusion of Empedocles's opinion: the heaven kept up by the speed of its whirl", '2.1.9', 'excludit opinionem Empedoclis',
                  ibi='neque propter circumgyrationem'),
                n("Exclusion of Plato's opinion: the heaven kept in motion by a soul", '2.1.10', 'excludit tertiam opinionem, quae est Platonis',
                  ibi='sed adhuc neque ab anima', kids=[
                    n("Plato's opinion excluded from the side of the body", '2.1.10', 'Et primo ex parte ipsius corporis'),
                    n("Plato's opinion excluded from the side of the soul", '2.1.11', 'ostendit idem ex parte animae', ibi='neque enim'),
                ]),
            ]),
            n('The truth concluded: the heaven moved without labor', '2.1.8', 'secundo concludit veritatem intentam', '2.1.12', ibi='si itaque quemadmodum'),
        ]),
    ]),
])

pythag_faults = n("Faults of the Pythagoreans in giving the heaven these differences", '2.2.8',
                  'ostendit Pythagoricos male attribuisse caelo huiusmodi differentias', ibi='propter quod et Pythagoricos',
                  unsure='not announced in the division of 2.2.2; a "Deinde cum dicit" part, put under the account of others\' opinion', kids=[
    n('First fault: two of six positions given the heaven, the rest left out', '2.2.8', 'Primus autem modus est'),
    n('Second fault: the more principal positions left out', '2.2.9', 'Secundum modum ponit', ibi='nihil minus', kids=series('argument', [
        ('2.2.9', 'Quarum primam ponit', 'nihil enim minorem'),
        ('2.2.10', 'Secundam rationem ponit', 'et sursum et deorsum'),
        ('2.2.11', 'Tertiam rationem ponit', 'adhuc autem'),
        ('2.2.12', 'Quartam rationem ponit', 'adhuc autem si sursum quidem'),
    ])),
    n('Third fault: right and left put in all things', '2.2.13', 'Tertium modum ponit', ibi='et quia haec'),
])

parts = n('Diversity of the parts of the heaven', '2.1.1', 'secundo de diversitate partium eius', '2.2.1', ibi='quoniam autem quidam sunt', b=True, kids=[
    n('Parts of the heaven by position: up and down, right and left, front and back', '2.2.1',
      'Et primo determinat de diversitate partium caeli quae accipiuntur secundum diversitatem situs', b=True, kids=[
        n("Parts of the heaven by position, according to others' opinion", '2.2.1',
          'primo determinat de diversitate situalium partium caeli secundum opinionem aliorum', b=True, kids=[
            n('Statement: whether right and left are to be given the heaven', '2.2.1', 'primo proponit quod intendit'),
            n('The question made plain', '2.2.1', 'secundo manifestat propositum', '2.2.2', ibi='determinatum est quidem igitur', kids=[
                n('Principles of position as found in other things', '2.2.2', 'Et primo ostendit conditionem istorum principiorum', kids=[
                    n('Principles of position as not all in all things', '2.2.2', 'primo ostendit quod non omnia praedicta principia insunt omnibus', kids=[
                        n('Some principles of position in some things, not all', '2.2.2',
                          'primo ostendit quod huiusmodi principia non omnia omnibus insint'),
                        n('Unfitness of giving the heaven some principles of position and not all', '2.2.2',
                          'secundo ostendit hoc omnino esse inconveniens', '2.2.3', ibi='si autem oportet caelo adaptare'),
                    ]),
                    n('Order of the principles of position to each other', '2.2.2', 'secundo ostendit quo ordine se habeant ad invicem', '2.2.4',
                      ibi='est autem sursum quidem', kids=[
                        n('Their order from the dimensions', '2.2.4', 'Primo quidem ex parte ipsarum dimensionum'),
                        n('Their order from the motions', '2.2.5', 'probat idem ex parte motuum', ibi='adhuc autem aliter'),
                    ]),
                ]),
                n('Principles of position as not in all bodies', '2.2.2', 'secundo ostendit quod non inveniuntur in omnibus corporibus', '2.2.6',
                  ibi='propter quod et non in omni corpore', kids=[
                    n('Principles of position as not properly in inanimate bodies', '2.2.6', 'Et primo concludit ex praemissis'),
                    n('How principles of position are said of inanimate bodies', '2.2.6', 'secundo ostendit per quem modum ibi esse dicuntur', '2.2.7',
                      ibi='sed in his quidem'),
                ]),
                pythag_faults,
            ]),
        ]),
        n("Parts of the heaven by position, according to Aristotle's own opinion", '2.2.1', 'secundo secundum opinionem propriam', '2.3.1',
          ibi='nobis autem quoniam determinatum est', b=True, kids=[
            n('Differences of position as in the heaven', '2.3.1', 'primo ostendit quod huiusmodi differentias oportet esse in caelo', kids=[
                n('Proof: the heaven as animate, having a principle of motion', '2.3.1', 'primo ostendit propositum', '2.3.2'),
                n('Exclusion of two objections', '2.3.1', 'secundo excludit quasdam obiectiones', '2.3.5', ibi='non oportet enim dubitare', kids=[
                    n('The objections stated: the parts of a sphere alike, and all moved at once', '2.3.5', 'et primo ponit eas'),
                    n('Solution to the objections', '2.3.6', 'solvit praedictas obiectiones', ibi='sed intelligere', kids=[
                        n('Solution to the first objection', '2.3.6', 'Et primo primam'),
                        n('Solution to the second objection', '2.3.7', 'Secundam solvit', ibi='eodem autem modo'),
                    ]),
                ]),
            ]),
            n('The dimension in which up and down are taken: length', '2.3.1',
              'secundo ostendit secundum quam dimensionem caeli accipiatur sursum et deorsum in ipso', '2.3.8', ibi='dico autem longitudinem', kids=[
                n('Statement: up and down taken in the length of the heaven', '2.3.8',
                  'ostendit secundum quam dimensionem caeli attendatur sursum et deorsum'),
                n('Proof that up and down are taken in length', '2.3.9', 'probat propositum dupliciter', ibi='differentiam enim', kids=[
                    n('Proof by reason', '2.3.9', 'Primo quidem per rationem'),
                    n('Proof from the common way of speaking', '2.3.10', 'probat idem per communem modum loquendi', ibi='simul autem'),
                ]),
            ]),
            n('Which part of the heaven is up and which down', '2.3.1', 'tertio ostendit quae pars in caelo sit sursum et quae deorsum', '2.3.11',
              ibi='polorum autem qui quidem super nos', kids=[
                n('Up and down as to the first motion', '2.3.11', 'Et primo ostendit hoc quantum ad motum primum', kids=[
                    n('Statement: the hidden pole as up', '2.3.11', 'primo proponit quod intendit'),
                    n('Proof that the hidden pole is up', '2.3.11', 'secundo probat quod dixerat', '2.3.12', ibi='dextrum enim'),
                    n('Conclusion on the dwellers of the earth', '2.3.11', 'tertio infert conclusionem ex dictis', '2.3.16',
                      ibi='et ibi quidem habitantes'),
                ]),
                n('Up and down as to the motion of the planets', '2.3.11', 'secundo quantum ad motum planetarum', '2.3.17', ibi='sed secundae quidem'),
            ]),
        ]),
    ]),
    n('Parts of the heaven by the order of the spheres: why there are many spheres', '2.2.1',
      'secundo de diversitate partium quae accipiuntur secundum ordinem corporum caelestium ad invicem', '2.4.1',
      ibi='quoniam autem non est contrarius motus', b=True, kids=[
        n('The doubt why there are many circular motions', '2.4.1', 'primo ponit dubitationem', '2.4.2'),
        n('Difficulty of the solution', '2.4.1', 'secundo ostendit difficultatem solutionis', '2.4.3', ibi='et quidem a longe tentantibus'),
        n('Solution: the cause of many motions in the heaven', '2.4.1', 'tertio incipit solvere', '2.4.4', ibi='unumquodque est quorum est opus', kids=[
            n('The cause by way of composition', '2.4.4', 'Et primo assignat eam per viam compositionis', kids=series('conditional', [
                ('2.4.5', 'Singula igitur per ordinem manifestat: et primo primum', None),
                ('2.4.6', 'ostendit secundam conditionalem', 'propter quid igitur'),
                ('2.4.7', 'ostendit tertiam conditionalem', 'sed adhuc si terram'),
                ('2.4.9', 'ponit quartam conditionalem', 'sed adhuc si quidem'),
                ('2.4.10', 'probat quintam conditionalem', 'his autem existentibus'),
                ('2.4.12', 'probat sextam conditionalem', 'si autem'),
            ])),
            n('The cause by way of resolution', '2.4.4', 'secundo per viam resolutionis', '2.4.14', ibi='nunc autem tantum manifestum est'),
        ]),
    ]),
])

figure = n('Figure of the heaven: spherical', '2.1.1', 'tertio determinat de figura ipsius', '2.5.1', ibi='figuram autem sphaericam', b=True, kids=[
    n('The heaven as spherical', '2.5.1', 'Et primo ostendit caelum esse sphaericae figurae', kids=[
        n('The heaven as spherical, from the heaven itself', '2.5.1',
          'primo ostendit caelum esse sphaericae figurae, rationibus sumptis ex parte ipsius caeli', kids=[
            n('Statement: the sphere as most proper to the heaven and first of figures', '2.5.1', 'Primo proponit quod intendit'),
            n('Proof that the heaven is spherical', '2.5.1', 'probat propositum. Et primo', ibi='dicamus autem universaliter', kids=[
                n('The sphere as the first of figures', '2.5.1',
                  'Et primo ostendit caelum esse sphaericae figurae, ex hoc quod haec figura est prima figurarum', kids=[
                    n('The highest heaven as spherical', '2.5.1', 'primo ostendit quod supremum caelum est sphaericae figurae', '2.5.2', kids=[
                        n('Proof of the minor: the sphere as the first of bodily figures', '2.5.2', 'primo probat minorem', kids=[
                            n('The sphere as first, shown by reasons', '2.5.2',
                              'primo probat figuram sphaericam esse primam corporalium figurarum, per rationes', kids=[
                                n('Statement: which figure is first, among plane and solid figures', '2.5.2',
                                  'Primo proponit quod intendit: et dicit quod universaliter'),
                                n('Proof of which figure is first', '2.5.3', 'probat propositum: et primo quantum ad figuras superficiales',
                                  ibi='omnis itaque', kids=[
                                    n('The circle as first of plane figures', '2.5.3', 'et primo quantum ad figuras superficiales', kids=series('argument', [
                                        ('2.5.3', 'Circa primum ponit duas rationes', None),
                                        ('2.5.4', 'Secundam rationem ponit', 'adhuc autem si quidem'),
                                    ])),
                                    n('The sphere as first of solid figures', '2.5.3', 'secundo quantum ad corporales', '2.5.5', ibi='similiter autem et sphaera'),
                                ]),
                            ]),
                            n("The sphere as first, shown from others' opinions", '2.5.2', 'secundo per opiniones aliorum', '2.5.6',
                              ibi='adhuc autem dividentes', kids=series('opinion', [
                                ('2.5.6', 'Et ponit duas opiniones', None),
                                ('2.5.7', 'Secundam opinionem ponit', 'est autem et secundum numerum'),
                            ])),
                        ]),
                        n('The conclusion drawn, the major being supposed', '2.5.2', 'secundo, posita maiori, infert conclusionem', '2.5.8',
                          ibi='quoniam autem prima quidem'),
                    ]),
                    n('The lower heavenly bodies as spherical', '2.5.1',
                      'secundo ostendit quod etiam alia caelestia corpora inferiora sunt sphaericae figurae', '2.5.9', ibi='et continuum igitur illi'),
                ]),
                n('The sphere as most fitting to the heaven', '2.5.1', 'secundo ex hoc quod est convenientissima caelo', '2.6.1',
                  ibi='adhuc autem quoniam videtur', kids=[
                    n('The sphere as fitting the heaven as container of all bodies', '2.6.1',
                      'Et primo ex eo quod est propria caelo quantum ad hoc quod est universaliter continens omnia corpora', '2.6.2'),
                    n('The sphere as fitting the heaven whose motion measures all motions', '2.6.1',
                      'secundo quantum ad hoc quod motus eius est universalis mensura omnium motuum', '2.6.4', ibi='adhuc autem si quidem'),
                ]),
            ]),
        ]),
        n('The heaven as spherical, from the lower bodies', '2.5.1', 'secundo ratione sumpta ex parte inferiorum corporum', '2.6.5',
          ibi='sumet autem utique quis', kids=[
            n('The argument from the surface of water', '2.6.5', 'Et primo ponit rationem'),
            n("Proof of the supposition: the water's surface as spherical", '2.6.5', 'secundo probat quod supposuerat', '2.6.7',
              ibi='sed et quod aquae superficies'),
        ]),
    ]),
    n('The spherical figure as perfectly in the heaven', '2.5.1', 'secundo ostendit quod haec figura perfecte in ipso existit', '2.6.8',
      ibi='quod quidem igitur sphaericus est'),
])

motion = n('Motion of the heaven', '2.1.1', 'secundo de his quae pertinent ad motum eius', '2.7.1', ibi='quoniam autem est dupliciter', b=True, kids=[
    n('Manner of the motion: why the heaven moves one way and not the other', '2.7.1', 'Et primo determinat de modo motus', b=True, kids=[
        n('The question', '2.7.1', 'primo ponit quaestionem', kids=[
            n('Premises from which the doubt arises', '2.7.1', 'Primo proponit quaedam ex quibus oritur dubitatio'),
            n('The doubt raised: why the heaven moves this way', '2.7.2', 'movet dubitationem', ibi='sed si nihil'),
            n('How the cause is to be assigned', '2.7.3', 'ostendit qualiter sit huiusmodi causa assignanda', ibi='necesse enim'),
        ]),
        n('Difficulty of the question', '2.7.1', 'secundo ostendit difficultatem quaestionis', '2.7.4', ibi='forte quidem igitur'),
        n('Solution to the question: nature doing the best', '2.7.1', 'tertio proponit solutionem', '2.7.5', ibi='nunc autem quod videtur'),
    ]),
    n('Uniformity of the heavenly motion', '2.7.1', 'secundo determinat de uniformitate motus caelestis', '2.8.1', ibi='de motu autem ipsius', b=True, kids=[
        n('Statement of the intention', '2.8.1', 'Et primo proponit quod intendit', kids=[
            n('The intention: the motion of the heaven as regular', '2.8.1', 'Primo proponit quod intendit: et dicit'),
            n('The intention explained', '2.8.2', 'exponit quod dixerat', ibi='dico autem hoc'),
        ]),
        n('Proof that the heaven moves regularly', '2.8.1', 'secundo probat propositum', '2.8.3', ibi='si enim irregulariter movebitur', kids=[
            n('First argument: from the form of circular motion', '2.8.3', 'Quarum prima sumitur ex ipsa forma motus circularis'),
            n('Second argument: from mover and moved together', '2.8.7', 'Secundam rationem ponit', ibi='adhuc quoniam omne'),
            n('Third argument: from the moved alone', '2.9.1', 'Hic ponit tertiam rationem, quae sumitur solum ex parte mobilis'),
            n('Fourth argument: from the mover', '2.9.3', 'Quartam rationem ponit', ibi='adhuc autem et irrationabile', kids=[
                n('Motion not quickened through infinite time and then slackened', '2.9.3',
                  'Primo ergo ostendit impossibile esse quod infinito tempore intendatur prius', '2.9.4'),
                n('Motion not always quickened or always slackened', '2.9.3',
                  'secundo ostendit impossibile esse quod semper intendatur vel semper remittatur', '2.9.5', ibi='sed adhuc neque',
                  kids=series('argument', [
                    ('2.9.5', 'et hoc duabus rationibus', None),
                    ('2.9.6', 'Secundam rationem ponit', 'adhuc autem si quis'),
                ])),
                n('Motion not quickened and slackened by turns', '2.9.3',
                  'tertio ostendit impossibile esse quod vicissim intendatur et remittatur', '2.9.8', ibi='relinquitur itaque'),
            ]),
        ]),
    ]),
])

heaven = n('The heaven', '2.1.1', 'primo determinat de caelo, quod est corpus circulariter motum', b=True, kids=[
    n('Substance of the heaven', '2.1.1', 'primo determinat de his quae pertinent ad substantiam caeli', b=True, kids=[everlasting, parts, figure]),
    motion,
])

star_motion = n('Motion of the stars', '2.10.1', 'secundo de motu earum', '2.11.1', ibi='quoniam autem videntur', b=True, kids=[
    n('The stars as not moved of themselves but carried by their spheres', '2.11.1', 'Et primo ostendit qualiter stellae moveantur', b=True, kids=[
        n('First argument: from the comparison of stars and circles', '2.11.1', 'Quarum prima sumitur per comparationem stellarum ad orbes', kids=[
            n('Star and circle both at rest: excluded', '2.11.2', 'Et primo prosequitur primum', ibi='utraque quidem igitur'),
            n('Star and circle both moved: excluded', '2.11.3', 'destruit alterum membrum', ibi='si quidem igitur ambo movebuntur'),
            n('One moved and the other at rest', '2.11.5', 'inquirit de tertio membro', ibi='sed adhuc iterum', kids=[
                n('The star moved and the circle at rest: excluded', '2.11.5',
                  'Et primo ostendit quod non est possibile quod stella moveatur et circulus quiescat'),
                n('The circle moved and the star at rest: verified', '2.11.6', 'verificat ultimum membrum divisionis', ibi='quoniam quidem igitur'),
            ]),
        ]),
        n('Second argument: from the spherical figure of the stars', '2.12.1', 'hic ponit rationem secundam, quae sumitur ex figura stellarum', kids=[
            n('The stars as spherical', '2.12.2', 'Primo ergo proponit stellas esse sphaericae figurae'),
            n('The two motions proper to a sphere: rolling and spinning', '2.12.3', 'Deinde ostendit differentiam motuum circularium'),
            n('The stars as not moved by spinning', '2.12.4', 'Deinde ostendit quod neutro horum motuum causetur motus'),
            n('The stars as not moved by rolling', '2.12.8', 'Deinde ostendit quod stellae non moventur motu volutationis'),
        ]),
        n('Third argument: from the stars having no organs of progressive motion', '2.13.1', 'hic ponit ad idem tertiam rationem'),
    ]),
    n('Whether the motion of the stars causes sound', '2.11.1', 'secundo ostendit utrum ex eorum motu sonus causetur', '2.14.1',
      ibi='manifestum autem ex his', b=True, kids=[
        n("Exclusion of the Pythagoreans' opinion of a harmony of the heavens", '2.14.1', 'primo excludit opinionem aliorum', kids=[
            n('Statement: the opinion of a harmony as not true', '2.14.1', 'primo ponit quod intendit'),
            n("The Pythagoreans' argument", '2.14.1', 'secundo inducit rationem aliter sentientium', '2.14.2', ibi='videtur autem quibusdam', kids=[
                n("The Pythagoreans' argument that the stars make a sound", '2.14.2', 'inducit rationem Pythagoricorum'),
                n("The Pythagoreans' argument that the sound is harmonious", '2.14.3', 'ostendit quomodo probabant quod sonus eorum esset harmonicus',
                  ibi='supponentes autem'),
            ]),
            n("The Pythagoreans' answer to a doubt", '2.14.1', 'tertio ostendit quomodo dubitationi satisfacere nituntur', '2.14.4',
              ibi='quoniam autem irrationabile', kids=[
                n('The doubt: why the sound is not heard', '2.14.4', 'Primo ergo ponit dubitationem'),
                n("The Pythagoreans' answer: a sound heard from birth", '2.14.4', 'ostendit quomodo huic dubitationi obviabant', ibi='causam huius'),
                n("Refutation of the Pythagoreans' answer", '2.14.5', 'improbat dictam responsionem', ibi='haec autem quemadmodum'),
            ]),
        ]),
        n('The truth: no sound from the stars', '2.14.1', 'secundo determinat veritatem', '2.14.9', ibi='sed rationabiliter neque audimus', kids=[
            n('Statement: with reason no sound is heard', '2.14.9', 'Et primo proponit quod intendit'),
            n('The truth made plain', '2.14.9', 'secundo manifestat propositum', '2.14.10', ibi='quaecumque quidem', kids=[
                n('From the efficient cause of sound', '2.14.10', 'et primo ratione sumpta ex causa effectiva soni'),
                n('From the final cause', '2.14.10', 'secundo ex causa finali', '2.14.11', ibi='velut futurum'),
            ]),
        ]),
    ]),
])

stars = n('The stars', '2.1.1', 'secundo de stellis quae sunt in caelo', '2.10.1', ibi='de vocatis autem astris', b=True, kids=[
    n('The truth about the stars', '2.10.1', 'Et primo determinat veritatem', b=True, kids=[
        n('Nature of the stars', '2.10.1', 'primo determinat de natura stellarum', b=True, kids=[
            n('Statement of the intention', '2.10.1', 'primo dicit de quo est intentio'),
            n('The truth about the nature of the stars', '2.10.1', 'secundo manifestat veritatem', '2.10.2', ibi='rationabilissimum autem', kids=[
                n('The stars as of the nature of the heavenly body', '2.10.2', 'ostendit ex qua natura sint corpora stellarum'),
                n("Agreement of this with others' sayings", '2.10.5', 'ostendit hoc etiam esse consonum aliqualiter dictis aliorum',
                  ibi='sicut enim ignea'),
            ]),
            n('Exclusion of an objection: heat and light from the stars', '2.10.1', 'tertio excludit obiectionem', '2.10.6', ibi='calor autem ab ipsis', kids=[
                n('Solution to the objection by an example: missiles set on fire', '2.10.6', 'primo solvit hanc obiectionem per quoddam exemplum'),
                n('Difference of the example from the case of the stars', '2.10.6', 'secundo ostendit differentiam exempli ad propositum', '2.10.7',
                  ibi='hae quidem ipsae'),
                n('Answer to an unspoken question: why heat comes chiefly from the sun', '2.10.6', 'tertio respondet tacitae quaestioni', '2.10.8',
                  ibi='et hac maxime'),
            ]),
        ]),
        star_motion,
        n('Order and position of the stars', '2.10.1', 'tertio de ordine earum', '2.15.1', ibi='de ordine autem ipsorum', b=True, kids=[
            n('What the natural philosopher supposes from the mathematician', '2.15.1',
              'primo ostendit quid circa hoc naturalis a mathematico supponere debeat'),
            n('What belongs to the natural philosopher: the speed and slowness of the planets', '2.15.1',
              'secundo ostendit quid circa hoc proprie ad considerationem naturalis pertineat', '2.15.2', ibi='accidit autem'),
        ]),
        n('Figure of the stars', '2.10.1', 'quarto de figura earum', '2.16.1', ibi='figuram autem uniuscuiusque', b=True, kids=[
            n('The stars as spherical, shown by reason', '2.16.1', 'primo ostendit stellas esse figurae sphaericae, per rationem', '2.16.2'),
            n('The stars as spherical, shown from what appears to sense', '2.16.1', 'secundo per ea quae sensibiliter apparent', '2.16.5',
              ibi='adhuc autem similiter quidem', kids=[
                n('From the figures of the waxing and waning moon', '2.16.5', 'primo quidem per ea quae communiter ab omnibus considerantur'),
                n('From the crescent eclipses of the sun', '2.16.8', 'Secundo ostendit idem per astrologicas observationes'),
            ]),
        ]),
    ]),
    n('Doubts about the stars, and their solution', '2.10.1', 'secundo movet quasdam dubitationes et solvit', '2.17.1', ibi='duabus autem dubitationibus',
      b=True, kids=[
        n('The questions about the stars', '2.17.1', 'primo ponit quaestiones', b=True, kids=[
            n('Excuse from presumption in treating hard questions', '2.17.1', 'primo excusat se a praesumptione pertractandi has difficiles quaestiones'),
            n('The questions raised', '2.17.1', 'secundo movet eas', '2.17.2', ibi='adhuc autem', kids=[
                n('First question: why the planets nearer the first sphere are not moved by more motions', '2.17.2', 'movet dubitationes duas', kids=[
                    n('The first question raised', '2.17.2', 'primo movet quaestionem'),
                    n('Proof of the order of the planets supposed in the question', '2.17.2', 'secundo probat quod supposuerat', '2.17.6',
                      ibi='palam autem hoc de quibusdam'),
                ]),
                n('Second question: why many stars in the first sphere and one in each other', '2.17.2', 'quarum secunda incipit ibi', '2.17.7',
                  ibi='et hoc itaque'),
            ]),
            n('Difficulty of the questions', '2.17.1', 'tertio ostendit quaestionum difficultatem', '2.17.8', ibi='de his quidem'),
        ]),
        n('Solution to the questions about the stars', '2.17.1', 'secundo solvit eas', '2.18.1', ibi='sed nos ut de corporibus', b=True, kids=[
            n('Solution to the first question', '2.18.1', 'et primo solvit primam quaestionem', b=True, kids=[
                n('What is to be supposed: the stars as sharing in life and action', '2.18.1', 'primo ostendit quid oporteat supponere'),
                n('The solution', '2.18.1', 'secundo ponit solutionem', '2.18.2', ibi='videtur autem', kids=[
                    n('Principles of the solution', '2.18.2', 'Et primo ponit solutionis principia', kids=[
                        n('Principles for why the upper planets have many motions and the first moved one', '2.18.2',
                          'primo ponit principia, ex quibus assignatur ratio quare superiores planetae moventur pluribus motibus, primum autem mobile',
                          kids=[
                            n('The principle: the best possessed with no action, or with few or many', '2.18.2', 'primo ponit principium'),
                            n('The principle made plain by an example from the body', '2.18.2', 'secundo manifestat per exemplum', ibi='quemadmodum in corpore'),
                        ]),
                        n('Principles for why the lower planets have fewer motions than the upper', '2.18.2',
                          'secundo ponit principia, ex quibus assignatur ratio quare superiores planetae moventur pluribus motibus, inferiores',
                          '2.18.3', ibi='iterum autem alteri', kids=[
                            n('The principles', '2.18.3', 'Et primo ponit principia', kids=[
                                n('A grade lower than the three named', '2.18.3', 'primo ponit esse quendam gradum inferiorem tribus praedictis'),
                                n('Diversity within this grade: many things or many times', '2.18.3',
                                  'ostendit in hoc etiam gradu esse quandam diversitatem', ibi='est autem dirigere'),
                                n('Example of this diversity', '2.18.3', 'ponit exemplum de eo quod nunc dictum est', ibi='puta myrios'),
                            ]),
                            n('Examples of the principles: man, the other animals, plants', '2.18.3', 'secundo adhibet exemplum', '2.18.4',
                              ibi='propter quod oportet putare'),
                        ]),
                    ]),
                    n('The principles applied to the heavenly bodies', '2.18.2', 'secundo applicat ad propositum', '2.18.6', ibi='hoc quidem igitur habet'),
                ]),
            ]),
            n('Solution to the second question', '2.18.1', 'secundo secundam', '2.19.1', ibi='de dubitatione autem', b=True, kids=series('solution', [
                ('2.19.2', 'Ponit autem ad hoc tres solutiones', None),
                ('2.19.4', 'Secundam rationem ponit', 'erit autem utique'),
                ('2.19.5', 'Tertiam rationem ponit', 'et adhuc propter hoc'),
            ])),
        ]),
    ]),
])

earth_others = n("Others' opinions on the earth", '2.20.2', 'Et primo prosequitur praedicta tria secundum opinionem aliorum', b=True, kids=[
    n('False opinions on the earth', '2.20.2', 'primo ponit falsas opiniones quorundam circa terram', b=True, kids=[
        n('Opinions on the position of the earth', '2.20.2', 'primo ponit opiniones aliorum circa situm terrae; secundo circa quietem', b=True, kids=[
            n('The opinions stated: the earth in the middle, or fire', '2.20.2', 'primo ponit opiniones aliorum circa situm terrae; secundo ponit rationes',
              '2.20.3'),
            n("The Pythagoreans' reasons", '2.20.2', 'secundo ponit rationes eorum', '2.20.4', ibi='non ad apparentia', kids=[
                n("Kind of the Pythagoreans' reasoning: from reasons, not appearances", '2.20.4', 'primo ponit qualitatem rationis eorum', kids=[
                    n('The reasons the Pythagoreans used', '2.20.4', 'primo ponit qualibus rationibus Pythagorici utebantur'),
                    n('Others able to be moved by the same reasons', '2.20.4',
                      'ostendit quod eisdem rationibus Pythagoricorum, multos alios possibile est moveri', ibi='multis autem utique'),
                ]),
                n("The Pythagoreans' reasons themselves", '2.20.4', 'secundo ponit ipsas rationes', '2.20.5', ibi='honorabilissimo enim',
                  kids=series('argument', [
                    ('2.20.5', 'ponit duas rationes', None),
                    ('2.20.6', 'Secundam rationem ponit', 'adhuc autem Pythagorici'),
                ])),
            ]),
            n("Solution to the Pythagoreans' reasons", '2.20.2', 'tertio solvit', '2.20.7', ibi='tanquam medium'),
        ]),
        n('Opinions on the rest and motion of the earth', '2.20.2', 'secundo circa quietem et motum', '2.21.1', ibi='similiter autem et de mansione',
          b=True, kids=[
            n('First opinion: the earth moved about the middle', '2.21.1', 'Et ponit duas opiniones', kids=[
                n('The opinion stated', '2.21.1', 'primo ponit positiones', '2.21.2'),
                n('A proof offered for it', '2.21.1', 'secundo inducit quandam probationem ipsorum', '2.21.3', ibi='propter quod et lunae'),
                n('How its holders met contrary arguments', '2.21.1', 'tertio ostendit quomodo obviabant rationibus in contrarium inductis', '2.21.4',
                  ibi='quoniam enim non est terra'),
            ]),
            n("Second opinion: the earth in the middle, wound about the axis", '2.21.1', 'quarum secundam ponit ibi', '2.21.5',
              ibi='quidam autem et positam'),
        ]),
        n('Opinions on the figure of the earth', '2.20.2', 'tertio quantum ad figuram', '2.21.6', ibi='similiter autem et de figura', b=True, kids=[
            n('The opinions stated: spherical or flat', '2.21.6', 'Et primo ponit opiniones'),
            n('Arguments for the flat earth', '2.21.7', 'ponit rationes duas huius secundae opinionis', ibi='faciunt autem argumentum',
              kids=series('argument', [
                ('2.21.7', 'Quarum prima est quod faciunt argumentum', None),
                ('2.21.8', 'Secundam rationem ponit', 'sed adhuc'),
            ])),
        ]),
    ]),
    n("False reasons given for the earth's rest", '2.20.2', 'secundo assignat falsas rationes aliorum circa veram positionem de quiete terrae', '2.22.1',
      ibi='haesitare (vel dubitare) quidem igitur', b=True, kids=[
        n('The doubt why the earth rests', '2.22.1', 'Et primo movet dubitationem', '2.22.2'),
        n('Insufficiency of the solutions given', '2.22.1', 'secundo proponit solutionum insufficientiam', '2.22.3', ibi='solutiones autem de hoc'),
        n('The solutions pursued one by one', '2.22.1', 'tertio prosequitur singulas solutiones', '2.22.4', ibi='hi quidem enim propter hoc', b=True, kids=[
            n('First solution: the earth rooted without end below', '2.22.4', 'ponit quinque solutiones', b=True, kids=[
                n('The first solution stated', '2.22.4', 'Primo proponit solutionem primam'),
                n("Empedocles's mockery of the first solution", '2.22.5', 'ponit quomodo Empedocles hanc solutionem derisit', ibi='propter quod et Empedocles'),
            ]),
            n("Second solution: the earth floating on water, Thales's", '2.22.4', 'Secunda incipit ibi', '2.22.6', ibi='hi autem in aqua', b=True, kids=[
                n('The second solution stated', '2.22.6', 'Et primo proponit eam'),
                n('Refutation of the second solution', '2.22.6', 'secundo improbat', '2.22.7', ibi='tanquam non eadem', kids=series('argument', [
                    ('2.22.7', 'improbat quod dictum est, tribus rationibus', None),
                    ('2.22.8', 'Secundam rationem ponit', 'adhuc autem quemadmodum'),
                    ('2.22.9', 'Tertiam rationem ponit', 'adhuc autem si quidem'),
                ])),
                n('Cause of the failure of such solutions', '2.22.6', 'tertio assignat rationem defectus huiusmodi solutionum', '2.22.10', ibi='sed videntur'),
            ]),
            n("Third solution: the earth borne up by air, Anaximenes's", '2.22.4', 'tertia ibi', '2.23.1', ibi='Anaximenes autem', b=True, kids=[
                n('The third solution stated', '2.23.1', 'Et primo ponit solutionem'),
                n('Refutation of the third solution', '2.23.1', 'secundo improbat eam', '2.23.2', ibi='primum quidem', kids=series('argument', [
                    ('2.23.2', 'improbat praedictam solutionem tribus rationibus', None),
                    ('2.23.3', 'Secundam rationem ponit', 'quamvis mansionis'),
                    ('2.23.4', 'Tertiam rationem ponit', 'totaliter autem'),
                ])),
            ]),
            n("Fourth solution: the earth held by the whirl of the heaven, Empedocles's", '2.22.4', 'quarta ibi', '2.24.1', ibi='quoniam autem manet',
              b=True, kids=[
                n('The fourth solution stated', '2.24.1', 'Et primo ponit quartam rationem quietis terrae'),
                n('Refutation of the fourth solution', '2.24.1', 'secundo improbat eam', '2.24.2', ibi='quamvis neque gyratione', kids=[
                    n("Refutation as to the earth's rest", '2.24.2', 'Et primo quantum ad quietem terrae', kids=[
                        n("Refutation common to the causes of the earth's rest given", '2.24.2', 'primo improbat causam quietis terrae communiter'),
                        n("Refutation proper to Empedocles", '2.24.2', 'secundo specialiter improbat hanc positionem quantum ad Empedoclem', '2.24.3',
                          ibi='adhuc autem ad Empedoclem'),
                    ]),
                    n("Refutation as to the earth's motion", '2.24.2', 'secundo quantum ad motum', '2.24.4', ibi='inconveniens autem',
                      kids=series('argument', [
                        ('2.24.4', 'improbat rationem quam assignant communiter de motu terrae, tribus rationibus', None),
                        ('2.24.5', 'Secundam rationem ponit', 'adhuc autem et ignis'),
                        ('2.24.6', 'Tertiam rationem ponit', 'sed adhuc neque gyratione'),
                    ])),
                ]),
            ]),
            n("Fifth solution: the earth's like relation to every part of the heaven", '2.22.4', 'quinta ibi', '2.25.1', ibi='sunt autem quidam',
              b=True, kids=[
                n('The fifth solution stated', '2.25.1', 'Et primo assignat hanc rationem'),
                n('Refutation of the fifth solution', '2.25.1', 'secundo improbat eam', '2.25.2', ibi='hoc autem dicitur', kids=[
                    n('The solution as not necessary', '2.25.2', 'Et primo ex hoc quod ratio non est necessaria', kids=series('argument', [
                        ('2.25.2', 'Et hoc probat quatuor rationibus', None),
                        ('2.25.3', 'Secundam rationem ponit', 'sed et non necessarium'),
                        ('2.25.4', 'Tertiam rationem ponit', 'inconveniens autem'),
                        ('2.25.5', 'Quartam rationem ponit', 'mirabile autem'),
                    ])),
                    n('The solution as supposing something false', '2.25.2', 'secundo ex hoc quod supponit falsum', '2.25.6',
                      ibi='sed adhuc neque verum quod dicitur'),
                ]),
            ]),
        ]),
    ]),
])

earth_truth = n('The truth about the earth', '2.20.2', 'secundo secundum veritatem', '2.26.1', ibi='nos autem dicamus', b=True, kids=[
    n('Place and rest of the earth', '2.26.1', 'Et primo determinat de loco et quiete terrae', b=True, kids=[
        n('Place and rest of the earth shown by natural reasons', '2.26.1', 'primo determinat veritatem per rationes naturales', kids=[
            n('Impossibility of the earth being moved', '2.26.1', 'primo ostendit quod impossibile est terram moveri', kids=[
                n('Statement of the question: whether the earth is moved or at rest', '2.26.1', 'Primo dicit de quo est intentio'),
                n('Necessity of the inquiry', '2.26.1', 'assignat necessitatem praedictae inquisitionis', ibi='quemadmodum enim diximus'),
                n('Proof that the earth cannot be moved', '2.26.2', 'ostendit quod impossibile est terram sic moveri, quatuor rationibus',
                  ibi='quod autem est impossibile', kids=[
                    n('First argument: circular motion as violent to the earth, and so not everlasting', '2.26.2', 'In quarum prima accipit hoc pro principio'),
                    n('Second argument: every body moved circularly as moved by more than one motion', '2.26.3', 'Secundam rationem ponit', ibi='adhuc omnia'),
                    n('Third argument: from the natural motion of the earth and its parts to the middle', '2.26.4', 'Tertiam rationem ponit',
                      ibi='adhuc autem latio', kids=[
                        n('The natural motion of the earth and its parts', '2.26.4', 'primo proponit qualis sit motus naturalis terrae et partium eius'),
                        n('A doubt about this motion: to the middle of the world or of the earth', '2.26.4', 'secundo circa hoc movet quandam dubitationem',
                          '2.26.5', ibi='hoc enim utique', kids=[
                            n('The doubt raised', '2.26.5', 'movet circa hoc quandam dubitationem'),
                            n('Solution to the doubt: heavy bodies borne to the middle of the world', '2.26.5', 'solvit dubitationem', ibi='necesse itaque'),
                            n('Proof that heavy bodies are borne to the middle', '2.26.6', 'probat quod supposuerat', ibi='quoniam autem fertur'),
                        ]),
                        n('Conclusion: the earth not moved in the middle', '2.26.4', 'tertio concludit quod intendit', '2.26.7'),
                    ]),
                    n('Fourth argument: heavy things thrown up falling to the same place', '2.26.8', 'Quartam rationem ponit', ibi='et quia vi proiecta'),
                ]),
            ]),
            n("The true cause of the earth's rest", '2.26.1', 'secundo ex praemissis assignat veram rationem quietis terrae', '2.26.9',
              ibi='adhuc autem palam'),
        ]),
        n('Place and rest of the earth confirmed by astronomical signs', '2.26.1', 'secundo per signa astrologica', '2.26.10',
          ibi='testificantur autem his'),
    ]),
    n('Figure of the earth: spherical', '2.26.1', 'secundo de figura ipsius', '2.27.1', ibi='figuram autem habere sphaericam', b=True, kids=[
        n('The earth as spherical, by natural reasons from its motion', '2.27.1', 'Et primo probat terram esse sphaericam, rationibus naturalibus', b=True,
          kids=[
            n('From the species of the natural motion of the earth', '2.27.1',
              'primo ostendit propositum, ratione sumpta ex ipsa specie naturalis motus terrae', kids=[
                n('The argument: every part of the earth tending to the middle', '2.27.1', 'primo ponit rationem', '2.27.2'),
                n("The argument compared with the ancients' account of the earth's figure", '2.27.1', 'secundo comparat eam rationi quam antiqui assignabant',
                  '2.27.3', ibi='oportet autem intelligere'),
                n('Exclusion of objections to the argument', '2.27.1', 'tertio excludit quasdam obviationes ad rationem praedictam', '2.27.4',
                  ibi='sive igitur similiter', kids=series('objection', [
                    ('2.27.4', 'Quarum prima est', None),
                    ('2.27.6', 'Secundam obviationem excludit', 'quod enim utique'),
                    ('2.27.8', 'Tertiam obiectionem excludit', 'sive igitur facta est'),
                ])),
            ]),
            n('From the figure of its motion: heavy bodies falling at like angles', '2.27.1', 'secundo ex figura motus ipsius', '2.28.1',
              ibi='et quia omnia'),
        ]),
        n('The earth as spherical, by mathematical and astronomical reasons', '2.27.1', 'secundo rationibus mathematicis et astrologicis', '2.28.2',
          ibi='adhuc autem et per apparentia', b=True, kids=series('proof', [
            ('2.28.2', 'Et inducit tres probationes', None),
            ('2.28.3', 'Secundam probationem ponit', 'adhuc autem per astrorum'),
            ('2.28.4', 'Tertiam probationem inducit', 'et mathematicorum'),
        ])),
    ]),
])

earth = n('The earth, the center of the circular motion', '2.1.1', 'secundo determinat de centro super quod circulariter moventur', '2.20.1',
          ibi='reliquum autem de terra dicere', b=True, kids=[
    n('Statement of the intention: the position, rest or motion, and figure of the earth', '2.20.1', 'Primo ergo dicit de quo est intentio'),
    n('Position, rest or motion, and figure of the earth, pursued', '2.20.1', 'secundo prosequitur propositum', '2.20.2', ibi='de positione quidem', b=True,
      kids=[earth_others, earth_truth]),
])

heavenly = n('The heavenly body', '1.2.1', 'in secunda determinat de corpore caelesti', '2.1.1', ibi='quod quidem igitur neque factum est', b=True, kids=[
    n('Bodies moved circularly: the heaven and the stars', '2.1.1', 'Et primo determinat de ipsis corporibus circulariter motis', b=True,
      kids=[heaven, stars]),
    earth,
])

# ---------------------------------------------------------------- Book III to lect. 8: the heavy and the light
prooem3 = n('Prooemium to the treatise on bodies moved straight', '3.1.1', 'Et primo praemittit prooemium, in quo explicat suam intentionem', b=True, kids=[
    n('What has been said: the first heaven and its parts, and the stars', '3.1.1', 'primo continuat se ad praecedentia', '3.1.2'),
    n('What remains to be said', '3.1.1', 'secundo ostendit de quibus restat dicendum', '3.1.3', ibi='quoniam autem eorum quae natura', kids=[
        n('The whole consideration of natural philosophy: bodies, and their works and affections', '3.1.3',
          'Et primo manifestat in quo consistat tota consideratio naturalis philosophiae', '3.1.4', kids=[
            n('The minor: natural things as substances, or their works and affections', '3.1.4', 'Primo igitur praemittit minorem'),
            n('The conclusion: natural science as chiefly about bodies', '3.1.4', 'Secundo infert conclusionem'),
            n('The major: every natural substance a body or with a body', '3.1.5', 'Tertio ponit maiorem'),
        ]),
        n('What remains to be said after the heaven', '3.1.3', 'secundo ex hoc concludit quid post praemissa restat dicendum', '3.1.6', ibi='de primo quidem',
          kids=[
            n('What remains as to substances: the other two simple bodies', '3.1.6', 'Et primo quantum ad substantias'),
            n('What remains as to works and affections: generation and motion', '3.1.7', 'ostendit quid restet dicendum quantum ad opera et passiones',
              ibi='simul autem accidet'),
        ]),
    ]),
])

plato_natural = n("Refutation of Plato's opinion by natural arguments", '3.3.1', 'secundo rationibus naturalibus', '3.3.4',
                  ibi='quaecumque autem de naturalibus', kids=[
    n('Why natural arguments are needed besides mathematical ones', '3.3.4',
      'Et primo assignat rationem quare necesse sit huiusmodi rationes inducere'),
    n("Impossibilities that follow from Plato's opinion about natural bodies", '3.3.4', 'secundo exequitur propositum', '3.3.5', ibi='multa autem sunt', kids=[
        n('A general argument: affections of bodies as divisible', '3.3.5', 'Et primo ponit quandam rationem generalem'),
        n('Special arguments', '3.3.5', 'secundo explicat eam per partes', '3.3.6', ibi='si itaque impossibilium', kids=[
            n('First argument: heavy bodies from weightless points', '3.3.6', 'ponit speciales rationes ad improbandum positionem praedictam', kids=[
                n('The first argument stated', '3.3.6', 'primo proponit rationem'),
                n('Proof of what the first argument supposed', '3.3.6', 'secundo probat ea quae supposuerat', '3.3.7', ibi='sed et quod punctum', kids=[
                    n('The point as not heavy', '3.3.7', 'Et primo probat quod punctum non sit grave', kids=series('argument', [
                        ('3.3.7', 'Primum autem probat tribus rationibus', None),
                        ('3.3.8', 'Secundam rationem ponit', 'adhuc si grave'),
                        ('3.3.9', 'Tertiam rationem ponit', 'si autem omne grave'),
                    ])),
                    n('Nothing heavy composed of things not heavy', '3.3.7', 'secundo quod ex non gravibus non potest componi aliquid grave', '3.3.10',
                      ibi='sed adhuc neque ex non habentibus', kids=series('argument', [
                        ('3.3.10', 'ostendit quod nullum grave potest componi ex duobus vel pluribus', None),
                        ('3.3.11', 'Secundam rationem ponit', 'et si omnis gravitas'),
                    ])),
                ]),
            ]),
            n('Second argument: surfaces joined only by lines', '3.4.1', 'hic ponit secundam rationem'),
            n('Third argument: the heavier body as made of more surfaces', '3.4.4', 'ponit tertiam rationem', ibi='adhuc si quidem'),
            n('Fourth argument: all magnitude able to be taken away', '3.4.5', 'ponit quartam rationem', ibi='totaliter autem accidit'),
            n('Fifth argument: time likewise taken away', '3.4.6', 'ponit quintam rationem', ibi='adhuc autem'),
        ]),
    ]),
])

generation_whether = n('Whether there is generation, according to the ancients', '3.2.1',
                       'primo inquirit, secundum opiniones antiquorum philosophorum, an sit generatio', b=True, kids=[
    n("The ancients' opinions on generation", '3.2.1', 'primo enumerat opiniones antiquorum circa generationem', b=True, kids=[
        n('Diversity of the philosophers on generation', '3.2.1', 'primo ponit diversitatem philosophorum circa generationem'),
        n('Opinions of those who deny generation: Parmenides and Melissus', '3.2.1', 'secundo ponit opiniones negantium generationem', '3.2.2',
          ibi='hi quidem enim ipsorum'),
        n('Opinions of those who give generation to bodies', '3.2.1', 'tertio ponit opiniones attribuentium generationem corporibus', '3.2.4',
          ibi='alteri autem quidam', kids=series('opinion', [
            ('3.2.4', 'et ponit tres opiniones', None),
            ('3.2.5', 'Secundam opinionem ponit', 'deinde et aliorum'),
            ('3.2.6', 'Tertiam opinionem ponit', 'sunt autem quidam'),
        ])),
    ]),
    n("Inquiry into the truth of the opinions: Plato's bodies made of surfaces", '3.2.1', 'secundo inquirit de veritate earum', '3.3.1',
      ibi='de aliis quidem igitur alter sit sermo', b=True, kids=[
        n("Refutation of Plato's opinion that bodies are made of surfaces", '3.3.1', 'primo improbat hanc opinionem', kids=[
            n("Refutation of Plato's opinion by mathematical arguments", '3.3.1', 'primo improbat praedictam opinionem rationibus mathematicis', '3.3.2',
              kids=series('argument', [
                ('3.3.2', 'Circa primum ponit duas rationes', None),
                ('3.3.3', 'Secundam rationem ponit', 'deinde palam'),
            ])),
            plato_natural,
        ]),
        n("Refutation of the Pythagoreans' opinion, bodies made of numbers, by the same arguments", '3.3.1',
          'secundo ostendit eisdem rationibus improbari posse opinionem Pythagoricorum', '3.4.7', ibi='idem autem accidit'),
    ]),
])

motion_natural = n('Whether local motion is natural to natural bodies', '3.2.1', 'secundo inquirit an motus localis sit naturalis corporibus naturalibus',
                   '3.5.1', ibi='quod autem necessarium existere motum', b=True, kids=[
    n('Natural bodies as having natural motions, and heaviness and lightness', '3.5.1',
      'primo ostendit quod corpora naturalia habent motus naturales; secundo ostendit quomodo', b=True, kids=[
        n('Natural bodies as having natural motions', '3.5.1', 'primo ostendit quod corpora naturalia habent motus naturales; secundo ostendit quod habent',
          b=True, kids=[
            n('Proof that natural bodies have natural motions', '3.5.1', 'primo probat quod corpora naturalia habent motus naturales', kids=[
                n('Statement: natural motions of bodies remaining to be treated', '3.5.1', 'Primo proponit quod intendit'),
                n('Proof that natural bodies have natural motions', '3.5.2', 'probat propositum duabus rationibus', ibi='quoniam enim mota',
                  kids=series('argument', [
                    ('3.5.2', 'Quarum prima sumitur ex parte motus', None),
                    ('3.5.3', 'Secundam rationem ponit', 'adhuc autem'),
                ])),
            ]),
            n('Refutation of the opinions of philosophers who erred about natural motion', '3.5.1', 'secundo improbat quorundam philosophorum opiniones',
              '3.5.4', ibi='propter quod et Leucippo', b=True, kids=[
                n("Refutation of Democritus's opinion", '3.5.4', 'Et primo opinionem Democriti', kids=[
                    n("Insufficiency of Democritus's sayings", '3.5.4', 'Primo ex praemissis concludit insufficientiam dictorum Democriti'),
                    n("Democritus's excuse, and its exclusion", '3.5.5', 'ponit quandam excusationem', ibi='si enim aliud ab alio'),
                ]),
                n("Refutation of Plato's opinion of a disordered motion before the world", '3.5.4', 'secundo opinionem Platonis', '3.6.1',
                  ibi='idem autem hoc accidere', kids=[
                    n("Refutation of Plato's opinion by arguments", '3.6.1', 'Et primo per rationes', '3.6.2', kids=series('argument', [
                        ('3.6.2', 'Circa primum ponit quatuor rationes', None),
                        ('3.6.3', 'Secundam rationem ponit', 'adhuc autem'),
                        ('3.6.4', 'Tertiam rationem ponit', 'his autem qui infinita'),
                        ('3.6.5', 'Quartam rationem ponit', 'adhuc autem inordinate'),
                    ])),
                    n("Refutation of Plato's opinion from the sayings of other philosophers", '3.6.1', 'secundo per dicta aliorum philosophorum', '3.6.6',
                      ibi='videtur autem hoc ipsum'),
                ]),
            ]),
        ]),
        n('Natural bodies as having heaviness and lightness', '3.5.1', 'secundo ostendit quod habent gravitatem et levitatem', '3.7.1',
          ibi='quod autem quaedam habere', b=True, kids=[
            n('Statement: bodies moved straight as having heaviness and lightness', '3.7.1', 'Primo ergo proponit quod intendit'),
            n('Proof that bodies moved straight have heaviness and lightness', '3.7.2', 'inducit probationem ad propositum', ibi='moveri quidem enim'),
            n('Proof of the supposition: without heaviness and lightness no motion', '3.7.3', 'probat quod supposuerat', ibi='sit enim quod quidem in quo', kids=[
                n('No natural motion without heaviness and lightness', '3.7.3', 'Et primo ostendit quod non moverentur naturaliter'),
                n('No violent motion without heaviness and lightness', '3.7.3', 'secundo ostendit quod non moverentur per violentiam', '3.7.4',
                  ibi='adhuc autem si erit aliquod corpus'),
            ]),
        ]),
    ]),
    n('How violent motion is completed, as distinct from natural motion', '3.5.1',
      'secundo ostendit quomodo motus violenti corporum perficiantur diversimode a motibus naturalibus', '3.7.5', ibi='quoniam autem natura', b=True, kids=[
        n('Difference of natural and violent motion', '3.7.5', 'primo ostendit differentiam motus naturalis et violenti; secundo ostendit quomodo uterque',
          kids=[
            n('The difference of natural and violent motion itself', '3.7.5',
              'primo ostendit differentiam motus naturalis et violenti; secundo ostendit quomodo violenta'),
            n('Violence mixed with natural motion', '3.7.5', 'secundo ostendit quomodo violenta admiscentur etiam motui naturali', ibi='eum quidem'),
        ]),
        n('Air as serving both motions', '3.7.5', 'secundo ostendit quomodo uterque motus invenitur in aere', '3.7.6', ibi='ad ambo autem', kids=[
            n('Air as serving violent motion', '3.7.6', 'Et primo quomodo deservit motui violento'),
            n('Air as serving natural motion', '3.7.6', 'secundo quomodo deservit motui naturali', '3.7.7', ibi='et eum autem qui secundum naturam'),
        ]),
    ]),
])

which_why = n('Of what bodies there is generation, and why', '3.2.1', 'secundo quorum et propter quid sit', '3.8.1',
              ibi='quod autem neque omnium est generatio', b=True,
              unsure='Aquinas wrote to 3.8.9; of this part the questions whether the elements are finite or infinite, and whether one, '
                     'and how bodies are generated, are announced but not reached', kids=[
    n('Refutation completed: not every body generated', '3.8.1', 'primo resumit quoddam improbandum', kids=[
        n('What was shown above restated: generation neither of all nor of none', '3.8.1', 'primo proponit id quod supra probatum est', '3.8.2'),
        n('The proof completed: a separate void would follow', '3.8.1', 'secundo perficit probationem', '3.8.2', ibi='impossibile enim'),
        n('Exclusion of an objection', '3.8.1', 'tertio excludit quandam obviationem', '3.8.3', ibi='aliud quidem enim'),
    ]),
    n('How the generation and motion of bodies come about', '3.8.1', 'secundo prosequitur propositum', '3.8.5', ibi='reliquum autem dicere', kids=[
        n('Intention and order of proceeding', '3.8.5', 'primo dicit de quo est intentio, et quo ordine id sit agendum'),
        n('The intention pursued: the elements of bodies', '3.8.5', 'secundo exequitur propositum', '3.8.6', ibi='sit itaque elementum', kids=[
            n('Nature of an element: its definition', '3.8.6', 'Primo enim ostendit quae sit elementi natura', kids=[
                n('Parts of the definition of an element', '3.8.6', 'primo ponit partes definitionis elementi'),
                n('Proof of the definition from common usage', '3.8.6', 'secundo probat hanc elementi definitionem', ibi='tale enim'),
            ]),
            n('Which and what kind the elements of bodies are', '3.8.6', 'secundo quae et qualia sint corporum elementa', '3.8.7', ibi='si itaque quod dictum est',
              kids=[
                n('Some bodies as elements', '3.8.7', 'primo ostendit quod necesse est quaedam esse elementa corporum', kids=[
                    n('Elements concluded from the definition', '3.8.7', 'primo concludit ex praemissa definitione elementi'),
                    n('Anaxagoras and Empedocles on the elements', '3.8.7', 'secundo ostendit quomodo haec diversimode ponebant Anaxagoras et Empedocles',
                      '3.8.8', ibi='Anaxagoras autem', kids=[
                        n("Anaxagoras's and Empedocles's opinions on the elements", '3.8.8', 'Et primo ponit opinionem utriusque'),
                        n("Empedocles's opinion as preferable", '3.8.8', 'secundo ostendit quae earum sit praeferenda', '3.8.9', ibi='quoniam autem est omnis'),
                    ]),
                ]),
            ]),
        ]),
    ]),
])

heavylight = n('The other simple bodies: the heavy and the light', '1.2.1',
               'in tertia parte determinat de aliis simplicibus corporibus, scilicet de gravi et levi', '3.1.1', ibi='de primo quidem igitur caelo', b=True,
               kids=[
    prooem3,
    n('The bodies moved straight, pursued', '3.1.1', 'secundo prosequitur propositum', '3.2.1', ibi='prius quidem igitur philosophantes', b=True,
      unsure='its second part, the truth determined in Book IV ("de gravi autem et levi"), is announced in 3.2.1 but not reached', kids=[
        n("Inquiry into the philosophers' opinions on generation and motion", '3.2.1', 'Et primo inquirendo de opinionibus philosophorum circa praedicta',
          b=True, kids=[
            n('Whether there is generation and motion of natural bodies', '3.2.1', 'primo inquirit de generatione et motu corporum naturalium, an sit', b=True,
              kids=[generation_whether, motion_natural]),
            which_why,
        ]),
    ]),
])

treatise = n('The universe and its principal parts, the simple bodies', '1.1.1', 'secundo incipit prosequi suum propositum', '1.2.1', ibi='continuum quidem',
             b=True, kids=[universe, heavenly, heavylight])

tops = [pro, preface, treatise]
for top in tops:
    up(top)
out = flatten(tops, 'W', [])
(HERE / 'Cael.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print(len(out), 'nodes')
