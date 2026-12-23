"""One book's two blind readings beside each other. python3 -I compare.py OUT AUD BOOK
Writes AUD/first-<book>.json; prints how often they agree, by rule, and who needs a third reader."""
import collections, glob, json, os, sys
O, A, B = sys.argv[1:4]; T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json')) if t['chapter'].startswith(B + '.')}; out = []
for f in sorted(glob.glob(f'{A}/packets/b{B}-*.json')):
    g = os.path.basename(f)[:-5]; a, b = (json.load(open(f'{A}/answers/{g}-{x}.json')) for x in 'ab'); assert [x['n'] for x in a] == [x['n'] for x in b] == json.load(open(f))
    out += [dict(n=x['n'], a=x, b=y) for x, y in zip(a, b)]
assert out and [x['n'] for x in out] == list(T), 'not every number once, in order'
for x in out:
    t, a, b = T[x['n']], x['a'], x['b']; d = abs(a['i'] - b['i']); why = []; oa, ob = a.get('objection'), b.get('objection'); col = x['n'].endswith(('a1', 'b1')); x['both'] = None
    if col and a['rule'] == b['rule'] == 'R3' and oa and ob and abs(oa['i'] - ob['i']) <= 2: x['both'] = min(oa['i'], ob['i'])      # setting 3: both object to R3 and agree on a better word
    else:
        if d > 2: why.append('differ')
        if a['free'] or b['free']: why.append('free')
        if oa or ob: why.append('objection')
        if t['rules'] is not None and min(abs(t['rules'] - a['i']), abs(t['rules'] - b['i'])) > 2: why.append('script elsewhere')      # both readers may share a blind spot
    x.update(gap=d, third=why, rules=t['rules'], by=t['by'], now=t['now'])
json.dump(out, open(f'{A}/first-{B}.json', 'w'), ensure_ascii=False, indent=0)
D = [x['gap'] for x in out]; print(f'book {B}:', len(out), 'numbers; same word', sum(d == 0 for d in D), 'within 2', sum(d <= 2 for d in D), '3-5', sum(3 <= d <= 5 for d in D), 'over 5', sum(d > 5 for d in D))
print('third reader:', sum(bool(x['third']) for x in out), collections.Counter(w for x in out for w in x['third']), '; both object to R3 and agree:', [x['n'] for x in out if x['both'] is not None])
ok = [x for x in out if x['gap'] <= 2 and x['rules'] is not None]
for k in ('rules', 'now'): e = [min(abs(x[k] - x['a']['i']), abs(x[k] - x['b']['i'])) for x in ok if x[k] is not None]; print(f'where the readers agree ({len(e)}): {k} within 2 of them {sum(v <= 2 for v in e)}, over 5 {sum(v > 5 for v in e)}')
for r in sorted({x['by'] for x in ok}): v = [x for x in ok if x['by'] == r]; print(f"  script says {r}: {len(v)}, readers elsewhere (over 2) {sum(min(abs(x['rules'] - x['a']['i']), abs(x['rules'] - x['b']['i'])) > 2 for x in v)}; readers' own rule {dict(collections.Counter(x['a']['rule'] for x in v).most_common(5))}")
