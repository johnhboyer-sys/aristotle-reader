"""Who wrote each lecture: python3 -I lectures.py -> lectures.json (tracked).

{work: [{"k": "2.3", "authors": ["Cajetan"]}, ...]} in order. Aquinas's lectures are read from in/<Work>.json, the others'
from ../aquinas-latin/continuations/<Work>.json. A lecture both had a hand in has both names, Aquinas first (Meteora II, 10).
The De caelo continuation goes by Aristotle's chapters, so its keys are "3.ch4".
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
AQUINAS = 'Thomas Aquinas'
WORKS = 'Int APo Phys Cael GC Mete Sens Mem Meta EN Pol'.split()


def key(k):
    return [-1] if k == 'pr' else [int(re.sub(r'\D', '', x)) for x in k.split('.')]


def lectures(work):
    who = {}
    for p in json.load(open(HERE / f'in/{work}.json', encoding='utf-8')):
        who[p['lectio']] = [AQUINAS]
    other = HERE / f'../aquinas-latin/continuations/{work}.json'
    if other.exists():
        for r in json.load(open(other, encoding='utf-8')):
            b, (unit, n) = r['book'].split()[-1], r['lecture'].split()
            k = f'{b}.{"ch" if unit == "Chapter" else ""}{n}'
            if r['author'] not in who.setdefault(k, []):
                who[k].append(r['author'])
    return [{'k': k, 'authors': a} for k, a in sorted(who.items(), key=lambda x: key(x[0]) if 'ch' not in x[0] else [key(x[0])[0], 1000 + key(x[0])[1]])]


if __name__ == '__main__':
    out = {w: lectures(w) for w in WORKS}
    with open(HERE / 'lectures.json', 'w', encoding='utf-8') as f:
        f.write('{\n' + ',\n'.join(f'"{w}": [\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in v) + '\n]' for w, v in out.items()) + '\n}\n')
    print({w: [len(v), sum(1 for x in v if x['authors'] != [AQUINAS])] for w, v in out.items()})
