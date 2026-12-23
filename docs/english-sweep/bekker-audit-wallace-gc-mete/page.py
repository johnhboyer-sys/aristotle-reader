"""John's page: python3 -I page.py OUT_PREFIX TEMPLATE LOOKUP LXDIST OUTFILE
TEMPLATE is the page of the Smith audit (artifact 4VWTnJCA8wWrGFaubb6d9p, index.html), kept as it is but for the data, the Scan mark and the questions
on a rule. LOOKUP is docs/level-columns/rules-pilot/lookup.py of claude/level-space, which makes the parse and definition of every Greek word."""
import json, os, re, sys
P, TPL, LK, LXD, F = sys.argv[1:6]; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from works import W as WORKS
C, R = {}, {}
for K in WORKS: C[K] = json.load(open(f'{P}{K}/chapters.json')); R[K] = json.load(open(f'{H}/{K}/result.json'))
def half(w, said):      # the letters before `said` in a run joined by a dash
    a = re.search(r"[A-Za-z’'-]+", said).group(); return 0 if a.lower() == w.lower() or not w.lower().endswith('-' + a.lower()) else len(w) - len(a)
def card(K, r, a, b, back=48, on=48):
    c = C[K][r['chapter']]; W = c['words']; L = [g[0] for g in c['greek']]; j = L.index(r['n']); A, B = a[0], b[0]; lo, hi = max(0, min(A, B) - back), min(len(W), max(A, B) + on); out = []; cut = {i: h for i, w in (a, b) for h in [half(W[i], w)] if h}
    for i in range(lo, hi):
        g = c['raw'][c['wend'][i - 1] if i > lo else c['wstart'][i]:c['wstart'][i]]; w = c['raw'][c['wstart'][i]:c['wend'][i]]
        if i in cut: out += [[g, w[:cut[i]], i], ['', w[cut[i]:], i + .5]]
        else: out.append([g, w, i])
    pos = lambda q: q[0] + (.5 if half(W[q[0]], q[1]) else 0)
    def name(q):
        p = pos(q); k = next(k for k, x in enumerate(out) if x[2] == p); return ''.join((g if n else '') + w for n, (g, w, _) in enumerate(out[k:k + 5])).replace('\n', ' ').strip()
    num = lambda l: re.sub(r'^\d+[ab]', '', l); line = lambda q: dict(n=num(L[q]) if L[q][:len(L[j]) - len(num(L[j]))] == r['n'][:len(L[j]) - len(num(L[j]))] else L[q], t=c['greek'][q][1])
    return dict(id=f"{K}-{r['n']}", key=r['n'], tr=f"{K}/{WORKS[K]['who']} · ch. {r['chapter']}", ln=num(r['n']), greek=c['greek'][j][1], prev='', next='', before=[line(q) for q in range(max(0, j - 4), j)], after=[line(q) for q in range(j + 1, min(len(L), j + 4))],
        w=out, a=[pos(a), name(a)], b=[pos(b), name(b)], open=lo > 0, close=hi < len(W), end=re.match(r'[^\sA-Za-z]*', c['raw'][c['wend'][hi - 1]:]).group())
cards, far = {}, {}
for K in WORKS:
    fst = {k: c['greek'][0][0] for k, c in C[K].items()}
    for r in R[K]:
        b = r['better']
        if r['how'] == 'unsettled': q = card(K, r, [r['i'], r['at']], [r['other']['i'], r['other']['w']]); g = 'split'; q['tr'] += ' · readers split'
        elif b and abs(b['i'] - r['i']) > 2: q = card(K, r, [r['i'], r['at']], [b['i'], b['w']]); g = 'open' if fst[r['chapter']] == r['n'] else r['rule'] if r['rule'] in ('R4', 'R5') else 'one'
        else: continue
        q['g'] = g; far[q['id']] = abs(q['a'][0] - q['b'][0]); cards.setdefault(g, []).append(q)
closing = json.load(open(f'{H}/r5.json')); nR4 = sum(r['rule'] == 'R4' for K in R for r in R[K])
ask = lambda i, t, x, o: dict(id='rule-' + i, rule=t, text=x, opts=o)
Q = {'R4': ask('R4', 'R4: the line’s opening words come late', f"The rule uses the sentence fraction. It fixed {nR4} numbers here. On {len(cards['R4'])} of them the fraction fell in another line’s English or inside a phrase. Where that happens, put the number:", [['own', 'Where the line’s own English starts'], ['fraction', 'On the fraction, as now'], ['each', 'Ask each time']]),
     'R5': ask('R5', 'R5: three or four words close the last sentence', f"The rule uses the sentence fraction. There are {closing['lines']} such lines here. On {closing['bad']} a reader found the fraction bad, nearly always because it fell in the line before. Put the number:", [['next', 'On the next clause'], ['fraction', 'On the fraction, as now'], ['each', 'Ask each time']]),
     'open': ask('open', 'The line that opens a chapter', "In three chapters of the Meteorology the translator adds an opening, so R1 lands a few words in. The readers put two of the three on the first word (338a20, 342b25) and split on the third, below. Put the number:", [['first', 'On the chapter’s first word'], ['rules', 'Where the rules put it'], ['each', 'Ask each time']])}
D = []
for g in ('R4', 'R5', 'open', 'split', 'one'):
    if g in Q: D.append(Q[g])
    D += sorted(cards.get(g, []), key=lambda q: -far[q['id']])
n = len([d for d in D if 'rule' not in d]); s = open(TPL, encoding='utf-8').read()
def sub(a, b, k=1):
    global s
    assert s.count(a) == k, (s.count(a), a[:80]); s = s.replace(a, b)
T = 'Bekker ticks — Wallace, Joachim, Webster'; sub('Bekker ticks — Smith, De anima', T, 2)
s = re.sub(r'<meta name="claude:search" content="[^"]*">', f'<meta name="claude:search" content="A ruling page of {n} cards and three questions on the rules. Each card is a Greek line of the De anima, On Generation and Corruption or the Meteorology beside its English, with two marked places where the line could begin. The reader picks one or taps another word.">', s)
s = re.sub(r'<p class="foot" style="margin:10px 0 0">.*?</p>', '<p class="foot" style="margin:10px 0 0">A is where the rules put it. B is where the AI readers would put it. Where the readers split, A and B are their two places. Tap a Greek word for its parse and definition.</p>', s, flags=re.S)
s = re.sub(r'/\* first word of the scan.*?\*/\n', '', s, flags=re.S); s = re.sub(r'const SCAN = .*?;\n', '', s, flags=re.S)
sub("""(i === SCAN[c.id] ? '<span class="mk P">Scan</span>' : '') + """, ''); sub('.mk.P{color:var(--ink);background:var(--bg)}', '')
sub('0 / 10', f'0 / {len(D)}')
js = json.dumps(D, ensure_ascii=False).replace('<', '\\u003c'); s = re.sub(r'const D = \[.*?\];\n', lambda m: 'const D = ' + js + ';\n', s, count=1, flags=re.S)
sub("cs.innerHTML = D.map(c => `<div", """const ruleCard = c => `<div class="case" data-q="${esc(c.id)}"><div class="key">${esc(c.rule)}</div><p style="margin:0">${esc(c.text)}</p>
<div class="opts">${c.opts.map(([k, t]) => `<button class="opt" type="button" data-k="${esc(k)}" aria-pressed="false">${esc(t)}</button>`).join('')}</div>
<div class="saved" aria-live="polite"></div></div>`;
cs.innerHTML = D.map(c => c.rule ? ruleCard(c) : `<div""")
sub('<div class="key">${esc(c.id)}</div><div class="tr">', '<div class="key">${esc(c.key)}</div><div class="tr">')
sub('<div class="en">… ${c.w', '<div class="en">${c.open ? \'… \' : \'\'}${c.w'); sub("""</span>`).join('')} …</div>""", """</span>`).join('')}${esc(c.end)}${c.close ? ' …' : ''}</div>""")
sub("const out = { choice: q ? k : 'C', i: q ? q[0] : rec.word, word: q ? q[1] : rec.text,", "const out = c.rule ? { choice: k, word: c.opts.find(o => o[0] === k)[1], at: new Date().toISOString() } : { choice: q ? k : 'C', i: q ? q[0] : rec.word, word: q ? q[1] : rec.text,")
lk = open(LK, encoding='utf-8').read(); lk = re.sub(r'^HERE=.*$', 'HERE=' + repr(os.path.dirname(os.path.abspath(F)) + '/'), lk, flags=re.M); lk = re.sub(r'^DIST=.*$', 'DIST=' + repr(LXD.rstrip('/') + '/'), lk, flags=re.M).replace('d[f] if isinstance(d[f],str)', 'd[f] if isinstance(d.get(f,""),str)').replace('for d in D:', 'for d in [d for d in D if "rule" not in d]:')
os.makedirs(os.path.dirname(os.path.abspath(F)), exist_ok=True); assert os.path.basename(F) == 'index.html'; open(F, 'w', encoding='utf-8').write(s)
ns = dict(__file__=F, __name__='lookup'); exec(compile(lk, 'lookup', 'exec'), ns); _, LX, tot, hit, miss = ns['main']()
s = re.sub(r'const LX = \{.*?\};\n', lambda m: 'const LX = ' + json.dumps(LX, ensure_ascii=False).replace('<', '\\u003c') + ';\n', s, count=1, flags=re.S); open(F, 'w', encoding='utf-8').write(s)
print(n, 'cards and', len(D) - n, 'questions;', {g: len(v) for g, v in cards.items()}, '; Greek words', tot, 'with an entry', hit, 'without', dict(miss)); assert not re.search('John|SCAN|Scan', s)
for d in D: print(d['id'], '|', d['a'][1], '|', d['b'][1]) if 'a' in d else print('==', d['rule'])
