#!/usr/bin/env python3
"""final/questions.json from the five settled shares, with the changes made after the shares were read through (listed here, each with its ground)."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)) + '/..'; L = lambda p: json.load(open(p, encoding='utf-8'))
IX = {r['id']: i for i, r in enumerate(L(H + '/base.json'))}
Q = [q for n in range(1, 6) for q in L(f'{H}/final/share-{n}.json')]; BY = {q['id']: q for q in Q}
assert len(BY) == len(Q), 'an id is used twice'
for q in Q: q.setdefault('see', []); q.setdefault('scholars', [])
# 1. "It is not plain what the one thing is" (422b32) is a puzzle he states and leaves; it was folded into the question whether touch is one sense.
t = BY['touch-one-or-many']; r = next(r for r in t['raised'] if r['from'] == '422b32'); t['raised'].remove(r)
t['short'] = 'Not fully settled. Having many pairs of contraries does not prove touch several. At the tongue, touch and taste turn out to be two.'
t['undecided'] = 'Whether touch apart from taste is one sense.'
Q.append({'id': 'what-touch-is-of', 'q': 'What one thing do all the objects of touch share, as all the objects of hearing are sound?', 'main': False, 'theme': 'The five senses',
  'short': 'He gives no answer: he says it is not plain what this one thing is. Later he calls the objects of touch the differences of body as body, but does not say that this is the one thing he was looking for.',
  'raised': [dict(r, how='puzzle')], 'views': [], 'answers': [{'from': '423b26', 'to': '423b29', 'line': '423b27', 'gr': 'αἱ διαφοραὶ τοῦ σώματος ᾗ σῶμα', 'en': 'the differences of body as body', 'en_ours': True, 'says': 'What can be touched are the differences of body as body: hot and cold, dry and moist. He does not connect this with the puzzle.', 'part': 'leans'}],
  'status': 'left open', 'undecided': 'What the one thing is, or whether there is one.', 'open_words': 'He says that it is “not plain” (οὐκ ἔστιν ἔνδηλον), not that there is none.', 'sure': 'high', 'a': 111, 'b': 112, 'differed': '', 'see': ['touch-one-or-many'], 'scholars': []})
# 2. 429b5-9: found by the comparison with Aquinas's division (n. 700); neither reader had it. A part only.
h = BY['how-thinking-comes-about']; h['answers'].insert(1, {'from': '429b5', 'to': '429b9', 'line': '429b9', 'gr': 'καὶ αὐτὸς δι’ αὑτοῦ τότε δύναται νοεῖν', 'en': 'and it can then think through itself', 'en_ours': True, 'says': 'Once mind has learned, it is still potential in a way, but not as before learning; it can now think through itself.', 'part': 'part'})
# 2b. The last check (check-final/faults.json), each fault read against the Greek and accepted.
def A(i, **k): BY[i]['answers'].append(k); BY[i]['answers'].sort(key=lambda r: (r['part'] == 'leans', IX[r['from']]))
def says(i, frm, **k): next(r for r in BY[i]['answers'] if r['from'] == frm).update(k)
BY['why-powers-in-order'].update(short='He gives causes for some steps: whatever grows and decays must feed; no animal could survive without touch; without perceiving no one could learn or understand. Why reasoning needs every one of the lower powers he does not say.',
  undecided='Why reasoning is never found without all the other powers, movement from place to place among them; nor does he say that these passages answer this question.')
A('why-powers-in-order', **{'from': '432a3', 'to': '432a8', 'line': '432a7', 'gr': 'μὴ αἰσθανόμενος μηθὲν οὐθὲν ἂν μάθοι οὐδὲ ξυνείη', 'en': 'one who perceived nothing would learn and understand nothing', 'en_ours': True, 'says': 'The things thought are in the forms of things perceived, so without perceiving no one could learn or understand anything.', 'part': 'part'})
A('why-powers-in-order', **{'from': '434a32', 'to': '434b8', 'line': '434b3', 'gr': 'οὐχ οἷόν τε δὲ σῶμα ἔχειν μὲν ψυχὴν καὶ νοῦν κριτικόν', 'en': 'nor can a body have soul and a mind that judges', 'en_ours': True, 'says': 'A body that moves about cannot have soul and a mind that judges without perceiving.', 'part': 'part'})
BY['why-powers-in-order']['see'].append('moving-body-without-perception'); BY['moving-body-without-perception']['see'].append('why-powers-in-order')
BY['circling-mind-thinks'].update(short='He names no way and no object. Thinking by points or by stretches fails, and all our thinking has limits. Later he says it is clear from this that the soul cannot go round in a circle (408a29-30).', undecided='How a thing with parts could think what has none, or the reverse, is asked and left.')
A('circling-mind-thinks', **{'from': '408a29', 'to': '408a30', 'line': '408a30', 'gr': 'οὔτε κύκλῳ περιφέρεσθαι, δῆλον ἐκ τῶν εἰρημένων', 'en': 'nor be carried round in a circle, is clear from what has been said', 'en_ours': True, 'says': 'It is clear from what has been said that the soul cannot be carried round in a circle. This denies the view; it does not say how such a mind would think.', 'part': 'leans'})
BY['feeding-without-perceiving']['short'] = 'All that lives must grow and decay, and so must feed, but not all need perceive. No animal survives without touch; the other senses are for living well, though animals that move about need them to survive.'
says('feeding-without-perceiving', '434b24', says='The other senses are for living well and belong only to certain kinds of animal; those that move about must have them, to perceive from a distance.')
GEN = {'from': '416b23', 'to': '416b25', 'line': '416b25', 'gr': 'εἴη ἂν ἡ πρώτη ψυχὴ γεννητικὴ οἷον αὐτό', 'en': 'the first soul would be what generates another like itself', 'en_ours': True, 'says': 'Things are rightly named from their end, and the end here is to generate another like oneself; so the first soul would be what generates its like.', 'part': 'part'}
A('what-each-power-is', **GEN); A('soul-of-each-kind', **GEN)
BY['what-each-power-is']['short'] = 'The power that feeds keeps its possessor in being and generates another like it. What perceives is potentially such as its object is actually. The power to think has no nature but this, that it is able.'
BY['soul-of-each-kind']['short'] = 'For plants he says: the feeding power, which keeps in being what has it and generates its like. For beasts and human beings he says which powers they have, but never what their soul is as a whole.'
BY['which-changes-in-emotions'].update(q='Of anger, thinking and the like, which come about by something changing place, which by alteration, and how?', undecided='Which come about in which way, and how. That the heart moves in anger or fear is given only as an example.')
BY['what-perishes-when-soul-leaves']['q'] = 'If the soul is not the ratio of the body’s mixture, what is it that perishes when the soul leaves?'
BY['what-is-thinkable']['short'] = 'He says where it is found, in the perceptible forms, and how it stands to mind, but he does not define it. Whether mind can think anything that exists separately he leaves for later.'
t['short'] = 'Not fully settled. That touch has many pairs of contraries need not make it several, since other senses have several too; but what one thing its objects share is not plain. At the tongue, touch and taste are two.'
t['undecided'] = 'Whether touch apart from taste is one sense, and what one thing all its objects share.'
says('touch-one-or-many', '422b27', says='There is a sort of answer to the puzzle: the other senses have several pairs too. But what one thing underlies the objects of touch, as sound does for hearing, is not plain.')
says('how-many-parts-of-soul', '432a24', to='432b4')
says('soul-apart-from-body', '413a3', says='It is plain enough that the soul, or certain parts of it if it has parts, is not separable from the body.')
# 3. Links between questions that bear on each other.
SEE = L(H + '/final/see.json')
for a, bs in SEE.items():
    for b in bs:
        for x, y in ((a, b), (b, a)):
            q = next((q for q in Q if q['id'] == x), None)
            if q is None or not any(z['id'] == y for z in Q): sys.exit(f'see: no {x} or {y}')
            if y not in q['see']: q['see'].append(y)
# 4. Where interpreters are known to disagree: only from pages that were opened, 23 Dec 2026.
for s in L(H + '/final/scholars.json'):
    for i in s['for']: next(q for q in Q if q['id'] == i)['scholars'].append({k: s[k] for k in ('text', 'url', 'source')})
Q.sort(key=lambda q: (IX[q['raised'][0]['from']], IX[q['raised'][0]['line']]))
for q in Q:
    for f in ('views',):
        for v in q[f]:
            if not v.get('reply'): v['reply'] = ''
json.dump(Q, open(H + '/final/questions.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(len(Q), 'questions')
