"""The end checks, all scored against the final result. python3 -I rate.py    At a column start the fresh reader's better word counts as their word, as it does in the audit."""
import collections, json, os
H = os.path.dirname(os.path.abspath(__file__))
for w in ('DA', 'GC', 'Mete'):
    R = {r['n']: r for r in json.load(open(f'{H}/{w}/result.json'))}; T = [0, 0]
    for s in ('s1', 's2', 's3'):
        f = f'{H}/{w}/answers/{s}-a.json'
        if not os.path.exists(f): continue
        k, m, plain, bad = 0, 0, 0, []
        for y in json.load(open(f)):
            r = R[y['n']]
            if r['how'] == 'unsettled': continue
            o = y.get('objection'); i = o['i'] if o and r['n'][-2:] in ('a1', 'b1') else y['i']; m += 1; plain += abs(y['i'] - r['i']) > 2
            if abs(i - r['i']) > 2: k += 1; bad.append(f"{r['n']} ({r['how']}, {r['rule']}) {r['i']} against {i}")
        T[0] += k; T[1] += m; print(w, s, f'apart {k} of {m} = {100 * k / m:.1f}%; rule words alone {plain}', bad)
    print(w, 'all checks', f'{T[0]} of {T[1]} = {100 * T[0] / T[1]:.1f}%')
