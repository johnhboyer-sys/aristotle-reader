"""Join the two readings of the shorter headings: python3 -I merge.py -> headings.json. Applies nothing.

Each entry: the part, `old`, `b` (the longer draft of ../headings.json), `new` (the shorter one), `key_la`, and `second`:
"agreed"; "corrected", with the first draft, the reason, and the Latin the second reader quotes; or "decided", from `mine.json`
({"<Work> <id>": {"new", "why", "key_la"}}), for what was settled after both. `manner: "John"` marks the three he was shown.
"""
import json
import statistics
import sys
from pathlib import Path

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import packs  # noqa: E402
import validate  # noqa: E402

JOHN = {'P2:1.1.2.1.1': 'How change is divided', 'P2:1.1.2.1.1.2': 'The three kinds of change', 'P2:1.1.2.1.2': 'Which kinds of change are motion'}


def load(name):
    return json.load(open(H / name, encoding='utf-8'))


def main():
    mine = load('mine.json') if (H / 'mine.json').exists() else {}
    first, second, out, bad, note = {}, {}, [], [], []
    for s in packs.SHARES:
        first.update({(e['work'], e['id']): e for e in load(f'out-{s}.json')})
        second.update({(e['work'], e['id']): e for e in load(f'check-{s}.json')})
    for h in packs.HEADS:
        k = h['work'], h['id']
        e, c = first[k], second[k]
        r = {x: h[x] for x in ('work', 'id', 'said', 'first', 'old')} | {'b': h['new'], 'new': e['c'], 'key_la': e['key_la'], 'second': 'agreed'}
        if c['verdict'] == 'fault':
            r |= {'new': c['better'], 'key_la': c['la'], 'second': 'corrected', 'first_draft': e['c'], 'why': c['why']}
        m = mine.pop(' '.join(k), None)
        if m:
            r |= {'second': 'decided', 'first_draft': e['c']} | m
        if h['work'] == 'Phys' and h['id'] in JOHN:
            r['manner'] = 'John'
            if r['new'] != JOHN[h['id']]:
                bad.append(f'{k}: not the wording John saw: {r["new"]}')
        if e.get('unsure') and r['second'] == 'agreed':
            r['unsure'] = e['unsure']
        validate.heading(r['new'], ' '.join(k), bad, note)
        out.append(r)
    bad += [f'{k}: in mine.json, and not a part of the list' for k in mine]
    new = {(r['work'], r['id']): r['new'] for r in out}
    for w in dict.fromkeys(r['work'] for r in out):   # as they would stand together
        ns = json.load(open(packs.ROOT / f'{w}.json', encoding='utf-8'))
        now = {n['id']: new.get((w, n['id']), n['en']).lower() for n in ns}
        la = validate.flat(' '.join(p['la'] for p in json.load(open(packs.ROOT / f'in/{w}.json', encoding='utf-8'))))
        fam = {}
        for n in ns:
            i, touched = n['id'], (w, n['id']) in new
            if n['parent'] in now and now[i] == now[n['parent']] and (touched or (w, n['parent']) in new):
                bad.append(f'{w} {i}: the same as its parent: {now[i]}')
            twin = fam.setdefault((n['parent'], now[i]), i)
            if twin != i and (touched or (w, twin) in new):
                bad.append(f'{w} {i}: the same as its sibling {twin}: {now[i]}')
        bad += [f'{w} {r["id"]}: key_la not in the Latin' for r in out if r['work'] == w and validate.flat(r['key_la']) not in la]
    by = {}
    for r in out:
        by[r['second']] = by.get(r['second'], 0) + 1
    size = [len(r['new'].split()) for r in out]
    print(f'{len(out)} headings {by}; words: median {statistics.median(size)}, longest {max(size)}; {len(bad)} faults', *bad, sep='\n')
    if bad:
        return 1
    (H / 'headings.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    return 0


if __name__ == '__main__':
    sys.exit(main())
