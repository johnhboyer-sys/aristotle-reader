"""John's comments of 2026-12-04 on the Finder mock-up. Heading renames by id; _word_ marks a Latin word printed in italics."""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
F = {
 # "I don't know about opinions FROM motion": n. 31 "viam ad investigandum", n. 33 "a motu", "a cognitione seu sensu", "ex utroque"
 'I.2.1.2': 'Diverse opinions on the soul by diverse ways',
 'I.2.1.2.1': 'Philosophers who approached the soul through motion',
 'I.2.1.2.2': 'Philosophers who approached the soul through knowing and sensing',
 'I.2.1.2.3': 'Philosophers who approached the soul through both: a self-moving number',
 # "if the latin says simpliciter print that (in italics)": n. 851 "simpliciter de omnibus animalibus"
 'III.5.2.2.2': 'Sense in all animals _simpliciter_',
 # "mover in place is awkward": n. 796 "circa principium motus", n. 808 "principium motus secundum locum"
 'III.4': 'The part of the soul that moves the animal locally',  # n. 309 "de motivo secundum locum"
 'III.4.2.1.2': 'Disputation on which part of the soul is the principle of local motion',
 'III.4.2.1.2.1': 'Two arguments that the vegetative power is not the principle of local motion',
 'III.4.2.1.2.2': 'Argument that sense is not the principle of local motion',
 'III.4.2.1.2.3': 'Arguments that intellect is not the principle of local motion',
 'III.4.2.1.2.3.1': 'Argument that speculative intellect is not the principle of local motion',
 'III.4.2.1.2.3.2': 'Argument that practical intellect is not the principle of local motion',
 'III.4.2.1.2.4': 'Argument that appetite is not the principle of local motion',
 # "Don't like the wording": n. 796 "disputat contra distinctionem potentiarum animae ... recitat divisionem ... quam quidam ponebant ... disputat contra eas"
 'III.4.2.1.1': 'Objections to some philosophers’ division of the soul’s powers',
 'III.4.2.1.1.1': 'The division stated',
 'III.4.2.1.1.2': 'Objections to the division',
}
seen = set()
for b in (1, 2, 3):
    p = f'{here}/out-{b}.json'; O = json.load(open(p))
    for o in O:
        if o['id'] in F: o['en'] = F[o['id']]; seen.add(o['id'])
    open(p, 'w').write(json.dumps(O, ensure_ascii=False, indent=1) + '\n')
assert seen == set(F), set(F) - seen
print('renamed', len(seen))
