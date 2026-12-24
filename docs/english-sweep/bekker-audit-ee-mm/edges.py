"""Chapters that our Greek and the English divide at different points, by the word links: python3 -I edges.py OUT
Prints every chapter edge with English left unlinked beside it, or Greek lines with no English, for a person to read."""
import json, sys
O = sys.argv[1]; C = json.load(open(f'{O}/chapters.json')); T = {t['bekker'] for t in json.load(open(f'{O}/ticks.json'))}; ks = list(C)
for p, k in zip(ks, ks[1:]):
    if p.rsplit('.', 1)[0] != k.rsplit('.', 1)[0]: continue
    a, c = C[p], C[k]; n = len(a['words']); last = max(map(int, a['links']), default=0); first = min(map(int, c['links']), default=0); L = [g[0] for g in a['greek']]; M = [g[0] for g in c['greek']]
    ml = [l for l in L[-4:] if not any(l in v for v in a['links'].values())]; mf = [l for l in M[:4] if not any(l in v for v in c['links'].values())]
    if n - 1 - last > 4 or first > 4 or ml or mf:
        print('##', p, '|', k, 'unlinked at the end', n - 1 - last, 'at the head', first, 'lines with no English', ml, mf); show = lambda W, r: ' '.join(f'{i}:{W[i]}' if i % 5 == 0 else W[i] for i in r)
        for g in a['greek'][-3:] + c['greek'][:4]: print('  ', '*' if g[0] in T else ' ', g[0], g[1], f'(from word {g[2]})' if g[2] else '')
        print('   END ', show(a['words'], range(max(0, n - max(18, n - last + 8)), n))); print('   HEAD', show(c['words'], range(0, min(len(c['words']), max(18, first + 8)))))
