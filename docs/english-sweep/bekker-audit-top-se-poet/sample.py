"""The end check: python3 -I sample.py OUT READ HERE [--score] [--round K]. Settled numbers at random, no options shown; the excerpt is cut off-centre, so the place cannot be guessed from the middle."""
import json, os, random, sys
O, A, H = sys.argv[1:4]; W = os.path.basename(O); K = sys.argv[sys.argv.index('--round') + 1] if '--round' in sys.argv else '1'; N = 60; C = json.load(open(f'{O}/chapters.json')); T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}; name = f'{W}s{K}a'
R = json.load(open(f'{H}/{W}/result.json')); g = random.Random(f'{W}{K}'); f = f'{O}/' + ('reread' if '--contested' in sys.argv or '--numbers' in sys.argv else 'sample') + f'-{K}.json'
if '--score' in sys.argv:
    pick = json.load(open(f)); Y = {x['n']: x for x in json.load(open(f'{A}/answers/{name}-s.json'))}; bad = []; w = lambda r, i: ' '.join(C[r['chapter']]['words'][i:i + 5])
    for r in pick:
        y = Y[r['n']]; d = min(abs(y['i'] - r['i']), abs(y['other']['i'] - r['i']) if r['how'].startswith('R3 put') and y.get('other') else 999)      # an R3 word put aside is matched by the fresh reader's objection
        if d > 2: bad.append(r); print(r['n'], r['how'], r['rule'], r['i'], w(r, r['i']), '| fresh', y['rule'], y['i'], w(r, y['i']), '|', r['greek'], '|', y['why'], '| settled because:', r['why'], '| other', y.get('other'))
    print(f"same word {sum(Y[r['n']]['i'] == r['i'] for r in pick)}, within 2 {len(pick) - len(bad)}, apart {len(bad)} of {len(pick)} = {100 * len(bad) / len(pick):.1f}%"); sys.exit()
if '--contested' in sys.argv:            # after the end check: every number that was not settled by the two first readers alone, and each chapter's first, read once more
    N = int(sys.argv[sys.argv.index('--contested') + 1]); op = {c['greek'][0][0] for c in C.values()}
    allp = [r for r in R if r['greek'] and r['how'] != 'order' and not r['card'] and (r['how'] == 'third' or r['how'].startswith('R3 put aside: a reader'))]
    sets = [allp[q * len(allp) // N:(q + 1) * len(allp) // N] for q in range(N)]
elif '--numbers' in sys.argv: allp = [r for r in R if r['n'] in sys.argv[sys.argv.index('--numbers') + 1].split(',')]; N = 1; sets = [allp]
else: sets = None
import glob
prior = {x['n'] for q in glob.glob(f'{O}/sample-*.json') if q != f for x in json.load(open(q))} if not sets else set()
pick = sets and allp or g.sample([r for r in R if not r['card'] and r['greek'] and r['n'] not in prior], N); pick.sort(key=lambda r: R.index(r)); json.dump(pick, open(f, 'w'), ensure_ascii=False); out = []
for r in pick:
    c = C[r['chapter']]; ws = c['words']; L = [x[0] for x in c['greek']]; j = L.index(T[r['n']]['line']); wide = 120 if '--numbers' in sys.argv else 0; lo = max(0, r['i'] - wide - g.randint(90, 170)); hi = min(len(ws), r['i'] + wide + g.randint(90, 170)); e, p = '', c['wstart'][lo]
    for i in range(lo, hi): e += c['raw'][p:c['wstart'][i]] + (f'‹{i}›' if i % 5 == 0 or i == lo else ''); p = c['wstart'][i]
    e += c['raw'][p:c['wend'][hi - 1]]; s = c['greek'][j][3]
    out.append('\n'.join([f"## {r['n']}   (chapter {r['chapter']}){'   COLUMN START' if r['n'].endswith(('a1', 'b1')) else ''}", ''] + [('* ' if q == j else '  ') + f'{L[q].replace("~2", "")}  {c["greek"][q][1]}' for q in range(max(0, j - 6), min(len(L), j + 7))] + ['', f'Sentence count: [s {s[0]}/{s[1]}]', '', ('… ' if lo else '') + e + (' …' if hi < len(ws) else ''), '']))
if sets:
    for q in range(N):
        a, b = q * len(allp) // N, (q + 1) * len(allp) // N; m = f'{W}s{K}{chr(97 + q)}'; open(f'{A}/packets/{m}.md', 'w').write('\n'.join(out[a:b])); json.dump([r['n'] for r in pick[a:b]], open(f'{A}/packets/{m}.json', 'w')); print(m, b - a, sum(map(len, out[a:b])))
    sys.exit()
open(f'{A}/packets/{name}.md', 'w').write('\n'.join(out)); json.dump([r['n'] for r in pick], open(f'{A}/packets/{name}.json', 'w')); print(name, len(out), sum(map(len, out)))
