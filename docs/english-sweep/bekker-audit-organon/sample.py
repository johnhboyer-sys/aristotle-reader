"""The end check. python3 -I sample.py WORK OUT READ [--n 60] [--set s1|s2 ...] [--score]   Settled numbers at random, for a fresh reader, no options shown; the excerpt is cut off-centre."""
import json, os, random, sys
K, O, R = sys.argv[1:4]; H = os.path.dirname(os.path.abspath(__file__)); N = int(sys.argv[sys.argv.index('--n') + 1]) if '--n' in sys.argv else 60
rows = json.load(open(f'{H}/{K}/result.json')); C = json.load(open(f'{O}/chapters.json')); S = sys.argv[sys.argv.index('--set') + 1] if '--set' in sys.argv else 's1'; P = f'{R}/packets/{S}.json'; by = {r['n']: r for r in rows}
if '--score' in sys.argv:
    Y = {x['n']: x for x in json.load(open(f'{R}/answers/{S}-a.json'))}; pick = [by[n] for n in json.load(open(P))]; bad = []
    for r in pick:
        y = Y[r['n']]; d = y['i'] - r['i']; w = C[r['chapter']]['words']; o = y.get('objection')
        if abs(d) > 2: bad.append(r); print(r['n'], r['how'], r['rule'], r['i'], ' '.join(w[r['i']:r['i'] + 5]), '| fresh', y['rule'], y['i'], ' '.join(w[y['i']:][:5]), '| free' if y['free'] else '|', f"its better word {o['i']} {o['w']}" if o else '', '|', r['greek'], '|', y['why'])
    def own(r): y = Y[r['n']]; o = y.get('objection'); return abs((o['i'] if o and r['reader_word'] and r['i'] == r['reader_word']['i'] else y['i']) - r['i']) > 2
    k = sum(map(own, pick)); print(f'{K}: counting its better word where ours is the readers’ over R3, apart {k} of {len(pick)} = {100 * k / len(pick):.0f}%')
    print(f"{K}: same word {sum(Y[r['n']]['i'] == r['i'] for r in pick)}, within 2 {len(pick) - len(bad)}, apart {len(bad)} of {len(pick)} = {100 * len(bad) / len(pick):.0f}%"); sys.exit()
g = random.Random(f'{K} 2026-12-23 {S}'); import glob; used = {n for q in glob.glob(f'{R}/packets/s*.json') if os.path.basename(q) != f'{S}.json' for n in json.load(open(q))}; pick = g.sample([r for r in rows if r['how'] not in ('unsettled', 'John') and r['n'] not in used], min(N, sum(r['how'] not in ('unsettled', 'John') and r['n'] not in used for r in rows))); pick.sort(key=lambda r: rows.index(r)); out = []
for r in pick:
    c = C[r['chapter']]; L = [x[0] for x in c['greek']]; j = L.index(r['n']); lo = max(0, r['i'] - g.randint(60, 130)); hi = min(len(c['words']), r['i'] + g.randint(60, 130)); e, p = '', c['wstart'][lo]
    for i in range(lo, hi): e += c['raw'][p:c['wstart'][i]] + (f'‹{i}›' if i % 5 == 0 else ''); p = c['wstart'][i]
    e += c['raw'][p:c['wend'][hi - 1]]; s = c['greek'][j][3]
    out.append('\n'.join([f"## {r['n']}   (chapter {r['chapter']}){'   COLUMN START' if r['n'].endswith(('a1', 'b1')) else ''}", ''] + [('* ' if q == j else '  ') + f'{L[q]}  {c["greek"][q][1]}' for q in range(max(0, j - 5), min(len(L), j + 6))] + ['', f'Sentence count: [{s[0]}/{s[1]}]', '', ('… ' if lo else '') + e + (' …' if hi < len(c['words']) else ''), '']))
open(f'{R}/packets/{S}.md', 'w').write('\n'.join(out)); json.dump([r['n'] for r in pick], open(P, 'w')); print(len(out), sum(map(len, out)))
