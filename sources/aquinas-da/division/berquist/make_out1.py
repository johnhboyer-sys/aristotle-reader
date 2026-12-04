"""Writes out-1.json: the draft's checked fields, new headings, broad flags, pruned parts."""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
draft = json.load(open(os.path.join(here, 'current-book1.json')))

DROP = {
    # n.10 lists three difficulties ("reducuntur ad tria"): no ibi, not said of what Aristotle does
    'I.1.3.1.2.1', 'I.1.3.1.2.2', 'I.1.3.1.2.3',
    # n.46 "probat per triplex dictum Platonis": three proofs of one conclusion
    'I.2.1.2.2.2.2.1', 'I.2.1.2.2.2.2.2', 'I.2.1.2.2.2.2.3',
}

BROAD = {'W', 'I.1', 'T', 'I.2', 'I.2.1', 'I.2.1.1', 'I.2.1.2', 'I.2.1.3', 'I.2.2',
         'I.2.2.1', 'I.2.2.1.1', 'I.2.2.1.1.1', 'I.2.2.1.1.2', 'I.2.2.1.2',
         'I.2.2.2', 'I.2.2.2.1', 'I.2.2.2.2', 'I.2.2.3'}

P = 'I.2.2.1.1.1'   # the soul as moved in moving the body
EN = {
 'W': 'The science of the soul',
 'I.1': 'Preface: dignity, order, and difficulty of the science of the soul',
 'I.1.1': 'Dignity and usefulness of the science of the soul',
 'I.1.1.1': 'Dignity of the science of the soul',
 'I.1.1.2': 'Usefulness of the science of the soul',
 'I.1.2': 'Order of the science of the soul',
 'I.1.3': 'Difficulty of the science of the soul',
 'I.1.3.1': 'Difficulty in knowing the substance of the soul',
 'I.1.3.1.1': 'Difficulty in the way of defining the soul',
 'I.1.3.1.2': 'Difficulty in what enters the definition of the soul',
 'I.1.3.2': 'Difficulty in knowing the accidents of the soul',
 'I.1.3.2.1': 'The doubt whether the soul has affections of its own, and its solution',
 'I.1.3.2.1.1': 'Difficulty of the question of the soul’s own affections',
 'I.1.3.2.1.2': 'Necessity of the question of the soul’s own affections',
 'I.1.3.2.2': 'Knowledge of the soul as belonging to natural philosophy',
 'I.1.3.2.2.1': 'Proof that knowledge of the soul belongs to natural philosophy',
 'I.1.3.2.2.2': 'Natural and other definitions of the soul’s affections',
 'T': 'The nature of the soul',
 'I.2': 'The nature of the soul according to other philosophers',
 'I.2.1': 'Account of other philosophers’ opinions on the soul',
 'I.2.1.1': 'The philosophers’ way into the soul: motion and sensation',
 'I.2.1.2': 'Diverse opinions on the soul from motion, from knowing, and from both',
 'I.2.1.2.1': 'Philosophers who sought the soul from motion',
 'I.2.1.2.1.1': 'The opinion of Democritus on the soul',
 'I.2.1.2.1.2': 'The opinion of some Pythagoreans on the soul',
 'I.2.1.2.1.3': 'The opinion of Anaxagoras on the soul',
 'I.2.1.2.1.3.1': 'Agreement of Anaxagoras with the earlier philosophers: the soul as mover',
 'I.2.1.2.1.3.2': 'Difference between Anaxagoras and Democritus on mind',
 'I.2.1.2.1.3.2.1': 'The opinion of Democritus on mind and soul',
 'I.2.1.2.1.3.2.2': 'The opinion of Anaxagoras on mind and soul, and its refutation',
 'I.2.1.2.1.3.2.2.1': 'The opinion of Anaxagoras on mind and soul',
 'I.2.1.2.1.3.2.2.2': 'Refutation of the opinion of Anaxagoras on mind and soul',
 'I.2.1.2.2': 'Philosophers who sought the soul from knowing and sensing',
 'I.2.1.2.2.1': 'Agreement that the soul is made of the principles',
 'I.2.1.2.2.2': 'Differences over the principles of the soul',
 'I.2.1.2.2.2.1': 'The opinion of Empedocles on the principles of the soul',
 'I.2.1.2.2.2.2': 'The opinion of Plato on the principles of the soul',
 'I.2.1.2.3': 'Philosophers who sought the soul from both: a self-moving number',
 'I.2.1.3': 'Diverse opinions on the soul from diverse principles',
 'I.2.1.3.1': 'Root of the diverse opinions on the soul',
 'I.2.1.3.2': 'Enumeration of the diverse opinions on the soul',
 'I.2.1.3.2.1': 'Opinions that the first principle and the soul are fire',
 'I.2.1.3.2.2': 'Opinions that the first principle and the soul are air',
 'I.2.1.3.2.2.1': 'The opinion of Diogenes on the soul as air',
 'I.2.1.3.2.2.2': 'The opinion of Heraclitus on the soul as vapor',
 'I.2.1.3.2.2.3': 'The opinion of Alcmaeon on the soul as ever moving',
 'I.2.1.3.2.3': 'Opinions that the first principle and the soul are water',
 'I.2.1.3.3': 'Summary of the diverse opinions on the soul',
 'I.2.1.3.3.1': 'Summary as to the principles',
 'I.2.1.3.3.2': 'Summary as to the contraries in the principles',
 'I.2.2': 'Examination of other philosophers’ opinions on the soul',
 'I.2.2.1': 'The soul as principle of motion',
 'I.2.2.1.1': 'The soul as moved',
 P: 'The soul as moved in moving the body',
 P+'.1': 'The soul’s motion in general',
 P+'.1.1': 'The thesis that the soul cannot be moved',
 P+'.1.2': 'Arguments that the soul cannot be moved',
 P+'.2': 'The soul’s motion in particular opinions',
 P+'.2.1': 'Democritus on the soul’s motion',
 P+'.2.1.1': 'The opinion of Democritus on the soul’s motion',
 P+'.2.1.2': 'Objections to the opinion of Democritus on the soul’s motion',
 P+'.2.2': 'Plato on the soul’s motion',
 P+'.2.2.1': 'The opinion of Plato on the soul’s motion',
 P+'.2.2.1.1': 'Likeness of Plato’s opinion to Democritus’',
 P+'.2.2.1.2': 'Explanation of Plato’s opinion: the soul’s composition and motion',
 P+'.2.2.1.2.1': 'Composition of the soul’s substance, in Plato’s opinion',
 P+'.2.2.1.2.2': 'Procession of motion from the soul, in Plato’s opinion',
 P+'.2.2.2': 'Refutation of the opinion of Plato on the soul’s motion',
 P+'.2.3': 'The opinion that the soul is a harmony',
 P+'.2.3.1': 'The harmony opinion and its reason',
 P+'.2.3.1.1': 'The harmony opinion stated',
 P+'.2.3.1.2': 'Reason for the harmony opinion',
 P+'.2.3.2': 'Disputation against the harmony opinion',
 P+'.2.3.2.1': 'Disputation against the harmony opinion in general',
 P+'.2.3.2.2': 'Disputation against Empedocles as holder of the harmony opinion',
 P+'.2.3.3': 'Probability of the harmony opinion',
 'I.2.2.1.1.2': 'The soul as moved in its own works',
 'I.2.2.1.1.2.1': 'The doubt whether the soul is moved in its works',
 'I.2.2.1.1.2.2': 'Solution of the doubt whether the soul is moved in its works',
 'I.2.2.1.1.2.2.1': 'The soul’s works as not motions of the soul',
 'I.2.2.1.1.2.2.2': 'Proof from the intellect that the soul’s works are not its motions',
 'I.2.2.1.2': 'The soul as a self-moving number',
 'I.2.2.1.2.1': 'Unfitness of “self-moving number” as to the soul’s substance',
 'I.2.2.1.2.1.1': 'Arguments against “self-moving number” as the soul’s definition',
 'I.2.2.1.2.1.2': 'The other opinions’ absurdities as following from “self-moving number”',
 'I.2.2.1.2.2': 'Unfitness of “self-moving number” as to the soul’s accidents',
 'I.2.2.2': 'The soul as principle of knowing',
 'I.2.2.2.1': 'The opinion of Empedocles that the soul is made of the elements',
 'I.2.2.2.2': 'The opinion that the soul is in the elements',
 'I.2.2.2.2.1': 'The opinion that the soul is mixed in the whole universe, and its refutation',
 'I.2.2.2.2.1.1': 'The opinion that the soul is mixed in the whole universe',
 'I.2.2.2.2.1.2': 'Refutation of the opinion that the soul is mixed in the whole universe',
 'I.2.2.2.2.2': 'Reason for the opinion that the soul is in the elements',
 'I.2.2.2.2.2.1': 'The reason from the likeness of whole and part, and its refutation',
 'I.2.2.2.2.2.1.1': 'The reason from the likeness of whole and part',
 'I.2.2.2.2.2.1.2': 'Refutation of the reason from the likeness of whole and part',
 'I.2.2.2.2.2.2': 'Conclusion: neither knowing nor motion belongs to the soul from the elements',
 'I.2.2.3': 'Questions on the parts of the soul: one principle or several',
 'I.2.2.3.1': 'Statement of the questions on the parts of the soul',
 'I.2.2.3.2': 'Solution of the questions on the parts of the soul',
 'I.2.2.3.2.1': 'Solution of the first question: the soul’s works in the whole soul or in parts',
 'I.2.2.3.2.1.1': 'The opinion that the soul is divided into parts',
 'I.2.2.3.2.1.2': 'Refutation of the opinion that the soul is divided into parts',
 'I.2.2.3.2.2': 'Solution of the second question: where life lies in the soul',
}

KEEP = ('id', 'parent', 'en', 'la', 'said', 'first', 'ibi', 'from', 'greek', 'lectio', 'book')
out, depth = [], {}
for n in draft:
    if n['id'] in DROP:
        continue
    assert n['id'] in EN, n['id']
    m = {k: n[k] for k in KEEP}
    m['en'] = EN[n['id']]
    m['broad'] = n['id'] in BROAD
    depth[m['id']] = 0 if m['parent'] is None else depth[m['parent']] + 1
    m['depth'] = depth[m['id']]
    out.append(m)
assert set(EN) == {n['id'] for n in out}
byid = {n['id']: n for n in out}
for n in out:   # every broad node's parent is broad
    assert not n['broad'] or n['parent'] is None or byid[n['parent']]['broad'], n['id']
json.dump(out, open(os.path.join(here, 'out-1.json'), 'w'), ensure_ascii=False, indent=1)
print(len(out), 'nodes;', sum(n['broad'] for n in out), 'broad')
