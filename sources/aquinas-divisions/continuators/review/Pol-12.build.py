"""Writes Pol-1.json and Pol-2.json from the verdicts reached in reading (lecture by lecture; # = place of the part within its lecture, by paragraph).
Every part is named: OK lists those judged right, V the others. A part named in neither, or in both, stops the script."""
import json
from pathlib import Path
H = Path(__file__).resolve().parent
OK = {'Pol-1': {
 '3.7': '1-14 16 18-23 25-29', '3.8': '1-4 6-14 16-26', '3.9': '1-26', '3.10': '1-13',
 '3.11': '1-2 4-7 9 11-19 21', '3.12': '1-7 9-22', '3.13': '1-29', '3.14': '1-13 15-33', '3.15': '2-25', '3.16': '1-11 13-16'},
 'Pol-2': {
 '4.1': '1-25', '4.2': '1-26 28 30', '4.3': '1-19 22-27', '4.4': '1-25 28-32', '4.5': '2 5-14', '4.6': '1-7', '4.7': '1-19',
 '4.8': '1-10', '4.9': '1-9', '4.10': '2-35', '4.11': '2-37', '4.12': '2-34', '4.13': '1-17 19-31', '4.14': '1-21', '4.15': '1-7 9-23'}}
C, D = 'change', 'doubtful'
V = {'Pol-1': {
 ('3.7', 15): (C, 'Exchange and common defense as not the end of the city', '3.7.6', 'quod nec gratia commutationis, aut compugnationis', 'American spelling: defense'),
 ('3.7', 17): (C, 'The city as not instituted for common defense, exchange, or contracts', '3.7.7', 'civitas non est instituta gratia compugnationis ad inimicos', 'American spelling: defense'),
 ('3.7', 24): (C, 'Neighborhood, intermarriage, exchange, and defense as not making one city', '3.7.11', 'adhuc non esset una civitas', 'American spelling: neighborhood, defense'),
 ('3.8', 5): (C, 'Objections to rule by the multitude, the few, or one virtuous man', '3.8.2', 'arguit contra ista singula, et ad minus contra plura',
   '"Each claimant" says too much: he argues "at least against several", and 3.8.10 says that the one worst man is not argued against'),
 ('3.8', 15): (C, 'Objection to one virtuous man: the others left without honor', '3.8.7', 'plures erunt inhonorati honore principatus', 'American spelling: honor'),
 ('3.11', 3): (C, 'Wealth, noble birth, freedom, and virtue as necessary to the city', '3.11.1', 'divitiae, nobilitas et libertas', 'One word for libertas: "freedom" in Aquinas\'s outline and in Book IV'),
 ('3.11', 8): (C, 'The claims to rule by wealth, freedom, virtue, and multitude', '3.11.3', 'secundum dignitatem libertatis', 'One word for libertas: "freedom"'),
 ('3.11', 10): (C, 'The claim to rule by freedom and noble birth', '3.11.4', 'secundum dignitatem libertatis et ingenuitatis debeat distribui', 'One word for libertas: "freedom"'),
 ('3.11', 20): (C, 'Solution to the doubt about the good by which rule is distributed', '3.11.11', 'nullum istorum per se determinate sit illud, secundum cuius dignitatem debet distribui principatus',
   '"The doubt by which good rule is distributed" is read as if the doubt distributed good rule'),
 ('3.12', 8): (C, 'Exclusion of the man of surpassing virtue: arguments, objection, and correction', '3.12.4', 'Et primo arguit quod iste vel isti non sint pars civitatis. Secundo respondet ad obiectionem',
   'The heading says the same as its first child; its three members are the arguments, a reply to an objection, and a correction'),
 ('3.14', 14): (C, 'The ruler as lord only where law fails: the doubt between one and many', '3.14.5', 'oportet quod dominetur in illis quae non possunt per legem terminari',
   'The heading repeats its parent and leaves out what the stretch says first, the limit of the ruler\'s lordship'),
 ('3.15', 1): (D, None, None, None, 'The place is right (3.15.1 announces this inquiry in the same words), but not the lemma: "quoniam autem tres" opens 3.16.7. The two lemmas of 3.14.1 have changed places; this part should have "de rege". Text places must not be taken from the printed lemma'),
 ('3.16', 12): (D, None, None, None, 'The place is right, but not the lemma: 3.16.7 opens with "quoniam autem", printed at 3.14.1 for the inquiry of 3.15; "de rege" belongs there'),
}, 'Pol-2': {
 ('4.2', 27): (C, 'Freedom and wealth as distinguishing democracy and oligarchy per se, number per accidens', '4.2.11', 'per se determinantur libertate et divitiis, et per accidens multitudine et paucitate', 'A pronoun without its noun ("them")'),
 ('4.2', 29): (C, 'Proof that number does not distinguish democracy and oligarchy per se', '4.2.12', 'multitudine et paucitate per se non distinguuntur nec determinantur', 'A pronoun without its noun ("them")'),
 ('4.3', 20): (C, 'The judicial part', '4.3.8', 'iudicativum sit pars civitatis', 'One word for iudicativum: "the judicial part" at 4.12 and 4.15'),
 ('4.3', 21): (C, 'The deliberative part', '4.3.9', 'consiliativum sit pars civitatis', 'One word for consiliativum: "the deliberative part" at 4.12'),
 ('4.4', 26): (C, 'Proof that rule by decree is not properly a polity', '4.4.13', 'Et primo declarat, quod non est proprie politia', 'A pronoun without its noun ("it")'),
 ('4.4', 27): (C, 'Proof that rule by decree is not properly a democracy', '4.4.14', 'talis popularis non est proprie popularis', 'A pronoun without its noun ("it")'),
 ('4.5', 1): (D, None, None, None, 'No member announced it: 4.4.4 gives only the kinds and the reasons for them. He does say here that an incidental point is put in, and divides it, so it may stand; else it would go under the reasons (1.2.1.1.2.2.2.1.3), whose lemma "non oportet autem" seems to open it. I would keep it as drafted'),
 ('4.5', 3): (C, "Cause of living by one polity under another's laws: gradual change of polity", '4.5.2', 'cum transmutatur de una republica in aliam, aliquid retinet de prima', '"This mixture" points to nothing in the list, and "mixture" is the word for the composition of polity in 4.7-4.8'),
 ('4.5', 4): (D, None, None, None, 'By the announced lemma, "non oportet autem", it would begin at 4.5.1, with the incidental point inside it; by his words on arrival it begins at 4.5.3 ("quod autem"). I would keep 4.5.3 and not use the lemma for the text place'),
 ('4.8', 11): (C, 'What must be observed in a well-mixed polity: both extremes, neither, and self-preservation', '4.8.7', 'oportet quod utrumque extremorum esse videatur et neutrum', 'The heading does not say what must be observed'),
 ('4.10', 1): (D, None, None, None, 'No division announces it as a member: 4.2.1 divides its first part into two only. It hangs by the order given at 4.1.13. And the lemma of 4.2.1 for the second main part, "quae autem sit", seems to be the opening of this lecture, so by the lemma it would stand under 1.2.2; by the matter ("partibus principalibus") it cannot. I would keep it here'),
 ('4.11', 1): (D, None, None, None, 'As with 1.2.1.3: no division announces it, and it hangs only by the order given at 4.1.13'),
 ('4.12', 1): (D, None, None, None, 'By the lemma announced at 4.2.1, "quae autem sit", it would begin at 4.10.1; by the matter ("quibusdam partibus principalibus", said again at 4.12.1) it begins here. I would keep 4.12.1 and not use the lemma for the text place'),
 ('4.13', 18): (C, "Reply to objections: small cities' offices as the same in kind, and not impeding one another", '4.13.7', 'Ista duo removet', 'He removes two objections; the heading gives only the second'),
 ('4.15', 8): (C, 'Eight kinds of judgment, from the correction of lawbreakers to small exchanges', '4.15.2', 'species iudiciorum in universali octo sunt. Una est correctiva secundum quam transgredientes legem puniuntur', 'The heading repeats its parent'),
}}
MISSING = {'Pol-2': {('4.15', 18): [
 ('Judgment of disputes of strangers with one another', 'Quaedam quae est iudicativa controversiae quae est inter peregrinos adinvicem'),
 ('Judgment of disputes between strangers and citizens', 'Alia est iudicativa de disceptatione quae est inter peregrinos extraneos et cives')]}}


def nums(s):
    for w in s.split():
        a, _, b = w.partition('-')
        yield from range(int(a), int(b or a) + 1)


for f in OK:
    parts = json.load(open(H.parent / f'drafts/{f}/Pol.json', encoding='utf-8'))
    paras = [p['k'] for p in json.load(open(H.parent / 'in/Pol.json', encoding='utf-8'))]
    at, count = {}, {}
    for n in sorted(parts, key=lambda n: paras.index(n['first'])):
        count[n['lectio']] = count.get(n['lectio'], 0) + 1
        at[n['id']] = (n['lectio'], count[n['lectio']])
    ok = {(L, i) for L, s in OK[f].items() for i in nums(s)}
    assert not ok & set(V[f]), ok & set(V[f])
    assert ok | set(V[f]) == set(at.values()), (ok | set(V[f])) ^ set(at.values())
    out = []
    for n in parts:
        p = at[n['id']]
        if p in ok:
            out.append({'id': n['id'], 'verdict': 'ok'})
        else:
            v, new, k, la, why = V[f][p]
            r = {'id': n['id'], 'verdict': v, 'new': new, 'key_la': la, 'k': k, 'why': why}
            out.append({a: b for a, b in r.items() if b})
            print(n['id'], '|', n['en'], '->', new or v)
        for en, la in MISSING.get(f, {}).get(p, []):
            out.append({'verdict': 'missing', 'k': n['first'], 'la': la, 'en': en, 'parent': n['id'],
                        'why': 'He counts two ("ista est duplex") and gives both, as he does the kinds of judgment on homicide, which have their parts'})
    json.dump(out, open(H / f'{f}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
