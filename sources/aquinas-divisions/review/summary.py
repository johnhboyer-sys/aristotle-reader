"""Count the review's findings: python3 -I summary.py -> a table by section and kind, and findings.json (all of them,
each with its work, chunk, and the part's current heading, for the ruling page)."""
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from prep import CHUNKS, nodes_of  # noqa: E402
from check import KINDS  # noqa: E402

KINDS = sorted(KINDS)


def main():
    allf, missing = [], []
    print(f'{"section":14}{"parts":>6}' + ''.join(f'{k[:7]:>8}' for k in KINDS) + f'{"all":>6}')
    for chunk in CHUNKS:
        p = HERE / f'out/{chunk}.json'
        if not p.exists():
            missing.append(chunk)
            continue
        work, _, mine = nodes_of(chunk)
        by_id = {n['id']: n for n in mine}
        fs = json.load(open(p, encoding='utf-8'))['findings']
        c = Counter(f['kind'] for f in fs)
        print(f'{chunk:14}{len(mine):>6}' + ''.join(f'{c[k]:>8}' for k in KINDS) + f'{len(fs):>6}')
        for i, f in enumerate(fs):
            n = by_id.get(f['id'])
            allf.append({'n': f'{chunk}#{i}', 'work': work, 'chunk': chunk, **f,
                         'en': n['en'] if n else None, 'lectio': n['lectio'] if n else f['key'].rsplit('.', 1)[0]})
    c = Counter(f['kind'] for f in allf)
    print(f'{"all":14}{"":>6}' + ''.join(f'{c[k]:>8}' for k in KINDS) + f'{len(allf):>6}')
    if missing:
        print('not yet in:', ', '.join(missing))
    (HERE / 'findings.json').write_text(json.dumps(allf, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
