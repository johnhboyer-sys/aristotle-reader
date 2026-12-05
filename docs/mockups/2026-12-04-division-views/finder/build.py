"""division.json for the Finder-style mock-up, from the Berquist redraw (div2/out-1..3.json), in reading order."""
import json, os
import sys
S = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/div2'  # the folder holding out-N.json, bookN.json and greek.txt
O, P = [], {}
for b in (1, 2, 3):
    O += json.load(open(f'{S}/out-{b}.json'))
    P.update({p['n']: (b, p['lectio']) for p in json.load(open(f'{S}/book{b}.json'))})
lines = [l.split('  ', 1)[0] for l in open(f'{S}/greek.txt', encoding='utf-8') if l.strip()]
pos = {}
for i, l in enumerate(lines): pos.setdefault(l, i)
kids = {}
for o in O: kids.setdefault(o['parent'], []).append(o)
for k in kids.values(): k.sort(key=lambda o: (o['first'], pos[o['from']]))
order = []
def walk(o, d):
    o['d'] = d; order.append(o)
    for k in kids.get(o['id'], []): walk(k, d + 1)
walk(next(o for o in O if o['parent'] is None), 0)
assert len(order) == len(O)
out = []
for i, o in enumerate(order):
    j = i + 1
    while j < len(order) and order[j]['d'] > o['d']: j += 1
    nxt = order[j] if j < len(order) else None
    last = nxt['first'] - 1 if nxt else max(P)
    bk = max(P[x['first']][0] for x in order[i:j])
    last = min(last, max(n for n in P if P[n][0] == bk))
    to = lines[pos[nxt['from']] - 1] if nxt and pos[nxt['from']] > pos[o['from']] else (o['from'] if nxt else lines[-1])
    (b0, l0), (b1, l1) = P[o['first']], P[last]
    out.append({'id': o['id'], 'p': o['parent'], 'en': o['en'], 'la': o['la'], 'said': o['said'], 'n0': o['first'], 'n1': last,
                'from': o['from'], 'to': to, 'gr': o['greek'], 'b': b0, 'l': l0, 'b1': b1, 'l1': l1, 'bd': o['broad'], 'a': bool(o.get('arg'))})
open(os.path.dirname(os.path.abspath(__file__)) + '/division.json', 'w').write('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in out) + '\n]\n')
print(len(out))
