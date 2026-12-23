"""The review page for the drafted divisions: python3 -I page.py -> page/index.html, page/<Work>.json (not tracked).

Each node: [depth, heading, range, bekker, broad, listed, latin, cue, paragraph, unsure]. The range runs from the
lectio where the part's exposition begins to the lectio of the last paragraph before the next part that is not
inside it ("Book I, lect. 3–5"; Meteora counts chapters; De sensu and De memoria one tractate each).
A part Aquinas announces and never reaches (`unreached`) shows the lecture that takes it up. The part is his and has no mark;
the lectures by another hand are listed at the head of the work with their authors (lectures.json).
main(src, dest) reads and writes other folders, for a trial.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORKS = [('Int', 'Peri hermeneias'), ('APo', 'Posterior Analytics'), ('Phys', 'Physics'), ('Cael', 'De caelo'),
         ('GC', 'De generatione'), ('Mete', 'Meteora'), ('Sens', 'De sensu'), ('Mem', 'De memoria'),
         ('Meta', 'Metaphysics'), ('EN', 'Ethics'), ('Pol', 'Politics')]
ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII']


def lect_name(work, lec):
    if lec == 'pr':
        return 'Prooemium'
    b, _, l = lec.partition('.')
    if not l:
        return f'Book {ROMAN[int(b)]}'
    if l.startswith('ch'):
        return f'Book {ROMAN[int(b)]}, on ch. {l[2:]}'
    unit = 'cap.' if work == 'Mete' else 'lect.'
    return f'{unit} {l}' if work in ('Sens', 'Mem') else f'Book {ROMAN[int(b)]}, {unit} {l}'


def span(work, a, b):
    if a == b:
        return lect_name(work, a)
    x, y = lect_name(work, a), lect_name(work, b)
    if a != 'pr' and b != 'pr' and a.split('.')[0] == b.split('.')[0]:
        return f"{x}–{y.split(' ')[-1]}"
    return f'{x} – {y}'


def rows(w, nodes, paras):
    idx = {p['k']: i for i, p in enumerate(paras)}
    out = []
    for i, n in enumerate(nodes):
        if n.get('unreached'):
            out.append([n['depth'], n['en'], n.get('mark') or (lect_name(w, n['lecture']) if n.get('lecture') else ''), '', int(n['broad']), 0, n['la'], n.get('ibi') or '', n['said'], ''])
            continue
        end = len(paras) - 1
        for m in nodes[i + 1:]:
            if m['depth'] <= n['depth'] and not m.get('unreached'):
                end = max(idx[n['first']], idx[m['first']] - 1)
                break
        rng = span(w, n['lectio'] if n['lectio'] != 'pr' else 'pr', paras[end]['lectio'])
        out.append([n['depth'], n['en'], rng, n.get('from') or '', int(n['broad']), int(bool(n.get('arg'))),
                    n['la'], n.get('ibi') or '', n['said'], n.get('unsure') or ''])
    return out


def others(w):
    """[[author, 'Book II, lect. 3–14'], ...]: the lectures by another hand, in runs."""
    runs = []
    for x in json.load(open(HERE / 'lectures.json', encoding='utf-8'))[w]:
        a = [n for n in x['authors'] if n != 'Thomas Aquinas']
        if a and len(x['authors']) > 1:
            runs.append([a[0], x['k'], x['k'], ' (in part)'])
        elif a and runs and runs[-1][0] == a[0] and not runs[-1][3] and runs[-1][2].split('.')[0] == x['k'].split('.')[0] and not runs[-1][4:]:
            runs[-1][2] = x['k']
        elif a:
            runs.append([a[0], x['k'], x['k'], ''])
        elif runs:
            runs[-1].append('end')
    return [[r[0], (lect_name(w, r[1]) if r[1] == r[2] else f"{lect_name(w, r[1])}–{r[2].split('.')[1].lstrip('ch')}") + r[3]] for r in runs]


def main(src=HERE, dest=HERE / 'page'):
    dest.mkdir(exist_ok=True)
    counts = {}
    for w, _ in WORKS:
        nodes = json.load(open(src / f'{w}.json', encoding='utf-8'))
        table = rows(w, nodes, json.load(open(HERE / f'in/{w}.json', encoding='utf-8')))
        (dest / f'{w}.json').write_text(json.dumps(table, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
        counts[w] = [len(table), sum(r[4] for r in table), sum(1 for r in table if r[9])]
    text = (HERE / 'page-template.html').read_text(encoding='utf-8')
    text = text.replace('/*WORKS*/', json.dumps([[w, t, *counts[w], others(w)] for w, t in WORKS], ensure_ascii=False))
    (dest / 'index.html').write_text(text, encoding='utf-8')
    print(counts)


if __name__ == '__main__':
    main()
