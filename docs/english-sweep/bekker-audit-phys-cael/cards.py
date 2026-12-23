"""HERE/cards.json for page.py, from the result files: python3 -I cards.py HERE. A is the place the rule in the note gives, B the other."""
import json, sys
H = sys.argv[1]; R = {r['n']: r for w in ('Phys', 'Cael') for r in [dict(x, work=w) for x in json.load(open(f'{H}/{w}/result.json'))] if r['card']}
G = [('R7', 'Rule 7: words of the line before follow B. If they are most of what follows, the number moves on to A. {}', '206a10 216b20 215b5 253a10 189a35 284b10 311a35 311b35 263b30 273b20 197b10'),
     ('R4', 'Rule 4: the line’s first words come late in the English, so A goes by its share of the sentence. {}', '287b30 261a30 258b15 257b25 280a15 213a15 211b15 209a15 211a5 203a5 271a10'),
     ('CH', 'First line of a chapter. The English opens with words that are not in this line. A is where the line’s own words begin.', '307b28 311a15 250b11'),
     ('R5', 'Rule 5: three words close the last sentence, so A goes by its share of that sentence. B is the next sentence.', '284b20 219a25 188b35'),
     ('R3', 'Rule 3: a column’s first line, so A goes by its share of the sentence. {}', '233a1 200b1 300a1 306b1')]
OWN = {'209a30': 'Rule 6 takes the number back to the start of its clause, A. The readers split on whether it applies.', '239b20': 'Rule 5: one word closes the last sentence, so the number goes to the next clause. The readers split on where that starts.', '279b25': 'Rule 1: A is where the line’s first words stand. The readers would take the start of its clause.',
       '185b10': '', '237b25': '', '306a5': '', '266a20': '', '227a7': 'This Greek edition moves these lines up to the head of the column. The English keeps the old order, so A stands before the number 226b35. B is where the English of line 1 begins.'}
out = []
def add(n, note, rule=None):
    r = R[n]; p = [(r['i'], r['rule']), (r['better']['i'], r['better'].get('rule'))]
    if n == '227a7' or (r['card'] == 'split' and rule in ('R7', 'R4') and p[1][1] == rule and p[0][1] != rule) or (rule == 'R3' and abs(p[1][0] - r['script']) < abs(p[0][0] - r['script'])): p.reverse()
    out.append(dict(work=r['work'], n=n, a=p[0][0], b=p[1][0], note=note.format('The readers split evenly.' if r['card'] == 'split' else 'The readers think B is better.')))
for k, note, ns in G:
    for n in ns.split(): add(n, note, k)
for n, note in OWN.items(): add(n, note or 'Rule 1: the number goes where the line’s first words stand. The readers split on where that is.')
assert sorted(x['n'] for x in out) == sorted(R), set(x['n'] for x in out) ^ set(R)
json.dump(out, open(f'{H}/cards.json', 'w'), ensure_ascii=False, indent=0); print(len(out)); [print(x['n'], x['a'], x['b'], x['note'][:60]) for x in out]
