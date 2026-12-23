"""One more blind reading of a list of numbers: python3 -I blind.py OUT AUD RESULT.json NAMES.json LETTER PARTS      writes packets LETTER1, LETTER2 ...
No options, no reasons; the excerpt is cut off-centre."""
import json, random, sys
O, A, RF, NF, LT, N = sys.argv[1:6] + [int(sys.argv[6])]; R = {r['n']: r for r in json.load(open(RF))}; ns = [n for n in R if n in json.load(open(NF))]; C = json.load(open(f'{O}/chapters.json')); g = random.Random(LT + str(len(ns))); out = []
for n in ns:
    r = R[n]; c = C[r['chapter']]; L = [x[0] for x in c['greek']]; j = L.index(n); s = c['greek'][j][3]; at = sum(len(x[4]) for x in c['greek'][:j]); sent = [w for _, ws in c['tok'][max(0, at - s[0]):at - s[0] + s[1]] for w in ws]
    lo = max(0, r['i'] - g.randint(50, 110)); hi = min(len(c['words']), r['i'] + g.randint(50, 110)); near = lambda w: abs(w - r['i']) < 220
    if n.endswith(('a1', 'b1')) or r['rule'] in ('R4', 'R5'): lo = max(0, min([lo] + [w - 6 for w in sent if near(w)])); hi = min(len(c['words']), max([hi] + [w + 8 for w in sent if near(w)]))      # the fraction needs the whole sentence
    e, p = '', c['wstart'][lo]
    for i in range(lo, hi): e += c['raw'][p:c['wstart'][i]] + (f'‹{i}›' if i % 5 == 0 else ''); p = c['wstart'][i]
    e += c['raw'][p:c['wend'][hi - 1]]
    out.append('\n'.join([f"## {n}   (chapter {r['chapter']}){'   COLUMN START' if n.endswith(('a1', 'b1')) else ''}", ''] + [('* ' if q == j else '  ') + f'{L[q]}  {c["greek"][q][1]}' for q in range(max(0, j - 4), min(len(L), j + 4))] + ['', f'Sentence count: [{s[0]}/{s[1]}]', '', ('… ' if lo else '') + e + (' …' if hi < len(c['words']) else ''), '']))
for k in range(N):
    a, b = k * len(ns) // N, (k + 1) * len(ns) // N; open(f'{A}/packets/{LT}{k + 1}.md', 'w').write('\n'.join(out[a:b])); json.dump(ns[a:b], open(f'{A}/packets/{LT}{k + 1}.json', 'w')); print(f'{LT}{k + 1}', b - a, sum(map(len, out[a:b])))
