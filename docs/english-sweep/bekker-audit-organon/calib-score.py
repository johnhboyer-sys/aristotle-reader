"""The two models on John's ruled lines, and what the decider made of the end-check misses. python3 -I calib-score.py SCRATCH"""
import json, os, sys
S = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); T = {'o': [0, 0], 's': [0, 0], 'pair': [0, 0]}
for K in ('APr', 'APo', 'Int', 'Cat'):
    R = {r['n']: r for r in json.load(open(f'{H}/{K}/result.json'))}; C = json.load(open(f'{S}/out-{K}/chapters.json')); f = lambda q, r: min(abs(q - z) for z in r['john']) <= 2; line = K
    for m in 'os':
        p = f'{S}/read/{K}/answers/j1-{m}.json'
        if not os.path.exists(p): continue
        Y = json.load(open(p)); k = sum(f(y['i'], R[y['n']]) for y in Y); b = sum(f(y['i'], R[y['n']]) or bool(y.get('objection')) and f(y['objection']['i'], R[y['n']]) for y in Y); T[m][0] += k; T[m][1] += len(Y); line += f" | {'Opus' if m == 'o' else 'Sonnet'} within 2 of John {k} of {len(Y)} ({b} counting its better word)"
    J = [r for r in R.values() if r['how'] == 'John']; T['pair'][0] += sum(f(q, r) for r in J for q in r['readers'][:2]); T['pair'][1] += 2 * len(J); print(line)
    p = f'{S}/read/{K}/answers/m1-c.json'
    if os.path.exists(p):
        E = {}
        for s in ('s1', 's2', 's3', 's4'):
            q = f'{S}/read/{K}/answers/{s}-a.json'
            if os.path.exists(q): E.update({y['n']: (s, y['i']) for y in json.load(open(q))})
        for y in json.load(open(p)):
            r = R[y['n']]; s, e = E[y['n']]; W = C[r['chapter']]['words']; side = 'ours' if abs(y['i'] - r['i']) <= 2 else 'theirs' if abs(y['i'] - e) <= 2 else 'neither'
            print('   ', y['n'], 'Opus check' if s in ('s1', 's3') else 'Sonnet check', '| ours', r['i'], ' '.join(W[r['i']:r['i'] + 4]), f"({r['how']})", '| theirs', e, ' '.join(W[e:e + 4]), '| decider:', side, y['i'], '' if y['settled'] else 'NOT SETTLED', '|', y['why'][:170])
print('all: first two readers', T['pair'], 'Opus', T['o'], 'Sonnet', T['s'])
