"""The review page: BEKKER_DIST=DIST python3 -I page.py OUT PAGE.html     cards.json says which numbers, in which groups and order.
page.html is the template of the other Bekker review pages (its scan mark left out)."""
import json, os, re, sys
O, F = sys.argv[1:3]; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import lookup
R = {r['n']: r for r in json.load(open(f'{H}/result.json'))}; C = json.load(open(f'{O}/chapters.json')); K = json.load(open(f'{H}/cards.json')); D = []
NAME = dict(Sens='Sense and Sensibilia, Beare', Mem='On Memory, Beare', Somn='On Sleep, Beare', Insomn='On Dreams, Beare', DivSomn='On Divination in Sleep, Beare', Long='On Length of Life, Ross', Juv='On Youth, Old Age and Respiration, Ross', MA='Movement of Animals, Farquharson', IA='Progression of Animals, Farquharson', PA='Parts of Animals, Ogle')
for g in K['groups']:
    for q, x in enumerate(g['cards']):
        n, a, b = x; r = R[n]; k = r['chapter']; c = C[k]; W = c['words']; G = list({y[0]: y for q_ in C if q_.rsplit('.', 1)[0] == k.rsplit('.', 1)[0] for y in C[q_]['greek']}.values()); L = [y[0] for y in G]; j = L.index(n); wk, bk, ch = k.split('.'); lo, hi = max(0, min(a, b) - 34), min(len(W), max(a, b) + 32); num = lambda l: re.sub(r'^\d+[ab]', '', l); w = []
        for i in range(lo, hi): w.append([c['raw'][c['wend'][i - 1] if i > lo else c['wstart'][i]:c['wstart'][i]], c['raw'][c['wstart'][i]:c['wend'][i]], i])
        t = lambda i: c['raw'][c['wstart'][i]:c['wend'][min(i + 4, len(W) - 1)]].replace('\n', ' ')
        D.append(dict(id=n, work=wk, tr=NAME[wk] + ' · ' + (f'book {bk}, ch. {ch}' if wk == 'PA' else f'ch. {ch}'), ln=num(n), greek=G[j][1], before=[dict(n=num(G[z][0]), t=G[z][1]) for z in range(max(0, j - 4), j)], after=[dict(n=num(G[z][0]), t=G[z][1]) for z in range(j + 1, min(len(G), j + 4))], w=w, a=[a, t(a)], b=[b, t(b)], head=[g['head'], g['text']] if q == 0 else None))
LX, tot, hit, miss = lookup.build(D); js = lambda x: json.dumps(x, ensure_ascii=False).replace('<', '\\u003c'); s = open(f'{H}/page.html', encoding='utf-8').read()
for k, v in (('/*TITLE*/', K['title']), ('/*SEARCH*/', K['search']), ('/*LEAD*/', K['lead']), ('/*D*/', js(D)), ('/*LX*/', js(LX))): s = s.replace(k, v)
open(F, 'w', encoding='utf-8').write(s); print(len(D), 'cards;', tot, 'Greek words,', hit, 'with an entry; none for', list(miss)[:20])
