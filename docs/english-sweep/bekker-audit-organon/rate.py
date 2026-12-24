"""End checks by model, scored on the final places. python3 -I rate.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); SON = {('APr', 's2'), ('APo', 's2'), ('APo', 's4'), ('APo', 's5'), ('Int', 's2'), ('Cat', 's2'), ('Cat', 's3'), ('APo', 's6'), ('Int', 's6'), ('Cat', 's6')}
for w in ('APr', 'APo', 'Int', 'Cat'):
    R = {r['n']: r for r in json.load(open(f'{H}/{w}/result.json'))}; T = {'Opus': [0, 0], 'Sonnet': [0, 0]}
    for s in ('s1', 's2', 's3', 's4', 's5', 's6'):
        f = f'{H}/{w}/answers/{s}-a.json'
        if not os.path.exists(f): continue
        m = 'Sonnet' if (w, s) in SON else 'Opus'; k = n = 0; bad = []
        for y in json.load(open(f)):
            r = R[y['n']]
            if r['how'] in ('unsettled', 'John'): continue
            o = y.get('objection'); i = o['i'] if o and r['reader_word'] and r['i'] == r['reader_word']['i'] else y['i']; n += 1
            if abs(i - r['i']) > 2: k += 1; bad.append(y['n'])
        T[m][0] += k; T[m][1] += n; print(w, s, m, f'{k} of {n} = {100 * k / n:.1f}%', bad)
    print(w, {m: f'{a} of {b} = {100 * a / b:.1f}%' for m, (a, b) in T.items() if b})
