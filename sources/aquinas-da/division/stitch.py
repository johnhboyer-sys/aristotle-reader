"""Join the three books' divisions into one tree of the whole commentary, by Aquinas's own words (n. 2, 31, 309, 350); writes whole.json."""
import json, re
P = {}
for b in (1, 2, 3):
    for p in json.load(open(f'book{b}.json')): P[p['n']] = dict(p, book=b)
flat = lambda s: re.sub(r'\s+', ' ', s).strip()
def said(n, la): assert flat(la) in flat(P[n]['la']), (n, la); return n
nodes = {}
for b in (1, 2, 3):
    for n in json.load(open(f'out-{b}.json')): n['book'] = b; nodes[n['id']] = n
# Book I's root was the builder's own heading, and Book III's root (n. 565) is Pirotta's local division of the part his Book III begins with
del nodes['I'], nodes['III']
nodes['W'] = {'id': 'W', 'parent': None, 'en': 'Aquinas on De anima', 'la': 'In tractatu autem de anima, quem habemus prae manibus, primo ponit prooemium', 'said': said(2, 'In tractatu autem de anima, quem habemus prae manibus, primo ponit prooemium'), 'first': 2, 'ibi': None, 'from': '402a1', 'greek': 'Τῶν καλῶν', 'lectio': 1, 'book': 1}
nodes['T'] = {'id': 'T', 'parent': 'W', 'en': 'The treatise', 'la': 'Dividitur autem tractatus iste in duas partes', 'said': said(31, 'Dividitur autem tractatus iste in duas partes'), 'first': 31, 'ibi': None, 'from': nodes['I.2']['from'], 'greek': nodes['I.2']['greek'], 'lectio': 3, 'book': 1}
nodes['I.1']['parent'] = 'W'; nodes['I.2']['parent'] = 'T'; nodes['II']['parent'] = 'T'
# n. 309: what each part is: vegetative, sensitive, intellective, motive; and, second, why they follow one another
ea = next(n for n in nodes.values() if n['said'] == 309 and n['la'].startswith('In prima determinat de singulis partibus'))
nodes['III.3'].update(parent=ea['id'], la='In tertia de intellectivo, ibi, de parte autem animae, qua cognoscit', said=said(309, 'In tertia de intellectivo, ibi, de parte autem animae, qua cognoscit'))
nodes['III.4'].update(parent=ea['id'], la='In quarta de motivo secundum locum, ibi, de movente autem, quod forte animae sit', said=said(309, 'In quarta de motivo secundum locum, ibi, de movente autem, quod forte animae sit'))
nodes['III.5'].update(parent=ea['parent'], la='In secunda assignat causam, quare talem consequentiam habent adinvicem, ibi, vegetabilem igitur habent animam', said=said(309, 'In secunda assignat causam, quare talem consequentiam habent adinvicem, ibi, vegetabilem igitur habent animam'))
# n. 350: the sensitive part: what shows (the outer senses), then what lies hidden in it
sens = next(n for n in nodes.values() if n['said'] == 309 and n['la'].startswith('In secunda de sensitivo'))
hid = {'id': 'S2', 'parent': sens['id'], 'en': 'What lies hidden in the sensitive part', 'la': 'In secunda determinat de eo quod latet in parte sensitiva, ibi, quod autem non sit sensus alter', 'said': said(350, 'In secunda determinat de eo quod latet in parte sensitiva, ibi, quod autem non sit sensus alter'),
       'first': nodes['III.1']['first'], 'ibi': 'quod autem non sit sensus alter', 'from': nodes['III.1']['from'], 'greek': nodes['III.1']['greek'], 'lectio': nodes['III.1']['lectio'], 'book': 3}
nodes['S2'] = hid; nodes['III.1']['parent'] = 'S2'; nodes['III.2']['parent'] = 'S2'
# order: pre-order, children by their place in the text
order = [l.split('  ', 1)[0] for l in open('greek.txt', encoding='utf-8') if l.strip()]
pos = {}
for i, l in enumerate(order): pos.setdefault(l, i)
kids = {}
for n in nodes.values(): kids.setdefault(n['parent'], []).append(n)
out = []
def walk(n, d):
    n['depth'] = d; out.append(n)
    for k in sorted(kids.get(n['id'], []), key=lambda k: (pos[k['from']], k['first'])): walk(k, d + 1)
walk(nodes['W'], 0)
assert len(out) == len(nodes), (len(out), len(nodes))
bad = []
for n in out:
    sib = kids.get(n['parent'], [])
for p, ks in kids.items():
    ks = sorted(ks, key=lambda k: (pos[k['from']], k['first']))
    for a, b in zip(ks, ks[1:]):
        if b['first'] < a['first']: bad.append(f'{p}: {b["id"]} n.{b["first"]} before {a["id"]} n.{a["first"]}')
print(len(out), 'parts;', 'order problems:', bad or 'none')
json.dump(out, open('whole-with-arguments.json', 'w'), ensure_ascii=False, indent=1)
for n in out:
    if n['depth'] <= 4 and not n['id'].startswith('I.1.'): print('  ' * n['depth'] + n['id'], n['from'], 'B' + str(n['book']), 'L' + str(n['lectio']), '|', n['en'])
