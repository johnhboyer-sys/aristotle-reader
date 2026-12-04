"""Writes out-3.json: Aquinas's division of De anima Book III, on the model of out-1.json."""
import json, os

D = os.path.dirname(os.path.abspath(__file__))
draft = json.load(open(os.path.join(D, 'current-book3.json')))
argfile = {a['id']: a for a in json.load(open(os.path.join(D, 'arguments-book3.json')))}
ctx = {c['id'] for c in json.load(open(os.path.join(D, 'context-book3.json')))}

EN = {
 'S2': 'What lies hidden in the sensitive part, beyond the outer senses',
 'III.1': 'Whether there is a sense beyond the five outer senses',
 'III.1.1': 'No proper sense beyond the five',
 'III.1.1.1': 'Proof that there is no sense beyond the five',
 'III.1.1.1.1': 'No sense beyond the five for the proper sensibles',
 'III.1.1.1.1.1': 'The thesis that there is no sense beyond the five',
 'III.1.1.1.1.2': 'First premise: an animal with a sense organ senses all that organ’s sensibles',
 'III.1.1.1.1.3': 'Second premise: perfect animals have every sense organ',
 'III.1.1.1.2': 'No sense beyond the five for the common sensibles',
 'III.1.1.1.2.1': 'The conclusion: no proper organ for the common sensibles',
 'III.1.1.1.2.2': 'Proof that the common sensibles are sensed per se, not incidentally',
 'III.1.1.1.2.3': 'The common sensibles as incidental, were they proper to one sense',
 'III.1.1.2': 'Cause of the senses being several, not one only',
 'III.1.2': 'A common sense beyond the proper senses',
 'III.1.2.1': 'The power by which we sense that we see and hear',
 'III.1.2.1.1': 'The question whether we sense that we see by sight or by another sense',
 'III.1.2.1.2': 'Arguments on both sides of the question whether sight senses its own seeing',
 'III.1.2.1.2.1': 'Two arguments that sight senses its own seeing',
 'III.1.2.1.2.2': 'Argument that sight does not sense its own seeing: the seer as colored',
 'III.1.2.1.3': 'Two solutions to the doubt whether sight senses its own seeing',
 'III.1.2.1.3.1': 'First solution: sensing by sight as said in many ways',
 'III.1.2.1.3.2': 'Second solution: the seer as in a way colored',
 'III.1.2.1.3.2.1': 'Statement of the second solution',
 'III.1.2.1.3.2.2': 'Proof of what the second solution assumed: one act of sense and sensible',
 'III.1.2.1.3.2.3': 'Solution to two further questions from the one act of sense and sensible',
 'III.1.2.2': 'The power by which we discern the sensibles of diverse senses',
 'III.1.2.2.1': 'Discernment within a proper sense',
 'III.1.2.2.2': 'Discernment beyond a proper sense',
 'III.1.2.2.2.1': 'The truth about discernment beyond a proper sense',
 'III.1.2.2.2.1.1': 'Discernment of white from sweet as belonging to sense',
 'III.1.2.2.2.1.2': 'Discernment of white from sweet as belonging to one power, not two',
 'III.1.2.2.2.1.3': 'Discernment of white from sweet as made at one time',
 'III.1.2.2.2.2': 'Objection to the one discerning power, and its solution',
 'III.1.2.2.2.2.1': 'The objection: one indivisible power cannot be moved by contraries at once',
 'III.1.2.2.2.2.2': 'A first solution: the discerning power as one in subject, diverse in being',
 'III.1.2.2.2.2.3': 'Refutation of the first solution',
 'III.1.2.2.2.2.4': 'The true solution: the common principle as a point',
 'III.2': 'Intellect and sense as in no way the same',
 'III.2.1': 'Understanding and wisdom as other than sense',
 'III.2.1.1': 'The opinion that sense and intellect are the same, and its cause',
 'III.2.1.1.1': 'Statement of the opinion that sense and intellect are the same',
 'III.2.1.1.1.1': 'The opinion that sense and intellect are the same, in general',
 'III.2.1.1.1.2': 'Sayings of the ancients for the opinion that sense and intellect are the same',
 'III.2.1.1.2': 'Cause of the opinion that sense and intellect are the same',
 'III.2.1.2': 'Refutation of the opinion that sense and intellect are the same',
 'III.2.1.2.1': 'Refutation as to the cause of the opinion',
 'III.2.1.2.2': 'Refutation as to the opinion itself',
 'III.2.1.2.2.1': 'Being wise as not sensing',
 'III.2.1.2.2.2': 'Understanding as not sensing, by two middle terms',
 'III.2.2': 'Imagination as other than opinion',
 'III.2.2.1': 'Proof that imagination is not opinion',
 'III.2.2.1.1': 'The thesis that imagination is not opinion',
 'III.2.2.1.2': 'Two arguments that imagination is not opinion',
 'III.2.2.1.3': 'Kinds of intellectual acceptance, left for elsewhere',
 'III.2.2.2': 'Inquiry into what imagination is',
 'III.2.2.2.1': 'Statement of the inquiry into imagination',
 'III.2.2.2.2': 'Pursuit of the inquiry into imagination',
 'III.2.2.2.2.1': 'Imagination as none of the powers or habits that judge',
 'III.2.2.2.2.1.1': 'The powers and habits that judge: sense, intellect, opinion, and knowledge',
 'III.2.2.2.2.1.2': 'Imagination as none of the four judging powers',
 'III.2.2.2.2.1.2.1': 'Imagination as not sense',
 'III.2.2.2.2.1.2.1.1': 'Imagination as neither sense in potency nor sense in act',
 'III.2.2.2.2.1.2.1.2': 'Imagination as not sense in potency',
 'III.2.2.2.2.1.2.1.3': 'Four arguments that imagination is not sense in act',
 'III.2.2.2.2.1.2.2': 'Imagination as not intellect or knowledge',
 'III.2.2.2.2.1.2.3': 'Two arguments from the beasts that imagination is not opinion',
 'III.2.2.2.2.1.3': 'Imagination as no compound of the judging powers',
 'III.2.2.2.2.1.3.1': 'The thesis that imagination is no compound of opinion and sense',
 'III.2.2.2.2.1.3.2': 'The opinion such a compound would need: of the same thing as the sense',
 'III.2.2.2.2.1.3.3': 'Refutation of imagination as a compound of opinion and sense',
 'III.2.2.2.2.2': 'Imagination defined, with the reasons for its properties',
 'III.2.2.2.2.2.1': 'Definition of imagination: a motion caused by sense in act',
 'III.2.2.2.2.2.2': 'Reasons for the properties of imagination',
 'III.2.2.2.2.2.2.1': 'Reason why imagination is sometimes true, sometimes false',
 'III.2.2.2.2.2.2.2': 'Reason for the name of imagination',
 'III.2.2.2.2.2.2.3': 'Reason why animals act by imagination',
 'III.3': 'The intellective part',
 'III.3.1': 'Intellect in itself and compared with sense',
 'III.3.1.1': 'Intellect in itself: its kinds and its operation',
 'III.3.1.1.1': 'Kinds of intellect: possible, agent, and in act',
 'III.3.1.1.1.1': 'The possible intellect',
 'III.3.1.1.1.1.1': 'Nature of the possible intellect and its coming to act',
 'III.3.1.1.1.1.1.1': 'Nature of the possible intellect',
 'III.3.1.1.1.1.1.1.1': 'Statement of the inquiry into the part by which the soul knows',
 'III.3.1.1.1.1.1.1.2': 'Proof of the nature of the possible intellect',
 'III.3.1.1.1.1.1.1.2.1': 'Likeness of understanding to sensing',
 'III.3.1.1.1.1.1.1.2.2': 'Nature of the possible intellect concluded from that likeness',
 'III.3.1.1.1.1.1.1.2.2.1': 'The possible intellect as unmixed with bodily things',
 'III.3.1.1.1.1.1.1.2.2.2': 'The possible intellect as without a bodily organ',
 'III.3.1.1.1.1.1.1.2.2.2.1': 'Proof that the possible intellect has no bodily organ',
 'III.3.1.1.1.1.1.1.2.2.2.2': 'The ancients’ saying that the soul is the place of forms',
 'III.3.1.1.1.1.1.1.2.3': 'Unlikeness of intellect and sense in impassibility',
 'III.3.1.1.1.1.1.2': 'Coming of the possible intellect to act',
 'III.3.1.1.1.1.2': 'Object of the possible intellect: the quiddity of the thing',
 'III.3.1.1.1.1.3': 'Doubts about the possible intellect, and their solution',
 'III.3.1.1.1.1.3.1': 'Two doubts about the possible intellect',
 'III.3.1.1.1.1.3.2': 'Solution to the doubts about the possible intellect',
 'III.3.1.1.1.1.3.2.1': 'Solution to the first doubt: how the intellect is acted on',
 'III.3.1.1.1.1.3.2.2': 'Solution to the second doubt: how the intellect is intelligible',
 'III.3.1.1.1.1.3.2.2.1': 'The possible intellect as intelligible through a species, like other things',
 'III.3.1.1.1.1.3.2.2.2': 'Reply to the objection: why the intellect does not always understand',
 'III.3.1.1.1.2': 'The agent intellect',
 'III.3.1.1.1.2.1': 'Existence of the agent intellect, by reason and example',
 'III.3.1.1.1.2.2': 'Nature of the agent intellect',
 'III.3.1.1.1.3': 'Intellect in act',
 'III.3.1.1.1.3.1': 'Conditions of intellect in act',
 'III.3.1.1.1.3.2': 'Conditions of the whole intellective part',
 'III.3.1.1.1.3.2.1': 'The intellective part as separate, incorruptible, and perpetual',
 'III.3.1.1.1.3.2.2': 'Objection excluded: no remembering after death',
 'III.3.1.1.2': 'The two operations of intellect',
 'III.3.1.1.2.1': 'Distinction of the two operations of intellect',
 'III.3.1.1.2.2': 'Each operation of intellect, and what is common to both',
 'III.3.1.1.2.2.1': 'Understanding of indivisibles',
 'III.3.1.1.2.2.1.1': 'Understanding of the continuous as indivisible in act',
 'III.3.1.1.2.2.1.2': 'Understanding of the indivisible in species',
 'III.3.1.1.2.2.1.3': 'Understanding of the wholly indivisible: point and unit',
 'III.3.1.1.2.2.2': 'Composition and division',
 'III.3.1.1.2.2.3': 'What is common to both operations: knowledge in act as the thing known',
 'III.3.1.2': 'Intellect compared with sense',
 'III.3.1.2.1': 'Motion of sense: from potency to act without alteration',
 'III.3.1.2.2': 'Likeness of the motion of intellect to the motion of sense',
 'III.3.1.2.2.1': 'Progress of motion in sense: from apprehension to desire or flight',
 'III.3.1.2.2.2': 'Like progress of motion in intellect',
 'III.3.1.2.2.2.1': 'Intellect about sensible things',
 'III.3.1.2.2.2.1.1': 'Intellect about sensible things in action',
 'III.3.1.2.2.2.1.1.1': 'Statement of the likeness of intellect to sense in action',
 'III.3.1.2.2.2.1.1.2': 'Explanation of the likeness of intellect to sense in action',
 'III.3.1.2.2.2.1.1.2.1': 'Images as sensibles to the intellect',
 'III.3.1.2.2.2.1.1.2.2': 'Pursuit and flight upon affirming or denying good or evil',
 'III.3.1.2.2.2.1.2': 'Practical intellect compared with speculative',
 'III.3.1.2.2.2.2': 'Intellect about things separate from sensibles',
 'III.3.1.2.2.2.2.1': 'Understanding of mathematicals, abstracted from sensible matter',
 'III.3.1.2.2.2.2.2': 'The question whether our intellect understands things separate from matter',
 'III.3.2': 'The soul’s nature in light of sense and intellect',
 'III.3.2.1': 'The soul as in a way all things, partly as the ancients held',
 'III.3.2.1.1': 'The soul as in a way all things, as the ancients said',
 'III.3.2.1.2': 'The soul as all things otherwise than the ancients said: by forms, not by things',
 'III.3.2.2': 'Dependence of intellect on sense',
 'III.3.2.2.1': 'Need of intellect for sense: no understanding without images',
 'III.3.2.2.2': 'Difference of intellect from imagination',
 'III.3.2.2.2.1': 'Difference of intellect from imagination in composition and division',
 'III.3.2.2.2.2': 'Difference of first understandings from images',
 'III.4': 'The part that moves the animal in place',
 'III.4.1': 'Statement of the inquiry into the principle of local motion',
 'III.4.2': 'Inquiry into the principle of local motion, by disputation and by determination',
 'III.4.2.1': 'Disputation on the parts of the soul and on the principle of local motion',
 'III.4.2.1.1': 'The division of the soul’s powers held by some, and objections to it',
 'III.4.2.1.1.1': 'The divisions of the soul’s powers held by some',
 'III.4.2.1.1.2': 'Objections to the divisions of the soul’s powers',
 'III.4.2.1.2': 'Disputation on which part of the soul moves the animal in place',
 'III.4.2.1.2.1': 'Two arguments that the vegetative power is not the mover in place',
 'III.4.2.1.2.2': 'Argument that sense is not the mover in place',
 'III.4.2.1.2.3': 'Arguments that intellect is not the mover in place',
 'III.4.2.1.2.3.1': 'Argument that speculative intellect is not the mover in place',
 'III.4.2.1.2.3.2': 'Argument that practical intellect is not the mover in place',
 'III.4.2.1.2.4': 'Argument that appetite is not the mover in place',
 'III.4.2.2': 'Determination of the truth about the principle of local motion',
 'III.4.2.2.1': 'The principle of local motion in general',
 'III.4.2.2.1.1': 'What the principle of local motion is',
 'III.4.2.2.1.1.1': 'Two principles of local motion: intellect and appetite',
 'III.4.2.2.1.1.2': 'Reduction of the two movers to one, the desirable',
 'III.4.2.2.1.1.2.1': 'Proof that the desirable is the one mover',
 'III.4.2.2.1.1.2.2': 'Cause of error in our motions and actions',
 'III.4.2.2.1.1.2.3': 'Refutation of the ancients’ division of the soul’s powers',
 'III.4.2.2.1.1.3': 'Solution to the objection from the continent, by contrary appetites',
 'III.4.2.2.1.2': 'Order of movers and moved in local motion',
 'III.4.2.2.1.2.1': 'Movers as one in species and many in number',
 'III.4.2.2.1.2.2': 'Order of mover, organ, and moved',
 'III.4.2.2.1.2.3': 'The organ of local motion, in summary',
 'III.4.2.2.2': 'The principle of local motion in diverse animals',
 'III.4.2.2.2.1': 'The principle of motion common to all animals that move',
 'III.4.2.2.2.2': 'The principle of motion in imperfect animals',
 'III.4.2.2.2.3': 'The principle of motion in man',
 'III.4.2.2.2.3.1': 'Deliberating reason as the mover in man',
 'III.4.2.2.2.3.2': 'Deliberating reason as overcome by lower appetite',
 'III.4.2.2.2.3.3': 'The reason that moves: practical and particular',
 'III.5': 'Cause of the order among the parts of the soul',
 'III.5.1': 'The vegetative part in all living things',
 'III.5.2': 'The sensitive part in some living things only',
 'III.5.2.1': 'Sense as not in all living things',
 'III.5.2.2': 'Sense as in every animal',
 'III.5.2.2.1': 'Sense in animals that move from place to place',
 'III.5.2.2.1.1': 'Proof that an animal moving from place to place must sense',
 'III.5.2.2.1.2': 'Exclusion of a moving body with intellect but without sense',
 'III.5.2.2.2': 'Sense in all animals simply',
 'III.5.2.2.2.1': 'Proof that sense is necessary to every animal',
 'III.5.2.2.2.1.1': 'The thesis that no animal body is simple, since every animal has touch',
 'III.5.2.2.2.1.2': 'Proof of the thesis on touch and the animal body',
 'III.5.2.2.2.1.2.1': 'Touch as in every animal, the other senses in some',
 'III.5.2.2.2.1.2.1.1': 'Touch and taste as necessary to every animal',
 'III.5.2.2.2.1.2.1.1.1': 'Touch as necessary to every animal',
 'III.5.2.2.2.1.2.1.1.2': 'Taste as necessary to every animal, as a kind of touch',
 'III.5.2.2.2.1.2.1.2': 'The other senses as in some animals only',
 'III.5.2.2.2.1.2.1.2.1': 'The other senses as for well-being, in animals that move',
 'III.5.2.2.2.1.2.1.2.2': 'Sensing through a medium, made plain by local motion',
 'III.5.2.2.2.1.2.2': 'The animal body as not simple',
 'III.5.2.2.2.2': 'Relation of the senses to the animal’s life',
 'III.5.2.2.2.2.1': 'Relation of touch to the animal’s life: by its loss alone the animal dies',
 'III.5.2.2.2.2.2': 'Relation of the other senses to the animal’s life: for well-being',
}

BROAD = {'S2', 'III.1', 'III.1.1', 'III.1.2', 'III.1.2.1', 'III.1.2.2',
         'III.2', 'III.2.1', 'III.2.2', 'III.2.2.1', 'III.2.2.2',
         'III.3', 'III.3.1', 'III.3.1.1', 'III.3.1.1.1', 'III.3.1.1.1.1', 'III.3.1.1.1.2',
         'III.3.1.1.1.3', 'III.3.1.1.2', 'III.3.1.2', 'III.3.2',
         'III.4', 'III.4.1', 'III.4.2', 'III.4.2.1', 'III.4.2.2', 'III.4.2.2.1', 'III.4.2.2.2',
         'III.5', 'III.5.1', 'III.5.2'}

ORD = ['First', 'Second', 'Third', 'Fourth', 'Fifth', 'Sixth']

# Numbered items, per parent: (word, [source nodes in order]). A source is a draft id,
# an arguments-file id, or a dict for an item neither holds.
ARGS = {
 'III.1.2.1.2.1': ('argument', ['III.1.2.1.2.1.1', 'III.1.2.1.2.1.2']),
 'III.1.2.1.3.2.3': ('question', ['III.1.2.1.3.2.3.1', 'III.1.2.1.3.2.3.2']),
 'III.2.1.2.2.2': ('middle term', [
     dict(la='Quorum primum tale est', said=630, first=630, ibi=None, from_='427b8', greek='ἀλλ’ οὐδὲ τὸ', lectio=4),
     dict(la='ideo adiungit aliud medium ad hoc excludendum', said=631, first=631, ibi=None, from_='427b12', greek='καὶ πᾶσιν ὑπάρχει', lectio=4)]),
 'III.2.2.1.2': ('argument', ['III.2.2.1.2.1', 'III.2.2.1.2.2']),
 'III.2.2.2.2.1.2.1.3': ('argument', ['III.2.2.2.2.1.2.1.3.1', 'III.2.2.2.2.1.2.1.3.2', 'III.2.2.2.2.1.2.1.3.3', 'III.2.2.2.2.1.2.1.3.4']),
 'III.2.2.2.2.1.2.3': ('argument', ['III.2.2.2.2.1.2.3.1', 'III.2.2.2.2.1.2.3.2']),
 'III.3.1.1.1.1.3.1': ('doubt', ['III.3.1.1.1.1.3.1.1', 'III.3.1.1.1.1.3.1.2']),
 'III.4.2.1.1.2': ('argument', ['III.4.2.1.1.2.1', 'III.4.2.1.1.2.2', 'III.4.2.1.1.2.3', 'III.4.2.1.1.2.4']),
 'III.4.2.1.2.1': ('argument', ['III.4.2.1.2.1.1', 'III.4.2.1.2.1.2']),
}

byid = {n['id']: n for n in draft}
absorbed = {s for _, srcs in ARGS.values() for s in srcs if isinstance(s, str)}
F = ['id', 'parent', 'en', 'la', 'said', 'first', 'ibi', 'from', 'greek', 'lectio', 'book', 'depth', 'broad']

out = []
for n in draft:
    if n['id'] in absorbed:
        continue
    m = {k: n[k] for k in F if k in n}
    m['en'] = EN[n['id']]
    m['broad'] = n['id'] in BROAD
    out.append(m)
    if n['id'] in ARGS:
        word, srcs = ARGS[n['id']]
        for i, s in enumerate(srcs):
            if isinstance(s, str):
                src = byid.get(s) or argfile[s]
                a = {k: src[k] for k in ('la', 'said', 'first', 'ibi', 'from', 'greek', 'lectio')}
            else:
                a = dict(s); a['from'] = a.pop('from_')
            out.append({'id': f"{n['id']}.a{i+1}", 'parent': n['id'], 'en': f'{ORD[i]} {word}',
                        'la': a['la'], 'said': a['said'], 'first': a['first'], 'ibi': a['ibi'],
                        'from': a['from'], 'greek': a['greek'], 'lectio': a['lectio'], 'book': 3,
                        'depth': n['depth'] + 1, 'broad': False, 'arg': True})

missing = [n['id'] for n in draft if n['id'] not in EN and n['id'] not in absorbed]
assert not missing, missing
unused = set(EN) - {n['id'] for n in out}
assert not unused, unused
used_args = {s for _, srcs in ARGS.values() for s in srcs if isinstance(s, str) and s in argfile}
assert used_args == set(argfile), set(argfile) ^ used_args
# broad nodes hang under broad nodes or context
ids = {n['id']: n for n in out}
for n in out:
    if n['broad']:
        assert n['parent'] in ctx or ids[n['parent']]['broad'], n['id']
json.dump(out, open(os.path.join(D, 'out-3.json'), 'w'), ensure_ascii=False, indent=1)
print(len(out), 'nodes;', sum(n['broad'] for n in out), 'broad;', sum(bool(n.get('arg')) for n in out), 'arguments')
