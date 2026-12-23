"""John's page: python3 -I page.py TEMPLATE.html CARDS.json WORKDIR LOOKUP_DIST LOOKUP.py OUTFILE
TEMPLATE is the live Smith page (read, never republished). Each card: {slot, n, a:[i], b:[i] or null, note}. Every Greek word gets its parse and definition from the
site's own data by rules-pilot/lookup.py. The Scan mark is left out."""
import json, re, sys
TP, CF, S, DIST, LK, OUT = sys.argv[1:7]; s = open(TP, encoding='utf-8').read(); spec = json.load(open(CF)); Q = spec['cards']; cards = []
CH = {k: json.load(open(f'{S}/{k}/chapters.json')) for k in ('english', 'ross')}; NAME = {'english': 'Jowett', 'ross': 'Ellis'}
for q in Q:
    c = next(CH[q['slot']][k] for k in [q['ch']]); W, ws, we, raw = c['words'], c['wstart'], c['wend'], c['raw']; g = q.get('greek_ch', q['ch']); G = [[x[0], x[1]] for k in CH[q['slot']] if k[0] == g[0] for x in CH[q['slot']][k]['greek'] if not x[2]]; L = [x[0] for x in G]; j = L.index(q['n'])
    num = lambda l: re.sub(r'^\d+[ab]', '', l); pts = [p for p in (q['a'], q['b']) if p is not None]; lo, hi = max(0, min(pts) - 48), min(len(W), max(pts) + 45)
    w = [[raw[we[i - 1] if i > lo else ws[i]:ws[i]], raw[ws[i]:we[i]], i] for i in range(lo, hi)]; tail = raw[we[hi - 1]:we[hi - 1] + 1].strip()
    if tail: w[-1][1] += tail if tail in '.,;:?!' else ''
    name = lambda i: ' '.join(W[i:i + 4])
    cards.append(dict(id=f"{'J' if q['slot'] == 'english' else 'E'}-{q['n']}", show=q['n'], tr=f"{NAME[q['slot']]} · {q['ch']}{' · ' + q['tag'] if q.get('tag') else ''}", ln=num(q['n']), greek=G[j][1], prev='', next='', before=[dict(n=num(l), t=t) for l, t in G[max(0, j - 4):j]], after=[dict(n=num(l), t=t) for l, t in G[j + 1:j + 4]],
                      w=w, a=[q['a'], name(q['a'])], b=[q['b'], name(q['b'])] if q['b'] is not None else None, note=q.get('note', '')))
i = s.index('const D = ') + 10; e = json.JSONDecoder().raw_decode(s[i:])[1]; js = lambda o: json.dumps(o, ensure_ascii=False).replace('<', '\\u003c')
s = s[:i] + js(cards) + s[i + e:]
s = re.sub(r'/\* first word of the scan.*?\*/\nconst SCAN = .*?;\n', '', s, flags=re.S); s = s.replace("(i === SCAN[c.id] ? '<span class=\"mk P\">Scan</span>' : '') + ", ''); assert 'SCAN' not in s and 'Scan' not in re.sub('Scan is the first word.*?number\\.', '', s)
s = s.replace("i === c.b[0] ?", "c.b && i === c.b[0] ?"); s = s.replace('<div class="key">${esc(c.id)}</div><div class="tr">${esc(c.tr)}</div>', '<div class="key">${esc(c.show)}</div><div class="tr">${esc(c.tr)}</div>${c.note ? `<p class="note">${esc(c.note)}</p>` : \'\'}')
s = s.replace('<button class="opt" type="button" data-k="B" aria-pressed="false"><b class="B">B</b>${esc(c.b[1])}</button>', '${c.b ? `<button class="opt" type="button" data-k="B" aria-pressed="false"><b class="B">B</b>${esc(c.b[1])}</button>` : \'\'}'); assert '${c.b ? ' in s and 'class="note"' in s
s = s.replace('.foot{', '.note{font-size:15px;line-height:1.4;color:var(--mut);margin:0 0 10px}\n.foot{', 1)
t = spec['title']; s = s.replace('Bekker ticks — Smith, De anima', t); s = re.sub(r'<meta name="claude:search" content="[^"]*">', f'<meta name="claude:search" content="{spec["search"]}">', s)
s = re.sub(r'<p class="foot" style="margin:10px 0 0">.*?</p>', lambda m: ''.join(f'<p class="foot" style="margin:10px 0 0">{x}</p>' for x in spec['intro']), s, flags=re.S); s = s.replace('0 / 10', f'0 / {len(cards)}')
# the words' parses and definitions
ns = {'__name__': 'lk', '__file__': LK}; src = open(LK, encoding='utf-8').read(); src = re.sub(r'^DIST=.*$', f'DIST={DIST + "/"!r}', src, flags=re.M); src = re.sub(r'^WORK=.*$', 'WORK={"J":"Pol","E":"Pol"}', src, flags=re.M); src = re.sub(r'^HERE=.*$', f'HERE={S + "/page/"!r}', src, flags=re.M)
open(f'{S}/page/index.html', 'w', encoding='utf-8').write(re.sub(r'const D = .*', lambda m: 'const D = ' + js(cards) + ';', s, count=1)); exec(compile(src, LK, 'exec'), ns); _, LX, tot, hit, miss = ns['main']()
i = s.index('const LX = ') + 11; e = json.JSONDecoder().raw_decode(s[i:])[1]; s = s[:i] + js(LX) + s[i + e:]
assert 'John' not in s, 'names him'; open(OUT, 'w', encoding='utf-8').write(s); print(len(cards), 'cards;', tot, 'Greek words,', hit, 'with an entry; none for', list(miss)[:20]); print(len(s), 'characters')
