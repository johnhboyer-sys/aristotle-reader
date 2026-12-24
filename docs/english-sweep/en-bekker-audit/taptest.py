"""John's own lines for a reader of a second model, blind: python3 -I taptest.py OUT READ PREFIX HERE NAME [--score] -> packet PREFIXtap. He is the outside test of which model is nearer him on these lines."""
import json, random, sys
O, RD, PX, H, NAME = sys.argv[1:6]; L = lambda p: json.load(open(p)); C = L(f'{O}/chapters.json'); TAP = L(f'{O}/taps.json'); T = [t for t in L(f'{O}/ticks.json') if t['bekker'] in TAP]; g = random.Random(17); name = f'{PX}tap'
if '--score' in sys.argv:
    off = lambda i, n: min(abs(i - j) for j in TAP[n]['any']); Y = {y['n']: y for y in L(f'{RD}/answers/{name}-e.json')}; F = {x['n']: x for b in range(1, 11) for x in L(f'{O}/first-{b}.json')}; ns = [t['bekker'] for t in T]
    print(NAME, len(ns), 'taps; within two words: reader a', sum(off(F[n]['a']['i'], n) <= 2 for n in ns), 'reader b', sum(off(F[n]['b']['i'], n) <= 2 for n in ns), 'second model', sum(off(Y[n]['i'], n) <= 2 for n in ns), 'script every stop', sum(t['rules2'] is not None and off(t['rules2'], t['bekker']) <= 2 for t in T))
    print('  second model off', [(n, TAP[n]['i'], Y[n]['i'], F[n]['a']['i'], F[n]['b']['i']) for n in ns if off(Y[n]['i'], n) > 2], '(number, John, it, a, b)'); sys.exit()
out = []
for t in T:
    c = C[t['chapter']]; W = c['words']; G1 = [x[0] for x in c['greek']]; j = G1.index(t['bekker']); m = TAP[t['bekker']]['i']; lo = max(0, m - g.randint(60, 130)); hi = min(len(W), m + g.randint(60, 130)); e, p = '', c['wstart'][lo]
    for i in range(lo, hi): e += c['raw'][p:c['wstart'][i]] + (f'‹{i}›' if i % 5 == 0 else ''); p = c['wstart'][i]
    e += c['raw'][p:c['wend'][hi - 1]]; s = c['greek'][j][4]
    out.append('\n'.join([f"## {t['bekker']}   (chapter {t['chapter']}){'   COLUMN START' if t['first'] else ''}", ''] + [('* ' if q == j else '  ') + f'{G1[q]}  ' + ' '.join(c['greek'][q][1].split()[c['greek'][q][2]:]) for q in range(max(0, j - 4), min(len(G1), j + 5))] + ['', f'Sentence count: [{s[0]}/{s[1]}]', '', ('… ' if lo else '') + e + (' …' if hi < len(W) else ''), '']))
open(f'{RD}/packets/{name}.md', 'w').write('\n'.join(out)); json.dump([[t['bekker'], t['chapter']] for t in T], open(f'{RD}/packets/{name}.json', 'w')); json.dump({t['chapter']: C[t['chapter']]['words'] for t in T}, open(f'{RD}/words/{name}.json', 'w')); print(name, len(out), sum(map(len, out)))
