"""The end check: python3 -I sample.py OUT READ PREFIX HERE NAME [--second] [--score]. --second: 60 other numbers, for a reader of another model. 60 settled numbers at random (none John ruled, none without English), no options
shown; each excerpt is cut off-centre, so the place cannot be guessed from the middle."""
import json, random, sys
O, RD, PX, H, NAME = sys.argv[1:6]; R = json.load(open(f'{H}/result-{NAME}.json')); C = json.load(open(f'{O}/chapters.json')); THREE = '--final' in sys.argv; TWO = '--second' in sys.argv or THREE; g = random.Random(20261226 if THREE else 20261225 if TWO else 20261224)      # --final: 60 more for the second model, after its votes and the counts
USED = {n for k in ('s1', 's2')[:1 + THREE] for n, _ in json.load(open(f'{RD}/packets/{PX}{k}.json'))} if TWO else set(); pick = g.sample([r for r in R if r['how'] not in ('unsettled', 'John', 'end check') and not r['free'] or r['how'] == 'end check' if not TWO or r['n'] not in USED], 60); pick.sort(key=lambda r: R.index(r)); name = f'{PX}s3' if THREE else f'{PX}s2' if TWO else f'{PX}s1'
if '--score' in sys.argv:
    want = json.load(open(f'{RD}/packets/{name}.json')); by = {r['n']: r for r in R}; Y = {x['n']: x for x in json.load(open(f'{RD}/answers/{name}-e.json'))}; bad = 0; same = 0
    for n, k in want:
        r = by[n]; y = Y[n]; w = C[k]['words']; d = abs(y['i'] - r['i']); same += d == 0
        if d > 2 and r['rule'] == 'R3 left' and y.get('objection') and abs(y['objection']['i'] - r['i']) <= 2: print('  (R3 left: the fresh reader gave the fraction and objected with our word)', n); same += y['objection']['i'] == r['i']; continue
        if d > 2: bad += 1; print(n, r['how'], r['rule'], r['i'], ' '.join(w[r['i']:r['i'] + 6]), '| fresh', y['rule'], y['i'], ' '.join(w[y['i']:y['i'] + 6]), '| objection', y.get('objection') and y['objection']['i'], '|', y['why'])
    print(f'{NAME}: same word {same}, within two {len(want) - bad}, apart {bad} of {len(want)}'); sys.exit()
out = []
for r in pick:
    c = C[r['chapter']]; W = c['words']; L = [x[0] for x in c['greek']]; j = L.index(r['n']); lo = max(0, r['i'] - g.randint(60, 130)); hi = min(len(W), r['i'] + g.randint(60, 130)); e, p = '', c['wstart'][lo]
    for i in range(lo, hi): e += c['raw'][p:c['wstart'][i]] + (f'‹{i}›' if i % 5 == 0 else ''); p = c['wstart'][i]
    e += c['raw'][p:c['wend'][hi - 1]]; s = c['greek'][j][4]
    out.append('\n'.join([f"## {r['n']}   (chapter {r['chapter']}){'   COLUMN START' if r['first'] else ''}", ''] + [('* ' if q == j else '  ') + f'{L[q]}  ' + ' '.join(c['greek'][q][1].split()[c['greek'][q][2]:]) for q in range(max(0, j - 4), min(len(L), j + 5))] + ['', f'Sentence count: [{s[0]}/{s[1]}]', '', ('… ' if lo else '') + e + (' …' if hi < len(W) else ''), '']))
open(f'{RD}/packets/{name}.md', 'w').write('\n'.join(out)); json.dump([[r['n'], r['chapter']] for r in pick], open(f'{RD}/packets/{name}.json', 'w')); json.dump({r['chapter']: C[r['chapter']]['words'] for r in pick}, open(f'{RD}/words/{name}.json', 'w')); print(name, len(out), sum(map(len, out)))
