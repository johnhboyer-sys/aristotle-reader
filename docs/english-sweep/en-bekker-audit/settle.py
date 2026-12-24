"""The audit's result for one translation, books done so far. python3 -I settle.py OUT READ PREFIX HERE NAME BOOK...
Writes HERE/result-NAME.json (word numbers, no text) and checks the set as a whole; phrases.py then writes the anchors file. The live anchors are not read or written."""
import collections, glob, json, os, re, sys
O, RD, PX, H, NAME = sys.argv[1:6]; BK = list(map(int, sys.argv[6:])); T = [t for t in json.load(open(f'{O}/ticks.json')) if t['book'] in BK]; C = json.load(open(f'{O}/chapters.json')); rows = []; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lone; L = lambda p: json.load(open(p))
FIX = L(f'{H}/fix-{NAME}.json') if os.path.exists(f'{H}/fix-{NAME}.json') else {}      # places changed after the readings, with the reason
F, Y = {}, {}
for b in BK:
    F.update({x['n']: x for x in L(f'{O}/first-{b}.json')})
for f in glob.glob(f'{RD}/answers/{PX}[0-9]*t-c.json'): Y.update({x['n']: x for x in L(f)})
W2 = {x: {y['n']: y for f in [f'{RD}/answers/{PX}w-{x}.json'] if os.path.exists(f) for y in L(f)} for x in 'ab'}; X = {y['n']: y for f in [f'{RD}/answers/{PX}x-c.json'] if os.path.exists(f) for y in L(f)}      # the R7 reread (again.py), and the reader who decided where the two rereaders differ
lack = [n for n, x in F.items() if x['third'] and n not in Y]
G = lone.readings(O, RD, PX); LONE = []; SECOND = []; COUNT = L(f'{H}/counts.json').get(NAME, {}); COUNTED = []      # close R7 numbers, settled by the written count, not the vote
M2 = {y['n']: y for f in sorted(glob.glob(f'{RD}/answers/{PX}n[0-9]-e.json')) + [f for f in [f'{RD}/answers/{PX}s2-e.json'] if os.path.exists(f) and NAME != 'rackham'] for y in L(f)}      # the second model's blind readings (Rackham's s2 was drawn last, as a check on the finished file, so it has no vote)
for t in T:
    n = t['bekker']; x = F[n]; a, b = x['a'], x['b']; y = Y.get(n) if x['third'] else None; better = None; free = a['free'] or b['free']
    if x['tap']: i, rule, how = x['tap']['i'], 'John', 'John'
    elif n in FIX: i, rule, how = FIX[n]['i'], FIX[n]['rule'], FIX[n]['how']; free = FIX[n].get('free', False)
    elif x['agreed']: i, rule, how = x['agreed']['i'], 'R3 left', 'both left R3'
    elif y: i, rule, how, better, free = y['i'], 'R3 left' if y.get('left_r3') else y['rule'], 'third' if y['settled'] else 'unsettled', (y.get('better') or {}).get('i'), y.get('free', False)
    elif x['third']: i, rule, how = a['i'], a['rule'], 'WAITS FOR A THIRD'
    else: r = b if b['i'] == t['rules2'] else a; i, rule, how = r['i'], r['rule'], 'two'
    first_place = i
    if n in W2['a'] and n in W2['b'] and how not in ('John', 'no English', 'phrase', 'end check') and n not in FIX:
        p, q = W2['a'][n], W2['b'][n]
        if abs(p['i'] - q['i']) <= 2:
            if abs(p['i'] - i) > 2 or how == 'unsettled': r = q if q['i'] == t['rules2'] else p; i, rule, better = r['i'], r['rule'], None if p['settled'] or q['settled'] else (p.get('better') or {}).get('i'); rule = 'R7' if t['links'] is not None and i - t['links'] > 2 else 'R1'; how = 'reread'
        elif n in X: i, rule, how, better = X[n]['i'], X[n]['rule'], 'reread, decided' if X[n]['settled'] else 'unsettled', (X[n].get('better') or {}).get('i')
        else: how = 'WAITS: rereaders differ'
    # a number that rested on fewer than three readings: a fourth blind reading, a fifth where that differs; three readings within two words carry it
    d = {w: p for w, p in G.get(n, [])}; before4 = i
    if 'fourth' in d and n not in FIX:
        near = [w for w in ('fourth', 'fourth better') if w in d and abs(d[w] - i) <= 2]
        if near: how = 'fourth agrees' if how != 'unsettled' else 'unsettled' if lone.support(G[n], i) < 3 else 'three readings'
        elif 'fifth' in d:
            best = max(sorted({p for _, p in G[n]}), key=lambda p: (lone.support(G[n], p), sum(q == p for _, q in G[n]), p == i))
            if lone.support(G[n], best) >= 3:
                how = 'three readings'; rival = [q for _, q in G[n] if abs(q - best) > 2 and lone.support(G[n], q) >= 3]      # another word with three readings of its own is a true split
                if abs(best - i) > 2: i, better = best, None; rule = ('R3 left' if abs(i - x['a']['i']) > 2 else 'R3') if t['first'] else 'R7' if t['links'] is not None and i - t['links'] > 2 else 'R1'
                if rival: how = 'unsettled'; better = max(rival, key=lambda q: (lone.support(G[n], q), sum(p == q for _, p in G[n])))
            else: how = 'unsettled'; better = better if better is not None and abs(better - i) > 2 else d['fourth']
        else: how = 'WAITS FOR A FIFTH'
        LONE.append((n, how, before4, i))
    # a second model's reading is one vote: the number moves only where the votes for another word then outnumber the votes for its own
    second = None
    if n in M2 and how not in ('John', 'no English', 'phrase') and n not in FIX:
        y = M2[n]; G[n].append(('second model', y['i'])); own = [y['i']]
        if t['first'] and y.get('objection'): G[n].append(('second model better', y['objection']['i'])); own.append(y['objection']['i'])
        g = dict(G[n]); V = [g.get(w + ' better', p) for w, p in G[n] if not w.endswith(' better')]      # one vote each: on a column start, for the better word where a reader named one
        v = lambda p: sum(abs(q - p) <= 2 for q in V); best = max(sorted(set(V)), key=lambda p: (v(p), V.count(p), p == i)); was = i
        if min(abs(p - i) for p in own) <= 2: second = 'agrees'
        elif v(best) > v(i) and abs(best - i) > 2:
            second = 'moved'; i, better, how = best, None, 'votes with the second model'; rule = ('R3 left' if abs(i - x['a']['i']) > 2 else 'R3') if t['first'] else 'R7' if t['links'] is not None and i - t['links'] > 2 else 'R1'
        else: second = 'close' if v(own[-1]) >= v(i) or v(i) - v(own[-1]) == 1 else 'apart'
        SECOND.append((n, second, was, i, own[-1], v(was), v(own[-1]), v(i)))
    if n in COUNT and (second in ('moved', 'close') or NAME == 'rackham'):      # for Rackham also where the two R7 counters and the later readers came apart
        COUNTED.append((n, i, COUNT[n]['i'], was if second else i)); i, rule, better, how = COUNT[n]['i'], COUNT[n]['rule'], None, 'R7 counted'
    rows.append(dict(n=n, before_reread=first_place, chapter=t['chapter'], i=i, rule=rule, how=how, free=free, better=better, readers=[a['i'], b['i']], readers_rule=[a['rule'], b['rule']], objections=[(r.get('objection') or {}).get('i') for r in (a, b)], script=t['rules'], script_rule=t['by'], script_every_stop=t['rules2'], rule_every_stop=t['by2'], closing=t.get('closing'), live=t['live'], first=t['first'], why_third=x['why'], second_model=second, count=COUNT[n]['count'] if how == 'R7 counted' else None, votes=None if x['tap'] or len(G[n]) < 3 else ', '.join(f'{w} {p}' for w, p in G[n])))
bad = [f'needs a third reader: {lack}'] if lack else []; ns = [r['n'] for r in rows]
if len(set(ns)) != len(ns): bad.append('a number twice')
want = [g[0] for k in C if C[k]['book'] in BK for g in C[k]['greek'] if re.fullmatch(r'\d+[ab](1|\d*[05])', g[0])]; miss = [w for w in want if w not in ns]
if miss: bad.append(f'Greek lines 1, 5, 10 ... with no number: {miss}')
for p, r in zip(rows, rows[1:]):
    if p['chapter'] == r['chapter'] and r['i'] <= p['i']: bad.append(f"runs back or shares a word: {p['n']} {p['i']} ({p['how']}, {p['rule']}) then {r['n']} {r['i']} ({r['how']}, {r['rule']})")
for r in rows:
    if r['n'] not in [g[0] for g in C[r['chapter']]['greek']]: bad.append(f"{r['n']} is not in chapter {r['chapter']}")
order = lambda r: (int(r['n'][:4]), r['n'][4], int(r['n'][5:]))
if ns != [r['n'] for r in sorted(rows, key=order)]: bad.append('not in Bekker order')
flat = {k: ' '.join(c['raw'].split()) for k, c in C.items()}; out = []
for r in rows:
    c = C[r['chapter']]; r['anchor'] = FIX[r['n']]['i'] if r['how'] == 'John' and r['n'] in FIX else r['i']; o = c['wstart'][r['anchor']]; raw = c['raw']
    while o and raw[o - 1] in '(\'"‘“[': o -= 1
    w = raw[o:].split()
    for m in list(range(5, 40)):
        at = ' '.join(w[:m]); hits = [k for k, s in flat.items() for _ in range(s.count(at))]
        if len(hits) == 1 or m >= len(w): break
    if hits != [r['chapter']] or flat[r['chapter']].index(at) != len(' '.join((raw[:o] + '#').split())) - 1: bad.append(f"{r['n']}: phrase stands in {hits}")
    out.append(f'- bekker: "{r["n"]}"\n  at: {json.dumps(at, ensure_ascii=False)}\n')
json.dump(rows, open(f'{H}/result-{NAME}.json', 'w'), ensure_ascii=False, indent=0)
print(NAME, 'books', BK, len(rows), 'numbers;', len(bad), 'faults'); [print('  FAULT', b) for b in bad]
def tell(name, key, rr=None):
    rr = [r for r in rr or rows if r[key] is not None and r['how'] != 'unsettled']; d = [abs(r['i'] - r[key]) for r in rr]
    if d: print(f' {name}: {len(d)}; same word {sum(v == 0 for v in d)}, 1-2 {sum(1 <= v <= 2 for v in d)}, 3-5 {sum(3 <= v <= 5 for v in d)}, 6-11 {sum(6 <= v <= 11 for v in d)}, over 11 {sum(v > 11 for v in d)}, furthest {max(d)}')
print(' the R7 reread: read', sum(r['n'] in W2['a'] for r in rows), 'moved over two words', [(r['n'], r['before_reread'], r['i']) for r in rows if abs(r['before_reread'] - r['i']) > 2]); print(' resting on fewer than three readings, read again:', len(LONE), dict(collections.Counter(h for _, h, _, _ in LONE)), 'moved over two words', [(n, a, b) for n, h, a, b in LONE if abs(a - b) > 2]); print(' settled by', dict(collections.Counter(r['how'] for r in rows)), '| too free', [r['n'] for r in rows if r['free']], '| unsettled', [r['n'] for r in rows if r['how'] == 'unsettled'])
print(' R7 counted:', len(COUNTED), 'of', len(COUNT), '| moved against the place before the count (number, was, now)', [q[:3] for q in COUNTED if abs(q[1] - q[2]) > 2], '| moved against the place before the vote', [(q[0], q[3], q[2]) for q in COUNTED if abs(q[3] - q[2]) > 2]); print(' second model: read', len(SECOND), dict(collections.Counter(q[1] for q in SECOND)), '| moved (number, was, now, votes was, votes now)', [(q[0], q[2], q[3], q[5], q[7]) for q in SECOND if q[1] == 'moved'], '| close (number, ours, its, votes)', [(q[0], q[2], q[4], q[5], q[6]) for q in SECOND if q[1] == 'close'])
tell('from the live site', 'live'); tell('from the script', 'script'); tell('from the script, every stop', 'script_every_stop'); cs = [r for r in rows if r['first']]; tell('column starts from the live site', 'live', cs)
for k, s in (('script_rule', 'script'), ('rule_every_stop', 'script_every_stop')): print(f' {s} overturned by over two words:', {q: f"{sum(r[k] == q and abs(r['i'] - r[s]) > 2 for r in rows)} of {sum(r[k] == q for r in rows)}" for q in ('R1', 'R3', 'R4', 'R5', 'R6', 'R7')})
print(' rule that fixed the place', dict(collections.Counter(r['rule'] for r in rows)), '| R3 left', [r['n'] for r in rows if r['rule'] == 'R3 left'], '| better than the rule’s', [(r['n'], r['rule']) for r in rows if r['better'] is not None and r['how'] != 'unsettled'])
sys.exit(bool(bad))
