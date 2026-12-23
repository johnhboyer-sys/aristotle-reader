"""python3 -I Pol.py : Pol.src.txt + Pol.src-notes.txt -> Pol.json, Pol.notes.json.
Source line: label ^ parent label ^ flags (b broad, a listed) ^ en ^ la ^ said ^ first ^ ibi ^ ?unsure or #note"""
import json
from pathlib import Path
H = Path(__file__).resolve().parent
P = {p['k']: p for p in json.load(open(H.parent.parent / 'in/Pol.json', encoding='utf-8'))}
key = lambda k: k if k.count('.') == 2 else '4.' + k
nodes, kids = {}, {}
for line in open(H / 'Pol.src.txt', encoding='utf-8'):
    if not line.strip() or line.startswith('//'): continue
    f = [x.strip() for x in line.split('^')]
    assert len(f) >= 8, line
    lab, par, fl, en, la, said, first, ibi = f[:8]
    assert lab not in nodes, lab
    assert par == 'W' or par in nodes, line
    n = dict(en=en, la=la, said=key(said), first=key(first) if first else key(said), ibi=ibi or None, broad='b' in fl)
    if 'a' in fl: n['arg'] = True
    for x in f[8:]:
        if x.startswith('?'): n['unsure'] = x[1:].strip()
        if x.startswith('#'): n['note'] = x[1:].strip()
    nodes[lab] = n
    kids.setdefault(par, []).append(lab)
out, ids = [], {}
def walk(lab, pid):
    i = 0
    for c in kids.get(lab, []):
        n = nodes[c]
        i += 1
        s = ('a' if n.get('arg') else '') + str(i)
        d = f'P2:{s}' if pid == 'W' else f'{pid}.{s}'
        ids[c] = d
        o = {'id': d, 'parent': pid, 'en': n['en'], 'la': n['la'], 'said': n['said'], 'first': n['first'], 'ibi': n['ibi'],
             'lectio': P[n['first']]['lectio'], 'broad': n['broad'], 'by': P[n['first']]['by']}
        for x in ('arg', 'unsure', 'note'):
            if x in n: o[x] = n[x]
        out.append(o)
        walk(c, d)
walk('W', 'W')
notes = []
for line in open(H / 'Pol.src-notes.txt', encoding='utf-8'):
    if not line.strip(): continue
    f = [x.strip() for x in line.split('^')]
    o = dict(k=key(f[0]), kind=f[1], la=f[2], note=f[3])
    if f[1] == 'pointer': o.update(en=f[4], under=ids[f[5]])
    assert len(o['la'].split()) <= 20, line
    notes.append(o)
order = {k: i for i, k in enumerate(P)}
notes.sort(key=lambda o: order[o['k']])
for name, x in (('Pol.json', out), ('Pol.notes.json', notes)):
    (H / name).write_text(json.dumps(x, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
