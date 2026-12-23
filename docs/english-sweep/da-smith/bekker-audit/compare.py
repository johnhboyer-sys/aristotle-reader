"""The two blind readings beside each other. python3 -I compare.py OUT AUDIT
Writes OUT/first.json; prints how often they agree, by rule, and who needs a third reader."""
import collections, json, re, statistics as st, sys
O, A = sys.argv[1:3]; T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}; N = json.load(open(f'{O}/order.json')); out = []
for g in range(1, 9):
    a, b = (json.load(open(f'{A}/answers/{g}-{x}.json')) for x in 'ab')
    assert [x['n'] for x in a] == [x['n'] for x in b]
    out += [dict(n=x['n'], a=x, b=y) for x, y in zip(a, b)]
assert [x['n'] for x in out] == list(T), 'not every number once, in order'
for x in out:
    t, a, b = T[x['n']], x['a'], x['b']; d = abs(a['i'] - b['i']); why = []
    if d > 2: why.append('differ')
    if a['free'] or b['free']: why.append('free')
    if a.get('objection') or b.get('objection'): why.append('objection')
    if x['n'] == '405a25': why.append('shown in the brief')
    P = t['printed_line']; o = N.get(x['n'], {})
    if not why and o.get('reordered') and P and not P[0] - 11 <= a['i'] <= P[1] + 4: why.append('reordered, off the printed line')
    if not why and min(abs(t['rules'] - a['i']), abs(t['rules'] - b['i'])) > 2: why.append('script elsewhere')      # both readers may share a blind spot, R7 above all
    x.update(gap=d, third=why, rules=t['rules'], by=t['by'], now=t['now'], live=t['live'])
json.dump(out, open(f'{O}/first.json', 'w'), ensure_ascii=False, indent=0)
D = [x['gap'] for x in out]; print(len(out), 'numbers; same word', sum(d == 0 for d in D), 'within 2', sum(d <= 2 for d in D), '3-5', sum(3 <= d <= 5 for d in D), 'over 5', sum(d > 5 for d in D))
print('third reader:', sum(bool(x['third']) for x in out), collections.Counter(w for x in out for w in x['third']))
ok = [x for x in out if x['gap'] <= 2]
for k in ('rules', 'now', 'live'): e = [min(abs(x[k] - x['a']['i']), abs(x[k] - x['b']['i'])) for x in ok]; print(f'where the readers agree ({len(ok)}): {k} within 2 of them {sum(v <= 2 for v in e)}, over 5 {sum(v > 5 for v in e)}')
for r in sorted({x['by'] for x in out}): v = [x for x in ok if x['by'] == r]; print(f"  script says {r}: {len(v)}, readers elsewhere (over 2) {sum(min(abs(x['rules'] - x['a']['i']), abs(x['rules'] - x['b']['i'])) > 2 for x in v)}; readers’ own rule {dict(collections.Counter(x['a']['rule'] for x in v).most_common(5))}")
