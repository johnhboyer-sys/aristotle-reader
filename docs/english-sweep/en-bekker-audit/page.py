"""John's page: DIST=... python3 page.py CARDS.json THIRD_OUT ROSS_OUT TEMPLATE.html LOOKUP_DIR OUT.html
CARDS.json: [{"head": ..., "ask": ..., "cards": [{"t": "ostwald"|"ross", "n": ..., "i": [word, word]}]}]. A is the earlier word in the English, B the later; nothing on the page says whose is whose."""
import json, re, sys
CARDS, TO, RO, TPL, LK, OUT = sys.argv[1:7]; sys.path.insert(0, LK); import lookup
C = {'ostwald': json.load(open(f'{TO}/chapters.json')), 'ross': json.load(open(f'{RO}/chapters.json'))}; G = json.load(open(CARDS)); D = []; low = {}
for g in G:
    for q in g['cards']:
        k, c = next((k, c) for k, c in C[q['t']].items() if any(l[0] == q['n'] and (l[2] == 0 or k == q.get('ch', k)) for l in c['greek'])); W = c['words']; L = c['greek']; j = [l[0] for l in L].index(q['n']); a, b = sorted(q['i']); lo, hi = max(0, a - 55), min(len(W), b + 55)
        ln = lambda l: re.sub(r'^\d+[ab]', '', l[0]); w = []
        for i in range(lo, hi): w.append([re.sub(r'\s+', ' ', c['raw'][c['wend'][i - 1]:c['wstart'][i]].replace('*', '')) if i > lo else '', c['raw'][c['wstart'][i]:c['wend'][i]], i])
        D.append(dict(id=f"{q['t']}-{q['n']}", tr=f"{q['t'].title()} · {k.replace('.', '.')}", bek=q['n'], ln=ln(L[j]), greek=L[j][1], prev='', next='', before=[dict(n=ln(l), t=l[1]) for l in L[max(0, j - 4):j]], after=[dict(n=ln(l), t=l[1]) for l in L[j + 1:j + 4]], w=w, a=[a, ' '.join(W[a:a + 5])], b=[b, ' '.join(W[b:b + 5])], head=g['head'] if q is g['cards'][0] else '', ask=g['ask'] if q is g['cards'][0] else ''))
s = open(TPL, encoding='utf-8').read(); J = lambda x: json.dumps(x, ensure_ascii=False).replace('<', '\\u003c')
def sub(pat, new):
    global s
    s, n = re.subn(pat, lambda m: new, s, flags=re.S); assert n == 1, (n, pat[:60])
sub(r'const D = \[.*?\];\n', 'const D = ' + J(D) + ';\n'); sub(r'/\* first word of the scan.*?\n', ''); sub(r'const SCAN = .*?;\n', '')
sub(re.escape("""(i === SCAN[c.id] ? '<span class="mk P">Scan</span>' : '') + """), ''); sub(r'\.mk\.P\{[^}]*\}', '')
sub(r'<title>.*?</title>', '<title>Bekker ticks — Ethics, Ostwald and Ross</title>'); sub(r'<h1>.*?</h1>', '<h1>Bekker ticks — Ethics, Ostwald and Ross</h1>')
sub(r'<meta name="claude:search".*?>', f'<meta name="claude:search" content="A ruling page of {len(D)} cards from the Nicomachean Ethics, each a Greek line with Ostwald’s or Ross’s English and two places where the line could begin. The reader picks one or taps another word.">')
sub(r'<p class="foot" style="margin:10px 0 0">.*?</p>', f'<p class="foot" style="margin:10px 0 0">For each Greek line in larger type, pick the English word its number should stand before. A is the earlier of the two places, B the later. Tap a Greek word for its parse and definition.</p>')
sub(r'<span id="count">.*?</span>', f'<span id="count">0 / {len(D)}</span>')
sub(re.escape('cs.innerHTML = D.map(c => `<div class="case side" data-q="${esc(c.id)}"><div class="key">${esc(c.id)}</div>'), 'cs.innerHTML = D.map(c => `${c.head ? `<h2>${esc(c.head)}</h2><p class="ask">${esc(c.ask)}</p>` : \'\'}<div class="case side" data-q="${esc(c.id)}"><div class="key">${esc(c.bek)}</div>')
s = s.replace('</style>', 'h2{font:600 24px/1.15 Oswald,"Arial Narrow",sans-serif;margin:40px 0 6px}.ask{margin:0 0 16px}\n</style>', 1)
open(OUT, 'w', encoding='utf-8').write(s); lookup.HERE = OUT.rsplit('/', 1)[0] + '/'; lookup.WORK = {'ostwald': 'EN', 'ross': 'EN'}; import os
if not OUT.endswith('/index.html'): raise SystemExit('OUT must be .../index.html: lookup.py works there')
_, LX, tot, hit, miss = lookup.main(); sub(r'const LX = .*?;\n(?=/\*GW-JS\*/)', 'const LX = ' + json.dumps(LX, ensure_ascii=False).replace('<', '\\u003c') + ';\n'); open(OUT, 'w', encoding='utf-8').write(s)
assert 'John' not in s and 'Scan' not in s and 'SCAN' not in s; print(len(D), 'cards; Greek words looked up', tot, 'with an entry', hit, 'without', list(miss)[:20], len(s))
