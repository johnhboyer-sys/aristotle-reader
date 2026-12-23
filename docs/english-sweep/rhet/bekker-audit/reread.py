"""After the end check: the numbers one deciding reader settled miss far more often than the ones two blind readers agreed on, so they are all read again.
python3 -I reread.py OUT READ HERE SLOT blind PARTS   packets u1.. : blind excerpts, no options, for a fresh reader (answers u1-e.json)
python3 -I reread.py OUT READ HERE SLOT again         packet w1: where that reader stands over two words from the settled word, one more blind reader (answer w1-g.json)
settle.py then lets three readings within two words of each other carry it."""
import glob, json, random, re, sys
O, D, H, SL, MODE = sys.argv[1:6]; C = json.load(open(f'{O}/chapters.json')); g = random.Random(7)
def block(n, k, lo, hi):
    c = C[k]; L = [x[0] for x in c['greek']]; j = L.index(n); W = c['words']; lo, hi = max(0, lo), min(len(W), hi); e, p = '', c['wstart'][lo]; s = c['greek'][j][3]
    for i in range(lo, hi):
        e += c['raw'][p:c['wstart'][i]] + (f'‹{i}›' if i % 5 == 0 else ''); p = c['wstart'][i]
    e += c['raw'][p:c['wend'][hi - 1]]
    return [f"## {n}   (chapter {k}){'   COLUMN START' if n.endswith(('a1', 'b1')) else ''}", ''] + [('* ' if q == j else '  ') + f'{L[q]}  {c["greek"][q][1]}' for q in range(max(0, j - 4), min(len(L), j + 5))] + ['', f'[s {s[0]}/{s[1]}]', '', ('… ' if lo else '') + e + (' …' if hi < len(W) else ''), '']
def put(name, bl, ns): open(f'{D}/packets/{name}.md', 'w').write('\n'.join(bl)); json.dump(ns, open(f'{D}/packets/{name}.json', 'w')); print(name, len(ns), sum(map(len, bl)))
if MODE == 'blind':
    R = [r for r in json.load(open(f'{H}/{SL}/result.json')) if r['how'] in ('third', 'R3 third')]; N = int(sys.argv[6])
    for q in range(N):
        rs = R[q * len(R) // N:(q + 1) * len(R) // N]; put(f'u{q + 1}', ['\n'.join(block(r['n'], r['chapter'], r['i'] - g.randint(55, 110), r['i'] + g.randint(55, 110))) for r in rs], [r['n'] for r in rs])
else:
    E = {x['n']: x for f in sorted(glob.glob(f'{D}/answers/u[0-9]-e.json')) for x in json.load(open(f))}; TH = {x['n']: x for f in glob.glob(f'{D}/answers/t[123][0-9]-c.json') for x in json.load(open(f))}; R = {r['n']: r for r in json.load(open(f'{H}/{SL}/result.json'))}
    ns = [n for n in E if abs(E[n]['i'] - TH[n]['i']) > 2]; put('w1', ['\n'.join(block(n, R[n]['chapter'], TH[n]['i'] - g.randint(60, 110), TH[n]['i'] + g.randint(60, 110))) for n in ns], ns)
