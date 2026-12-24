"""The second model (z) and a fresh reader (a) on the disputed numbers: python3 -I second.py OUT AUD RESULT.json [--show]
holds   at least one of the two is within two words of the settled place
count   neither is, and R7 is in play (the settled rule or either reader's): the written count decides, by hand; a tie leaves the number on the line's first words
vote    neither is, no R7: it moves only if one other place has more of all the readings, old and new, than the settled one
waits   neither is, and R4 or R5 is in play: both words are recorded, for John's answers"""
import collections, glob, json, os, sys
O, A, RF = sys.argv[1:4]; R = {r['n']: r for r in json.load(open(RF))}; C = json.load(open(f'{O}/chapters.json')); P = {}
for f in glob.glob(f'{A}/answers/y*-[az].json'): P.setdefault(f[-6], {}).update({x['n']: x for x in json.load(open(f))})
D = json.load(open(f'{A}/disputed.json')); near = lambda a, b: abs(a - b) <= 2; out = {}
for n in D:
    r = R[n]; a, z = P['a'][n], P['z'][n]; ws = r['readings'] + [a['i'], z['i']]; at = lambda p: sum(near(p, w) for w in ws); rules = {r['rule'], a['rule'], z['rule']}
    k = 'holds' if near(a['i'], r['i']) or near(z['i'], r['i']) else 'waits' if rules & {'R4', 'R5'} else 'count' if 'R7' in rules else 'vote'
    best = max((w for w in ws if not near(w, r['i'])), key=at, default=None); out[n] = dict(n=n, chapter=r['chapter'], kind=k, settled=r['i'], rule=r['rule'], votes=at(r['i']), other=best, other_votes=at(best) if best is not None else 0, readings=ws, a=a, z=z)
json.dump(list(out.values()), open(f'{A}/second.json', 'w'), ensure_ascii=False, indent=0); print(len(out), collections.Counter(x['kind'] for x in out.values()), 'by rule, not held:', collections.Counter(x['rule'] for x in out.values() if x['kind'] != 'holds'), 'of', collections.Counter(x['rule'] for x in out.values()))
print('apart from the settled word: fresh', sum(not near(x['a']['i'], x['settled']) for x in out.values()), 'second model', sum(not near(x['z']['i'], x['settled']) for x in out.values()))
if '--show' in sys.argv:
    for x in out.values():
        if x['kind'] == 'holds': continue
        c = C[x['chapter']]; L = [g[0] for g in c['greek']]; j = L.index(x['n']); pts = {x['settled']: 'NOW', x['a']['i']: 'a', x['z']['i']: 'z'}; lo, hi = max(0, min(pts) - 16), min(len(c['words']), max(pts) + 24); t, p = '', c['wstart'][lo]
        for i in range(lo, hi): t += c['raw'][p:c['wstart'][i]] + (f'[{pts[i]}]' if i in pts else ''); p = c['wstart'][i]
        print(f"\n## {x['n']} {x['kind']} | now {x['rule']} {x['settled']} ({x['votes']}) | a {x['a']['rule']} {x['a']['i']} | z {x['z']['rule']} {x['z']['i']} | best other {x['other']} ({x['other_votes']}) {x['readings']}"); print('\n'.join(('  * ' if q == j else '    ') + c['greek'][q][1] for q in range(max(0, j - 2), min(len(L), j + 2)))); print('  ', t.replace('\n', ' ')); print('   a:', x['a']['why']); print('   z:', x['z']['why'])
