"""The two blind readings beside each other. python3 -I compare.py OUT READ [BOOKS]   (BOOKS like 1 or 12; all when left out)
Writes OUT/first-<books>.json: how often they agree, and which numbers go to a third reader, and why."""
import collections, glob, json, os, re, sys
O, R = sys.argv[1:3]; B = sys.argv[3] if len(sys.argv) > 3 else None; T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json')) if not B or t['chapter'][0] in B}; out = []
ps = sorted(os.path.basename(p)[:-3] for p in glob.glob(f'{R}/packets/[0-9]p*.md') if not B or os.path.basename(p)[0] in B); ps.sort(key=lambda g: [int(x) for x in g.split('p')])
for g in ps:
    a, b = (json.load(open(f'{R}/answers/{g}-{x}.json')) for x in 'ab'); assert [x['n'] for x in a] == [x['n'] for x in b]; out += [dict(n=x['n'], a=x, b=y) for x, y in zip(a, b)]
assert [x['n'] for x in out] == list(T), 'not every number once, in order'
for x in out:
    t, a, b = T[x['n']], x['a'], x['b']; d = abs(a['i'] - b['i']); why = []; oa, ob = a.get('objection'), b.get('objection'); x['r3'] = None
    first = re.search(r'[ab]1$', x['n'])
    if first and oa and ob and abs(oa['i'] - ob['i']) <= 2 and not (a['free'] or b['free']): x['r3'] = oa['i'] if t['rules'] is None or abs(oa['i'] - t['rules']) <= abs(ob['i'] - t['rules']) else ob['i']      # both object, and agree
    else:
        if d > 2: why.append('differ')
        if a['free'] or b['free']: why.append('free')
        if oa or ob: why.append('objection')
        if t['rules'] is not None and min(abs(t['rules'] - a['i']), abs(t['rules'] - b['i'])) > 2: why.append('script elsewhere')
    if t['john'] and t['bekker'] != '55b10': why = []                      # his word is final; the readings are kept as a test (55b10: he meant to come back to it)
    x.update(gap=d, third=why, rules=t['rules'], by=t['by'], now=t['now'], john=t['john'])
json.dump(out, open(f"{O}/first-{B or 'all'}.json", 'w'), ensure_ascii=False, indent=0); D = [x['gap'] for x in out]; n = len(D)
print(n, 'numbers; the two readers: same word', sum(d == 0 for d in D), 'within 2', sum(d <= 2 for d in D), '3-5', sum(3 <= d <= 5 for d in D), 'over 5', sum(d > 5 for d in D))
print('third reader:', sum(bool(x['third']) for x in out), dict(collections.Counter(w for x in out for w in x['third'])), '; only because the script is elsewhere', sum(x['third'] == ['script elsewhere'] for x in out), '; R3 by both readers', [x['n'] for x in out if x['r3'] is not None])
ok = [x for x in out if x['gap'] <= 2 and x['rules'] is not None]; j = [x for x in out if x['john']]
print(f"John's lines ({len(j)}): reader a within 2 of him {sum(min(abs(x['a']['i'] - q) for q in x['john']) <= 2 for x in j)}, reader b {sum(min(abs(x['b']['i'] - q) for q in x['john']) <= 2 for x in j)}, script {sum(x['rules'] is not None and min(abs(x['rules'] - q) for q in x['john']) <= 2 for x in j)}"); m = [x['n'] for x in out if x['a'].get('moved') or x['b'].get('moved')]; print('marked as moved:', m)
for k in ('rules', 'now'): e = [min(abs(x[k] - x['a']['i']), abs(x[k] - x['b']['i'])) for x in ok]; print(f'where they agree ({len(ok)}): {k} within 2 of them {sum(v <= 2 for v in e)}, over 5 {sum(v > 5 for v in e)}')
for r in sorted({x["by"] for x in ok if x["by"]}): v = [x for x in ok if x['by'] == r]; print(f"  script {r}: {len(v)}, readers elsewhere (over 2) {sum(min(abs(x['rules'] - x['a']['i']), abs(x['rules'] - x['b']['i'])) > 2 for x in v)}; their rule {dict(collections.Counter(x['a']['rule'] for x in v).most_common(5))}")
