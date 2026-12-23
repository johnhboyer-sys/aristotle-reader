"""The two blind readings of a book beside each other. python3 -I compare.py OUT READ PREFIX BOOK...
Writes OUT/first-<book>.json; prints the agreement with John's taps, with each other, and who needs a third reader."""
import collections, glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from r7 import r7
O, RD, PX = sys.argv[1:4]; T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}; C = json.load(open(f'{O}/chapters.json')); TAP = json.load(open(f'{O}/taps.json'))
for b in map(int, sys.argv[4:]):
    out = []
    for f in sorted(glob.glob(f'{RD}/packets/{PX}{b}p[0-9].md')):
        p = os.path.basename(f)[:-3]; A, B = (json.load(open(f'{RD}/answers/{p}-{x}.json')) for x in 'ab'); assert [x['n'] for x in A] == [x['n'] for x in B]
        out += [dict(n=x['n'], a=x, b=y) for x, y in zip(A, B)]
    assert [x['n'] for x in out] == [t['bekker'] for t in T.values() if t['book'] == b], 'not every number once, in order'
    for x in out:
        t, A, B = T[x['n']], x['a'], x['b']; c = C[t['chapter']]; d = abs(A['i'] - B['i']); why = []; oa, ob = A.get('objection'), B.get('objection'); agreed = None
        if t['first'] and d <= 2 and oa and ob and abs(oa['i'] - ob['i']) <= 2: agreed = min((oa, ob), key=lambda o: o['i'])      # John's setting: both object to R3's word and agree on a better
        if d > 2: why.append('differ')
        if A['free'] or B['free']: why.append('free')
        if not agreed and any(o and abs(o['i'] - r['i']) > 2 for o, r in ((oa, A), (ob, B))): why.append('objection')
        if t['rules2'] is not None and min(abs(t['rules2'] - A['i']), abs(t['rules2'] - B['i'])) > 2: why.append('script elsewhere')
        if any(r['rule'] in ('R1', 'R2', 'R6') and abs(r7(c, x['n'], r['i']) - r['i']) > 2 for r in (A, B)): why.append('R7')
        x.update(chapter=t['chapter'], gap=d, agreed=agreed, tap=TAP.get(x['n']), third=[] if x['n'] in TAP else why, why=why)
    json.dump(out, open(f'{O}/first-{b}.json', 'w'), ensure_ascii=False, indent=0)
    D = [x['gap'] for x in out]; print(f'book {b}:', len(out), 'numbers; same word', sum(d == 0 for d in D), 'within 2', sum(d <= 2 for d in D), '3-5', sum(3 <= d <= 5 for d in D), 'over 5', sum(d > 5 for d in D))
    print(' third reader:', sum(bool(x['third']) for x in out), dict(collections.Counter(w for x in out for w in x['third'])), '| R3 word left by both', [x['n'] for x in out if x['agreed']])
    tp = [x for x in out if x['tap']]; off = lambda i, x: min(abs(i - j) for j in x['tap']['any'])
    if tp:
        s = {k: sum(off(f(x), x) <= 2 for x in tp) for k, f in (('reader a', lambda x: x['a']['i']), ('reader b', lambda x: x['b']['i']), ('script', lambda x: T[x['n']]['rules']), ('script, every stop', lambda x: T[x['n']]['rules2']))}
        both = [x for x in tp if x['gap'] <= 2]; print(f' John’s taps {len(tp)}, within two words:', s, f'| where the readers agree: {sum(min(off(x[r]["i"], x) for r in "ab") <= 2 for x in both)} of {len(both)}')
        for x in tp:
            W = C[x['chapter']]['words']; w = lambda i: f"{i} {' '.join(W[i:i + 3])}"
            if max(off(x[r]['i'], x) for r in 'ab') > 2: print('   ', x['n'], 'John', w(x['tap']['i']), '| a', x['a']['rule'], w(x['a']['i']), '| b', x['b']['rule'], w(x['b']['i']), '| script', T[x['n']]['by'], w(T[x['n']]['rules']), '| objections', [x[r]['objection'] and x[r]['objection']['i'] for r in 'ab'], '| why third', x['why'])
