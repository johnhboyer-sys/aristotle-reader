"""The report's tables, from result.json and the end checks.   python3 -I tables.py AUDIT READ"""
import collections, glob, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from state import load, WORKS
AU, RD = sys.argv[1:3]; O = ['Poet-butcher', 'Cat-taylor', 'Int-taylor', 'APo-bouchier', 'Cat-owen', 'Int-owen', 'APr-owen', 'APo-owen', 'Top-owen', 'SE-owen', 'DM-forster']; name = lambda k: f"{WORKS[k]['title']} ({WORKS[k]['who']})"; tot = collections.Counter(); T1, T2, T3 = [], [], []
for k in O:
    R = json.load(open(f'{H}/{k}/result.json')); T, BK, V, J = load(k, AU, RD); d = [abs(r['i'] - r['now']) if r['now'] is not None else None for r in R]; e = [x for x in d if x is not None]
    c = [len(R), sum(x == 0 for x in e), sum(1 <= x <= 2 for x in e), sum(3 <= x <= 5 for x in e), sum(6 <= x <= 11 for x in e), sum(12 <= x <= 30 for x in e), sum(x > 30 for x in e), sum(x > 2 for x in e)]
    T1.append(f"| {name(k)} | " + ' | '.join(map(str, c[:7])) + f' | {c[7]} ({c[7] / len(R):.0%}) | {sum(x is None for x in d)} |'); [tot.update({i: x}) for i, x in enumerate(c)]; tot['new'] += sum(x is None for x in d)
    ab = [({v['reader']: v['i'] for v in V[t['book'], t['bekker']]}, t) for t in T]; ag = sum(abs(r['a'] - r['b']) <= 2 for r, _ in ab); hw = collections.Counter('John' if r['how'] == 'John' else 'open' if r['how'] == 'open' else 'two' if r['how'] == 'two readers' else 'more' for r in R)
    js = [(r, J[t['book'], t['bekker']]['js']) for r, t in ab if (t['book'], t['bekker']) in J]; near = lambda x: sum(min(abs(r[x] - q) for q in j) <= 2 for r, j in js)
    T2.append(f"| {name(k)} | {ag} of {len(R)} | {hw['two']} | {hw['more']} | {hw['John']} | {hw['open']} | " + (f"{near('a')} and {near('b')} of {len(js)}" if js else '–') + ' |'); tot['ag'] += ag; tot['ja'] += near('a'); tot['jb'] += near('b'); tot['js'] += len(js); [tot.update({'h' + x: n}) for x, n in hw.items()]
    runs = []; by = {r['n']: r for r in R}; read = miss = opened = 0
    for run in '123':
        f = f'{RD}/{k}/answers/s{run}x1-s.json'
        if not os.path.exists(f): continue
        st = json.load(open(f'{AU}/{k}/starts-s{run}x1.json'))[f's{run}x1']; m = 0; A = json.load(open(f))
        for x in A:
            r = by[x['n']]; o = abs(x['i'] + st[x['n']][1] - BK[str(r['book'])]['base'][r['chapter'].split('.')[1]] - r['i']) > 2
            if o and r['how'] == 'open': opened += 1
            elif o: m += 1
            elif r['how'] == 'open': opened += 1
        runs.append(f'{m} of {len(A)}'); read += len(A); miss += m
    T3.append((k, runs, read, miss, opened)); tot['read'] += read; tot['miss'] += miss; tot['opened'] += opened
print('| | numbers | same word | 1-2 words | 3-5 | 6-11 | 12-30 | over 30 | moves over two | no number today |\n|---|---|---|---|---|---|---|---|---|---|'); print('\n'.join(T1)); print('| **All** | ' + ' | '.join(str(tot[i]) for i in range(7)) + f" | {tot[7]} ({tot[7] / tot[0]:.0%}) | {tot['new']} |")
print('\n| | first two within two words | settled by them | by more readings | John’s taps | open | within two of John, by model |\n|---|---|---|---|---|---|---|'); print('\n'.join(T2)); print(f"| **All** | {tot['ag']} of {tot[0]} | {tot['htwo']} | {tot['hmore']} | {tot['hJohn']} | {tot['hopen']} | {tot['ja']} and {tot['jb']} of {tot['js']} |")
print('\n| | each check | drawn and found over two words off | now on the open list |\n|---|---|---|---|')
for k, runs, read, miss, op in T3: print(f"| {name(k)} | {', '.join(runs)} | {miss} of {read} ({miss / read:.1%}) | {op} |")
print(f"| **All** | | {tot['miss']} of {tot['read']} ({tot['miss'] / tot['read']:.1%}) | {tot['opened']} |")
