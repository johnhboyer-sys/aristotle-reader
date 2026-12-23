"""The end check: python3 -I sample.py OUT AUDIT [--round 2] [--score]. 100 settled numbers at random, in two halves for two fresh readers; the excerpt is cut off-centre
and carries no options, so the place cannot be guessed."""
import json, os, random, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from packets import english, greek
O, A = sys.argv[1:3]; R = json.load(open(f'{H}/result.json')); C = json.load(open(f'{O}/chapters.json')); g = random.Random(20261225 if '--round' in sys.argv else 20261224); RD = '2' if '--round' in sys.argv else ''; sf = f'{O}/sample{RD}.json'
if '--score' in sys.argv:
    P = {r['n']: r for r in R}; Y = {}; bad = []; pick = [dict(P[n], i=i) for n, i in json.load(open(sf))]
    for k in ('34' if RD else '12'): Y.update({x['n']: x for x in json.load(open(f'{A}/answers/s{k}-a.json'))})
    for r in pick:
        y = Y[r['n']]; w = C[r['chapter']]['words']; q = (y.get('objection') or y)['i'] if r['how'].startswith('R3,') else y['i']
        if abs(q - r['i']) > 2: bad.append(r); print(r['n'], '|', r['how'], r['rule'], r['i'], ' '.join(w[r['i']:r['i'] + 5]), '| fresh', y['rule'], q, ' '.join(w[q:q + 5]), '|', r['greek'], '|', y['why'])
    print(f"same word {sum(((Y[r['n']].get('objection') or Y[r['n']]) if r['how'].startswith('R3,') else Y[r['n']])['i'] == r['i'] for r in pick)}, within 2 {len(pick) - len(bad)}, apart {len(bad)} of {len(pick)}"); sys.exit()
# round 2, after the reread, takes none of round 1's numbers
old = {n for n, _ in json.load(open(f'{O}/sample.json'))} if RD else set(); pick = g.sample([r for r in R if not r['card'] and r['n'] not in old], 100); pick.sort(key=lambda r: R.index(r)); json.dump([[r['n'], r['i']] for r in pick], open(sf, 'w'))
for k, part in zip('34' if RD else '12', (pick[:50], pick[50:])):
    out = []
    for r in part:
        c = C[r['chapter']]; j = [x[0] for x in c['greek']].index(r['n']); lo = max(0, r['i'] - g.randint(55, 130)); hi = min(len(c['words']), r['i'] + g.randint(55, 130)); s = c['greek'][j][3]
        out.append('\n'.join([f"## {r['n']}   (chapter {r['chapter']}){'   COLUMN START' if r['column'] else ''}", ''] + greek(c, j, 4, 4) + ['', f'Sentence count: [s {s[0]}/{s[1]}]' + (f'   (the chapter opens at word {c["greek"][j][2]} of this line; place the part from there)' if c['greek'][j][2] else ''), '', ('… ' if lo else '') + english(c, lo, hi) + (' …' if hi < len(c['words']) else ''), '']))
    open(f'{A}/packets/s{k}.md', 'w').write('\n'.join(out)); json.dump([r['n'] for r in part], open(f'{A}/packets/s{k}.json', 'w')); print(k, len(part), sum(map(len, out)))
