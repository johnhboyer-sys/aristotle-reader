"""John 2026-12-05 (rulings page, thread 6e65e208): "Objections to Empedocles: the soul made of the elements" is awkward.
n. 179: "dicebant, quod anima erat composita ex omnibus elementis ... philosophus principaliter hic reprobat opinionem suam"; n. 180 "Improbat autem opinionem Empedoclis decem rationibus"."""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
F = {'I.2.2.2.1': 'Objections to Empedocles’s opinion that the soul is composed of all the elements',
     # thread 58b5f95d: "against soul as \"self-moving number\"" ("the soul", as in "Objections to the soul as self-moving number" above it)
     'I.2.2.1.2.1.1': 'Arguments against the soul as “self-moving number”'}
seen = set()
for b in (1, 2, 3):
    p = f'{here}/out-{b}.json'; O = json.load(open(p))
    for o in O:
        if o['id'] in F: o['en'] = F[o['id']]; seen.add(o['id'])
    open(p, 'w').write(json.dumps(O, ensure_ascii=False, indent=1) + '\n')
assert seen == set(F), set(F) - seen
print('renamed', len(seen))
