"""python3 -I review_check.py <Work> <outline.json> <review.json> [--partial] : every part has a verdict, once; quotations found.
New headings pass the same rules as drafted ones. --partial: the review covers only some of the outline's parts."""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('ccheck', HERE / 'check.py')
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


def main(work, outline, review, *opt):
    parts = {n['id']: n for n in json.load(open(outline, encoding='utf-8'))}
    text = {p['k']: p['la'] for p in json.load(open(HERE / f'in/{work}.json', encoding='utf-8'))}
    rows, bad, seen = json.load(open(review, encoding='utf-8')), [], set()
    if not rows:
        sys.exit('empty: nothing checked')
    for i, r in enumerate(rows):
        t, v = r.get('id') or f'entry {i}', r.get('verdict')
        if v not in ('ok', 'change', 'doubtful', 'missing'):
            bad.append(f'{t}: verdict {v!r}')
        if v == 'missing':
            if c.flat(r.get('la') or '?') not in c.flat(text.get(r.get('k'), '')) or not r.get('en') or r.get('parent') not in parts:
                bad.append(f'{t}: missing needs k, la found there, en, and a parent')
            continue
        if r.get('id') not in parts or r['id'] in seen:
            bad.append(f'{t}: no such part, or judged twice')
        seen.add(r.get('id'))
        if v == 'change' and not (r.get('new') and r.get('key_la')) or v in ('change', 'doubtful') and not r.get('why'):
            bad.append(f'{t}: {v} needs why, and a change needs new and key_la')
        if r.get('key_la') and c.flat(r['key_la']) not in c.flat(text.get(r.get('k'), '')):
            bad.append(f"{t}: key_la not found in {r.get('k')}")
        if r.get('new') and (len(r['new'].split()) > 16 or c.REJECT.search(r['new']) and not r.get('ok')):
            bad.append(f"{t}: the new heading is too long or of the rejected kind: {r['new']!r}")
    left = [i for i in parts if i not in seen]
    if left and '--partial' not in opt:
        bad.append(f'{len(left)} parts without a verdict: {left[:8]}')
    print('\n'.join(bad) or 'OK')
    print({v: sum(1 for r in rows if r.get('verdict') == v) for v in ('ok', 'change', 'doubtful', 'missing')}, file=sys.stderr)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:]))
