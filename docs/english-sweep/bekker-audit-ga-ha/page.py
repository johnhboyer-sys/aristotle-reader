"""The ruling page for both works: python3 -I page.py READ DIST OUTFILE. Adapted from meta-ross/bekker-audit/page.py; Greek look-ups by lookup.py (docs/level-columns/taylor-page-3/lookup.py, unchanged)
on the site's own data in DIST. Cards: a question for each pattern in a rule; numbers left open; numbers where at least two readings name another word than the rules'."""
import glob, json, os, re, sys, tempfile, unicodedata
READ, DIST, F = sys.argv[1:4]; H = os.path.dirname(os.path.abspath(__file__)); WK = ('GA', 'HA'); NAME = dict(GA='Gen. An., Platt', HA='Hist. An., Thompson')
R = {w: json.load(open(f'{H}/{w}/result.json')) for w in WK}; C = {w: json.load(open(f'{READ}/{w}/chapters.json'))['chapters'] for w in WK}; COL = re.compile(r'[ab]1$')
ALL = {w: [g[:2] for c in C[w].values() for g in c['greek'] if not g[2]] for w in WK}; AT = {w: {g[0]: i for i, g in enumerate(ALL[w])} for w in WK}
said = {}
for w in WK:
    for f in sorted(glob.glob(f'{READ}/{w}/answers/*.json')):
        for x in json.load(open(f)): said.setdefault(x['n'], []).append(x)
def backing(r, o): return sum(any(abs(y['i'] - o) <= 2 for y in [x] + [x[k] for k in ('objection', 'better') if x.get(k)]) for x in said[r['n']])
single = []; pat = dict(R5=[], open=[], R4=[], R3=[], R3one=[])
for w in WK:
    for r in R[w]:
        r['w'] = w; r['b'] = None
        if r['how'] in ('chapter opening', 'seam') or r.get('dropped'): continue
        first = C[w][r['chapter']]['greek'][0][0] == r['n']
        if first and r['i'] > 2 and not r['untranslated'] and not (r['better'] and r['better']['i'] > 2): r['b'] = 0; pat['open'].append(r); continue
        if r['how'] == 'unsettled': r['b'] = r['better']['i']; single.append(r); continue
        if r['rule'] == 'R3 overruled':
            if r['how'] == 'two, against R3': pat['R3'].append(r)
            continue
        if not r['better'] or abs(r['better']['i'] - r['i']) <= 2 or backing(r, r['better']['i']) < 2: continue
        r['b'] = r['better']['i']
        (pat['R5'] if r['rule'] == 'R5' else pat['R4'] if r['rule'] == 'R4' else pat['R3one'] if COL.search(r['n']) else single).append(r)
D = []
def card(r, a, b, **kw):
    w = r['w']; c = C[w][r['chapter']]; W = c['words']; raw = c['raw']; num = lambda l: re.search(r'[ab](\d+\w*)$', l).group(1); lo, hi = max(0, min(a, b) - 45), min(len(W), max(a, b) + 40)
    txt = [[raw[c['wend'][i - 1]:c['wstart'][i]] if i > lo else '', raw[c['wstart'][i]:c['wend'][i]], i] for i in range(lo, hi)]
    if hi == len(W): txt[-1][1] += raw[c['wend'][-1]:].rstrip()
    say = lambda i: ' '.join(raw[c['wstart'][i]:c['wend'][min(i + 4, len(W) - 1)]].split()); ctx = lambda q: [dict(n=num(g[0]), t=g[1]) for g in q]; j = AT[w][r['n']]
    D.append(dict(dict(id=r['n'], key=r['n'], tr=f"{NAME[w]} · ch. {r['chapter']}", ln=num(r['n']), greek=r['greek'], prev='', next='', before=ctx(ALL[w][max(0, j - 4):j]), after=ctx(ALL[w][j + 1:j + 4]), w=txt, a=[a, say(a)], b=[b, say(b)], work=w), **kw))
POST = 'δε γαρ μεν ουν τε γε δη αρα τοινυν μεντοι αν που δητα τοι γουν δηπου'.split(); bare = lambda t: re.sub('[^α-ω]', '', ''.join(x for x in unicodedata.normalize('NFD', t.lower()) if not unicodedata.combining(x)))
def closing(r):      # how many words, postpositives apart, close the last sentence
    m = re.search('[.\u00b7\u0387;\u037e]', r['greek']); return sum(bare(x) not in POST for x in r['greek'][:m.start()].split()) if m else 0
NR5 = sum(r['rule'] == 'R5' and 3 <= closing(r) <= 4 and not r['untranslated'] for w in WK for r in R[w]); NR4 = sum(r['rule'] == 'R4' for w in WK for r in R[w]); print('R5 with 3-4 closing words', NR5, [(r['n'], closing(r), r['better'] and r['better']['i']) for w in WK for r in R[w] if r['rule'] == 'R5'], 'R4', NR4)
pick = lambda rs, n: next((r for r in rs if r['n'] == n), rs[0]); num = lambda k: len(pat[k]); ncol = sum(bool(COL.search(r['n'])) for w in WK for r in R[w])
q = [('R5', '738b15', f"A line opens with three or four words that close the last sentence. The rule goes by the fraction (A). On {num('R5')} of the {NR5} such lines the readers found that this falls in the line before’s English. Should the number go to the next clause instead (B)?"),
     ('R4', '515a35', f"A line’s opening words come late in the English, so the rule goes by the fraction (A). On {num('R4')} of {NR4} such lines the readers would rather have the first words of the line that stand together (B). Should B be the rule?"),
     ('open', '778a16', f"A line opens a chapter, but the English puts other words first. The rules name a later word (A). Should the number stand on the chapter’s first word instead (B)? {num('open')} lines."),
     ('R3', '732a1', f"A column’s first line. On {num('R3')} of {ncol} column starts both blind readers turned down the fraction’s word (A) and agreed on another (B), mostly the line’s own first word. The proposed file has B there. Should every column start follow the line’s own first words, like any other line?")]
for k, (p, ex, ask) in enumerate(q):
    if not pat[p]: continue
    r = pick(pat[p], ex); a, b = (r['script'], r['i']) if p == 'R3' else (r['i'], r['b']); card(r, a, b, id='rule-' + p, ask=ask, key=r['n'], **({'part': 'The rules'} if not D else {}))
rank = lambda r: (r['how'] != 'unsettled', -backing(r, r['b']) / len(said[r['n']]), -abs(r['b'] - r['i']))
n0 = len(D)
for r in sorted(single, key=rank): card(r, r['i'], r['b'], **({'part': 'Single numbers'} if len(D) == n0 else {}))
n1 = len(D); rest = sorted(pat['R5'] + pat['R4'] + pat['open'] + pat['R3one'], key=lambda r: (r['w'], AT[r['w']][r['n']]))
for r in rest: card(r, r['i'], r['b'], **({'part': 'The lines behind the questions above. Skip these unless you want to settle them one by one.'} if len(D) == n1 else {}))
src = open(f'{H}/lookup.py', encoding='utf-8').read(); src = re.sub(r'DIST="[^"]+"', f'DIST={DIST + "/"!r}', src).replace('{"ENross":"EN"', '{**{d["id"]:d["work"] for d in CARDS},"ENross":"EN"').replace('w0=d["id"].split("-")[0]', 'w0=d["id"]')
with tempfile.TemporaryDirectory() as t:
    open(f'{t}/index.html', 'w', encoding='utf-8').write('const D = ' + json.dumps(D, ensure_ascii=False) + ';\n'); src = re.sub(r'HERE=os[^\n]+', f'HERE={t + "/"!r}', src)
    src = src.replace('("Meta","Phys","EN","Top","Pol")', '("Meta","Phys","EN","Top")'); G = dict(__name__='lookup', __file__=f'{t}/lookup.py', CARDS=D); exec(compile(src, 'lookup.py', 'exec'), G); _, LX, tot, hit, miss = G['main']()
js = lambda x: json.dumps(x, ensure_ascii=False).replace('</', '<\\/'); s = open(f'{H}/page-template.html', encoding='utf-8').read()
U = [r['n'] for r in single if r['how'] == 'unsettled']
intro = f'A is where the rules put the line’s number. B is where the AI readers would put it. {n0} questions about the rules come first, then {n1 - n0} single numbers.' + (f' On {", ".join(U)} the rules allow either.' if U else '') + ' Tap a Greek word for its parse and definition.'
for k, v in (('/*DATA*/[]', js(D)), ('/*LX*/{}', js(LX)), ('/*INTRO*/', intro), ('/*N*/', str(len(D)))): assert k in s, k; s = s.replace(k, v)
open(F, 'w', encoding='utf-8').write(s); print(len(D), 'cards:', n0, 'rules,', n1 - n0, 'single,', len(D) - n1, 'behind;', tot, 'Greek words,', hit, 'with an entry; without:', dict(miss)); print({k: [r['n'] for r in v] for k, v in pat.items()}); [print(d['id'], '| A', d['a'][1], '| B', d['b'][1]) for d in D]
