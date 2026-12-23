"""Join the readings on question or answer: python3 -I merge.py -> headings.json, sample.json, open.txt. Applies nothing.

Each entry is that of ../short/headings.json, with `kind` (question, answer, topic). A changed one has `last` (the short wording before it), the new `new`
and `key_la`, `why`, and `turn`: "agreed", "corrected" by the second reader, or "decided" in `mine.json` ({"<Work> <id>": {"new", "why", "key_la", "open"?}}).
`open` is what John must decide. ../ready.py, ../page.py and the outside check read this file.
"""
import importlib.util
import json
import random
import statistics
import sys
from collections import Counter
from pathlib import Path

H = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('answers_validate', H / 'validate.py')
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
packs = v.packs
FIXED = {('Phys', 'P2:1.1.2.1.1'): 'How change is divided', ('Phys', 'P2:1.1.2.1.1.2'): 'The three kinds of change', ('Phys', 'P2:1.1.2.1.2'): 'Which kinds of change are motion',
         ('EN', 'E2:2.2.2.1.1.2.1.2.2.1.2.1.1'): 'Shame as proper to youth'}   # John's


def load(name):
    return json.load(open(H / name, encoding='utf-8'))


def main():
    mine = load('mine.json') if (H / 'mine.json').exists() else {}
    first, second, out, bad, note = {}, {}, [], [], []
    for s in packs.SHARES:
        first |= {(e['work'], e['id']): e for e in load(f'out-{s}.json')}
        second |= {(e['work'], e['id']): e for e in load(f'check-{s}.json')}
    for h in packs.HEADS:
        k = h['work'], h['id']
        e, c, m = first[k], second.get(k), mine.pop(' '.join(k), None)
        r = h | {'kind': e['kind']}
        if e['do'] == 'change':
            r |= {'last': h['new'], 'new': e['new'], 'key_la': e['la'], 'why': e['why'], 'turn': 'agreed'}
            if c['verdict'] == 'fault':
                r |= {'new': c['better'], 'key_la': c['la'], 'turn': 'corrected', 'why': c['why'], 'turn_first': e['new']}
        op = [x['open'] for x in (e, c or {}) if x.get('open')]
        if op:
            r['open'] = ' '.join(op)
        if m:
            r |= {'last': h['new'], 'turn': 'decided'} | m
            if not m.get('open', True):
                r.pop('open')
            if r['new'] == h['new']:
                r.pop('last'), r.pop('turn')
        if k in FIXED and r['new'] != FIXED[k]:
            bad.append(f'{k}: not the wording John settled: {r["new"]}')
        v.heading(r['new'], ' '.join(k), bad, note)
        out.append(r)
    bad += [f'{k}: in mine.json, and not a part of the list' for k in mine]
    new = {(r['work'], r['id']): r['new'] for r in out}
    for w in dict.fromkeys(r['work'] for r in out):
        W = packs.Work(w)
        la = v.flat(' '.join(p['la'] for p in W.ps))
        now = {n['id']: v.flat(new.get((w, n['id']), n['en'])) for n in W.ns}
        fam = {}
        for n in W.ns:
            i, ours = n['id'], (w, n['id']) in new
            if n['parent'] in now and now[i] == now[n['parent']] and (ours or (w, n['parent']) in new):
                bad.append(f'{w} {i}: the same as its parent: {now[i]}')
            twin = fam.setdefault((n['parent'], now[i]), i)
            if twin != i and (ours or (w, twin) in new):
                bad.append(f'{w} {i}: the same as its sibling {twin}: {now[i]}')
        bad += [f'{w} {r["id"]}: key_la not in the Latin' for r in out if r['work'] == w and v.flat(r['key_la']) not in la]
    size = [len(r['new'].split()) for r in out]
    ch = [r for r in out if 'last' in r]
    print(f'{len(out)} headings, {len(ch)} changed {dict(Counter(r["turn"] for r in ch))}, by what they were {dict(Counter(r["kind"] for r in ch))}; '
          f'kept {dict(Counter(r["kind"] for r in out if "last" not in r))}; "Whether" {sum(r["new"].startswith("Whether") for r in out)}, open {sum("open" in r for r in out)}; '
          f'words: median {statistics.median(size)}, longest {max(size)}; {len(bad)} faults', *bad, sep='\n')
    if bad:
        return 1
    dump = lambda name, x: (H / name).write_text(json.dumps(x, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    dump('headings.json', out)
    dump('sample.json', [{x: r[x] for x in ('work', 'id', 'first', 'old', 'last', 'new')} for r in random.Random(20261223).sample(ch, min(20, len(ch)))])
    (H / 'open.txt').write_text('\n'.join(f'{r["work"]} {r["first"]} [{r["id"]}] "{r["new"]}": {r["open"]}' for r in out if 'open' in r) + '\n', encoding='utf-8')
    return 0


if __name__ == '__main__':
    sys.exit(main())
