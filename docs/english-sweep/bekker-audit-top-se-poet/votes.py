"""Where the extra reader stands more than two words from the settled place, the four readings vote: python3 -I votes.py OUT READ HERE
Adds to HERE/later.json: three votes on one place settle it; an even split, or none with three, goes to John with the two best places. Places within two words are one place."""
import glob, json, os, sys
O, A, H = sys.argv[1:4]; W = os.path.basename(O); R = {r['n']: r for r in json.load(open(f'{H}/{W}/result.json'))}; C = json.load(open(f'{O}/chapters.json')); F = {x['n']: x for x in json.load(open(f'{O}/first.json'))}; L = json.load(open(f'{H}/later.json')); L.setdefault(W, {}); Y, Y3 = {}, {}
for f in glob.glob(f'{A}/answers/{W}t*-c.json'): Y3.update({x['n']: x for x in json.load(open(f))})
for f in sorted(glob.glob(f'{A}/answers/{W}s2?-s.json')): Y.update({x['n']: x for x in json.load(open(f))})
Y5 = {}      # a fifth blind reading of the even splits (round 3)
for f in sorted(glob.glob(f'{A}/answers/{W}s3?-s.json')): Y5.update({x['n']: x for x in json.load(open(f))})
place = lambda x, r3: x['better'] if r3 and x.get('better') else x['other'] if r3 and x.get('other') else x
n_stay = n_move = n_open = 0
for n, y in Y.items():
    r = R[n]
    if L[W].get(n, {}).get('how', '').startswith('vote'): r = dict(r, i=L[W][n]['was'], how=L[W][n]['washow'])
    r3 = n.endswith(('a1', 'b1')) and r['how'].startswith('R3 put'); f = place(y, r3)
    if abs(f['i'] - r['i']) <= 2: continue
    V = [(q, place(x, r3), x['rule']) for q, x in (('a', F[n]['a']), ('b', F[n]['b']), ('third', Y3.get(n)), ('fresh', y), ('fifth', Y5.get(n))) if x]; best = []
    for q, v, rule in V:
        near = [z for z in V if abs(z[1]['i'] - v['i']) <= 2]; best.append((len(near), sum(z[1]['i'] == v['i'] for z in near), v['i'] == r['i'], v['i'], rule, v.get('why') or 'the line’s own first words', [z[0] for z in near]))
    best.sort(key=lambda b: b[:3], reverse=True); t = best[0]; u = next((b for b in best if abs(b[3] - t[3]) > 2), None); w = lambda i: ' '.join(C[r['chapter']]['words'][i:i + 4])
    base = dict(was=r['i'], washow=r['how'])
    if t[0] >= 3 and abs(t[3] - r['i']) <= 2: n_stay += 1; L[W].pop(n, None); print('stands', n, t[0], 'of', len(V)); continue
    if t[0] >= 3: n_move += 1; L[W][n] = dict(i=t[3], rule=t[4], why=t[5], how=f'vote: {t[0]} of {len(V)}', **base); print('moves', n, r['i'], w(r['i']), '->', t[3], w(t[3]), t[6])
    else: s = t if abs(t[3] - r['i']) <= 2 else u if u and abs(u[3] - r['i']) <= 2 else t; o = u if s is t else t; n_open += 1; L[W][n] = dict(i=s[3], rule=s[4], why=s[5], how='vote: split', card='split', better=dict(i=o[3], w=w(o[3]), why=o[5], rule=o[4]), **base); print('open ', n, s[3], w(s[3]), s[4], s[6], '|', o[3], w(o[3]), o[4], o[6], [v[1]['i'] for v in V])
json.dump(L, open(f'{H}/later.json', 'w'), ensure_ascii=False, indent=1); print(W, 'stand', n_stay, 'move', n_move, 'open', n_open)
