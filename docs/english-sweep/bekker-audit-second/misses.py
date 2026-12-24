"""What became of every number an end check put elsewhere.   python3 -I misses.py AUDIT READ OLD_RESULTS_DIR"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from state import load, tally, WORKS
import collections; tot = collections.Counter()
for k in WORKS:
    f = f'{H}/{k}/result.json'; T, BK, V, J = load(k, *sys.argv[1:3]); old = {r['n']: r for r in json.load(open(f'{sys.argv[3]}/{k}.json'))}; new = {r['n']: r for r in json.load(open(f))}
    ab = lambda r: BK[str(r['book'])]['base'][r['chapter'].split('.')[1]] + r['i']; c = collections.Counter()
    for t in T:
        vs = V[t['book'], t['bekker']]
        if not {'i', 'j'} <= {v['reader'] for v in vs}: continue
        o, n = old[t['bekker']], new[t['bekker']]; w = 'open' if n['how'] == 'open' else 'moved' if abs(ab(o) - ab(n)) > 2 else 'upheld'; c[w] += 1; b, m, _, m2 = tally(vs)
        if w != 'upheld': print('  ', k, t['bekker'], w, o['words'], '->', n['words'], f'{m}-{m2}', {v['reader']: v['i'] - ab(o) for v in vs})
    print(k, dict(c)); tot += c
print(dict(tot))
