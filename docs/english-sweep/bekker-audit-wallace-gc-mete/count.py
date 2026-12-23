"""The numbers that turn on R7 and on which the readers are not all within two words, for a decider who counts (R7-COUNT.md). python3 -I count.py WORK OUT READ"""
import glob, json, os, shutil, sys
sys.argv, (K, O, R) = [sys.argv[0], sys.argv[2], sys.argv[3], 'none', '0'], sys.argv[1:4]
H = os.path.dirname(os.path.abspath(__file__)); src = open(f'{H}/third.py').read(); a, b = src.index('C = json.load'), src.index("F = [x for x"); ns = dict(json=json, O=O)
exec(src[a:b], ns); exec(src[src.index('def block'):src.index("if __name__")], ns); T = ns['T']
A = {}
for f in glob.glob(f'{R}/answers/[1-9tx-y]*.json'):
    for x in json.load(open(f)): A.setdefault(x['n'], []).append(x)
wait = json.load(open(f'{R}/wait.json')) if os.path.exists(f'{R}/wait.json') else []; out, ns_ = [], []
for r in json.load(open(f'{H}/{K}/result.json')):
    V = A[r['n']]; col = r['n'].endswith(('a1', 'b1'))
    if col or not (r['n'] in wait or any(x['rule'] == 'R7' for x in V) and max(x['i'] for x in V) - min(x['i'] for x in V) > 2): continue
    opt = {i: dict(why=[]) for i in {x['i'] for x in V} | {q for q in (T[r['n']]['rules'], T[r['n']]['links']) if q is not None}}; ns_.append(r['n']); out.append(ns['block'](r['n'], opt))
open(f'{R}/packets/z1.md', 'w').write('\n'.join(out)); json.dump(ns_, open(f'{R}/packets/z1.json', 'w')); shutil.copy(f'{H}/R7-COUNT.md', R); print(K, len(ns_), ns_)
