"""Inputs for drafting Aquinas's division of each commentary: python3 -I prep.py -> in/<Work>.json, in/<Work>.txt

in/<Work>.json  every paragraph of Aquinas (Corpus Thomisticum, ../aquinas-latin/<Work>.json, corrections applied):
                {k, lectio, la}; k is "lib.lectio.n" (Mete: lib.cap.n; Sens, Mem: tr.l.n), "pr.N" for a prooemium.
in/<Work>.txt   the same, cut to the sentences where a division is likely: each paragraph's first sentence and every
                sentence naming a part or a place (ibi, primo/secundo/tertio, dividitur, facit, circa hoc, numbered
                reasons). A reading aid: the parts must be found and quoted from the full Latin in the .json.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORKS = ['Int', 'APo', 'Phys', 'Cael', 'GC', 'Mete', 'Sens', 'Mem', 'Meta', 'EN', 'Pol']
CUE = re.compile(r'\bibi\b|dividitur|divid[ui]|facit|circa (?:hoc|primum|secundum|tertium|quartum)|'
                 r'\b(?:primo|secundo|tertio|quarto|quinto|sexto|septimo|octavo)\b|'
                 r'\b(?:prim|secund|terti|quart|quint|sext)(?:a|am|o|um) (?:ratio|rationem|argument)', re.I)


def key(loc):
    if 'pr' in loc:
        return f"pr.{loc['pr']}", 'pr'
    if 'dedicatio' in loc:
        return 'pr.0', 'pr'
    a = loc.get('lib', loc.get('tr'))
    b = loc.get('l', loc.get('cap'))
    return f"{a}.{b}.{loc['n']}", f"{a}.{b}"


def main():
    (HERE / 'in').mkdir(exist_ok=True)
    for w in WORKS:
        rows = json.load(open(HERE.parent / f'aquinas-latin/{w}.json', encoding='utf-8'))
        paras, lines = [], []
        for r in rows:
            k, lec = key(r['loc'])
            paras.append({'k': k, 'lectio': lec, 'la': r['la']})
            s = re.split(r'(?<=[.;:?])\s+', r['la'])
            keep = [x for i, x in enumerate(s) if i == 0 or CUE.search(x)]
            lines.append(f"{k} | {' '.join(keep)}")
        assert len({p['k'] for p in paras}) == len(paras), w
        (HERE / f'in/{w}.json').write_text(json.dumps(paras, ensure_ascii=False, indent=0), encoding='utf-8')
        (HERE / f'in/{w}.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
        print(w, len(paras), 'paragraphs', len({p['lectio'] for p in paras}), 'lectiones')


if __name__ == '__main__':
    main()
