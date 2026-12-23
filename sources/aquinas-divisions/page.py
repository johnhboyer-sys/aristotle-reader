"""The review page for the drafted divisions: python3 -I page.py -> page/index.html, page/<Work>.json (not tracked).

Each node: [depth, heading, range, bekker, broad, listed, latin, cue, paragraph, unsure]. The range runs from the
lectio where the part's exposition begins to the lectio of the last paragraph before the next part that is not
inside it ("Book I, lect. 3–5"; Meteora counts chapters; De sensu and De memoria one tractate each).
A part Aquinas announces and never reaches (`reached`) has no range: the row says who took it up instead.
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
    b, l = lec.split('.')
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
        if n.get('reached'):
            out.append([n['depth'], n['en'], n['reached'], '', int(n['broad']), 0, n['la'], n.get('ibi') or '', n['said'], ''])
            continue
        end = len(paras) - 1
        for m in nodes[i + 1:]:
            if m['depth'] <= n['depth'] and not m.get('reached'):
                end = max(idx[n['first']], idx[m['first']] - 1)
                break
        rng = span(w, n['lectio'] if n['lectio'] != 'pr' else 'pr', paras[end]['lectio'])
        out.append([n['depth'], n['en'], rng, n.get('from') or '', int(n['broad']), int(bool(n.get('arg'))),
                    n['la'], n.get('ibi') or '', n['said'], n.get('unsure') or ''])
    return out


def main(src=HERE, dest=HERE / 'page'):
    dest.mkdir(exist_ok=True)
    counts = {}
    for w, _ in WORKS:
        nodes = json.load(open(src / f'{w}.json', encoding='utf-8'))
        table = rows(w, nodes, json.load(open(HERE / f'in/{w}.json', encoding='utf-8')))
        (dest / f'{w}.json').write_text(json.dumps(table, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
        counts[w] = [len(table), sum(r[4] for r in table), sum(1 for r in table if r[9])]
    text = (HERE / 'page-template.html').read_text(encoding='utf-8')
    text = text.replace('/*WORKS*/', json.dumps([[w, t, *counts[w]] for w, t in WORKS], ensure_ascii=False))
    (dest / 'index.html').write_text(text, encoding='utf-8')
    print(counts)


if __name__ == '__main__':
    main()
