"""The two blind readings beside each other. python3 -I compare.py OUT AUDIT [book ...]
Writes OUT/first.json for every packet with both answers; prints how often they agree and who needs a third reader."""
import collections, glob, json, re, sys
O, A = sys.argv[1:3]; T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}; out = []; BK = sys.argv[3:]
near = lambda p, q: p is not None and q is not None and abs(p - q) <= 2
for p in sorted(glob.glob(f'{A}/packets/[0-9]*-[0-9].json'), key=lambda f: [int(x) for x in re.findall(r'\d+', f.rsplit('/', 1)[1])[:2]]):
    k = p.rsplit('/', 1)[1][:-5]
    try: a, b = (json.load(open(f'{A}/answers/{k}-{x}.json')) for x in 'ab')
    except FileNotFoundError: continue
    want = json.load(open(p)); assert [x['n'] for x in a] == [x['n'] for x in b] == want, k
    out += [dict(n=x['n'], packet=k, a=x, b=y) for x, y in zip(a, b)]
for x in out:
    t, a, b = T[x['n']], x['a'], x['b']; d = abs(a['i'] - b['i']); why = []; col = bool(re.fullmatch(r'\d+[ab]1', x['n'])); oa, ob = a.get('objection'), b.get('objection')
    x['column'] = col; x['r3'] = None
    if col and oa and ob:                              # John's standing order on R3: two objectors who agree carry it
        x['r3'] = 'agree' if near(oa['i'], ob['i']) else 'differ'
    if x['r3'] != 'agree':
        if d > 2: why.append('differ')
        if a['free'] or b['free']: why.append('free')
        if oa or ob: why.append('objection')
        if not why and t['rules'] is not None and min(abs(t['rules'] - a['i']), abs(t['rules'] - b['i'])) > 2: why.append('script elsewhere')      # both readers may share a blind spot
    x.update(gap=d, third=why, rules=t['rules'], by=t['by'], now=t['now'])
json.dump(out, open(f'{O}/first.json', 'w'), ensure_ascii=False, indent=0)
def tell(name, v):
    D = [x['gap'] for x in v]; print(name, len(v), 'numbers; same word', sum(d == 0 for d in D), 'within 2', sum(d <= 2 for d in D), '3-5', sum(3 <= d <= 5 for d in D), 'over 5', sum(d > 5 for d in D), '; third reader', sum(bool(x['third']) for x in v), dict(collections.Counter(w for x in v for w in x['third'])), '; R3 objections', dict(collections.Counter(x['r3'] for x in v if x['r3'])), 'one-sided', sum(x['column'] and bool(x['a'].get('objection')) != bool(x['b'].get('objection')) for x in v), 'of', sum(x['column'] for x in v))
for b in range(1, 15):
    v = [x for x in out if x['packet'].split('-')[0] == str(b)]
    if v: tell(f'book {b}:', v)
tell('all:', out); ok = [x for x in out if x['gap'] <= 2]
for r in sorted({x['by'] or '-' for x in out}): v = [x for x in ok if x['by'] == r]; print(f"  script says {r}: {len(v)}, readers elsewhere (over 2) {sum(min(abs(x['rules'] - x['a']['i']), abs(x['rules'] - x['b']['i'])) > 2 for x in v)}; readers' own rule {dict(collections.Counter(x['a']['rule'] for x in v).most_common(5))}")
