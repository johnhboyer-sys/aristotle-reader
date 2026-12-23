"""python3 -I build.py : parts-*.txt and notes.txt (written by hand from the Latin) -> Mete.json, Mete.notes.json"""
import json
from pathlib import Path
H = Path(__file__).resolve().parent
lec = {p['k']: p['lectio'] for p in json.load(open(H.parents[1] / 'in/Mete.json', encoding='utf-8'))}
out = []
for f in ('parts-2-3.txt', 'parts-4.txt'):
    for line in open(H / f, encoding='utf-8'):
        if not line.strip() or line.startswith('#'):
            continue
        c = [x.strip() for x in line.rstrip('\n').split('|')]
        c += [''] * (8 - len(c))
        i, en, la, said, first, ibi, fl, unsure = c
        assert len(c) == 8 and fl in ('', 'B', 'L'), line
        first = first or said
        n = {'id': 'A:' + i, 'parent': 'A:' + i.rsplit('.', 1)[0] if '.' in i else 'W', 'en': en, 'la': la, 'said': said, 'first': first,
             'ibi': ibi or None, 'lectio': lec.get(first), 'broad': fl == 'B', 'by': 'Anonymous'}
        if fl == 'L':
            n['arg'] = True
        if unsure:
            n['unsure'] = unsure
        out.append(n)
json.dump(out, open(H / 'Mete.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
notes = []
for line in open(H / 'notes.txt', encoding='utf-8') if (H / 'notes.txt').exists() else []:
    if not line.strip() or line.startswith('#'):
        continue
    c = [x.strip() for x in line.rstrip('\n').split('|')]
    assert len(c) in (4, 6), line
    n = dict(zip(('k', 'kind', 'la', 'note'), c))
    if len(c) == 6:
        n.update(en=c[4], under='A:' + c[5])
    notes.append(n)
json.dump(notes, open(H / 'Mete.notes.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
