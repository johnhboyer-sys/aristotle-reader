"""The two blind readings of one book beside each other. python3 -I compare.py OUT READ BOOK PARTS
Writes OUT/first-BOOK.json and prints how often they agree, and which numbers need a third reader."""
import collections, json, re, sys
O, D, B, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json')) if t['chapter'][0] == B}; out = []
for g in range(1, N + 1):
    a, b = (json.load(open(f'{D}/answers/{B}{g}-{x}.json')) for x in 'ab'); assert [x['n'] for x in a] == [x['n'] for x in b] == json.load(open(f'{D}/packets/{B}{g}.json')), g
    out += [dict(n=x['n'], a=x, b=y) for x, y in zip(a, b)]
# Roberts I went to the readers before stops after a bracket or quotation mark were counted: where the count changed and the rule uses it, a third reads with the new count
OTHER = {'1365b20'} if O.rstrip('/').endswith('english') else set()      # Freese I.7 went out with this line, whose English is in his I.8; the deciding reader places it afresh
import os; RECOUNT = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/recount.json')) if B == '1' and O.rstrip('/').endswith('ross') else []
assert [x['n'] for x in out] == list(T), 'not every number once, in order'
for x in out:
    t, a, b = T[x['n']], x['a'], x['b']; d = abs(a['i'] - b['i']); why = []; oa, ob = a.get('objection'), b.get('objection'); first = bool(re.search(r'[ab]1$', x['n']))
    if x['n'] in OTHER: x.update(gap=0, third=['read in the wrong chapter'], rules=t['rules'], by=t['by']); continue
    both = first and oa and ob and abs(oa['i'] - ob['i']) <= 2          # setting 3: both object to R3's word and agree on a better one
    if both: x['agreed_better'] = [oa['i'], ob['i']]
    else:
        if d > 2: why.append('differ')
        if a['free'] or b['free']: why.append('free')
        if oa or ob: why.append('objection')
        if not why and x['n'] in RECOUNT and {a['rule'], b['rule']} & {'R4', 'R5'}: why.append('recount')
        if not why and t['rules'] is not None and min(abs(t['rules'] - a['i']), abs(t['rules'] - b['i'])) > 2: why.append('script elsewhere')
    x.update(gap=d, third=why, rules=t['rules'], by=t['by'])
json.dump(out, open(f'{O}/first-{B}.json', 'w'), ensure_ascii=False, indent=0)
g = [x['gap'] for x in out]; print(len(out), 'numbers; same word', sum(v == 0 for v in g), 'within 2', sum(v <= 2 for v in g), '3-5', sum(3 <= v <= 5 for v in g), 'over 5', sum(v > 5 for v in g))
print('third reader:', sum(bool(x['third']) for x in out), dict(collections.Counter(w for x in out for w in x['third'])), '; column starts', sum(x['n'][-2:] in ('a1', 'b1') for x in out), 'both object and agree', sum('agreed_better' in x for x in out))
ok = [x for x in out if x['gap'] <= 2 and x['rules'] is not None]
for r in sorted({x['by'] for x in ok}): v = [x for x in ok if x['by'] == r]; print(f"  script says {r}: {len(v)} where the readers agree, readers elsewhere {sum(min(abs(x['rules'] - x['a']['i']), abs(x['rules'] - x['b']['i'])) > 2 for x in v)}")
