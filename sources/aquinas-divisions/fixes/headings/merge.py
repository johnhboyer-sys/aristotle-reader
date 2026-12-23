"""Join the first and the second reading: python3 -I merge.py -> headings.json. Applies nothing.

Each entry: the part, `old`, `new`, `key_la`, and `second`: "agreed", or "corrected" with the first draft, the reason, and
the Latin the second reader quotes. `mine.json`, if there, holds the decisions made afterwards where neither stands:
{"<Work> <id>": {"new": ..., "why": ...}} ("new": null leaves the old heading). An entry left as it is stays out.
"""
import json
import sys
from pathlib import Path

import importlib.util

H = Path(__file__).resolve().parent
SHARES = ['meta-int', 'phys', 'cael-pol', 'small', 'en-1', 'en-2']
WORKS = 'Int APo Phys Cael GC Mete Sens Mem Meta EN Pol'.split()
spec = importlib.util.spec_from_file_location('validate', H / 'validate.py')
validate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validate)


def load(name):
    return json.load(open(H / name, encoding='utf-8'))


def main():
    mine = load('mine.json') if (H / 'mine.json').exists() else {}
    out, used, left = [], set(), 0
    for s in SHARES:
        first, second = load(f'out-{s}.json'), load(f'check-{s}.json')
        if [(e['work'], e['id']) for e in first] != [(c['work'], c['id']) for c in second]:
            sys.exit(f'{s}: the two readings do not list the same parts')
        for e, c in zip(first, second):
            r = {k: e[k] for k in ('work', 'id', 'said', 'first', 'old')} | {'new': e.get('new'), 'key_la': e.get('key_la'), 'second': 'agreed'}
            if c['verdict'] == 'fault':
                r |= {'new': c['better'], 'second': 'corrected', 'first_draft': e.get('new'), 'why': c['why'], 'key_la': c['la']}
            k = f"{e['work']} {e['id']}"
            if k in mine:
                used.add(k)
                r |= {'new': mine[k]['new'], 'why': mine[k]['why'], 'second': 'decided', 'first_draft': e.get('new')} | ({'key_la': mine[k]['key_la']} if 'key_la' in mine[k] else {})
            if not r['new'] or r['new'] == r['old']:
                left += 1
                continue
            out.append(r | {'verdict': 'change'})
    for k, v in mine.items():     # parts neither reading listed
        if k not in used:
            w, i = k.split(' ', 1)
            n = next(x for x in json.load(open(validate.ROOT / f'{w}.json', encoding='utf-8')) if x['id'] == i)
            out.append({'work': w, 'id': i, 'said': n['said'], 'first': n['first'], 'old': n['en'], 'new': v['new'], 'key_la': v['key_la'], 'why': v['why'], 'second': 'decided', 'verdict': 'change'})
    order = {(w, n['id']): (a, b) for a, w in enumerate(WORKS) for b, n in enumerate(json.load(open(validate.ROOT / f'{w}.json', encoding='utf-8')))}
    out.sort(key=lambda r: order[r['work'], r['id']])
    (H / 'headings.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    by = {}
    for r in out:
        by[r['second']] = by.get(r['second'], 0) + 1
    print(f'{len(out)} to change {by}, {left} left as they are')
    return validate.main([H / 'headings.json'])


if __name__ == '__main__':
    sys.exit(main())
