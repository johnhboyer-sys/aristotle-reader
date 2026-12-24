"""Two extra packets. python3 -I calibrate.py WORK OUT READ
j1: John's ruled lines, for one fresh reader of each model, to measure the models against him.   m1: every number an end-check reader put over two words away, with both words as options, for a decider."""
import glob, json, os, sys
K, O, R = sys.argv[1:4]; H = os.path.dirname(os.path.abspath(__file__)); rows = {r['n']: r for r in json.load(open(f'{H}/{K}/result.json'))}
sys.argv = ['', K, O, R]; ns = dict(__name__='x', __file__=f'{H}/lone.py'); exec(open(f'{H}/lone.py').read(), ns)
J = [r for r in rows.values() if r['how'] == 'John']; open(f'{R}/packets/j1.md', 'w').write('\n'.join(map(ns['block'], J))); json.dump([r['n'] for r in J], open(f'{R}/packets/j1.json', 'w'))
src = open(f'{H}/third.py').read(); a, b = src.index('C = json.load'), src.index("F = [x for x"); t = dict(json=json, O=O); exec(src[a:b], t); exec(src[src.index('def block'):src.index("if __name__")], t); out = {}
for f in sorted(glob.glob(f'{R}/answers/s*-a.json')):
    for y in json.load(open(f)):
        r = rows[y['n']]; o = y.get('objection'); i = o['i'] if o and r['reader_word'] and r['i'] == r['reader_word']['i'] else y['i']
        if abs(i - r['i']) > 2 and r['how'] != 'unsettled': out[y['n']] = {q: dict(why=[]) for q in {i, r['i'], *r['readers']}}
M = sorted(out, key=list(rows).index); open(f'{R}/packets/m1.md', 'w').write('\n'.join(t['block'](n, out[n]) for n in M)); json.dump(M, open(f'{R}/packets/m1.json', 'w')); print(K, len(J), 'ruled by John;', len(M), 'missed at the end checks', M)
