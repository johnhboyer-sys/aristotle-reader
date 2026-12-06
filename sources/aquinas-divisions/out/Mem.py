"""Draft division of Aquinas on the De memoria et reminiscentia (Mem), tractate 2. python3 -I out/Mem.py -> out/Mem.json"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARAS = json.load(open(HERE.parent / 'in/Mem.json', encoding='utf-8'))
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


# Aquinas's own opening (2.1.1-2.1.2): memory as the likeness of prudence in animals.
pro = n('Prooemium', '2.1.1',
        'Sicut philosophus dicit, in septimo de historiis animalium, natura ex inanimatis ad animata procedit paulatim', b=True)
pro['id'] = 'pr'

preface = n('Preface: memory and recollecting', '2.1.3',
            'Primo enim ponit prooemium, in quo manifestat suum propositum.', b=True, kids=[
    n('Memory and remembering: what it is, its cause, and its part of the soul', '2.1.3',
      'Primo quidem de memoria et memorari, quod est actus eius, circa quod tria se promittit dicturum.'),
    n('Recollecting, with a sign of its difference from remembering', '2.1.4', 'Secundo promittit se dicturum de reminisci.'),
])

what_memory = n('What remembering is', '2.1.6', 'Primo ostendit quid sit memorari.', b=True, kids=[
    n('The object of memory', '2.1.6', 'Primo inquirit quid sit obiectum memoriae.', kids=[
        n('The intention: what things are memorable', '2.1.6', 'Primo dicit de quo est intentio.'),
        n('Memory as of the past alone', '2.1.6', 'Secundo manifestat propositum', '2.1.7', ibi='neque enim futura', kids=[
            n('Memory as not of the future', '2.1.7', 'Et primo dicit quod memoria non est futurorum.'),
            n('Memory as not of the present', '2.1.7', 'Secundo, quod non est praesentium', '2.1.9', ibi='neque praesentis'),
            n('Memory as of the past', '2.1.7', 'Tertio quod est praeteritorum', '2.1.10', ibi='memoria autem facti est'),
        ]),
    ]),
    n('What memory is, concluded', '2.1.6', 'Secundo concludit quid sit memoria', '2.1.12', ibi='est quidem igitur memoria'),
])

part_of_soul = n('The part of the soul to which memory belongs', '2.1.6', 'Secundo cuius partis animae sit', '2.2.1',
                 ibi='quoniam autem de phantasia', b=True, kids=[
    n('A premise: no understanding without a phantasm', '2.2.1',
      'Primo praemittit quoddam, quod est necessarium ad propositi manifestationem.', kids=[
        n('The premise stated', '2.2.1', 'primo praemittit quod intendit'),
        n('The premise shown by the example of the geometer', '2.2.1', 'Secundario manifestat quod dixerat per exemplum', '2.2.2',
          ibi='accidit enim eadem passio'),
        n('What is left to another place: why man understands only with a phantasm', '2.2.1',
          'Tertio ostendit quid circa hoc sit alibi manifestandum', '2.2.4', ibi='propter quam igitur causam'),
    ]),
    n('Memory as belonging to the first sensitive part', '2.2.1', 'Secundo manifestat propositum', '2.2.8',
      ibi='magnitudinem autem et motum', kids=[
        n('Proof by reason', '2.2.8', 'Et primo per rationem.'),
        n('Proof by signs', '2.2.8', 'Secundo per signa', '2.2.13', ibi='unde et alteris', kids=[
            a('First sign', '2.2.13', 'Quorum primum sumitur ex parte animalium habentium memoriam'),
            a('Second sign', '2.2.15', 'Secundum signum ponit ibi, quoniam neque', ibi='quoniam neque'),
        ]),
        n('Conclusion: the part of the soul to which memory belongs', '2.2.8', 'Tertio concludit propositum', '2.2.16',
          ibi='cuius quidem igitur'),
    ]),
])

cause_memory = n('The cause of remembering', '2.1.6', 'Tertio propter quam causam fiat', '2.3.1',
                 ibi='dubitabit autem utique aliquis', b=True, kids=[
    n('The doubt: how the absent is remembered when only an affection is present', '2.3.1', 'Primo proponit dubitationem.', kids=[
        n('The doubt raised', '2.3.1', 'Primo movet dubitationem.'),
        n('A supposition of the doubt: an affection present in remembering', '2.3.1',
          'Secundo manifestat quoddam, quod dubitatio supponit', '2.3.2', ibi='manifestum enim quoniam oportet', kids=[
            n('The affection shown by its cause: a kind of picture left by sense', '2.3.2', 'Et primo manifestat hoc per causam.'),
            n('The affection shown by signs', '2.3.2', 'Secundo per signa', '2.3.4', ibi='unde et his quidem'),
        ]),
        n('Arguments on the doubt', '2.3.1', 'Tertio inducit rationes ad quaestionem', '2.3.9', ibi='sed si tale accidens', kids=[
            n('The question resumed', '2.3.9', 'resumit quaestionem'),
            n('Objection to one side: that the present affection is remembered', '2.3.10', 'obiicit ad unam partem',
              ibi='si quidem enim hoc'),
            n('Objections to the other side: that the absent thing is remembered', '2.3.11',
              'obiicit ad partem aliam tribus rationibus', ibi='si vero illud', kids=[
                a('First argument', '2.3.11', 'Quarum primam ponit dicens'),
                a('Second argument', '2.3.12', 'Secundam rationem ponit, ibi, et si est simile', ibi='et si est simile'),
                a('Third argument', '2.3.13', 'Tertiam rationem ponit, ibi, quomodo igitur', ibi='quomodo igitur'),
            ]),
        ]),
    ]),
    n('Solution to the doubt on remembering the absent', '2.3.1', 'Secundo solvit', '2.3.14', ibi='aut est ut contingit', kids=[
        n('How remembering comes about', '2.3.14', 'Et primo ostendit per quam causam contingat memorari.', kids=[
            n('The doubt solved: the phantasm regarded as an image', '2.3.14', 'Primo solvit dubitationem.'),
            n('The solution shown by signs', '2.3.14', 'Secundo manifestat solutionem per signum', '2.3.18',
              ibi='et ob hoc aliquando', kids=[
                a('First way', '2.3.19', 'Aliquando enim quamvis in nobis sint motus phantasmatum'),
                a('Second way', '2.3.20', 'Secundo vero contingit aliquando'),
                a('Third way', '2.3.21', 'Tertio autem modo aliquando accidit contrarium primi modi'),
            ]),
        ]),
        n('What preserves memory: meditation', '2.3.14',
          'Secundo ostendit quae sit causa quod aliquid bene in memoria conservetur', '2.3.22', ibi='meditationes autem'),
        n('Summary on memory and remembering', '2.3.14', 'Tertio epilogat', '2.3.23', ibi='quod quidem igitur'),
    ]),
])

what_recollection = n('What recollection is, by comparison with other apprehensions', '2.4.2',
                      'Primo ostendit quid sit reminiscentia, per comparationem ad alias apprehensiones.', b=True, kids=[
    n('What recollection is not', '2.4.2', 'Primo ostendit quid non sit reminiscentia.', kids=[
        n('Recollection as neither the resuming of memory nor a first acquiring, stated', '2.4.2', 'Primo proponit quod intendit.'),
        n('Proof that recollection is neither', '2.4.2', 'Secundo manifestat propositum', '2.4.3', ibi='cum enim primum addiscat', kids=[
            n('Difference of resuming memory and first acquiring', '2.4.3',
              'Primo ostendit differentiam duorum quae proposuerat, scilicet resumptionis memoriae et acceptionis.', kids=[
                n('First acquiring as not remembering', '2.4.3',
                  'Primo ostendit quod acceptio non est memoria, quia ille qui accipit non memoratur.'),
                n('Remembering as not first acquiring', '2.4.3', 'Secundo ostendit, quod nec e converso memorari est acceptio',
                  '2.4.4', ibi='neque ex principio', kids=[
                    n('Remembering as not the acquiring of knowledge', '2.4.4',
                      'Primo ostendit quod memorari non consistit in hoc quod est accipere notitiam.'),
                    n('Remembering as not in the first instant of having acquired', '2.4.4',
                      'Secundo ostendit quod non consistit in hoc quod est primo acceptum esse', '2.4.5', ibi='adhuc autem'),
                ]),
            ]),
            n('Recollection as neither the resuming of memory nor first acquiring', '2.4.3',
              'Secundo ostendit quod reminiscentia non sit memoriae resumptio, neque etiam acceptio', '2.4.6',
              ibi='amplius manifestum'),
        ]),
    ]),
    n('What recollection is', '2.4.2', 'Secundo quid sit', '2.4.7', ibi='sed cum resumat', kids=[
        n('Recollection as the resuming of a first acquiring', '2.4.7',
          'Et primo dicit, quod reminiscentia est resumptio primae acceptionis.'),
        n('Not every such resuming as recollection', '2.4.7',
          'Secundo ostendit quod non quaelibet talis resumptio est reminiscentia', '2.4.9', ibi='neque itaque'),
    ]),
])

as_to_things = n('Manner of recollecting as to the things recollected', '2.5.1',
                 'Primo ostendit modum reminiscendi quantum ad res quarum reminiscimur.', b=True, kids=[
    n('Cause of recollecting: the order of motions', '2.5.1', 'Primo proponit causam reminiscendi.'),
    n('How one proceeds in recollecting', '2.5.1', 'Secundo ostendit modum, quo proceditur in reminiscendo', '2.5.4',
      ibi='cum igitur reminiscimur', kids=[
        n('The manner of proceeding in recollecting', '2.5.4', 'Primo manifestat modum procedendi in reminiscendo.', kids=[
            n('The manner of proceeding shown', '2.5.4', 'Primo manifestat modum, quo proceditur in reminiscendo.', kids=[
                n('The manner proposed: from one motion to the one that follows', '2.5.4', 'Primo proponit modum reminiscendi.'),
                n('Solution to a doubt: why things long past are remembered and recent ones not', '2.5.4',
                  'Secundo ex hoc solvit quamdam dubitationem', '2.5.9', ibi='nihil autem oportet'),
                n('Signs of the manner of proceeding', '2.5.4', 'Tertio manifestat propositum per signa', '2.5.11',
                  ibi='unde citissime', kids=[
                    a('First sign', '2.5.11', 'Quorum primum ponit dicens'),
                    a('Second sign', '2.5.12', 'Secundum signum ponit ibi, et sunt', ibi='et sunt'),
                ]),
            ]),
            n('Recollecting compared with learning and finding again', '2.5.4',
              'Secundo ex hoc ostendit qualiter differt reminisci et addiscere, quod supra indeterminatum dimiserat', '2.6.1',
              ibi='et in hoc reminisci', kids=[
                n('Difference of recollecting from learning again', '2.6.1',
                  'Primo ostendit quomodo differt reminisci et iterum addiscere.'),
                n('Difference of recollecting from finding again', '2.6.1', 'Secundo quomodo differt reminisci et iterum invenisse',
                  '2.6.3', ibi='multotiens autem'),
            ]),
        ]),
        n('The starting point of recollecting', '2.5.4', 'Secundo ostendit unde oporteat reminiscentem procedere', '2.6.5',
          ibi='oportet autem acceptum esse principium', kids=[
            n('Need to begin from a principle, and from what principle', '2.6.5', 'Primo ostendit propositum.', kids=[
                n('Need to begin from a principle', '2.6.5', 'Primo ostendit quod oportet reminiscentem incipere a principio.', kids=[
                    n('Need to begin from a principle, stated', '2.6.5', 'Primo proponit quod intendit.'),
                    n('Need to begin from a principle, shown by a sign', '2.6.6', 'manifestat quod dixit per signum',
                      ibi='propter quod'),
                    n('Need to begin from a principle, shown by its cause', '2.6.7', 'manifestat propositum per causam',
                      ibi='causa autem'),
                ]),
                n('What principle to take', '2.6.5', 'Secundo a quali principio', '2.6.8', ibi='videtur autem'),
            ]),
            n('Cause of failure in recollecting', '2.6.5',
              'Secundo assignat causam defectus, quem quandoque patimur in reminiscendo', '2.6.10',
              ibi='eius autem quod ab eodem', kids=[
                n('Cause of sometimes failing to recollect from the same principle', '2.6.10',
                  'Et primo quantum ad hoc, quod omnino reminiscimur.'),
                n('Cause of recollecting wrongly', '2.6.10', 'Secundo quantum ad hoc quod corrupte reminiscimur', '2.6.12',
                  ibi='quoniam autem'),
            ]),
        ]),
    ]),
])

as_to_time = n('Manner of recollecting as to time', '2.5.1', 'Secundo quantum ad tempus', '2.7.1',
               ibi='maxime autem oportet cognoscere', b=True, kids=[
    n('Knowing time as most needed in recollecting', '2.7.1', 'Primo proponit quod intendit.'),
    n('Knowledge of time in recollecting shown', '2.7.1', 'Secundo manifestat propositum', '2.7.2', ibi='est autem aliquid', kids=[
        n('How the soul knows the measure of time', '2.7.2', 'Et primo ostendit quomodo anima cognoscat mensuram temporis.', kids=[
            n('Something in the soul judging greater and lesser time', '2.7.2', 'Primo manifestat propositum.'),
            n('The question how the soul tells greater from lesser magnitudes', '2.7.2', 'Secundo movet quamdam quaestionem',
              '2.7.4', ibi='quomodo enim differt', kids=[
                n('Statement of the question on greater and lesser magnitudes', '2.7.4', 'Primo proponit quaestionem.'),
                n('Solution to the question on greater and lesser magnitudes', '2.7.4', 'Secundo solvit', '2.7.5', ibi='aut quia'),
                n('The solution illustrated by letters', '2.7.4', 'Tertio solutionem exemplificat in literis', '2.7.6',
                  ibi='sicut igitur'),
            ]),
        ]),
        n('Knowledge of time as needed in recollecting', '2.7.2',
          'Secundo manifestat principale propositum, scilicet quod cognoscere tempus necessarium est reminiscenti', '2.7.11',
          ibi='cum igitur rei', kids=[
            n('Need of knowing time in recollecting', '2.7.11', 'Et primo ostendit quod reminiscentem oportet cognoscere tempus.'),
            n('Two ways of knowing time: with and without its measure', '2.7.11',
              'Secundo manifestat duplicem modum cognoscendi tempus', '2.7.12', ibi='qui vero est temporis'),
        ]),
    ]),
])

manner = n('The manner of recollecting', '2.4.2', 'Secundo determinat modum reminiscendi', '2.5.1',
           ibi='contingunt autem reminiscentiae', b=True, kids=[
    n('The manner of recollecting shown', '2.5.1', 'Et primo manifestat modum reminiscendi.', b=True,
      kids=[as_to_things, as_to_time]),
    n('Difference of memory and recollection', '2.5.1', 'Secundo ostendit differentiam inter memoriam et reminiscentiam', '2.8.1',
      ibi='quod quidem igitur non idem sunt', b=True, kids=[
        a('First difference', '2.8.1', 'quarum prima est ex aptitudine ad utrumque'),
        a('Second difference', '2.8.1', 'Secunda autem differentia est ex parte temporis'),
        a('Third difference', '2.8.1', 'Tertia differentia est ex parte subiecti'),
    ]),
])

bodily = n('Recollection as a bodily affection', '2.4.2', 'Tertio ostendit qualis passio sit reminiscentia', '2.8.3',
           ibi='quod autem corporea quaedam passio', b=True, kids=[
    n('Proof from what befalls those recollecting', '2.8.4', 'Et primo quidem per quoddam quod accidit reminiscentibus.', kids=[
        n('The accident: distress in those who cannot recollect', '2.8.4', 'Primo inducit accidens praedictum.'),
        n('Cause of the distress', '2.8.4', 'Secundo assignat causam praedicti accidentis', '2.8.5', ibi='causa autem eius', kids=[
            n('The cause: a motion in a bodily organ, not at will', '2.8.5', 'Et primo ponit causam.'),
            n('Those in whom the cause holds most', '2.8.5', 'Secundo ostendit in quibus maxime locum habet', '2.8.6',
              ibi='maxime autem turbantur'),
        ]),
        n('The cause shown by likenesses', '2.8.4', 'Tertio manifestat per simile', '2.8.7', ibi='unde et irae et timores', kids=[
            a('First likeness', '2.8.7', 'Quorum primum est de passionibus animae'),
            a('Second likeness', '2.8.8', 'Secundum simile ponit ibi, et comparatur', ibi='et comparatur'),
        ]),
    ]),
    n('Proof from bodily dispositions that impede recollection', '2.8.4',
      'Secundo per eos qui habent impedimentum reminiscentiae', '2.8.9', ibi='sunt autem et superiora', kids=[
        a('First disposition', '2.8.9', 'Quarum primam ponit dicens'),
        a('Second disposition', '2.8.10', 'Secunda dispositio impediens est'),
    ]),
])

treatise = n('The treatise: remembering and recollecting', '2.1.3', 'Secundo accedit ad tractandum ea de quibus intendit', '2.1.6',
             ibi='primum quidem igitur', b=True, kids=[
    n('Remembering', '2.1.6', 'Et primo determinat de memorari.', b=True, kids=[what_memory, part_of_soul, cause_memory]),
    n('Recollecting', '2.1.6', 'Secundo de reminisci', '2.4.1', ibi='de reminisci autem reliquum est dicere', b=True, kids=[
        n('The intention on recollecting', '2.4.1', 'Et primo dicit de quo est intentio.'),
        n('Recollection: what it is, its manner, and what affection it is', '2.4.1', 'Secundo prosequitur propositum', '2.4.2',
          ibi='non enim est memoria', b=True, kids=[what_recollection, manner, bodily]),
    ]),
])

for top in [pro, preface, treatise]:
    up(top)
out = flatten([pro, preface, treatise], 'W', [])
(HERE / 'Mem.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print(len(out), 'nodes')
