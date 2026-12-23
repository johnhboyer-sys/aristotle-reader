"""python3 -I compare.py <Work> <a.json> <b.json> [--lectures L,L] [--list] : how far two readers of the same lectures agree.

Two parts are the same if both readers quote the same place as announcing them (their `la` overlap in the same
paragraph), if both begin in the same paragraph at the same lemma, or if both
are the same member (say, the second) of a counted series that both found. Of the parts both found, it counts those that
begin in the same place, stand under the same parent, and are alike listed or not. --list prints the rest.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('check1', HERE.parent / 'check.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
flat = base.flat


def lemma(n):
    return tuple(re.findall(r'\w+', flat(n.get('ibi') or '')))[:2]


def match(a, b, text):
    def span(n):
        p, q = flat(text[n['said']]), flat(n['la'])
        i = p.find(q)
        return n['said'], i, i + len(q)
    pairs, used = {}, set()
    cand = []
    for x in a:
        for y in b:
            (ka, sa, ea), (kb, sb, eb) = span(x), span(y)
            over = (min(ea, eb) - max(sa, sb)) / max(1, min(ea - sa, eb - sb)) if ka == kb else 0
            same = x['first'] == y['first'] and lemma(x) and lemma(x) == lemma(y)
            if over > .5 or same:
                cand.append((over + (1 if x['first'] == y['first'] else 0) + (1 if same else 0) + (.5 if bool(x.get('arg')) == bool(y.get('arg')) else 0), x['id'], y['id']))
    for _, x, y in sorted(cand, key=lambda c: -c[0]):
        if x not in pairs and y not in used:
            pairs[x] = y
            used.add(y)
    A, B = {n['id']: n for n in a}, {n['id']: n for n in b}
    more = True
    while more:   # listed parts with the same place in a series both found, whatever words each reader quoted
        more = False
        for x in a:
            for y in b:
                if x['id'] not in pairs and y['id'] not in used and x.get('arg') and y.get('arg') and x['first'] == y['first'] \
                        and x['en'].split()[0] == y['en'].split()[0] and x['parent'] in A and pairs.get(x['parent']) == y['parent']:
                    pairs[x['id']] = y['id']
                    used.add(y['id'])
                    more = True
    return pairs


def main(argv):
    work, fa, fb = argv[:3]
    text = {p['k']: p['la'] for p in json.load(open(HERE / f'in/{work}.json', encoding='utf-8'))}
    a, b = (json.load(open(f, encoding='utf-8')) for f in (fa, fb))
    if '--lectures' in argv:
        only = set(argv[argv.index('--lectures') + 1].split(','))
        a, b = ([n for n in x if n['lectio'] in only] for x in (a, b))
    if not a or not b:
        sys.exit('nothing to compare')
    pairs = match(a, b, text)
    A, B = {n['id']: n for n in a}, {n['id']: n for n in b}
    where = sum(1 for x, y in pairs.items() if A[x]['first'] == B[y]['first'])
    par = sum(1 for x, y in pairs.items() if pairs.get(A[x]['parent'], 'W') == (B[y]['parent'] if B[y]['parent'] in B else 'W'))
    arg = sum(1 for x, y in pairs.items() if bool(A[x].get('arg')) == bool(B[y].get('arg')))
    n = len(pairs)
    print(f'{work}: {len(a)} and {len(b)} parts; {n} found by both ({100 * 2 * n // (len(a) + len(b))}%); of these {where} begin in the same '
          f'paragraph, {par} under the same parent, {arg} alike listed or not')
    if '--list' in argv:
        for t, xs, ys in ((fa, a, set(pairs)), (fb, b, set(pairs.values()))):
            for x in xs:
                if x['id'] not in ys:
                    print(f"  only {Path(t).parent.name}: {x['id']} {x['said']}>{x['first']} {x['en']!r} | {x['la'][:110]}")
        for x, y in pairs.items():
            p, q = A[x], B[y]
            d = [f for f, bad in (('first', p['first'] != q['first']), ('arg', bool(p.get('arg')) != bool(q.get('arg'))),
                                  ('parent', pairs.get(p['parent'], 'W') != (q['parent'] if q['parent'] in B else 'W'))) if bad]
            if d:
                print(f"  differ in {d}: {x} {p['first']} {p['en']!r} (under {A.get(p['parent'], {}).get('en')!r}) / {y} {q['first']} {q['en']!r} (under {B.get(q['parent'], {}).get('en')!r})")


if __name__ == '__main__':
    main(sys.argv[1:])
