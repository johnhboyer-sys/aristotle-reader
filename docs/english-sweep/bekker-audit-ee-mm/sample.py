"""The end check: python3 -I sample.py OUT READ NAME WORKS COUNT      then      ... --score ANSWERS.json
COUNT settled numbers at random from WORKS (Sens,Mem or PA); no option shown, and the excerpt is cut off-centre so the place cannot be guessed from its middle.
Chapter openings are left out: a convention fixes them, not a reading.
python3 -I sample.py OUT READ NAME open 0   one more blind reading: the numbers settle.py leaves open, in the same form (NAME x1-..., x2-...)"""
import json, os, random, sys
O, D, NM, WK, N = sys.argv[1:6]; H = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(os.environ.get('RESULT') or f'{H}/result.json'));      # RESULT: the places as they stood before the check
C = json.load(open(f'{O}/chapters.json')); g = random.Random('20261224' + NM); WK = WK.split(',')
f = f'{D}/packets/{NM}'
if '--score' in sys.argv:
    want = json.load(open(f + '.json'))['want']; Y = {x['n']: x for x in json.load(open(sys.argv[-1]))}; pick = [r for r in R if r['n'] in want]
    strict = own = real = 0
    for r in pick:
        y = Y[r['n']]; o = (y.get('objection') or {}).get('i'); w = C[r['chapter']]['words']; d = abs(y['i'] - r['i'])
        if d <= 2: continue
        strict += 1; mine = o is not None and abs(o - r['i']) <= 2
        if r['over_r3'] and mine: own += 1; continue
        if r['over_r3'] and abs(y['i'] - r['rules_word']) <= 2: tag = 'R3’s word, no objection or another'
        else: tag = 'APART'; real += 1
        print(tag, r['n'], r['how'], r['rule'], r['i'], '“' + ' '.join(w[r['i']:r['i'] + 5]), '” | fresh', y['rule'], y['i'], '“' + y['w'], '” | its better', o, '| script', r['script'], r['script_rule'], '|', r['own'], '|', r['greek'], '|', y['why'][:140])
    n_ = len(pick); print(f"{NM}: over two words apart, by the word given {strict} of {n_} ({100 * strict / n_:.0f}%). Of these {own} are column starts where the fresh reader gives R3’s word and names ours as better; {strict - own - real} where it gives R3’s word and does not; {real} ({100 * real / n_:.0f}%) are on another place altogether"); sys.exit()
OPEN = WK == ['open']; pool = [r for r in R if r['how'] == 'open' and r['n'] not in ('469a25', '469a27', '437a19', '651b20', '664a12', '667b10', '672b10', '673a32', '673b1')] if OPEN else [r for r in R if r['work'] in WK and r['how'] not in ('open', 'chapter opening', 'chapter edge', 'by hand') and r['chapter'] == r['greek_chapter']]; import glob; seen = {n for q in glob.glob(f'{D}/packets/s*-*.json') if not q.endswith(f'/{NM}.json') for n in json.load(open(q))['want']}; pool = pool if OPEN else [r for r in pool if r['n'] not in seen]; pick = pool if OPEN else g.sample(pool, int(N)); pick.sort(key=R.index); out = []
for r in pick:
    c = C[r['chapter']]; W = c['words']; L = [x[0] for x in c['greek']]; j = L.index(r['n']); q = 120 if r['top'] or r['script_rule'] in ('R4', 'R5') else 60; lo = max(0, r['i'] - g.randint(q, q + 70)); hi = min(len(W), r['i'] + g.randint(q, q + 70)); e, p = '', c['wstart'][lo]
    for i in range(lo, hi): e += c['raw'][p:c['wstart'][i]] + (f'‹{i}›' if i % 5 == 0 else ''); p = c['wstart'][i]
    e += c['raw'][p:c['wend'][hi - 1]]; s = c['greek'][j][3]
    out.append('\n'.join([f"## {r['n']}   ({r['chapter']}){'   COLUMN START' if r['top'] else ''}", ''] + [('* ' if q == j else '  ') + f'{L[q]}  {c["greek"][q][1]}' for q in range(max(0, j - 5), min(len(L), j + 5))] + ['', f'Sentence count: [s {s[0]}/{s[1]}]', '', ('… ' if lo else '') + e + (' …' if hi < len(W) else ''), '']))
open(f + '.md', 'w').write('\n'.join(out)); json.dump(dict(want=[r['n'] for r in pick], chapter={r['n']: r['chapter'] for r in pick}, words={r['chapter']: C[r['chapter']]['words'] for r in pick}), open(f + '.json', 'w')); print(NM, len(out), 'of', len(pool), sum(map(len, out)))
