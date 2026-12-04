"""John's comments 2026-12-04: the examination's parts are Aristotle's objections, so headed as objections. Rewrites out-1.json in place."""
import json
F = {
 'I.2.2.1': 'Objections to the soul as principle of motion',
 'I.2.2.1.1': 'Objections to the soul as simply principle of motion',
 'I.2.2.1.1.1': 'Objections to the soul as moved in moving the body',
 'I.2.2.1.1.1.1': 'General objections to the soul being moved',  # John's wording
 'I.2.2.1.1.1.2': 'Particular objections to the soul being moved',  # n. 69: in speciali; matches its sibling
 'I.2.2.1.1.2': 'Whether the soul is moved in its own works',
 'I.2.2.1.2': 'Objections to the soul as self-moving number',
 'I.2.2.2': 'Objections to the soul as principle of knowing',
 'I.2.2.2.1': 'Objections to Empedocles: the soul made of the elements',
 'I.2.2.2.2': 'Objections to the soul as in the elements',
 'I.2.2.1.1.1.2.1.1': 'Democritus’s opinion',  # John's wording
 'I.2.2.1.1.1.2.1.2': 'Objections to Democritus on the soul’s motion',  # John's wording
 'I.2.2.1.1.1.1.2': 'Six arguments that the soul is not moved per se',  # n. 74: probat sex rationibus
}
O = json.load(open('out-1.json'))
for o in O:
    if o['id'] in F: print(o['id'], o['en'], '→', F[o['id']]); o['en'] = F[o['id']]
for o in O:  # John: "to the", "generally"
    if o['en'].startswith('Solution of '): o['en'] = 'Solution to ' + o['en'][12:]
json.dump(O, open('out-1.json', 'w'), ensure_ascii=False, indent=1)
