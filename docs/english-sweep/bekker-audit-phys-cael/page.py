"""John's page: the numbers the readers could not settle. python3 -I page.py TEMPLATE DIST OUTROOT HERE PAGE.html
TEMPLATE is the De anima page (artifact 4VWTnJCA8wWrGFaubb6d9p, index.html); only its data, title and intro are changed and the Scan mark taken out.
OUTROOT holds Phys/ and Cael/ from prep.py; DIST the site's analyses.json, lsj-heads.json and lsj/. HERE/cards.json: [{work, n, a, b, note}], a and b word numbers."""
import collections, json, os, re, sys, unicodedata
TPL, DIST, OR, HERE, PAGE = sys.argv[1:6]; DIST += '/'; LEVEL = sys.argv[6] if len(sys.argv) > 6 else None
src = open(LEVEL, encoding='utf-8').read(); i = src.index('TOK=re.compile'); j = src.index('def main():'); HE = '/nowhere/'       # the lookup code of docs/level-columns/taylor-page-3/lookup.py, read, not copied
exec(src[i:j])
s = open(TPL, encoding='utf-8').read(); cards = json.load(open(f'{HERE}/cards.json')); NAME = {'Phys': 'Physics (Hardie and Gaye)', 'Cael': 'De caelo (Stocks)'}; D = []
for c in cards:
    C = json.load(open(f"{OR}/{c['work']}/chapters.json")); T = {t['bekker']: t for t in json.load(open(f"{OR}/{c['work']}/ticks.json"))}; t = T[c['n']]; k = C[t['chapter']]; W = k['words']; raw = k['raw']; g = k['greek']; q = [x[0] for x in g].index(t['line']); num = lambda l: re.sub(r'^\d+[ab]', '', l.replace('~2', ''))
    a, b = c['a'], c['b']; lo, hi = max(0, min(a, b) - 60), min(len(W), max(a, b) + 60); w = []
    for x in range(lo, hi): w.append(['' if x == lo else re.sub(r'\s+', ' ', raw[k['wend'][x - 1]:k['wstart'][x]]), raw[k['wstart'][x]:k['wend'][x]], x])
    end = min(len(raw), k['wend'][hi - 1] + 1); ph = lambda x: ' '.join(raw[k['wstart'][x]:k['wend'][min(len(W) - 1, x + 4)]].split())
    D.append(dict(id=c['n'], tr=f"{NAME[c['work']]} · {t['chapter']}", ln=num(t['line']), greek=g[q][1], before=[dict(n=num(x[0]), t=x[1]) for x in g[max(0, q - 4):q]], after=[dict(n=num(x[0]), t=x[1]) for x in g[q + 1:q + 4]], w=w, a=[a, ph(a)], b=[b, ph(b)], note=c.get('note', ''), work=c['work']))
LX = {}; miss = []
for d in D:
    for tx in [d['greek']] + [x['t'] for x in d['before'] + d['after']]:
        for t in TOK.findall(tx):
            t = re.sub('[’ʼ᾽]', "'", t)
            if t in LX: continue
            LX[t] = []
            if len(t) == 1 and t.isupper(): continue
            b = beta(t.replace('\u037e', '')); ents = None; cs = []       # the page's word pattern takes a Greek question mark along; the look-up must not
            if b:
                b2 = b.replace('\\', '/'); ac = [m.start() for m in re.finditer(r'[/=]', b2)]; cs = [b, b2] + ([b2[:ac[-1]] + b2[ac[-1] + 1:]] if len(ac) > 1 else []) + ([b2[:-1]] if b2.endswith('/') else [])
            for w in (d['work'], 'Phys', 'Cael'):
                for v in cs:
                    if v in A(w): ents = A(w)[v]; break
                if ents: break
            if ents and t[0].isupper() and not any(e['lemma'].startswith('*') for e in ents): ents = [e for e in ents if 'doric aeolic' not in e['parse']]
            by = {}
            for e in ents or []:
                gl = e.get('gloss') or (lsjgloss(e['lsj'][0]) if e.get('lsj') else ''); r = by.setdefault(head(e['lsj'][0] if e.get('lsj') else '', e['lemma']), [[], ''])
                if e['parse'] not in r[0]: r[0].append(e['parse'])
                if gl and not r[1]: r[1] = trim(gl)
            LX[t] = [[h, '; '.join(r[0][:2]), r[1]] for h, r in list(by.items())[:3]]
            if not LX[t]: miss.append(t)
js = lambda o: json.dumps(o, ensure_ascii=False).replace('<', '\\u003c'); n = len(D); title = 'Bekker ticks — Physics and De caelo'
def sub(rx, new, cnt=1):
    global s; s, k = re.subn(rx, lambda m: new, s, count=0, flags=re.S); assert k == cnt, (rx, k)
sub(r'const D = \[.*?\];\n(?=/\*)', f'const D = {js(D)};\n'); sub(r"/\* first word of the scan.*?const SCAN = \{.*?\};\n", ''); sub(r'const LX = \{.*?\};\n(?=/\*GW-JS)', f'const LX = {js(LX)};\n')
sub(re.escape("(i === SCAN[c.id] ? '<span class=\"mk P\">Scan</span>' : '') + "), ''); sub(r'\.mk\.P\{[^}]*\}', ''); sub('Bekker ticks — Smith, De anima', title, 2); sub(r'0 / 10', f'0 / {n}')
sub(r'(?<=<meta name="claude:search" content=")[^"]*', f'A ruling page of {n} cards. Each has a Greek line of Aristotle’s Physics or De caelo beside its English, with two places, A and B, where the line’s number could go. The reader picks one or taps another word.')
sub(r'(?<=<p class="foot" style="margin:10px 0 0">).*?(?=</p>)', open(f'{HERE}/page-intro.txt', encoding='utf-8').read().strip())
sub(re.escape('<div class="opts">'), '${c.note ? `<p class="foot" style="margin:12px 0 0">${esc(c.note)}</p>` : \'\'}<div class="opts">')
assert 'SCAN' not in s and 'Smith' not in s and len({d['id'] for d in D}) == n; open(PAGE, 'w', encoding='utf-8').write(s); print(n, 'cards;', len(LX), 'Greek forms,', len(miss), 'without an entry:', miss[:20], '; bytes', len(s.encode()))
