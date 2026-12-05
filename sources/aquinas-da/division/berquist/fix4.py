"""John's ruling of 2026-12-04 (division page, thread d6f8f333): asked whether "Democritus's opinion" should be the form for every
"The opinion of X" heading, he answered "yes". Each such heading takes the possessive; opinions held by no one named keep their form."""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
F = {
 'I.2.1.2.1.1': 'Democritus’s opinion on the soul',
 'I.2.1.2.1.2': 'Some Pythagoreans’ opinion on the soul',
 'I.2.1.2.1.3': 'Anaxagoras’s opinion on the soul',
 'I.2.1.2.1.3.2.1': 'Democritus’s opinion on mind and soul',
 'I.2.1.2.1.3.2.2': 'Anaxagoras’s opinion on mind and soul, and its refutation',
 'I.2.1.2.1.3.2.2.1': 'Anaxagoras’s opinion on mind and soul',
 'I.2.1.2.1.3.2.2.2': 'Refutation of Anaxagoras’s opinion on mind and soul',
 'I.2.1.2.2.2.1': 'Empedocles’s opinion on the principles of the soul',
 'I.2.1.2.2.2.2': 'Plato’s opinion on the principles of the soul',
 'I.2.1.3.2.2.1': 'Diogenes’s opinion on the soul as air',
 'I.2.1.3.2.2.2': 'Heraclitus’s opinion on the soul as vapor',
 'I.2.1.3.2.2.3': 'Alcmaeon’s opinion on the soul as ever moving',
 'I.2.2.1.1.1.2.2.1': 'Plato’s opinion on the soul’s motion',
 'I.2.2.1.1.1.2.2.2': 'Refutation of Plato’s opinion on the soul’s motion',
}
seen = set()
for b in (1, 2, 3):
    p = f'{here}/out-{b}.json'; O = json.load(open(p))
    for o in O:
        if o['id'] in F:
            assert 'opinion of' in o['en'], (o['id'], o['en'])  # renames only what still has the old form
            o['en'] = F[o['id']]; seen.add(o['id'])
    open(p, 'w').write(json.dumps(O, ensure_ascii=False, indent=1) + '\n')
assert seen == set(F), set(F) - seen
print('renamed', len(seen))
