"""Check a review's findings: python3 -I check.py <chunk> out/<chunk>.json -> OK, or the faults.

The file is {"chunk", "parts_read", "lectiones_read", "findings": [...]}. parts_read must equal the chunk's
part count (the reviewer says it read them all; the check will not take "nothing found" from a review that
says it read nothing). Each finding: kind one of KINDS; id a part of the chunk (null only for MISSING);
key a paragraph of the work; la found word for word in paragraph key; finding a sentence; proposed optional.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prep import CHUNKS, nodes_of  # noqa: E402

KINDS = {'MISSING', 'NOT-A-PART', 'HEADING', 'NESTING', 'PLACE', 'LIST', 'BROAD'}
HERE = Path(__file__).resolve().parent


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


def main(chunk, path):
    work, _, mine = nodes_of(chunk)
    ids = {n['id'] for n in mine}
    paras = {p['k']: norm(p['la']) for p in json.load(open(HERE.parent / f'in/{work}.json', encoding='utf-8'))}
    lect = {p.rsplit('.', 1)[0] for n in mine for p in (n['first'],)}
    r = json.load(open(path, encoding='utf-8'))
    bad = []
    if r.get('chunk') != chunk:
        bad.append(f'chunk is {r.get("chunk")!r}, not {chunk!r}')
    if r.get('parts_read') != len(mine):
        bad.append(f'parts_read {r.get("parts_read")} but the chunk has {len(mine)} parts')
    if not isinstance(r.get('lectiones_read'), int) or r['lectiones_read'] < len(lect):
        bad.append(f'lectiones_read {r.get("lectiones_read")}, the chunk spans at least {len(lect)}')
    fs = r.get('findings')
    if not isinstance(fs, list):
        bad.append('findings is not a list')
        fs = []
    for i, f in enumerate(fs):
        w = f'finding {i} ({f.get("id")})'
        if f.get('kind') not in KINDS:
            bad.append(f'{w}: kind {f.get("kind")!r}')
        if f.get('id') is None and f.get('kind') != 'MISSING':
            bad.append(f'{w}: id is null but kind is not MISSING')
        if f.get('id') is not None and f['id'] not in ids:
            bad.append(f'{w}: id not a part of this chunk')
        if f.get('key') not in paras:
            bad.append(f'{w}: key {f.get("key")!r} is not a paragraph')
        elif not f.get('la') or norm(f['la']) not in paras[f['key']]:
            bad.append(f'{w}: la not found in paragraph {f["key"]}')
        if not f.get('finding'):
            bad.append(f'{w}: no finding')
    for b in bad:
        print(b)
    print('OK' if not bad else f'{len(bad)} faults', f'({len(fs)} findings over {len(mine)} parts)')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
