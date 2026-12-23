"""Check the drafts of new headings: python3 -I validate.py out-*.json. Exit 1 if anything is wrong or nothing was read."""
import json
import re
import sys
import unicodedata
from pathlib import Path

H = Path(__file__).resolve().parent
ROOT = H.parents[1]
flat = lambda s: re.sub(r'\s+', ' ', unicodedata.normalize('NFC', s)).strip().lower()


def main(files):
    bad, n, seen, trees = [], 0, set(), {}
    for f in files:
        for e in json.load(open(f, encoding='utf-8')):
            w, t = e['work'], f"{e['work']} {e['id']}"
            if w not in trees:
                ps = json.load(open(ROOT / f'in/{w}.json', encoding='utf-8'))
                trees[w] = ({x['id']: x for x in json.load(open(ROOT / f'{w}.json', encoding='utf-8'))}, flat(' '.join(p['la'] for p in ps)))
            nodes, text = trees[w]
            n += 1
            if t in seen: bad.append(f'{t}: twice')
            seen.add(t)
            if e['id'] not in nodes: bad.append(f'{t}: no such part'); continue
            if nodes[e['id']]['en'] != e['old']: bad.append(f'{t}: old heading differs')
            if e['verdict'] not in ('change', 'leave'): bad.append(f'{t}: verdict {e["verdict"]}')
            if e['verdict'] == 'change':
                if not e.get('new') or e['new'] == e['old']: bad.append(f'{t}: no new heading')
                elif len(e['new'].split()) > 16: bad.append(f'{t}: {len(e["new"].split())} words')
                if not e.get('key_la') or flat(e['key_la']) not in text: bad.append(f'{t}: key_la not in the Latin')
    print(f'{n} entries, {len(bad)} faults', *bad[:20], sep='\n')
    return 1 if bad or not n else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
