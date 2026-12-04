"""John, 2026-12-04: "We could subdivide into list of arguments when aquinas numbers them. First argument (n. 75); Second argument (n. 78); etc"
Restores the numbered arguments that prune.py dropped (positions as checked in ../whole-with-arguments.json), and Plato's three sayings (n. 46,
"probat per triplex dictum Platonis. Primum est …"), as `arg: true` children headed by their number. Rewrites out-1.json in place; idempotent."""
import json
ORD = ['First', 'Second', 'Third', 'Fourth', 'Fifth', 'Sixth', 'Seventh', 'Eighth', 'Ninth', 'Tenth']
O = [o for o in json.load(open('out-1.json')) if not o.get('arg')]
ids = {o['id']: o for o in O}
A = json.load(open('../whole-with-arguments.json'))
W = json.load(open('../whole.json'))
keep = {w['id'] for w in W}
add = [a for a in A if a['book'] == 1 and a['id'] not in keep]
add += [w for w in W if w['id'].startswith('I.2.1.2.2.2.2.')]  # Plato's three sayings, merged away in the redraw
kids = {}
for a in add: kids.setdefault(a['parent'], []).append(a)
out = []
def sub(i):  # index after o's last descendant
    j = i + 1
    while j < len(O) and O[j]['id'].startswith(O[i]['id'] + '.'): j += 1
    return j
pos = 0
for i, o in enumerate(O):
    out.append(o)
    if o['id'] in kids and sub(i) == i + 1:
        what = 'saying' if o['id'] == 'I.2.1.2.2.2.2' else 'argument'
        for k, a in enumerate(sorted(kids.pop(o['id']), key=lambda a: a['first'])):
            n = {x: a[x] for x in ('id', 'parent', 'la', 'said', 'first', 'ibi', 'from', 'greek', 'lectio', 'book')}
            n.update(en=f'{ORD[k]} {what}', broad=False, arg=True, depth=o['depth'] + 1)
            out.append(n)
assert not kids, f'parents not found or not leaves: {list(kids)}'
json.dump(out, open('out-1.json', 'w'), ensure_ascii=False, indent=1)
print(len(out), 'nodes;', sum(1 for o in out if o.get('arg')), 'numbered arguments')
