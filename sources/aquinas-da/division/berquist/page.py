"""Build page/index.html: Aquinas's division of De anima, the broad outline (Berquist's form) and each lectio's subdivisions.
Reads out-1.json, out-2.json and out-3.json (those present), book1-3.json and greek.txt from this folder."""
import json, html, os, re
here = os.path.dirname(os.path.abspath(__file__))
O, P = [], {}
for b in (1, 2, 3):
    if os.path.exists(f'{here}/out-{b}.json'):
        O += json.load(open(f'{here}/out-{b}.json'))
        P.update({p['n']: dict(p, book=b) for p in json.load(open(f'{here}/book{b}.json'))})
lines = [l.split('  ', 1)[0] for l in open(f'{here}/greek.txt', encoding='utf-8') if l.strip()]
pos = {}
for i, l in enumerate(lines): pos.setdefault(l, i)
E = html.escape
def H(s): return re.sub(r'_(\w+)_', r'<i>\1</i>', E(s))  # _word_: a Latin word, in italics
ROM = ['I', 'II', 'III']
byid = {o['id']: o for o in O}
kids = {}
for o in O: kids.setdefault(o['parent'], []).append(o)
for k in kids.values(): k.sort(key=lambda o: (o['first'], pos[o['from']]))
root = next(o for o in O if o['parent'] is None)
order = []
def walk(o, d):
    o['d'] = d; order.append(o)
    for k in kids.get(o['id'], []): walk(k, d + 1)
walk(root, 0)
lost = [o['id'] for o in O if 'd' not in o]
assert not lost, f'nodes not reached from the root: {lost[:5]}'
END = len(lines) - 1 if max(P) > 800 else max(i for i, l in enumerate(lines) if l < ('412' if max(P) < 211 else '425'))
for i, o in enumerate(order):
    j = i + 1
    while j < len(order) and order[j]['d'] > o['d']: j += 1
    nxt = order[j] if j < len(order) else None
    o['last'] = nxt['first'] - 1 if nxt else max(P)
    bk = max(P[x['first']]['book'] for x in order[i:j])  # a part ends with its own book: n. 564-565 open Book III, they do not close Book II
    o['last'] = min(o['last'], max(n for n in P if P[n]['book'] == bk))
    o['to'] = lines[pos[nxt['from']] - 1] if nxt and pos[nxt['from']] > pos[o['from']] else (o['from'] if nxt else lines[END])
def bl(n): p = P[n]; return (p['book'], p['lectio'])
def lname(k): return f'Book {ROM[k[0]-1]}, lect. {k[1]}'  # John: I.2, III.13 are kept for Aristotle's chapters
def rng(a, b): return str(a) if a == b else f'{a}–{b}'
def lec(o):
    a, b = bl(o['first']), bl(o['last'])
    return lname(a) if a == b else lname(a) + ('–' + str(b[1]) if a[0] == b[0] else ' – ' + lname(b))
def ref(o): return f'{lec(o)} · {rng(o["from"], o["to"])} · n. {rng(o["first"], o["last"])}'
def la(o): return f'<p class="la">n. {o["said"]}: {E(o["la"])}' + (f' <span class="ibi">ibi “{E(o["ibi"])}”</span>' if o.get('ibi') else '') + '</p>'
def label(depth, i):
    a, r = 'abcdefghijklmnopqrstuvwxyz', ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x']
    s = [['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII'][i], chr(65 + i), str(i + 1), a[i], r[i], f'({i+1})', f'({a[i]})', f'({r[i]})']
    return s[depth % len(s)] + '.'  # the series repeats below the eighth level; the indent tells them apart

out = []
def broad(o, depth, i):
    out.append(f'<li style="--d:{depth}"><span class="lab">{label(depth, i)}</span><div><span class="h">{H(o["en"])}</span>, <span class="r">{ref(o)}</span>{la(o)}</div></li>')
    for j, k in enumerate([k for k in kids.get(o['id'], []) if k['broad']]): broad(k, depth + 1, j)
for i, k in enumerate([k for k in kids[root['id']] if k['broad']]): broad(k, 0, i)
BROAD = '\n'.join(out)

secs, toc = [], []
for key in sorted({bl(n) for n in P}):
    ns = [o for o in order if o['parent'] is not None and bl(o['first']) == key]
    if not ns: continue
    chain, p = [], ns[0]['parent']
    while p and byid[p]['parent'] is not None:
        chain.insert(0, byid[p]); p = byid[p]['parent']
    base = min(o['d'] for o in ns)
    pars = [n for n in P if bl(n) == key]
    rows = []
    for o in ns:
        cls = 'b' if o['broad'] else 'a' if o.get('arg') else 's'
        end = rng(o['first'], o['last']) if bl(o['last']) == key else f'{o["first"]}–'
        rows.append(f'<li class="{cls}" style="--d:{o["d"] - base}"><div><span class="h">{H(o["en"])}</span> <span class="r">{o["from"]} · n. {end}</span>{la(o)}</div></li>')
    ch = ' › '.join(H(c['en']) for c in chain)
    sid = f'l{key[0]}-{key[1]}'
    secs.append(f'<section id="{sid}"><h3>{["Book I", "Book II", "Book III"][key[0]-1]}, lectio {key[1]} <span class="r">n. {min(pars)}–{max(pars)}</span></h3>' + (f'<p class="chain">{ch}</p>' if ch else '') + f'<ol class="sub">{"".join(rows)}</ol></section>')
    toc.append((key, sid))
TOC = ''.join(f'<span class="bk">{ROM[b-1]}</span>' + ''.join(f'<a href="#{s}">{k[1]}</a>' for k, s in toc if k[0] == b) for b in sorted({k[0] for k, _ in toc}))
nb = sum(o['broad'] for o in O); na = sum(bool(o.get('arg')) for o in O)
books = sorted({k[0] for k, _ in toc})
BOOKS = 'Book I' if books == [1] else 'Books ' + ', '.join(ROM[b-1] for b in books[:-1]) + ' and ' + ROM[books[-1]-1]
page = open(f'{here}/template.html', encoding='utf-8').read()
for k, v in {'{{BROAD}}': BROAD, '{{SUBS}}': '\n'.join(secs), '{{TOC}}': TOC, '{{NB}}': str(nb), '{{NS}}': str(len(O) - nb - na - 1), '{{NA}}': str(na), '{{BOOKS}}': BOOKS}.items():
    page = page.replace(k, v)
os.makedirs(f'{here}/page', exist_ok=True)
open(f'{here}/page/index.html', 'w', encoding='utf-8').write(page)
print('wrote', len(page), BOOKS, len(O), 'nodes')
