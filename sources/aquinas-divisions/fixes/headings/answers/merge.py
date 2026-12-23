"""Join the readings on question or answer: python3 -I merge.py [A|B] -> headings.json, sample.json, open.txt. Applies nothing.

Each entry is that of ../short/headings.json with: `last`, the short wording before this; `mode` (problem, answer, none) and `mode_la`; `ask` and `tell`,
where the part has them; `turn`, "agreed", "corrected" by the second reader (then `first`-reading fields under `was`), or "decided" in `mine.json`
({"<Work> <id>": {fields}}); `open`, what John must look at. `new` is what would stand:
  A  a part in answer mode takes its question;   B  it takes its answer, and its question where no answer fits.
In both, a part in problem mode takes its question, and one with no mode stays as it was, or takes its `fix`. A is only what stands until John chooses.
../ready.py, ../page.py and the outside check read headings.json.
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
ASKS = {('Phys', 'P2:1.1.2.1.1'): 'How change is divided', ('Phys', 'P2:1.1.2.1.1.2'): 'The three kinds of change', ('Phys', 'P2:1.1.2.1.2'): 'Which kinds of change are motion'}
TELLS = {('EN', 'E2:2.2.2.1.1.2.1.2.2.1.1.1'): 'Shame is a passion, not a habit'}   # John's wordings
FIELDS = ('mode', 'mode_la', 'ask', 'tell', 'no_tell', 'fix', 'la', 'why')


def load(name):
    return json.load(open(H / name, encoding='utf-8'))


def stand(r, choice):
    return (r.get('tell') if choice == 'B' else None) or r.get('ask') or r.get('fix') or r['last']


def main(choice):
    mine = load('mine.json') if (H / 'mine.json').exists() else {}
    first, second, out, bad, note = {}, {}, [], [], []
    for s in packs.SHARES:
        first |= packs.reading(s)
        second |= {(e['work'], e['id']): e for e in load(f'check-{s}.json')}
    for h in packs.HEADS:
        k = h['work'], h['id']
        e, c, m = first[k], second.get(k, {}), mine.pop(' '.join(k), None)
        r = {x: h[x] for x in ('work', 'id', 'said', 'first', 'old', 'b')} | {'last': h['new'], 'key_la': h['key_la']} | {x: e[x] for x in FIELDS if e.get(x)}
        if packs.judged(e):
            r['turn'] = 'agreed'
        if c.get('verdict') == 'fault':
            fix = {x: c[x] for x in FIELDS if c.get(x)}
            r |= fix | {'turn': 'corrected', 'was': {x: e[x] for x in fix if e.get(x)}}
        if m:
            r |= m | {'turn': 'decided'}
        for x in {'problem': ('tell', 'no_tell', 'fix'), 'answer': ('fix',), 'none': ('ask', 'tell', 'no_tell', 'mode_la')}[r['mode']]:
            r.pop(x, None)
        if r.get('tell'):
            r.pop('no_tell', None)
        op = [m['open']] if m and 'open' in m else [x['open'] for x in (e, c) if x.get('open')]
        r.pop('open', None)
        if any(op):
            r['open'] = ' '.join(op)
        r['new'] = stand(r, choice)
        if (r.get('tell') and choice == 'B' or r.get('fix')) and r.get('la'):
            r['key_la'] = r['la']
        bad += [f'{" ".join(k)}: {x}' for x in v.faults(r, h['new'], bool(v.OPENS.search(h['new'])))]
        for want, f in ((ASKS, 'ask'), (TELLS, 'tell')):
            if k in want and r.get(f, h['new']) != want[k]:
                bad.append(f'{k}: not John\'s wording: {r.get(f)}')
        for x in v.WORDS:
            if r.get(x): v.heading(r[x], f'{" ".join(k)} {x}', bad, note)
        out.append(r)
    bad += [f'{k}: in mine.json, and not a part of the list' for k in mine]
    for w in dict.fromkeys(r['work'] for r in out):
        W = packs.Work(w)
        la = v.flat(' '.join(p['la'] for p in W.ps))
        bad += [f'{w} {r["id"]}: {x} not in the Latin' for r in out if r['work'] == w for x in ('key_la', 'mode_la', 'la') if r.get(x) and v.flat(r[x]) not in la]
        for ab in 'AB':   # each choice must hold as a whole
            new = {r['id']: stand(r, ab) for r in out if r['work'] == w}
            now, fam = {n['id']: v.flat(new.get(n['id'], n['en'])) for n in W.ns}, {}
            for n in W.ns:
                i, up = n['id'], n['parent']
                if up in now and now[i] == now[up] and (i in new or up in new):
                    bad.append(f'{ab} {w} {i}: the same as its parent: {now[i]}')
                twin = fam.setdefault((up, now[i]), i)
                if twin != i and (i in new or twin in new):
                    bad.append(f'{ab} {w} {i}: the same as its sibling {twin}: {now[i]}')
    both = [r for r in out if r.get('tell')]
    print(f'{len(out)} headings; modes {dict(Counter(r["mode"] for r in out))}; {len(both)} with question and answer, {sum(bool(r.get("no_tell")) for r in out)} in answer mode with the question alone; '
          f'read twice {dict(Counter(r["turn"] for r in out if "turn" in r))}; open {sum("open" in r for r in out)}')
    for ab in 'AB':
        size = [len(stand(r, ab).split()) for r in out]
        print(f'{ab}: {sum(stand(r, ab) != r["last"] for r in out)} differ from the last wording; "Whether" {sum(stand(r, ab).startswith("Whether") for r in out)}; median {statistics.median(size)}, longest {max(size)}')
    print(f'standing as {choice}; {len(bad)} faults', *bad, sep='\n')
    if bad:
        return 1
    dump = lambda name, x: (H / name).write_text(json.dumps(x, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    dump('headings.json', out)
    dump('sample.json', [{x: r.get(x) for x in ('work', 'id', 'first', 'old', 'last', 'mode', 'mode_la', 'ask', 'tell')} for r in random.Random(20261223).sample(both, min(20, len(both)))])
    (H / 'open.txt').write_text(''.join(f'{r["work"]} {r["first"]} [{r["id"]}] ask "{r.get("ask") or r["new"]}", tell "{r.get("tell", "")}": {r["open"]}\n' for r in out if 'open' in r), encoding='utf-8')
    return 0


if __name__ == '__main__':
    sys.exit(main((sys.argv[1:] or ['A'])[0]))
