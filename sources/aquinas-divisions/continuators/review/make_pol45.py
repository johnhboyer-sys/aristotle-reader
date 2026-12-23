"""Write review/Pol-4.json and review/Pol-5.json. Every part was read against the Latin first;
X holds the ones judged other than ok, as (verdict, new, key_la, k, why)."""
import json
from pathlib import Path
H = Path(__file__).resolve().parent
C, D = 'change', 'doubtful'
CO = '1.1.2.2.2.1.1.1.1.1.1.2.1'
X4 = {
 '1.1.2.1.1.1.2.1': (C, 'The doubt: whether equality means equal classes, delegates chosen from each, or rule by the majority',
   'utrum scilicet in distribuendis honoribus tantum oporteat distribuere vel dare mille pauperibus, quantum quingentis divitibus', '6.3.1',
   'The first way is not "by numbers": it gives a thousand poor as much as five hundred rich, class against class. "By groups" does not say that the second is a few chosen from each class.'),
 '1.1.2.1.1.1.2.2.1': (C, 'The just as what the majority judges, for democrats, or the richer, for oligarchs',
   'Populares enim dicunt illud esse iustum et aequale simpliciter quod videtur pluribus', '6.3.2',
   'Each view should be given to its holder; "the two opinions" leaves that to the parent.'),
 '1.1.2.1.1.2.2.2.2.1.a1.2': (C, 'Foreigners to be added only until the people outweigh the rich, nobles, and middle citizens',
   'expedit adiungere extraneos usquequo potentia multitudinis excedat', '6.5.4',
   '"The addition" has its noun only in the sibling, and "middle" should be "middle citizens".'),
 '1.1.2.1.1.2.2.2.2.2.2.2': (C, 'Public punishments to be avoided or kept few, as sources of dissension',
   'expedit ad salvationem reipublicae vindictas cavere, puta fustigationem et eiectionem a republica; vel ad minus valde paucas facere', '6.5.10',
   '"Public punishments as few" reads as a statement of fact; the lesson is that they be avoided or kept few, and why.'),
 '1.1.2.1.2.2.2.2.1.2': (C, 'Proof from sick bodies and ill-built ships that the worst polity needs most care',
   'Male autem ordinatae a modicis corrumpuntur; et ideo maiori indigent cautela', '6.6.5',
   'It does not say what is proved.'),
 '1.1.2.1.2.2.2.2.2.2.2.2': (C, 'Neglect of the elements preserving oligarchy by present oligarchs, who seek money rather than honor',
   'non enim quaerunt bonam famam magis, aut etiam honores, sed magis extorsiones pecuniarum calumniose', '6.6.13',
   '"These elements" points to the sibling; the reason for the neglect is the matter of the stretch.'),
 CO+'.1.1.2': (C, 'Proof that the office over the condemned is hard and necessary',
   'probat vel assignat rationem istorum. Et primo gravitatis ipsius', '6.7.10', '"The office" is named only in the parent; there are a dozen offices in this lecture.'),
 CO+'.1.1.2.1': (C, 'Proof that the office over the condemned is hard: the enmities it incurs',
   'principatus praedictus gravis est valde propter multas inimicitias multorum', '6.7.10', '"Its" has no noun in the heading, nor, clearly, in the parent.'),
 CO+'.1.1.2.2': (C, 'Proof that the office over the condemned is necessary: judgments are useless without execution',
   'nihil proficuum est recte secundum iustitiam sententiare de actionibus, et sententias rectas non deducere ad finem per executionem', '6.7.11', '"Its" has no noun in the heading.'),
 CO+'.1.2.1.2': (C, 'Reason for dividing the office over the condemned: less enmity to each holder',
   'dividetur inimicitia: quare minor erit ad singulos', '6.7.13', '"The division" and "each" have their nouns only in the parent.'),
 CO+'.2': (C, 'An accident of the office over the condemned: the difficulty of filling it',
   'viri boni fugiunt huiusmodi principatum, malos autem non est securum apponere in ipso', '6.7.15',
   '"This office" is a pointer, and the rest is word for word the first child; the parent should cover the remedies too.'),
 CO+'.2.1': (C, 'The good as avoiding the office over the condemned, the bad as unsafe in it',
   'viri boni fugiunt huiusmodi principatum, malos autem non est securum apponere in ipso', '6.7.15', '"The office" is not named.'),
 CO+'.2.2': (C, 'Remedies for the difficulty of filling the office over the condemned: several holders, by turns',
   'expediens est non esse tantum unum principantem in huiusmodi negotio, nec etiam continue eosdem principari', '6.7.16', 'It does not say what the remedies are for.'),
 '1.2.1.1.2.1.1.3': (D, None, None, None,
   'The part answers to no announced member: 7.1.3 gives two (the supposition, and its proof for goods of the soul), and this comes as a bare "Deinde cum dicit sed haec inquirit, hoc supposito". Under the rule that is a pointer inside the proof; but he divides it at once, and the lecture\'s main argument stands under it. The owner should decide. The heading is right.'),
 '1.2.1.2.1.3.1': (D, None, None, None,
   '"Pertinet primo ... Et secundo" numbers the things a polity supposes, in one sentence, and does not divide the text. If it counts at all it is a numbered series, to be listed (as the three aims at 7.11.13 are), not an ordinary part.'),
 '1.2.1.2.1.3.2': (D, None, None, None, 'As its sibling: the second of the things supposed, not a step of the text; list both or drop both.'),
 '1.2.1.2.2.1.1.1.1': (C, "Many ancients' opinion on the size of the city, and its refutation",
   'multi antiquorum opinati sunt civitatem illam felicem esse quae magna est', '7.3.5', '"Others" has no term to be other than; the holders are named, many of the ancients.'),
 '1.2.1.2.2.1.1.1.1.1': (C, "Many ancients' opinion: the city as great by the mere multitude of citizens",
   'Opinantur enim magnitudinem civitatis debere attendi simpliciter secundum multitudinem civium sine aliqua determinatione', '7.3.5', 'As the parent; and "simpliciter ... sine aliqua determinatione" is the point of the error.'),
 '1.2.1.2.2.1.1.1.2.1.1': (C, 'Determinate size as following from operation, principal parts, and government by laws',
   'secundum ordinem ad finem et operationem, quod accipiebatur in prima, et secundum partes principales', '7.3.9',
   '"The three arguments" stand under another parent; he names here what each contributes.'),
 '1.2.1.2.2.1.1.1.2.1.2.2': (C, 'A city of too few or too many citizens as not properly a city',
   'illa quae deficit a multitudine determinata, et illa quae excedit, proprie civitates non sunt', '7.3.11', '"By the likeness" points to the sibling, and a city cannot be "too few".'),
 '1.2.1.2.2.1.2.2.2.2': (C, 'Confirmation from the saying that guardians love those they know and are harsh to strangers',
   'Dicunt enim quod oportet custodes aliorum et principantes esse amativos notorum, ad ignotos autem sylvestres, et duros magis', '7.5.9', '"Others\' saying" does not give the saying, of which the children take up the two halves.'),
 '1.2.1.2.2.2.1.1.2.3.1.2': (C, "Proof from the city's self-sufficiency that food, arts, arms, and the rest are necessary",
   'Si vero aliquod praedictorum operum contingat deficere in aliqua multitudine', '7.6.6', '"These operations" are named only in the sibling.'),
}
LD = '3.2.2.2.2.2.2'
CH = LD+'.3.2.2.1.2'
MU = LD+'.3.2.2.2.3.2.2.2.2'
X5 = {
 '1.1.1.2.1.1.1': (C, "The ancient origins of the warriors' distinction and of the common meals",
   'quod oportet in civitate genus bellicorum et consiliariorum esse distinctum ab agricolis et artificibus et mercenariis', '7.7.9', '"The two institutions" are named only in the parent.'),
 '2.2.2': (C, 'Reason for not dwelling longer on buildings: easy to plan, hard to carry out',
   'facere ipsa magis difficile est propter raritatem eorum quae ad hoc sunt necessaria', '7.9.21', '"Such matters" is a pointer, and the reason itself is left out.'),
 '3.2.1.1.2.2.2.1': (C, "The virtuous man's good use of poverty and sickness, riches and health",
   'utetur studiosus istis pro paupertate et divitiis meliori modo, quo contingit ad ipsam', '7.10.6', '"Both kinds of goods" are told apart only in another branch.'),
 '3.2.2.1.1': (C, 'Natural disposition, custom in acting, and directing reason as making men virtuous',
   'Ista autem tria sunt naturalis dispositio ad virtutem, et illud quod est secundum rationem, et consuetudo in operatione, et etiam ratio dirigens', '7.10.13', '"Enumerated" reports what was done and does not name the three.'),
 '3.2.2.1.2': (C, 'How nature, custom, and reason each contribute to virtue',
   'primo quod natura faciat ad hoc', '7.10.14', '"The three" has its nouns only in the parent.'),
 '3.2.2.2.2.1.2.2.2': (C, 'Rule by turns and common education as fitting political rule, not rule over slaves',
   'In principatu autem politico expedit quod dictum est quantum ad principari et subiici, et quantum ad disciplinam', '7.10.24', '"The conclusion" is in the sibling, and the heading does not say in which rule it holds.'),
 LD+'.1.2.3.1.2.1': (C, 'Refutation from the facts: the Spartans neither rule others nor live well',
   'manifestum sit quod nunc pluribus non principantur, nec etiam sunt felices remanente eadem republica', '7.11.9', '"The opinion" is a pointer, and "the facts themselves" does not give the facts.'),
 LD+'.1.2.3.1.2.2': (C, 'Refutation from the kind of rule praised: civil rule over the free is better',
   'Tali enim principatu est alius principatus civilis liberorum excellentior et magis secundum virtutem', '7.11.11', '"The opinion" is a pointer, and "arguments about rule" is vague.'),
 LD+'.2.1.2.1': (C, 'Proof that virtues of occupation too are needed: occupation is for leisure',
   'ad vacationem contemplationis ordinantur omnes virtutes et quae ad vacationem et quae ad non vacationem sunt', '7.11.16', 'It does not say what is proved.'),
 CH+'.1.1.1.2': (C, 'The determinate age of marriage for men and for women',
   'intendit declarare, qua aetate expedit eam fieri ex termino generationis in utroque', '7.12.9', '"The determinate age" of what is said only in the sibling.'),
 CH+'.3.1.2.2': (C, 'A rule to avoid too many children, by limiting the time of generation',
   'ponit documentum ad hoc secundum intentionem suam, sumptum ex determinatione temporis deputati ad generationem', '7.12.23',
   '"Better" is not in the Latin, which says only that this rule is more after his own mind; and what the rule is for is missing.'),
 CH+'.3.1.2.2.2': (C, 'Union after the time limited for generation: for health, not for offspring',
   'non debent coniugati commisceri adinvicem manifeste propter generationem; sed si commisceantur, permittatur hoc gratia sanitatis', '7.12.24', '"That time" is a pointer, and what he allows is left out.'),
 CH+'.3.2.1.2.2': (C, 'Accustoming infants to cold by degrees, as the body grows stronger',
   'ut primo assuefiant ad toleranda magis temperata frigida, deinde excedentia magis et magis secundum quod magis fortificatur virtus', '7.12.29', '"They" has no noun; what is graded is the exposure to cold.'),
 CH+'.3.2.2.2.2.3': (C, 'A sign from Theodorus the actor that what is first known is loved more',
   'Theodorus tragoediarum actor non male in hoc censebat', '7.12.37',
   'The stretch refutes no opinion and names none, though 7.12.33 announces "reprobat opinionem contrariam"; he himself opens it "inquirit quoddam signum". The part stands, and the note on the mismatch should stay.'),
 LD+'.3.2.2.2.3.2.1.2': (C, 'How far, and for what end, the liberal disciplines should be learned',
   'multa differentia est ad quem finem aliquis addiscit aut exercetur in eis', '8.1.11', '"Cuius gratia" is explained as "ad quem finem": one\'s own virtue, a friend\'s, or gain. "For whose sake" narrows it to persons.'),
 LD+'.3.2.2.2.3.2.2.1': (C, 'Four disciplines customarily taught the young, useful and good in themselves',
   'sicut valde utiles ad operationes vitae humanae, et valde bonae secundum seipsas', '8.1.12', '"Enumerated" reports what was done; the names are already in the parent, so what is said of them should be the heading.'),
 MU+'.2.1.1.1': (C, 'Play and pastime as not reasons for teaching children music',
   'iuvenes non sunt erudiendi in musica causa ludi', '8.2.3', '"Each argued against" reports what was done.'),
 MU+'.2.1.1.2.2': (C, "Objection to learning music for later delight: grown men may enjoy others' playing",
   'non oportet ipsos futuros perfectos addiscere ipsam cum sunt pueri', '8.2.5', '"The opinion" is in the sibling.'),
 MU+'.2.2.1': (C, 'The questions: whether music is a discipline for virtue, for play, or for pastime',
   'utrum disciplinae, aut ludi, aut deductiones', '8.2.9', '"Resumed in brief" reports what was done; the questions should be named.'),
 MU+'.2.2.2.1.2.2': (C, 'The way to judge whether music contributes to morals: whether men become disposed by it',
   'manifestum erit, si quales quidam, hoc est dispositi ad mores, efficiantur per ipsam', '8.2.14', '"Decide it" has no noun.'),
 MU+'.2.2.2.2.2.2': (C, 'What befits each age in music, and the answer to its reproach',
   'exercitium in his quae secundum musicam non aequaliter competit, nec eodem modo secundum omnem aetatem', '8.2.32', '"The reproach" is not said to be of music.'),
 MU+'.2.2.2.2.2.2.2.1': (C, 'Grounds for removing the reproach of music: measure, melodies, rhythms, and instruments',
   'in istis enim est differentia quaedam ad propositum, et in ipsis est solutio increpationis propositae', '8.2.33', '"The solution" has its noun only in the parent.'),
 MU+'.2.2.2.2.2.2.2.2.2.2.1.1': (C, 'The questions: whether to use all harmonies and rhythms, and whether for education',
   'utrum omnibus harmoniis et rhythmis utendum sit in civitate', '8.3.1', '"All" has no noun.'),
}
for f, t, X in (('Pol-4', 'P4:', X4), ('Pol-5', 'P5:', X5)):
    rows, used = [], set()
    old = {}
    for n in json.load(open(H.parent / f'drafts/{f}/Pol.json', encoding='utf-8')):
        i = n['id'][len(t):]
        r = {'id': n['id'], 'verdict': 'ok'}
        if i in X:
            used.add(i)
            v, new, key, k, why = X[i]
            r['verdict'] = v
            if new:
                r.update(new=new, key_la=key, k=k)
            r['why'] = why
            print(n['en'], '\n    ->', new or v)
        rows.append(r)
    assert used == set(X), set(X) - used
    json.dump(rows, open(H / f'{f}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
