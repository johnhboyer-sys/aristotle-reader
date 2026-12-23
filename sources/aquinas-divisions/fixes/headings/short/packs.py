"""Reading packs: python3 -I packs.py draft|read|outside [share ...]. draft -> pack-<share>.txt; read (after out-<share>.json) -> read-<share>.txt;
outside (after merge.py) -> outside/items-<share>.txt, with the joined wording, for a model of another family."""
import json
import sys
from pathlib import Path

H = Path(__file__).resolve().parent
ROOT = H.parents[2]
HEADS = json.load(open(H.parent / 'headings.json', encoding='utf-8'))
SHARES = {'meta': [('Meta', '')], 'phys-1': [('Phys', 'P1')], 'phys-2': [('Phys', 'P2')], 'cael': [('Cael', '')], 'int-pol': [('Int', ''), ('Pol', '')],
          'apo-gc': [('APo', ''), ('GC', '')], 'mete-parva': [('Mete', ''), ('Sens', ''), ('Mem', '')], 'en-1': [('EN', 'E1')], 'en-2': [('EN', 'E2')], 'en-3': [('EN', 'E3')]}


def share(name):
    return [h for w, p in SHARES[name] for h in HEADS if h['work'] == w and h['id'].startswith(p)]


def main(kind, names):
    if sum(len(share(s)) for s in SHARES) != len(HEADS):
        sys.exit('the shares do not cover the headings once each')
    listed = {(h['work'], h['id']) for h in HEADS}
    for name in names or SHARES:
        items = share(name)
        c = {}
        for f in H.glob('out-*.json') if kind == 'read' else []:
            c.update({(e['work'], e['id']): e['c'] for e in json.load(open(f, encoding='utf-8'))})
        if kind == 'outside':
            c = {(e['work'], e['id']): e['new'] for e in json.load(open(H / 'headings.json', encoding='utf-8'))}
        out, tree = [], {}
        for h in items:
            w = h['work']
            if w not in tree:
                ns = json.load(open(ROOT / f'{w}.json', encoding='utf-8'))
                tree[w] = (ns, {n['id']: n for n in ns}, json.load(open(ROOT / f'in/{w}.json', encoding='utf-8')))
            ns, by, ps = tree[w]
            pos = {p['k']: i for i, p in enumerate(ps)}
            n = by[h['id']]
            say = lambda x: c.get((w, x['id']), x['en']) + (' [*]' if (w, x['id']) in listed and kind == 'draft' else '')
            up, x = [], by.get(n['parent'])
            while x and len(up) < 3:
                up.append(say(x))
                x = by.get(x['parent'])
            i = ns.index(n)
            nxt = next((m for m in ns[i + 1:] if not m['id'].startswith(n['id'] + '.') and m.get('first')), None)
            a, b = pos[n['first']], pos[nxt['first']] if nxt else len(ps)
            text = ps[a]['la']
            if n.get('ibi'):                       # begin at the cue, if it is here
                at = text.lower().find(n['ibi'].lower()[:18])
                text = text[max(0, at - 40):] if at > 0 else text
            text += ''.join(f' [{p["k"]}] {p["la"]}' for p in ps[a + 1:b])
            fam = [m for m in ns if m['parent'] == n['parent']]
            kids = [m for m in ns if m['parent'] == n['id']]
            out.append('\n'.join([f'## {w} {n["id"]}  ({n["first"]})',
                                  ('>> ' + c[w, n['id']]) if kind != 'draft' else f'old: {n["en"]}',
                                  'above: ' + ' < '.join(up),
                                  'beside: ' + ' | '.join(('(this)' if m is n else say(m)) for m in fam),
                                  *(['below: ' + ' | '.join(say(m) for m in kids)] if kids else []),
                                  f'announced ({n["said"]}): {n["la"]}',
                                  f'Latin: {text[:1300]}{" …" if len(text) > 1300 else ""}']))
        f = H / {'draft': f'pack-{name}.txt', 'read': f'read-{name}.txt', 'outside': f'outside/items-{name}.txt'}[kind]
        f.parent.mkdir(exist_ok=True)
        f.write_text('\n\n'.join(out) + '\n', encoding='utf-8')
        print(f.name, len(items), f.stat().st_size)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
