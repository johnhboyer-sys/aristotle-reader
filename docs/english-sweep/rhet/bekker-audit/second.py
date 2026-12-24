"""Two more blind readings of every number that had been in dispute, one by another model: python3 -I second.py OUT READ HERE SLOT pack PARTS | show
pack   packets y1.. : excerpts cut at random, no hint of any place; brief BRIEF2.md (the managing session's, with the R7 count written out)
       answers yN-p.json (a fresh reader of the audit's model), yN-q.json (the second model)
show   where neither new reading is within two words of the settled word: every reading, both reasons, the text. These are settled by hand in fixes.json:
       R7 in play, by the count of own and earlier words, a tie staying; else only if another place has more of all the readings."""
import glob, json, random, re, sys
O, D, H, SL, MODE = sys.argv[1:6]; C = json.load(open(f'{O}/chapters.json')); R = json.load(open(f'{H}/{SL}/result.json')); g = random.Random(11)
col = lambda n: bool(re.search(r'[ab]1$', n)); AGAIN = {'1361b20', '1404a20'} if SL == 'english' else set()      # agreed by two, challenged in an end check
pool = [r for r in R if not col(r['n']) and r['how'] not in ('open', 'unsettled') and (r['how'] in ('reread', 'three') or abs(r['readers'][0] - r['readers'][1]) > 2 or r['n'] in AGAIN)]
def text(c, lo, hi, marks={}):
    e, p = '', c['wstart'][lo]
    for i in range(lo, hi): e += c['raw'][p:c['wstart'][i]] + marks.get(i, '') + (f'‹{i}›' if i % 5 == 0 else ''); p = c['wstart'][i]
    return e + c['raw'][p:c['wend'][hi - 1]]
def greek(c, n, a, b):
    L = [x[0] for x in c['greek']]; j = L.index(n); s = c['greek'][j][3]; return [('* ' if q == j else '  ') + f'{L[q]}  {c["greek"][q][1]}' + (f'  [s {s[0]}/{s[1]}]' if q == j else '') for q in range(max(0, j - a), min(len(L), j + b + 1))]
if MODE == 'pack':
    N = int(sys.argv[6])
    for q in range(N):
        rs = pool[q * len(pool) // N:(q + 1) * len(pool) // N]; bl = []
        for r in rs:
            c = C[r['chapter']]; W = c['words']; lo, hi = max(0, r['i'] - g.randint(55, 110)), min(len(W), r['i'] + g.randint(55, 110)); bl.append('\n'.join([f"## {r['n']}   (chapter {r['chapter']})", ''] + greek(c, r['n'], 4, 4) + ['', ('… ' if lo else '') + text(c, lo, hi) + (' …' if hi < len(W) else ''), '']))
        open(f'{D}/packets/y{q + 1}.md', 'w').write('\n'.join(bl)); json.dump([r['n'] for r in rs], open(f'{D}/packets/y{q + 1}.json', 'w')); print(f'y{q + 1}', len(rs), sum(map(len, bl)))
else:
    load = lambda z: {x['n']: x for f in glob.glob(f'{D}/answers/y[0-9]-{z}.json') for x in json.load(open(f))}; P, Q = load('p'), load('q'); assert set(P) == set(Q); hold = one = 0
    seen = {n: [x['i'] for z in ('s1', 's2') for f in glob.glob(f'{D}/answers/{z}-d.json') for x in json.load(open(f)) if x['n'] == n] for n in P}
    for r in R:
        n, i = r['n'], r['i']
        if n not in P: continue
        p, q = P[n], Q[n]; a, b = abs(p['i'] - i) <= 2, abs(q['i'] - i) <= 2
        if a and b: hold += 1; continue
        if a or b: one += 1; continue
        ws = r['readers'] + seen[n] + [p['i'], q['i']]; c = C[r['chapter']]; m = {}
        for v, t in ((i, '[SETTLED]'), (p['i'], '[P]'), (q['i'], '[Q]')): m[v] = m.get(v, '') + t
        print(f"\n=== {n} {r['chapter']} {r['how']} {r['rule']} {i} | p {p['rule']} {p['i']} | q {q['rule']} {q['i']} | readings {ws}\n   settled: {r['why']}\n   p: {p['why']}\n   q: {q['why']}"); print('\n'.join('   ' + x for x in greek(c, n, 2, 1))); print('   ' + text(c, max(0, min(m) - 20), min(len(c['words']), max(m) + 24), m))
    print(f'\n{len(P)} read; both on the settled word {hold}, one of them {one}, neither {len(P) - hold - one}; p apart {sum(abs(P[r["n"]]["i"] - r["i"]) > 2 for r in R if r["n"] in P)}, q apart {sum(abs(Q[r["n"]]["i"] - r["i"]) > 2 for r in R if r["n"] in P)}')
