"""The two blind readings beside each other, one book. python3 -I compare.py KEY READ BOOK     (KEY and READ as prep.py wrote them)
Writes KEY/first-BOOK.json: every number, what the two said, and why a third reader is wanted, if one is."""
import collections, glob, json, os, re, sys
K, R, B = sys.argv[1:4]
IN = (lambda lo, hi: lambda k: lo <= int(k.split('.')[0]) <= hi)(*(int(q) for q in (B.split('-') * 2)[:2])) if '-' in B else lambda k: k.split('.')[0] == B      # B is a book, or a run of books such as 1-5
T = [t for t in json.load(open(f'{K}/ticks.json')) if IN(t['chapter']) and not t['opening']]; ans = {'a': [], 'b': []}
for f in sorted(glob.glob(f'{R}/packets/{B}-*.json')):
    s = re.search(r'packets/(.+)\.json', f)[1]
    for r in 'ab': ans[r] += json.load(open(f'{R}/answers/{s}-{r}.json'))
A, Bb = ({x['n']: x for x in ans[r]} for r in 'ab'); assert set(A) == set(Bb) == {t['bekker'] for t in T}, 'not every number read twice'
# numbers whose sentence count was corrected after the packet went out: read again where the count was used
RE = set(json.load(open(f'{K}/recount.json'))) if os.path.exists(f'{K}/recount.json') else set()
near = lambda i, j: i is not None and j is not None and abs(i - j) <= 2; out = []
for t in T:
    n = t['bekker']; a, b = A[n], Bb[n]; d = abs(a['i'] - b['i']); why = []; stand = None; col = bool(re.search(r'[ab]1$', n)); oa, ob = a.get('objection'), b.get('objection')
    recount = n in RE and {a['rule'], b['rule'], t['by']} & {'R3', 'R4', 'R5'}
    if recount: why.append('recount')
    if not recount and col and oa and ob and near(oa['i'], ob['i']): stand = oa['i'] if oa['i'] == t['rules'] or ob['i'] != t['rules'] else ob['i']      # both object to R3's word and agree on a better: theirs stands
    else:
        if d > 2: why.append('differ')
        if oa or ob: why.append('objection')
        if a['free'] or b['free']: why.append('free')
        if not why and t['rules'] is not None and not (near(t['rules'], a['i']) or near(t['rules'], b['i'])): why.append('script elsewhere')     # both may share a blind spot
    out.append(dict(n=n, a=a, b=b, gap=d, third=why, stand=stand, rules=t['rules'], by=t['by'], rules_dot=t['rules_dot'], links=t['links'], now=t['now']))
json.dump(out, open(f'{K}/first-{B}.json', 'w'), ensure_ascii=False, indent=0)
D = [x['gap'] for x in out]; print(f'book {B}:', len(out), 'numbers; same word', D.count(0), 'within 2', sum(d <= 2 for d in D), '3-5', sum(3 <= d <= 5 for d in D), 'over 5', sum(d > 5 for d in D))
print('third reader:', sum(bool(x['third']) for x in out), dict(collections.Counter(w for x in out for w in x['third'])), '; both objected to R3 and agree:', [x['n'] for x in out if x['stand'] is not None])
ok = [x for x in out if x['gap'] <= 2 and x['rules'] is not None]
for r in sorted({x['by'] for x in ok}):
    v = [x for x in ok if x['by'] == r]; far = [x for x in v if not (near(x['rules'], x['a']['i']) or near(x['rules'], x['b']['i']))]
    print(f"  script says {r}: {len(v)} where the readers agree, elsewhere on {len(far)}; readers’ rule there {dict(collections.Counter(x['a']['rule'] for x in far))}")
