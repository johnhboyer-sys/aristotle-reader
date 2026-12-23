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
