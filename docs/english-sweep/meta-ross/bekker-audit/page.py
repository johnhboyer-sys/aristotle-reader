"""The ruling page: python3 -I page.py OUT DIST OUTFILE. Cards from result.json (`card`), in the look of the other Bekker pages.
Greek look-ups by lookup.py (docs/level-columns/taylor-page-3/lookup.py on claude/level-space, unchanged) on the site's own data in DIST."""
import json, os, re, sys, tempfile
O, DIST, F = sys.argv[1:4]; H = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(f'{H}/result.json')); C = json.load(open(f'{O}/chapters.json'))
RANK = {'unsettled': 0, 'R3, readers differ': 1, 'better word': 2, 'R3 doubted': 3, 'split': 9}
ALL = [g[:2] for c in C.values() for g in c['greek'] if not g[2]]; AT = {g[0]: i for i, g in enumerate(ALL)}      # the Greek runs on over chapter breaks
R5 = {'986b10': 645, '1059a35': 263}      # two of the eleven R5 lines whose fraction falls in the line before's English; B is the next clause
for r in R:
    if r['n'] in R5 and not r['card']: r['card'], r['other'] = 'R5', dict(i=R5[r['n']], by=0)
RANK['R5'] = 1
cards = sorted((r for r in R if r['card']), key=lambda r: (RANK[r['card']], -(r['other'].get('by') or 0), -abs(r['other']['i'] - r['i'])))
D = []
for r in cards:
    c = C[r['chapter']]; W = c['words']; raw = c['raw']; a, b = r['i'], r['other']['i']; num = lambda l: re.search(r'[ab](\d+)$', l).group(1)
    lo, hi = max(0, min(a, b) - 45), min(len(W), max(a, b) + 40); w = [[raw[c['wend'][i - 1]:c['wstart'][i]] if i > lo else '', raw[c['wstart'][i]:c['wend'][i]], i] for i in range(lo, hi)]
    if hi == len(W): w[-1][1] += raw[c['wend'][-1]:].rstrip()
    say = lambda i: ' '.join(raw[c['wstart'][i]:c['wend'][min(i + 4, len(W) - 1)]].split())
    ctx = lambda q: [dict(n=num(g[0]), t=g[1]) for g in q]
    D.append(dict(id=r['n'], tr=f"Meta/Ross · ch. {r['chapter']}", ln=num(r['n']), greek=r['greek'], prev='', next='', before=ctx(ALL[max(0, AT[r['n']] - 4):AT[r['n']]]), after=ctx(ALL[AT[r['n']] + 1:AT[r['n']] + 4]), w=w, a=[a, say(a)], b=[b, say(b)]))
src = open(f'{H}/lookup.py', encoding='utf-8').read(); src = re.sub(r'DIST="[^"]+"', f'DIST={DIST + "/"!r}', src).replace('{"ENross":"EN"', '{**{d["id"]:"Meta" for d in CARDS},"ENross":"EN"').replace('w0=d["id"].split("-")[0]', 'w0=d["id"]')
with tempfile.TemporaryDirectory() as t:
    open(f'{t}/index.html', 'w', encoding='utf-8').write('const D = ' + json.dumps(D, ensure_ascii=False) + ';\n'); src = re.sub(r'HERE=os[^\n]+', f'HERE={t + "/"!r}', src)
    src = src.replace('("Meta","Phys","EN","Top","Pol")', '("Meta","Phys","EN","Top")'); G = dict(__name__='lookup', __file__=f'{t}/lookup.py', CARDS=D); exec(compile(src, 'lookup.py', 'exec'), G); _, LX, tot, hit, miss = G['main']()
js = lambda x: json.dumps(x, ensure_ascii=False).replace('</', '<\\/'); s = open(f'{H}/page-template.html', encoding='utf-8').read()
U = [r['n'] for r in cards if r['card'] in ('unsettled', 'split')]
intro = 'A is where the rules put the line’s number. B is where the AI readers would put it.' + (f' On {", ".join(U)} the readers could not decide.' if U else '') + ' On 986b10 and 1059a35 B is the start of the next clause: the rule for a short sentence ending gives A on eleven lines like these.' + ' Tap a Greek word for its parse and definition.'
for k, v in (('/*DATA*/[]', js(D)), ('/*LX*/{}', js(LX)), ('/*INTRO*/', intro), ('/*N*/', str(len(D)))): assert k in s, k; s = s.replace(k, v)
open(F, 'w', encoding='utf-8').write(s); print(len(D), 'cards;', tot, 'Greek words,', hit, 'with an entry; without:', dict(miss)); [print(d['id'], r['card'], '| A', d['a'][1], '| B', d['b'][1]) for d, r in zip(D, cards)]
