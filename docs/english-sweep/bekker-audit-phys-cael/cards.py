"""HERE/cards.json for page.py, from the result files: python3 -I cards.py HERE"""
import json, sys
H = sys.argv[1]; R = {r['n']: dict(r, work=w) for w in ('Phys', 'Cael') for r in json.load(open(f'{H}/{w}/result.json')) if r['card']}
R4 = 'Rule 4: the line’s first words come late in the English, so the number goes by its share of the sentence.'; R5 = 'Rule 5: the line opens by closing the last sentence, so the number goes by its share of that sentence.'; R7 = 'Rule 7: the number goes after the English of the line before.'; CH = 'The first line of a chapter. The English opens with words from the next line, so the rules put the number a few words in.'
N = {'227a7': 'This Greek edition moves these lines up to the head of the column. The English keeps the old order, so A stands before the number 226b35. B is where the English of line 1 begins.', '279b25': 'Rule 1: the number goes on the first words of the line.'}
first = ['287b30', '261a30', '258b15', '257b25', '280a15', '213a15', '211b15', '209a15', '211a5', '307b28', '311a15', '284b20', '219a25', '188b35', '263b30', '273b20', '311b35', '197b10', '279b25', '227a7']; assert set(first) == set(R), set(first) ^ set(R); out = []
for n in first:
    r = R[n]; a, b = r['i'], r['better']['i']
    if n == '227a7': a, b = b, a                                  # the file holds the place that keeps the order; the rules' own word is the other
    out.append(dict(work=r['work'], n=n, a=a, b=b, note=N.get(n) or (CH if n in ('307b28', '311a15') else {'R4': R4, 'R5': R5, 'R7': R7}[r['rule']])))
json.dump(out, open(f'{H}/cards.json', 'w'), ensure_ascii=False, indent=0); print(len(out))
