"""Cut the assembled divisions into review chunks: python3 -I prep.py -> in/<chunk>.txt (not tracked).

Each line is one part, indented by depth: id, parent, the paragraph where it is announced (said) and where its
exposition begins (first), broad/listed, heading, Aquinas's announcing words, the cue, the drafter's doubt.
The parts above the chunk's books that lead to it are given first, marked CONTEXT, and are not to be reviewed.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOP = HERE.parent
CHUNKS = {   # chunk: (work, books)
    'IntGC-Int': ('Int', None), 'IntGC-GC': ('GC', None),
    'SensMem-Sens': ('Sens', None), 'SensMem-Mem': ('Mem', None),
    'APo-1': ('APo', {'1'}), 'APo-2': ('APo', {'2'}),
    'Phys-1': ('Phys', {'1', '2', '3'}), 'Phys-2': ('Phys', {'4', '5'}), 'Phys-3': ('Phys', {'6', '7', '8'}),
    'Cael-1': ('Cael', {'pr', '1'}), 'Cael-2': ('Cael', {'2', '3'}),
    'Mete': ('Mete', None),
    'Meta-1': ('Meta', {'pr', '1', '2', '3'}), 'Meta-2': ('Meta', {'4', '5'}),
    'Meta-3': ('Meta', {'6', '7', '8', '9'}), 'Meta-4': ('Meta', {'10', '11', '12'}),
    'EN-1': ('EN', {'1', '2'}), 'EN-2': ('EN', {'3', '4'}), 'EN-3': ('EN', {'5', '6'}),
    'EN-4': ('EN', {'7', '8'}), 'EN-5': ('EN', {'9', '10'}),
    'Pol': ('Pol', None),
}


def nodes_of(chunk):
    work, books = CHUNKS[chunk]
    tree = json.load(open(TOP / f'{work}.json', encoding='utf-8'))
    mine = [n for n in tree if n['id'] != 'W' and (books is None or n['lectio'].split('.')[0] in books)]
    return work, tree, mine


def line(n, ctx):
    tag = 'CONTEXT ' if ctx else ''
    kind = 'BROAD' if n['broad'] else ('LISTED' if n.get('arg') else 'part')
    s = (f"{'  ' * n['depth']}{tag}[{n['id']}] parent={n['parent']} said={n['said']} first={n['first']} {kind}"
         f" | {n['en']} | la: {n['la']} | ibi: {n['ibi']}")
    return s + (f" | DRAFTER UNSURE: {n['unsure']}" if n.get('unsure') else '')


def main():
    (HERE / 'in').mkdir(exist_ok=True)
    for chunk in CHUNKS:
        work, tree, mine = nodes_of(chunk)
        ids = {n['id'] for n in mine}
        by_id = {n['id']: n for n in tree}
        ctx = set()
        for n in mine:
            p = n['parent']
            while p and p not in ids and p in by_id:
                ctx.add(p)
                p = by_id[p]['parent']
        lines = [line(n, n['id'] in ctx) for n in tree if n['id'] in ctx or n['id'] in ids]
        (HERE / f'in/{chunk}.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
        print(chunk, work, len(mine), 'parts', len(ctx), 'context')


if __name__ == '__main__':
    main()
