"""Packets for the second reading: python3 -I again.py OUT AUD RESULT.json PARTS [--third]. The numbers of AUD/again.json. Options carry no reasons and no source.
--third: one packet q1 of the numbers where the two fresh readers differ or could not settle it."""
import glob, json, os, re, sys
O, A, RF, N = sys.argv[1:4] + [int(sys.argv[4])]; TH = '--third' in sys.argv; T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}; C = json.load(open(f'{O}/chapters.json')); R = {r['n']: r for r in json.load(open(RF))}; ns = [n for n in T if n in json.load(open(f'{A}/again.json'))]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from r7 import r7
Z = {}
for f in glob.glob(f'{A}/answers/r*-[ab].json'): Z.setdefault(f[-6], {}).update({x['n']: x for x in json.load(open(f))})
if TH: ns = [n for n in ns if abs(Z['a'][n]['i'] - Z['b'][n]['i']) > 2 or not Z['a'][n]['settled'] or not Z['b'][n]['settled']]
rows = []; AB = 'ABCDEFGHIJKL'
for n in ns:
    r = R[n]; c = C[r['chapter']]; W = c['words']; opt = {r['i'], *r['readers'], r['script'], r7(c, n, r['i'])} | ({r['better']['i']} if r['better'] else set()) | ({z[n]['i'] for z in Z.values()} if TH else set()); opt = sorted(x for x in opt if x is not None and 0 <= x < len(W))
    L = [g[0] for g in c['greek']]; j = L.index(n); s = c['greek'][j][3]; at = sum(len(g[4]) for g in c['greek'][:j]); sent = [w for g, ws in c['tok'][max(0, at - s[0]):at - s[0] + s[1]] for w in ws]
    lo, hi = max(0, opt[0] - 32), min(len(W), opt[-1] + 32); lo, hi = max(lo - 90, min(lo, min(sent, default=lo) - 3), 0), min(hi + 60, max(hi, max(sent, default=hi) + 4), len(W)); e, p, run = '', c['wstart'][lo], []
    for i in range(lo, hi):
        q = c['wstart'][i]; e += c['raw'][p:q]; p = q
        if i in opt: e += f'[{AB[opt.index(i)]}] '
        if i % 5 == 0: e += f'‹{i}›'
    e += c['raw'][p:c['wend'][hi - 1]]
    for i in range(max(0, opt[0] - 10), min(len(W), opt[-1] + 24)):
        v = '+'.join(c['links'].get(str(i), []))
        if v and run and run[-1][2] == v: run[-1][1] = i
        elif v: run.append([i, i, v])
    rows.append('\n'.join([f"## {n}   (chapter {r['chapter']})", ''] + [('* ' if q == j else '  ') + f'{L[q]}  {c["greek"][q][1]}' for q in range(max(0, j - 3), min(len(L), j + 3))] + ['', f'Sentence count: [{s[0]}/{s[1]}]', '', e, '', 'Word links: ' + ', '.join(f"{a}{'-' + str(z) if z > a else ''}: {v}" for a, z, v in run), '', 'Options: ' + '; '.join(f"[{AB[k]}] {i} “{' '.join(W[i:i + 4])}”" for k, i in enumerate(opt)), '']))
for g in range(N):
    a, b = g * len(ns) // N, (g + 1) * len(ns) // N; m = f"{'q' if TH else 'r'}{g + 1}"; open(f'{A}/packets/{m}.md', 'w').write('\n'.join(rows[a:b])); json.dump(ns[a:b], open(f'{A}/packets/{m}.json', 'w')); print(m, b - a, sum(map(len, rows[a:b])))
