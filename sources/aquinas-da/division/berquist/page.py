"""Build page/index.html: Book I's division, broad outline (Berquist's form) and each lectio's subdivisions."""
import json, html, os
here = os.path.dirname(os.path.abspath(__file__))
O = json.load(open(f'{here}/out-1.json'))
P = {p['n']: p for p in json.load(open(f'{here}/book1.json'))}
lines = []
for l in open(f'{here}/greek.txt', encoding='utf-8'):
    if l.strip(): lines.append(l.split('  ', 1)[0])
pos = {}
for i, l in enumerate(lines): pos.setdefault(l, i)
B1_END = max(i for i, l in enumerate(lines) if l < '412')  # last line of Book I
B1_LAST_N = max(n for n in P)
E = html.escape
byid = {o['id']: o for o in O}
kids = {}
for o in O: kids.setdefault(o['parent'], []).append(o)

def is_desc(a, b):
    while b:
        if b == a: return True
        b = byid[b]['parent']
    return False
for i, o in enumerate(O):
    nxt = next((v for v in O[i+1:] if not is_desc(o['id'], v['id'])), None)
    o['to'] = lines[pos[nxt['from']] - 1] if nxt and pos[nxt['from']] > pos[o['from']] else (o['from'] if nxt else lines[B1_END])
    o['last'] = (nxt['first'] - 1) if nxt else B1_LAST_N
    o['l_end'] = P[o['last']]['lectio']

def rng(a, b): return str(a) if a == b else f'{a}–{b}'
def lec(o): return 'lect. ' + rng(o['lectio'], o['l_end'])
def ref(o): return f'{lec(o)} · {rng(o["from"], o["to"])} · n. {rng(o["first"], o["last"])}' + ('; continues in Book II' if o['parent'] == O[0]['id'] and o is kids[O[0]['id']][-1] else '')
def la(o): return f'<p class="la">n. {o["said"]}: {E(o["la"])}' + (f' <span class="ibi">ibi “{E(o["ibi"])}”</span>' if o.get('ibi') else '') + '</p>'

ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']
def label(depth, i):
    a = 'abcdefghijklmnopqrstuvwxyz'
    r = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii']
    return [ROMAN[i], chr(65 + i), str(i + 1), a[i], r[i], f'({i+1})', f'({a[i]})', f'({r[i]})'][depth] + '.'

# broad outline: Book I's branch, from the root's children
out = []
def broad(o, depth, i):
    out.append(f'<li class="b" style="--d:{depth}"><span class="lab">{label(depth, i)}</span><div><span class="h">{E(o["en"])}</span>, <span class="r">{ref(o)}</span>{la(o)}</div></li>')
    bk = [k for k in kids.get(o['id'], []) if k['broad']]
    for j, k in enumerate(bk): broad(k, depth + 1, j)
for i, k in enumerate([k for k in kids[O[0]['id']] if k['broad']]): broad(k, 0, i)
BROAD = '\n'.join(out)

# each lectio
secs = []
for L in sorted({p['lectio'] for p in P.values()}):
    ns = [o for o in O if o['lectio'] == L and o['parent'] is not None]
    first = ns[0]
    chain, p = [], first['parent']
    while p and byid[p]['parent'] is not None:
        chain.insert(0, byid[p])
        p = byid[p]['parent']
    chain = [c for c in chain if c not in ns]
    base = min(o['depth'] for o in ns)
    pars = [n for n, p in P.items() if p['lectio'] == L]
    lo, hi = min(pars), max(pars)
    ch = ' › '.join(E(c['en']) for c in chain)
    rows = []
    for o in ns:
        d = o['depth'] - base
        rows.append(f'<li class="{"b" if o["broad"] else "a" if o.get("arg") else "s"}" style="--d:{d}"><div><span class="h">{E(o["en"])}</span> <span class="r">{o["from"]} · n. {rng(o["first"], o["last"]) if o["l_end"] == L else str(o["first"]) + "–"}</span>{la(o)}</div></li>')
    secs.append(f'<section id="l{L}"><h3>Lectio {L} <span class="r">n. {lo}–{hi}</span></h3>' + (f'<p class="chain">{ch}</p>' if ch else '') + f'<ol class="sub">{"".join(rows)}</ol></section>')
SUBS = '\n'.join(secs)
nb = sum(o['broad'] for o in O)
TOC = ''.join(f'<a href="#l{L}">{L}</a>' for L in sorted({p["lectio"] for p in P.values()}))

page = open(f'{here}/template.html', encoding='utf-8').read()
page = page.replace('{{BROAD}}', BROAD).replace('{{SUBS}}', SUBS).replace('{{TOC}}', TOC).replace('{{NB}}', str(nb)).replace('{{NS}}', str(len(O) - nb - 1))
os.makedirs(f'{here}/page', exist_ok=True)
open(f'{here}/page/index.html', 'w', encoding='utf-8').write(page)
print('wrote', len(page))
