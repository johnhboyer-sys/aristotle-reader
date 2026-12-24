"""The live numbers of a translation against the script (every stop) and a blind sample: python3 -I measure.py OUT READ PREFIX [--score]
Sample: 30 printed marks and 30 spaced-out estimates at random -> packet PREFIXs0, for two readers (a, b)."""
import json, random, sys
O, RD, PX = sys.argv[1:4]; T = json.load(open(f'{O}/ticks.json')); C = json.load(open(f'{O}/chapters.json')); base, n = {}, 0
for k in C: base[k] = n; n += len(C[k]['words'])
def live(t):
    """the live word counted from the line's own chapter (outside it, if the number stands in another), and whether it is printed"""
    if t['live'] is not None: return t['live'], bool(t['real'])
    e = t.get('live_elsewhere')
    if not e: return None, False
    b, c = e[0].split('.'); k = next(k for k in C if k.split('.')[0] == b and c.split('-')[0] in k.split('.')[1].split('-')); return base[k] + e[1] - base[t['chapter']], bool(e[2])
def tell(lab, d):
    a = [abs(x) for x in d]; print(f"{lab}: {len(a)}; same word {sum(x == 0 for x in a)}, 1-2 {sum(1 <= x <= 2 for x in a)}, 3-5 {sum(3 <= x <= 5 for x in a)}, 6-11 {sum(6 <= x <= 11 for x in a)}, over 11 {sum(x > 11 for x in a)}, furthest {max(a)}; within two {sum(x <= 2 for x in a)} ({sum(x <= 2 for x in a) / len(a):.0%}); late by over two {sum(x > 2 for x in d)}, early {sum(x < -2 for x in d)}")
L = {t['bekker']: live(t) for t in T}; have = [t for t in T if L[t['bekker']][0] is not None and t['rules2'] is not None]
P = [t for t in have if L[t['bekker']][1]]; E = [t for t in have if not L[t['bekker']][1]]; dd = lambda ts: [L[t['bekker']][0] - t['rules2'] for t in ts]
print(len(T), 'numbers; no live number:', sum(L[t['bekker']][0] is None for t in T)); tell('live against the script, all', dd(have)); tell(' printed marks', dd(P)); tell('  column starts', dd([t for t in P if t['first']])); tell('  the others', dd([t for t in P if not t['first']])); tell(' estimates', dd(E))
name = f'{PX}s0'
if '--score' in sys.argv:
    ns = [n for n, _ in json.load(open(f'{RD}/packets/{name}.json'))]; A, B = ({y['n']: y for y in json.load(open(f'{RD}/answers/{name}-{x}.json'))} for x in 'ab'); by = {t['bekker']: t for t in T}
    tell('reader a against reader b', [A[n]['i'] - B[n]['i'] for n in ns])
    for lab, sel in (('printed', [n for n in ns if L[n][1]]), ('estimates', [n for n in ns if not L[n][1]])):
        near = lambda x: [min((x - r['i'] for r in (A[n], B[n])), key=abs) for n, x in [(n, L[n][0])]][0]
        for r, Y in (('a', A), ('b', B)): tell(f' live against reader {r}, {lab}', [L[n][0] - Y[n]['i'] for n in sel])
        tell(f' live against the nearer reader, {lab}', [min((L[n][0] - Y[n]['i'] for Y in (A, B)), key=abs) for n in sel]); tell(f' script against reader a, {lab}', [by[n]['rules2'] - A[n]['i'] for n in sel])
    sys.exit()
g = random.Random(20261227); pick = g.sample([t for t in P if L[t['bekker']][0] is not None], 30) + g.sample(E, 30); pick.sort(key=T.index); out = []
for t in pick:
    c = C[t['chapter']]; W = c['words']; G = [x[0] for x in c['greek']]; j = G.index(t['bekker']); m = t['rules2']; lo = max(0, m - g.randint(60, 130)); hi = min(len(W), m + g.randint(60, 130)); e, p = '', c['wstart'][lo]
    for i in range(lo, hi): e += c['raw'][p:c['wstart'][i]] + (f'‹{i}›' if i % 5 == 0 else ''); p = c['wstart'][i]
    e += c['raw'][p:c['wend'][hi - 1]]; s = c['greek'][j][4]
    out.append('\n'.join([f"## {t['bekker']}   (chapter {t['chapter']}){'   COLUMN START' if t['first'] else ''}", ''] + [('* ' if q == j else '  ') + f'{G[q]}  ' + ' '.join(c['greek'][q][1].split()[c['greek'][q][2]:]) for q in range(max(0, j - 4), min(len(G), j + 5))] + ['', f'Sentence count: [{s[0]}/{s[1]}]', '', ('… ' if lo else '') + e + (' …' if hi < len(W) else ''), '']))
open(f'{RD}/packets/{name}.md', 'w').write('\n'.join(out)); json.dump([[t['bekker'], t['chapter']] for t in pick], open(f'{RD}/packets/{name}.json', 'w')); json.dump({t['chapter']: C[t['chapter']]['words'] for t in pick}, open(f'{RD}/words/{name}.json', 'w')); print(name, len(out))
