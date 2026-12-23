"""python3 -I check.py <Work> <out.json> [--books 1,2] [--context ID,ID] [--listed-parts yes] : prints OK, or every problem (exit 1).

Checks a drafted division against the Latin in in/<Work>.json (run prep.py first):
fields present; ids unique; each parent earlier in the list (or a --context id); `la` and `ibi` found word for word
in paragraph `said`; `said` not after `first`; `lectio` is the lectio of `first`; a part not before its parent nor
before its elder sibling; a broad node's parent broad (or context); a listed argument (`arg`) not broad and a leaf
(with --listed-parts it may have parts: only where the owner has ruled so); a part announced but never reached
(`unreached`; `lecture` is the one that takes it up, if any) has no `first`, no parts under it, and stands after its siblings;
every lectio of the books named lies under the broad outline (at or after its first broad node, which starts the
first lectio). Refuses an empty list.
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent


def flat(s):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', s)).strip().lower()


def main(argv):
    work, out_path = argv[0], argv[1]
    opts = dict(zip(argv[2::2], argv[3::2]))
    books = set(opts.get('--books', '').split(',')) - {''}
    context = set(opts.get('--context', '').split(',')) - {''}
    listed_parts = opts.get('--listed-parts') == 'yes'
    paras = json.load(open(HERE / f'in/{work}.json', encoding='utf-8'))
    idx = {p['k']: i for i, p in enumerate(paras)}
    out = json.load(open(out_path, encoding='utf-8'))
    if not out:
        sys.exit('empty: nothing checked')
    bad, seen, last_child, kids = [], {}, {}, set()
    who = {x['k']: x['authors'] for x in json.load(open(HERE / 'lectures.json', encoding='utf-8'))[work]}
    names = {a for v in who.values() for a in v}
    for i, n in enumerate(out):
        t = n.get('id', f'#{i}')
        stub = bool(n.get('unreached'))
        for f in ('id', 'en', 'la', 'said') + (() if stub else ('first', 'lectio')):
            if n.get(f) in (None, ''):
                bad.append(f'{t}: no {f}')
        if 'broad' not in n:
            bad.append(f'{t}: no broad')
        if t in seen:
            bad.append(f'{t}: id used twice')
        par = n.get('parent')
        if par is None and (i > 0 or context):
            bad.append(f'{t}: parent null (only the first node of the work may be the root)')
        elif par is not None and par not in seen and par not in context:
            bad.append(f'{t}: parent {par} missing or later in the list')
        seen[t] = n
        if par in seen and seen[par].get('unreached'):
            bad.append(f'{t}: child of {par}, a part never reached')
        if n.get('by') and n['by'] not in names:
            bad.append(f'{t}: by {n["by"]!r}, who wrote no lecture of this work')
        if n.get('lecture'):
            took = [a for k, v in who.items() if k == n['lecture'] or k.startswith(n['lecture'] + '.') for a in v]
            if not stub or not took or took == ['Thomas Aquinas'] * len(took):
                bad.append(f'{t}: lecture {n["lecture"]!r} is not one by another hand that takes the part up')
        if stub:
            if n.get('first') or n.get('lectio') or n.get('arg'):
                bad.append(f'{t}: a part never reached cannot have a first paragraph or be listed')
            if n['said'] not in idx:
                bad.append(f'{t}: said {n["said"]!r} is not a paragraph key')
            else:
                la = flat(paras[idx[n['said']]]['la'])
                bad += [f'{t}: {f} not found in {n["said"]}: {n[f][:60]!r}' for f in ('la', 'ibi') if n.get(f) and flat(n[f]) not in la]
            if n.get('broad') and par in seen and not seen[par].get('broad'):
                bad.append(f'{t}: broad, but its parent {par} is not')
            last_child[par] = n
            continue
        if n.get('said') not in idx or n.get('first') not in idx:
            bad.append(f'{t}: said {n.get("said")!r} or first {n.get("first")!r} is not a paragraph key')
            continue
        la = flat(paras[idx[n['said']]]['la'])
        if n.get('la') and flat(n['la']) not in la:
            bad.append(f'{t}: la not found in {n["said"]}: {n["la"][:60]!r}')
        if n.get('ibi') and flat(n['ibi']) not in la:
            bad.append(f'{t}: ibi not found in {n["said"]}: {n["ibi"]!r}')
        if idx[n['said']] > idx[n['first']]:
            bad.append(f'{t}: said {n["said"]} after first {n["first"]}')
        if paras[idx[n['first']]]['lectio'] != n.get('lectio'):
            bad.append(f'{t}: lectio {n.get("lectio")!r} but {n["first"]} is in {paras[idx[n["first"]]]["lectio"]}')
        if par in seen:
            pp = seen[par]
            if pp.get('first') in idx and idx[n['first']] < idx[pp['first']]:
                bad.append(f'{t}: first {n["first"]} before its parent {par} ({pp["first"]})')
            if n.get('broad') and not pp.get('broad'):
                bad.append(f'{t}: broad, but its parent {par} is not')
            if pp.get('arg') and not listed_parts:
                bad.append(f'{t}: child of the listed argument {par}')
            prev = last_child.get(par)
            if prev and prev.get('unreached'):
                bad.append(f'{t}: after {prev["id"]}, a part never reached')
            if prev and prev.get('first') in idx and idx[n['first']] < idx[prev['first']]:
                bad.append(f'{t}: first {n["first"]} before its elder sibling {prev["id"]} ({prev["first"]})')
            last_child[par] = n
        if n.get('arg') and n.get('broad'):
            bad.append(f'{t}: a listed argument cannot be broad')
    broad = sorted(idx[n['first']] for n in out if n.get('broad') and n.get('first') in idx)
    lects = {}
    for i, p in enumerate(paras):
        if not books or p['k'].split('.')[0] in books:
            lects.setdefault(p['lectio'], i)
    if not lects:
        bad.append(f'no lectio of books {sorted(books)} in {work}')
    if not broad:
        bad.append('no broad node')
    else:
        early = [lec for lec, i in lects.items() if i < broad[0]]
        if early:
            bad.append(f'lectiones before the first broad node: {early}')
    print('OK' if not bad else '\n'.join(bad))
    print(f'{len(out)} nodes ({sum(1 for n in out if n.get("broad"))} broad, {sum(1 for n in out if n.get("arg"))} listed), '
          f'{len(lects)} lectiones in scope', file=sys.stderr)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
