"""John's ruling 1 (rulings page, 2026-12-05: A, "listed one by one, like the arguments"): every series Aquinas counts is listed.
Book I left one out: n. 10, the things that make the definition hard, "reducuntur ad tria, quorum primum est circa substantiam animae;
secundum circa partes eius; tertium circa adiutorium". Their places come from ../whole.json (the first draft's parts, checked by Grok).
Headed by their number and what Aquinas says each is about; "difficulty" is kept for n. 9's two (prima, secunda difficultas).
Run after fix2.py: fix2 rebuilds the listed items from its own sources and would drop these."""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
EN = {'I.1.3.1.2.1': 'First, about the soul’s substance', 'I.1.3.1.2.2': 'Second, about its parts', 'I.1.3.1.2.3': 'Third, about the help from its accidents'}
W = {w['id']: w for w in json.load(open(f'{here}/../whole.json'))}
p = f'{here}/out-1.json'; O = json.load(open(p))
O = [o for o in O if o['id'] not in EN]  # idempotent
i = next(i for i, o in enumerate(O) if o['id'] == 'I.1.3.1.2')
assert not (i + 1 < len(O) and O[i + 1]['parent'] == 'I.1.3.1.2'), 'I.1.3.1.2 already has children'
new = []
for k, e in EN.items():
    w = W[k]; n = {x: w[x] for x in ('id', 'parent', 'la', 'said', 'first', 'ibi', 'from', 'greek', 'lectio')}
    n.update(book=1, en=e, broad=False, arg=True, depth=O[i]['depth'] + 1); new.append(n)
O[i + 1:i + 1] = new
open(p, 'w').write(json.dumps(O, ensure_ascii=False, indent=1) + '\n')
print(len(O), 'nodes; added', [n['first'] for n in new])
