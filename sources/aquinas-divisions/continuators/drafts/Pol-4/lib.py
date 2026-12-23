import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
P = {p['k']: p for p in json.load(open(HERE.parents[1] / 'in/Pol.json', encoding='utf-8'))}
TAG = 'P4:'
nodes, notes, stack, counts = [], [], [], {}

def n(d, en, la, said, first=None, ibi=None, b=0, a=0, u=None, note=None):
    """d: depth (0 = top). first defaults to said. b broad, a listed."""
    first = first or said
    del stack[d:]
    assert len(stack) == d, (d, en)
    up = stack[-1] if stack else ''
    counts[up] = counts.get(up, 0) + 1
    i = (up + '.' if up else '') + ('a' if a else '') + str(counts[up])
    stack.append(i)
    x = dict(id=TAG + i, parent=TAG + up if up else 'W', en=en, la=la, said=said, first=first, ibi=ibi,
             lectio=P[first]['lectio'], broad=bool(b), by=P[first]['by'])
    if a: x['arg'] = True
    if u: x['unsure'] = u
    if note: x['note'] = note
    nodes.append(x)

ORD = 'First Second Third Fourth Fifth Sixth'.split()
def lst(d, word, *items):
    """items: (la, k, ibi)"""
    for j, (la, k, ibi) in enumerate(items):
        n(d, f'{ORD[j]} {word}', la, k, ibi=ibi, a=1)

def note(k, kind, la, text, en=None, under=None):
    """under: a depth, the open part at that depth; or an id"""
    x = dict(k=k, kind=kind, la=la, note=text)
    if en: x['en'] = en
    if under is not None: x['under'] = TAG + (stack[under] if isinstance(under, int) else under)
    notes.append(x)

def save():
    json.dump(nodes, open(HERE / 'Pol.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(notes, open(HERE / 'Pol.notes.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
