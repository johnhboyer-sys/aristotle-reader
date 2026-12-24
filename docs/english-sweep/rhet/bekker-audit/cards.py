"""Which numbers go on the page, in what order: python3 -I cards.py HERE   (after settle.py; writes cards.json and page-intro.txt)"""
import json, sys
H = sys.argv[1]; R = {s: {r['n']: r for r in json.load(open(f'{H}/{s}/result.json'))} for s in ('ross', 'english')}; key = lambda n: (int(n[:4]), n[4], int(n[5:]))
op = [(s, n) for s in R for n, r in R[s].items() if r['how'] in ('open', 'unsettled')]; LATER = {'1362a15', '1386b25', '1393a20'}
def grp(s, n): r = R[s][n]; return 4 if r['how'] == 'unsettled' else 0 if r['rule'] == 'R5' else 1 if r['rule'] == 'R4' else 2 if n in LATER else 3
T = [('Three or four words end the last sentence', 'The rule puts the number partway through the old sentence. On all {n} cards that word falls in the English of the line before. B is where the new sentence starts, or on 1372a5 the line’s own first words.'),
     ('The line’s first words come late in the English', 'The rule puts the number partway through the sentence. On these {n} that word breaks a phrase, or falls in the English of the line before.'),
     ('The English sentence opens with a later line’s words', 'The Greek line starts a sentence. A is the line’s own first words. B is the start of the English sentence.'),
     ('Single cases', 'These {n} have nothing in common.'),
     ('The readers split', 'Four or five readings did not settle these {n}. A and B are both readers’ words.')]
out = []; size = [sum(grp(*x) == g for x in op) for g in range(5)]
for g in range(5):
    for i, (s, n) in enumerate(sorted([x for x in op if grp(*x) == g], key=lambda x: (key(x[1]), x[0] != 'ross'))): out.append(dict(slot=s, n=n, **(dict(h=f'{T[g][0]} ({size[g]})', p=T[g][1].format(n=size[g])) if i == 0 else {})))
json.dump(out, open(f'{H}/cards.json', 'w'), ensure_ascii=False, indent=0)
open(f'{H}/page-intro.txt', 'w').write(f'On {len(out) - size[4]} of these {len(out)} numbers the rules give A and the AI readers think B is better. On the last {size[4]} the readers split. The first {size[0]} all turn on one rule. Tap a Greek word for its parse and definition.'); print(len(out), size)
