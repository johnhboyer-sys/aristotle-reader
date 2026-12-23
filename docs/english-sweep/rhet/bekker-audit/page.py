"""The ruling page: DIST=... python3 -I page.py OUTROOT HERE FILE   (template: the other Bekker review pages; lookup data by lookup.py)
Cards are the numbers settle.py leaves `open` or `unsettled`, in the order of HERE/cards.json if it is there ([{"slot", "n", "b": word number}], b optional)."""
import json, os, re, sys
O, H, F = sys.argv[1:4]; sys.path.insert(0, H); import lookup
NAME = dict(ross='Roberts', english='Freese'); R = {}; C = {}
for s in NAME:
    if os.path.exists(f'{H}/{s}/result.json'): R[s] = {r['n']: r for r in json.load(open(f'{H}/{s}/result.json'))}; C[s] = json.load(open(f'{O}/{s}/chapters.json'))
want = [(s, n) for s in R for n, r in R[s].items() if r['how'] in ('open', 'unsettled')]; order = json.load(open(f'{H}/cards.json')) if os.path.exists(f'{H}/cards.json') else [dict(slot=s, n=n) for s, n in want]
assert sorted(want) == sorted((o['slot'], o['n']) for o in order), (set(want) ^ {(o['slot'], o['n']) for o in order}); D = []
for o in order:
    s, n = o['slot'], o['n']; r = R[s][n]; c = C[s][r['chapter']]; W = c['words']; G = list({g[0]: g for k in C[s] for g in C[s][k]['greek']}.values()); L = [g[0] for g in G]; j = L.index(n); a, b = r['i'], o.get('b') if o.get('b') is not None else r['better']['i']
    lo, hi = max(0, min(a, b) - 45), min(len(W), max(a, b) + 45); num = lambda l: re.sub(r'^\d+[ab]', '', l); raw = lambda i: c['raw'][c['wstart'][i]:c['wend'][i]]
    D.append(dict(id=f'{NAME[s].lower()}-{n}', n=n, tr=f"Rhet/{NAME[s]} · {'I II III'.split()[int(r['chapter'][0]) - 1]}.{r['chapter'][2:]}", ln=num(n), greek=G[j][1], before=[dict(n=num(L[q]), t=G[q][1]) for q in range(max(0, j - 4), j)], after=[dict(n=num(L[q]), t=G[q][1]) for q in range(j + 1, min(len(L), j + 4))],
        w=[['' if i == lo else c['raw'][c['wend'][i - 1]:c['wstart'][i]], raw(i), i] for i in range(lo, hi)], a=[a, ' '.join(W[a:a + 4])], b=[b, ' '.join(W[b:b + 4])]))
    if o.get('h'): D[-1].update(h=o['h'], p=o['p'])
    assert a != b and lo <= a < hi and lo <= b < hi
LX, tot, hit, miss = lookup.table(D); js = lambda x: json.dumps(x, ensure_ascii=False).replace('<', '\\u003c'); t = open(f'{H}/page-template.html', encoding='utf-8').read()
intro = open(f'{H}/page-intro.txt', encoding='utf-8').read().strip() if os.path.exists(f'{H}/page-intro.txt') else 'A is where the rules put it. B is where the AI readers put it. Tap a Greek word for its parse and definition.'
for k, v in (('/*DATA*/[]', js(D)), ('/*LX*/{}', js(LX)), ('/*N*/0', str(len(D))), ('<!--INTRO-->', intro)): assert t.count(k) == 1, k; t = t.replace(k, v)
open(F, 'w', encoding='utf-8').write(t); print(len(D), 'cards;', tot, 'Greek forms,', hit, 'found; not found:', list(miss)); [print(d['id'], '| A', d['a'], '| B', d['b']) for d in D]
