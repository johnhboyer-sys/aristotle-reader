"""The contested numbers for a reader of a second model: python3 -I second.py OUT READ PREFIX HERE NAME PARTS -> packets PREFIXn<k>: no options, no reasons.
Contested: every settled number that the first two readers did not simply agree on (a deciding reader, a reread or a further reading settled it)."""
import json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); A = sys.argv[1:7]; import lone
O, RD, PX, H, NAME, N = A; N = int(N); L = lambda p: json.load(open(p)); R = L(f'{H}/result-{NAME}.json'); C = L(f'{O}/chapters.json'); G = lone.readings(O, RD, PX); g = random.Random(11); f = f'{RD}/answers/{PX}s2-e.json'; had = {y['n'] for y in L(f)} if os.path.exists(f) and PX != 'p' else set()
pick = [r for r in R if r['how'] not in ('John', 'no English', 'phrase', 'two', 'both left R3', 'unsettled') and not r['free'] and r['n'] in G and r['n'] not in had]; print(NAME, len(pick), 'contested, not yet read by the second model')
for k in range(N):
    part = pick[k * len(pick) // N:(k + 1) * len(pick) // N]; out, name = [], f'{PX}n{k + 1}'
    for r in part:
        c = C[r['chapter']]; W = c['words']; G1 = [x[0] for x in c['greek']]; j = G1.index(r['n']); ps = [p for _, p in G[r['n']]]; lo = max(0, min(ps) - g.randint(35, 60)); hi = min(len(W), max(ps) + g.randint(40, 65)); e, p = '', c['wstart'][lo]
        for i in range(lo, hi): e += c['raw'][p:c['wstart'][i]] + (f'‹{i}›' if i % 5 == 0 else ''); p = c['wstart'][i]
        e += c['raw'][p:c['wend'][hi - 1]]; s = c['greek'][j][4]
        out.append('\n'.join([f"## {r['n']}   (chapter {r['chapter']}){'   COLUMN START' if r['first'] else ''}", ''] + [('* ' if q == j else '  ') + f'{G1[q]}  ' + ' '.join(c['greek'][q][1].split()[c['greek'][q][2]:]) for q in range(max(0, j - 2), min(len(G1), j + 3))] + ['', f'Sentence count: [{s[0]}/{s[1]}]', '', ('… ' if lo else '') + e + (' …' if hi < len(W) else ''), '']))
    open(f'{RD}/packets/{name}.md', 'w').write('\n'.join(out)); json.dump([[r['n'], r['chapter']] for r in part], open(f'{RD}/packets/{name}.json', 'w')); json.dump({r['chapter']: C[r['chapter']]['words'] for r in part}, open(f'{RD}/words/{name}.json', 'w')); print(' ', name, len(part), sum(map(len, out)))
