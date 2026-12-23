"""The end check: python3 -I sample.py OUT READ NAME WORKS COUNT      then      ... --score ANSWERS.json
COUNT settled numbers at random from WORKS (Sens,Mem or PA); no option shown, and the excerpt is cut off-centre so the place cannot be guessed from its middle.
Chapter openings are left out: a convention fixes them, not a reading.
python3 -I sample.py OUT READ NAME open 0   one more blind reading: the numbers settle.py leaves open, in the same form (NAME x1-..., x2-...)"""
import json, os, random, sys
O, D, NM, WK, N = sys.argv[1:6]; H = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(f'{H}/result.json')); C = json.load(open(f'{O}/chapters.json')); g = random.Random('20261224' + NM); WK = WK.split(',')
f = f'{D}/packets/{NM}'
if '--score' in sys.argv:
    want = json.load(open(f + '.json'))['want']; Y = {x['n']: x for x in json.load(open(sys.argv[-1]))}; pick = [r for r in R if r['n'] in want]; bad = []
    for r in pick:
        y = Y[r['n']]; o = y.get('objection'); w = C[r['chapter']]['words']; d = abs(y['i'] - r['i'])
        if d > 2: bad.append(r); print(r['n'], r['how'], r['rule'], r['i'], '“' + ' '.join(w[r['i']:r['i'] + 5]), '” | fresh', y['rule'], y['i'], '“' + y['w'], '” | better, says the fresh:', o and o['i'], '| script', r['script'], r['script_rule'], '| readers', r['readers'], r['third'], '|', r['greek'], '|', y['why'])
    k = [r for r in bad if (Y[r['n']].get('objection') or {}).get('i') is not None and abs(Y[r['n']]['objection']['i'] - r['i']) <= 2]
    print(f"{NM}: same word {sum(Y[r['n']]['i'] == r['i'] for r in pick)}, within 2 {len(pick) - len(bad)}, apart {len(bad)} of {len(pick)} ({100 * len(bad) / len(pick):.0f}%); of the {len(bad)} apart, the fresh reader’s own better word is ours on {len(k)}"); sys.exit()
OPEN = WK == ['open']; pool = [r for r in R if r['how'] == 'open' and r['n'] not in ('469a25', '469a27', '437a19', '651b20', '664a12', '667b10', '672b10', '673a32', '673b1')] if OPEN else [r for r in R if r['work'] in WK and r['how'] not in ('open', 'chapter opening', 'chapter edge', 'by hand') and r['chapter'] == r['greek_chapter']]; pick = pool if OPEN else g.sample(pool, int(N)); pick.sort(key=R.index); out = []
for r in pick:
    c = C[r['chapter']]; W = c['words']; L = [x[0] for x in c['greek']]; j = L.index(r['n']); q = 120 if r['top'] or r['script_rule'] in ('R4', 'R5') else 60; lo = max(0, r['i'] - g.randint(q, q + 70)); hi = min(len(W), r['i'] + g.randint(q, q + 70)); e, p = '', c['wstart'][lo]
    for i in range(lo, hi): e += c['raw'][p:c['wstart'][i]] + (f'‹{i}›' if i % 5 == 0 else ''); p = c['wstart'][i]
    e += c['raw'][p:c['wend'][hi - 1]]; s = c['greek'][j][3]
    out.append('\n'.join([f"## {r['n']}   ({r['chapter']}){'   COLUMN START' if r['top'] else ''}", ''] + [('* ' if q == j else '  ') + f'{L[q]}  {c["greek"][q][1]}' for q in range(max(0, j - 5), min(len(L), j + 5))] + ['', f'Sentence count: [s {s[0]}/{s[1]}]', '', ('… ' if lo else '') + e + (' …' if hi < len(W) else ''), '']))
open(f + '.md', 'w').write('\n'.join(out)); json.dump(dict(want=[r['n'] for r in pick], chapter={r['n']: r['chapter'] for r in pick}, words={r['chapter']: C[r['chapter']]['words'] for r in pick}), open(f + '.json', 'w')); print(NM, len(out), 'of', len(pool), sum(map(len, out)))
