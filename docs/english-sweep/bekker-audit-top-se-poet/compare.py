"""The two blind readings beside each other. python3 -I compare.py OUT READ [BOOKS]     e.g. 1,2 (default: every book)
Writes OUT/first.json with, for each number, why it goes to a third reader (empty: settled by the two)."""
import collections, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from r7 import r7
O, R = sys.argv[1:3]; work = os.path.basename(O); T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}; C = json.load(open(f'{O}/chapters.json')); out = []
bs = sys.argv[3].split(',') if len(sys.argv) > 3 else sorted({k.split('.')[0] for k in C}); want = [n for n, t in T.items() if t['chapter'].split('.')[0] in bs and t['greek']]
for f in sorted(glob.glob(f'{R}/packets/{work}[0-9][a-z].json')):
    s = os.path.basename(f)[:-5]
    if s[len(work)] not in bs: continue
    a, b = (json.load(open(f'{R}/answers/{s}-{x}.json')) for x in 'ab'); assert [x['n'] for x in a] == [x['n'] for x in b] == json.load(open(f)); out += [dict(n=x['n'], a=x, b=y) for x, y in zip(a, b)]
assert sorted(x['n'] for x in out) == sorted(want), 'not every number once'; out.sort(key=lambda x: want.index(x['n']))
for x in out:
    t, a, b = T[x['n']], x['a'], x['b']; d = abs(a['i'] - b['i']); why = []; oa, ob = a.get('objection'), b.get('objection'); wa, wb = (v.get('other') if v.get('prefer') == 'other' else None for v in (a, b)); col = t['bekker'].endswith(('a1', 'b1'))
    x['r3'] = 'both' if col and wa and wb and abs(wa['i'] - wb['i']) <= 2 else 'apart' if col and wa and wb else 'one' if col and (wa or wb) else None
    if True:
        if d > 2: why.append('differ')
        if (wa or wb) and a.get('other') and b.get('other') and abs(a['other']['i'] - b['other']['i']) > 2: why.append('other word differs')
        if bool(a.get('moved')) != bool(b.get('moved')): why.append('moved?')
        if a['free'] or b['free']: why.append('free')
        if oa or ob: why.append('objection')
        if not why and t['rules'] is not None and min(abs(t['rules'] - v['i']) for v in (a, b)) > 2: why.append('script elsewhere')
        if not why and any(v['rule'] in ('R1', 'R2', 'R6') and abs(r7(C[t['chapter']], t['line'], v['i']) - v['i']) > 2 for v in (a, b)): why.append('R7 test')
    x.update(gap=d, third=why, moved=bool(a.get('moved') and b.get('moved')), rules=t['rules'], by=t['by'], now=t['now'])
json.dump(out, open(f'{O}/first.json', 'w'), ensure_ascii=False, indent=0)
D = [x['gap'] for x in out]; print(len(out), 'numbers; same word', sum(d == 0 for d in D), 'within 2', sum(d <= 2 for d in D), '3-5', sum(3 <= d <= 5 for d in D), 'over 5', sum(d > 5 for d in D))
print('third reader:', sum(bool(x['third']) for x in out), collections.Counter(w for x in out for w in x['third'])); print('moved, both say:', [x['n'] for x in out if x['moved']]); print('prefer, by rule:', collections.Counter((v['rule'], v['prefer']) for x in out for v in (x['a'], x['b']) if v.get('prefer'))); print('column starts:', sum(x['n'].endswith(('a1', 'b1')) for x in out), 'objected', collections.Counter(x['r3'] for x in out if x['r3']))
