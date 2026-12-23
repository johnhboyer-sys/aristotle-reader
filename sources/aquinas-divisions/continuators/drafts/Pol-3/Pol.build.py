"""Builds Pol.json and Pol.notes.json from the outline files beside it.
Line: indent (2 spaces a level) flag(B broad, P part, A listed) | en | la | said | first | ibi | unsure | note
`@under LABEL` hangs what follows on a labeled part; a flag like `B#x` labels it x. Keys drop the "5."."""
import json, sys
from pathlib import Path
H = Path(__file__).resolve().parent
text = {p['k']: p for p in json.load(open(H.parents[1] / 'in/Pol.json', encoding='utf-8'))}
nodes, notes, lab, kids, order = [], [], {}, {}, []
stack, base = [], 'W'
def new_id(par, arg):
    n = kids.setdefault(par, [0, 0]); n[arg] += 1
    num = f'a{n[1]}' if arg else str(n[0])
    return 'P3:' + num if par == 'W' else f'{par}.{num}'
for f in sorted(H.glob('l*.txt')):
    for raw in f.read_text(encoding='utf-8').splitlines():
        if not raw.strip() or raw.startswith('%'): continue
        if raw.startswith('@under '):
            base, stack = raw.split()[1], []
            base = 'W' if base == 'W' else lab[base]; continue
        ind = (len(raw) - len(raw.lstrip())) // 2
        c = [x.strip() for x in raw.strip().split(' | ')] + [''] * 8
        flag, _, label = c[0].partition('#')
        if flag == 'N':   # N | kind | k | la | note | en | under-label
            e = dict(k='5.' + c[2], kind=c[1], la=c[3], note=c[4])
            if c[1] == 'pointer': e.update(en=c[5], under=lab[c[6]] if c[6] else stack[-1])
            notes.append(e); continue
        assert ind <= len(stack), raw
        stack = stack[:ind]; par = stack[-1] if stack else base
        i = new_id(par, flag == 'A'); stack.append(i)
        if label: lab[label] = i
        first = '5.' + (c[4] or c[3])
        if first not in text: sys.exit('no paragraph: ' + raw)
        n = dict(id=i, parent=par, en=c[1], la=c[2], said='5.' + c[3], first=first,
                 ibi=None if c[5] in ('', '-') else c[5], lectio=text[first]['lectio'],
                 broad=flag == 'B', by=text[first]['by'])
        if flag == 'A': n['arg'] = True
        if c[6]: n['unsure'] = c[6]
        if c[7]: n['note'] = c[7]
        nodes.append(n)
# pre-order: children after their parent, siblings in the order written
ch = {}
for n in nodes: ch.setdefault(n['parent'], []).append(n)
def walk(p):
    for n in ch.get(p, []): order.append(n); walk(n['id'])
walk('W'); assert len(order) == len(nodes)
key = lambda k: tuple(int(x) for x in k.split('.'))
notes.sort(key=lambda e: key(e['k']))
json.dump(order, open(H / 'Pol.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(notes, open(H / 'Pol.notes.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
