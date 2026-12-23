"""Second reading of the numbers R7 touches: python3 -I again.py OUT AUDIT PARTS. Options carry no reasons and no source."""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from r7 import r7
O, A, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); T = json.load(open(f'{O}/ticks.json')); C = json.load(open(f'{O}/chapters.json')); F = {x['n']: x for x in json.load(open(f'{O}/first.json'))}
Y = {}
for f in glob.glob(f'{A}/answers/t[0-9]*-c.json'): Y.update({x['n']: x for x in json.load(open(f))})
NAMED = '411a20 411b20 415b20 422b10 423a5 423a10 424a20 426b5 428b30 429b25 431a20 433a20 402a10 404a10 409a15'.split()      # where a reader weighed R7 and refused it
rows, ns = [], []
for t in T:
    n = t['bekker']; c = C[t['chapter']]; x = F[n]; W = c['words']; ps = [(Y[n]['i'], Y[n]['rule'])] if n in Y else [(x[r]['i'], x[r]['rule']) for r in 'ab']
    mv = [r7(c, n, p) for p, r in ps if r in ('R1', 'R2', 'R6')]
    if not (t['by'] == 'R7' and any(abs(p - t['rules']) > 2 for p, _ in ps) or any(abs(q - p) > 2 for q in mv for p, _ in ps) or n in NAMED): continue
    ns.append(n); opt = sorted({p for p, _ in ps} | set(mv) | {x['a']['i'], x['b']['i'], t['rules'], t['links']} | ({Y[n]['better']['i']} if n in Y and Y[n].get('better') else set()))
    L = [g[0] for g in c['greek']]; j = L.index(n); lo, hi = max(0, opt[0] - 45), min(len(W), opt[-1] + 45); e, p = '', c['wstart'][lo]
    for i in range(lo, hi):
        s = c['wstart'][i]; e += c['raw'][p:s]; p = s
        if i in opt: e += f'[{"ABCDEFGHIJ"[opt.index(i)]}] '
        if i % 5 == 0: e += f'‹{i}›'
    e += c['raw'][p:c['wend'][hi - 1]]; run = []
    for i in range(opt[0], min(len(W), opt[-1] + 26)):
        v = '+'.join(c['links'].get(str(i), []))
        if v and run and run[-1][2] == v: run[-1][1] = i
        elif v: run.append([i, i, v])
    s1 = c['greek'][j][3]; rows.append('\n'.join([f"## {n}   (chapter {t['chapter']}){'   COLUMN START' if n.endswith(('a1', 'b1')) else ''}", ''] + [('* ' if q == j else '  ') + f'{L[q]}  {c["greek"][q][1]}' for q in range(max(0, j - 3), min(len(L), j + 4))]
        + ['', f'Sentence count: [{s1[0]}/{s1[1]}]', '', e, '', 'Word links: ' + ', '.join(f"{a}{'-' + str(z) if z > a else ''}: {v}" for a, z, v in run), '', 'Options: ' + '; '.join(f"[{'ABCDEFGHIJ'[k]}] {i} “{' '.join(W[i:i + 4])}”" for k, i in enumerate(opt)), '']))
os.makedirs(f'{A}/again', exist_ok=True); json.dump(ns, open(f'{O}/again.json', 'w'))
for g in range(N):
    a, b = g * len(ns) // N, (g + 1) * len(ns) // N; open(f'{A}/again/{g + 1}.md', 'w').write('\n'.join(rows[a:b])); json.dump(ns[a:b], open(f'{A}/packets/r{g + 1}.json', 'w')); print(g + 1, b - a, sum(map(len, rows[a:b])))
