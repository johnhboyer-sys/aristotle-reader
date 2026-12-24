"""The extra reading of the contested numbers beside the settled places: python3 -I contested.py OUT READ HERE
Votes are the readers' and the deciding reader's places, their better words included, and the fresh reader's; places within two words count as one."""
import collections, glob, json, os, sys
O, A, H = sys.argv[1:4]; W = os.path.basename(O); R = {r['n']: r for r in json.load(open(f'{H}/{W}/result.json'))}; C = json.load(open(f'{O}/chapters.json')); F = {x['n']: x for x in json.load(open(f'{O}/first.json'))}; Y3 = {}
for f in glob.glob(f'{A}/answers/{W}t*-c.json'): Y3.update({x['n']: x for x in json.load(open(f))})
Y = {}
for f in sorted(glob.glob(f'{A}/answers/{W}s2?-s.json')): Y.update({x['n']: x for x in json.load(open(f))})
same = 0; w = lambda r, i: ' '.join(C[r['chapter']]['words'][i:i + 4])
for n, y in Y.items():
    r = R[n]; ys = [y['i']] + ([y['objection']['i']] if y.get('objection') else [])
    if min(abs(v - r['i']) for v in ys[:1 + r['how'].startswith('R3 put')]) <= 2: same += 1; continue
    print(f"{n} {r['how']} settled {r['i']} {r['rule']} “{w(r, r['i'])}” | first two", [(F[n][q]['i'], F[n][q]['rule'], (F[n][q].get('objection') or {}).get('i')) for q in 'ab'], '| third', (Y3[n]['i'], (Y3[n].get('better') or {}).get('i')) if n in Y3 else None, f"| fresh {y['i']} {y['rule']} “{w(r, y['i'])}”", 'free' if y['free'] else '', ys[1:], '| script', r['script'], r['script_rule'], '|', r['greek'], '\n     settled:', r['why'], '\n     fresh:', y['why'])
print(W, len(Y), 'contested numbers read again;', same, 'stand within two words,', len(Y) - same, 'apart')
