"""python3 -I validate.py out-X.json | check-X.json ... Exit 1 on a fault, or if nothing was read. Notes are not faults."""
import json
import re
import sys
import unicodedata
from pathlib import Path

H = Path(__file__).resolve().parent
ROOT = H.parents[2]
sys.path.insert(0, str(H))
import packs  # noqa: E402

flat = lambda s: re.sub(r'\s+', ' ', unicodedata.normalize('NFC', s)).strip().lower()
ACT = re.compile(r'\b(stated|concluded|shown|made (plain|clear)|explained|proposed|set (out|down)|raised|given|recited|manifested|determined|expounded|laid down)\s*($|:)'
                 r'|^(Statement|Determination|Manifestation|Exposition|Presentation|Pursuit|The proposition|The point|Explanation)\b', re.I)


def heading(c, t, bad, note):
    n = len(c.split())
    if n > 10: bad.append(f'{t}: {n} words: {c}')
    if ACT.search(c): bad.append(f'{t}: reports the act: {c}')
    if c.endswith('.') or not c[:1].isupper() and c[:1] not in '"“_': bad.append(f'{t}: case or full stop: {c}')
    if re.search(r'\b(Aristotle|he|his|its|it|their|they|them|this|these)\b', c): note.append(f'{t}: a pronoun, or his name: {c}')


def main(files):
    bad, note, n = [], [], 0
    for f in files:
        name = re.fullmatch(r'(out|check)-(.+)\.json', Path(f).name)
        es = json.load(open(H / Path(f).name, encoding='utf-8'))
        want = [(h['work'], h['id']) for h in packs.share(name[2])]
        if [(e['work'], e['id']) for e in es] != want:
            bad.append(f'{f}: not the parts of the share, in order; missing {[x for x in want if x not in {(e["work"], e["id"]) for e in es}][:5]}')
        new = {(e['work'], e['id']): e.get('c') or e.get('better') for e in es}
        for w in dict.fromkeys(e['work'] for e in es):
            la = flat(' '.join(p['la'] for p in json.load(open(ROOT / f'in/{w}.json', encoding='utf-8'))))
            ns = json.load(open(ROOT / f'{w}.json', encoding='utf-8'))
            now = {x['id']: new.get((w, x['id'])) or x['en'] for x in ns}
            up = {x['id']: x['parent'] for x in ns}
            fam = {}
            for x in ns: fam.setdefault(x['parent'], []).append(x['id'])
            for e in (e for e in es if e['work'] == w):
                n, t = n + 1, f'{w} {e["id"]}'
                if name[1] == 'check' and e.get('verdict') == 'fine': continue
                if name[1] == 'check' and (e.get('verdict') != 'fault' or not e.get('why')): bad.append(f'{t}: no verdict or no reason'); continue
                c, q = new[w, e['id']], e.get('key_la') or e.get('la')
                if not c: bad.append(f'{t}: no heading'); continue
                if not q or flat(q) not in la: bad.append(f'{t}: the Latin quoted is not in the text')
                heading(c, t, bad, note)
                if flat(c) == flat(now.get(up[e['id']], '')): bad.append(f'{t}: the same as its parent: {c}')
                if name[1] == 'out' and any(flat(c) == flat(now[i]) for i in fam[up[e['id']]] if i != e['id']): bad.append(f'{t}: the same as a sibling: {c}')
                if name[1] == 'out' and any(flat(c) == flat(now[i]) for i in fam.get(e['id'], [])): bad.append(f'{t}: the same as a child: {c}')
    print(f'{n} entries, {len(bad)} faults, {len(note)} notes', *bad[:40], *(f'note  {x}' for x in note[:40]), sep='\n')
    return 1 if bad or not n else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
