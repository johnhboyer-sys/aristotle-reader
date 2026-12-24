"""The disputed numbers after both models' blind readings. python3 -I tally.py WORK OUT READ
A case is a number whose place any later blind reading (d, e, f, g, u, end check) puts over two words away. Every blind reading is counted once, at a column start by the reader's better word where the file has the readers' word.
Writes tally.json and packet c1: the cases in which R7 is in play, for a written count."""
import glob, json, os, sys
K, O, R = sys.argv[1:4]; H = os.path.dirname(os.path.abspath(__file__)); rows = {r['n']: r for r in json.load(open(f'{H}/{K}/result.json'))}; C = json.load(open(f'{O}/chapters.json')); pool = json.load(open(f'{R}/dispute.json')); V = {}
for p in ('[12]p*-[ab]', 'd*-d', 'e*-e', 'f*-[fg]', 's[1-5]-a', 'u*-[os]'):
    for f in sorted(glob.glob(f'{R}/answers/{p}.json')):
        for x in json.load(open(f)): V.setdefault(x['n'], []).append((os.path.basename(f)[:-5], x))
cases, r7 = [], []
for n in pool:
    r = rows[n]; over = r['how'] == 'two, over R3'; val = lambda x: x['objection']['i'] if over and x.get('objection') else x['i']; P = [(w, val(x), x['rule'], x['why']) for w, x in V[n]]; late = [p for p in P if 'p' not in p[0]]
    if not any(abs(p[1] - r['i']) > 2 for p in late) and r['how'] != 'unsettled': continue
    near = lambda i: [p for p in P if abs(p[1] - i) <= 2]; far = [p for p in P if abs(p[1] - r['i']) > 2]; alt = max(far, key=lambda p: len(near(p[1])))[1] if far else None
    x = dict(n=n, chapter=r['chapter'], how=r['how'], rule=r['rule'], ours=r['i'], votes=len(near(r['i'])), alt=alt, alt_votes=len(near(alt)) if far else 0, all=len(P), r7=r['rule'] == 'R7' or any(p[2] == 'R7' for p in far), P=P); cases.append(x)
json.dump(cases, open(f'{R}/tally.json', 'w'), ensure_ascii=False, indent=0); W = lambda c, i: ' '.join(C[c]['words'][i:i + 5]) if i is not None else ''
print(K, 'in question', len(pool), '; contested by a later reading', len(cases), '; R7 in play', sum(c['r7'] for c in cases))
for c in cases: print(f"  {c['n']} {c['how']} {c['rule']} ours {c['ours']} “{W(c['chapter'], c['ours'])}” {c['votes']} | other {c['alt']} “{W(c['chapter'], c['alt'])}” {c['alt_votes']} of {c['all']} {'R7' if c['r7'] else ''} {'<<' if c['alt_votes'] > c['votes'] else ''}")
src = open(f'{H}/third.py').read(); a, b = src.index('C = json.load'), src.index("F = [x for x"); ns = dict(json=json, O=O); exec(src[a:b], ns); exec(src[src.index('def block'):src.index("if __name__")], ns); X = [c for c in cases if c['r7']]
open(f'{R}/packets/c1.md', 'w').write('\n'.join(ns['block'](c['n'], {q: dict(why=[]) for q in {p[1] for p in c['P']} | {c['ours']}}) for c in X)); json.dump([c['n'] for c in X], open(f'{R}/packets/c1.json', 'w'))
