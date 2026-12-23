"""After the second end check. python3 -I round3.py WORK OUT READ
z2: a second count (R7-COUNT.md) where one counter went against the place most readers gave.
w packets (GC only): a third blind reading of every number only two readers have seen."""
import json, os, re, sys
K, O, R = sys.argv[1:4]; H = os.path.dirname(os.path.abspath(__file__)); rows = json.load(open(f'{H}/{K}/result.json')); Z = {x['n']: x for x in json.load(open(f'{R}/answers/z1-c.json'))}
src = open(f'{R}/packets/z1.md').read(); B = {re.match(r'## (\S+)', b).group(1): b for b in re.split(r'(?m)^(?=## )', src) if b.strip()}; over = []
for r in rows:
    if r['n'] not in Z: continue
    v = [i for i in r['readers']]; near = lambda c: sum(abs(i - c) <= 2 for i in v)
    if max(map(near, v)) >= 3 and near(Z[r['n']]['i']) < 3 and Z[r['n']]['settled']: over.append(r['n'])
open(f'{R}/packets/z2.md', 'w').write(''.join(B[n] for n in over)); json.dump(over, open(f'{R}/packets/z2.json', 'w')); print(K, 'count against the majority:', over)
if K == 'GC':
    sys.argv = ['', K, O, R, '0', '0']; s = open(f'{H}/reread.py').read(); ns = dict(__name__='r', __file__=f'{H}/reread.py'); exec(s, ns); X = [r for r in rows if len(r['readers']) == 2]
    for k in range(6):
        b = X[k * len(X) // 6:(k + 1) * len(X) // 6]; open(f'{R}/packets/w{k + 1}.md', 'w').write('\n'.join(map(ns['block'], b))); json.dump([r['n'] for r in b], open(f'{R}/packets/w{k + 1}.json', 'w')); print('w', k + 1, len(b))
