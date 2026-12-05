"""gen3.py on the Berquist redraw: reads ../finder/division.json (reading order). Args: book lectio [current heading]. Writes lec-B-L.html."""
import json, html, sys, collections, os
B, L = int(sys.argv[1]), int(sys.argv[2]); CUR = sys.argv[3] if len(sys.argv) > 3 else None
here = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(here + '/../finder/division.json')); byid = {n['id']: n for n in W}
kids = collections.defaultdict(list)
for n in W: kids[n['p']].append(n)
def depth(n): return 0 if n['p'] is None else depth(byid[n['p']]) + 1
for n in W: n['depth'] = depth(n)
esc = html.escape
def rng(a, z):
    if a == z: return a
    return f'{a}–{z[4:] if a[:3] == z[:3] and a[3] == z[3] else (z[3:] if a[:3] == z[:3] else z)}'
key = lambda n: (n['b'], n['l'])
keys = sorted({key(n) for n in W if n['p']})
k = keys.index((B, L)); prev = keys[k - 1] if k else None; nxt = keys[k + 1] if k + 1 < len(keys) else None
lec = [n for n in W if n['p'] and key(n) == (B, L)]
tops = lambda kk: [n for n in W if n['p'] and key(n) == kk and (byid[n['p']]['p'] is None or key(byid[n['p']]) != kk)]
before = tops(prev) if prev else []; after = tops(nxt) if nxt else []
base = min(n['depth'] for n in before + lec + after)
cur = next((n for n in lec if n['en'] == CUR), None) or next((n for n in lec if not kids[n['id']]), lec[0])
chain = []; x = byid.get(tops((B, L))[0]['p'])
while x and x['p'] is not None: chain.append(x); x = byid.get(x['p'])
chain.reverse()
ROM = {1: 'I', 2: 'II', 3: 'III'}
def row(n, closed=False):
    d = n['depth'] - base; ks = kids[n['id']]
    tw = ('▸' if closed else '▾') if ks else ''
    c = ' aria-current="true"' if n is cur else ''
    cls = ' class="nb"' if closed else ''
    return f'<li{cls}><a class="dvl" href="#"{c}><span class="t" style="--d:{d}"><span class="tw">{tw}</span>{esc(n["en"])}</span><span class="k">{rng(n["from"], n["to"])}</span></a></li>'
mk = lambda kk: f'<li class="lmk"><span>{"Book " + ROM[kk[0]] + " · " if kk[0] != B or kk == (B, L) else ""}Lectio {kk[1]}</span></li>'
rows = ['<li class="chain">' + ' › '.join(esc(c['en']) for c in chain) + '</li>']
if before: rows.append(mk(prev)); rows += [row(n, True) for n in before]
rows.append(mk((B, L)).replace('class="lmk"', 'class="lmk here"')); rows += [row(n) for n in lec]
if after: rows.append(mk(nxt)); rows += [row(n, True) for n in after]
open(f'{here}/lec4-{B}-{L}.html', 'w').write('<ol class="dvo wo">' + ''.join(rows) + '</ol>')
print(B, L, len(rows), 'rows; depths', base, '–', max(n['depth'] for n in before + lec + after), '; chain', len(chain), '; current:', cur['en'])
