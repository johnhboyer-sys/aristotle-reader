"""The fresh samples against the final places: python3 -I score.py READ WORK..."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from pool import where
R = sys.argv[1]; T = [0, 0, 0]
for w in sys.argv[2:]:
    p = f'{R}/{w}/answers/z{w}-1-c.json'
    if not os.path.exists(p): continue
    res = {r['n']: r for r in json.load(open(where(w)))}; C = json.load(open(f'{R}/{w}/chapters.json'))['chapters']; A = json.load(open(p)); bad = []; col = 0
    for y in A:
        r = res[y['n']]; W = C[r['chapter']]['words']
        if abs(y['i'] - r['i']) > 2: bad.append(y['n']); col += bool(re.search('[ab]1$', y['n'])); print('  ', w, y['n'], r['how'], r['rule'], r['i'], ' '.join(W[r['i']:r['i'] + 6]), '| second', y['rule'], y['i'], ' '.join(W[y['i']:y['i'] + 6]), '|', y['why'])
    print(w, f"same word {sum(y['i'] == res[y['n']]['i'] for y in A)}, apart {len(bad)} of {len(A)} ({100 * len(bad) / len(A):.1f}%), {col} of them column starts"); T[0] += len(bad); T[1] += len(A); T[2] += col
print('all', T)
