"""The end check: python3 -I sample.py OUT AUDIT HERE [--score]. 50 settled numbers at random; the excerpt is cut off-centre, so the place cannot be guessed from the middle."""
import json, random, sys
O, A, H = sys.argv[1:4]; R = json.load(open(f'{H}/result.json')); C = json.load(open(f'{O}/chapters.json')); g = random.Random(20261223)
SHOWN = {'405a25'}; pick = g.sample([r for r in R if r['how'] != 'unsettled' and r['n'] not in SHOWN], 50); pick.sort(key=lambda r: R.index(r))
if '--score' in sys.argv:
    Y = {x['n']: x for x in json.load(open(f'{A}/answers/s1-a.json'))}; bad = []
    for r in pick:
        d = Y[r['n']]['i'] - r['i']; w = C[r['chapter']]['words']
        if abs(d) > 2: bad.append(r); print(r['n'], r['how'], r['rule'], r['i'], ' '.join(w[r['i']:r['i'] + 5]), '| fresh', Y[r['n']]['rule'], Y[r['n']]['i'], ' '.join(w[Y[r['n']]['i']:][:5]), '|', r['greek'], '|', Y[r['n']]['why'])
    print(f"same word {sum(Y[r['n']]['i'] == r['i'] for r in pick)}, within 2 {len(pick) - len(bad)}, apart {len(bad)} of {len(pick)}"); sys.exit()
out = []
for r in pick:
    c = C[r['chapter']]; W = c['words']; L = [x[0] for x in c['greek']]; j = L.index(r['n']); lo = max(0, r['i'] - g.randint(55, 130)); hi = min(len(W), r['i'] + g.randint(55, 130)); e, p = '', c['wstart'][lo]
    for i in range(lo, hi):
        e += c['raw'][p:c['wstart'][i]] + (f'‹{i}›' if i % 5 == 0 else ''); p = c['wstart'][i]
    e += c['raw'][p:c['wend'][hi - 1]]; s = c['greek'][j][3]
    out.append('\n'.join([f"## {r['n']}   (chapter {r['chapter']}){'   COLUMN START' if r['n'].endswith(('a1', 'b1')) else ''}", ''] + [('* ' if q == j else '  ') + f'{L[q]}  {c["greek"][q][1]}' for q in range(max(0, j - 4), min(len(L), j + 5))] + ['', f'Sentence count: [{s[0]}/{s[1]}]', '', ('… ' if lo else '') + e + (' …' if hi < len(W) else ''), '']))
open(f'{A}/again/s1.md', 'w').write('\n'.join(out)); json.dump([r['n'] for r in pick], open(f'{A}/packets/s1.json', 'w')); print(len(out), sum(map(len, out)))
