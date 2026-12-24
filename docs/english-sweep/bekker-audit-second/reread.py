"""What the class reread changed.   python3 -I reread.py AUDIT READ KEY ..."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from state import load, status, tally
for k in sys.argv[3:]:
    T, BK, V, J = load(k, *sys.argv[1:3]); old = {r['n']: r for r in json.load(open(f'{H}/{k}/result.json'))}; mv = []; n = 0
    for t in T:
        vs = V[t['book'], t['bekker']]; r = {v['reader'] for v in vs}
        if not {'g', 'h'} <= r: continue
        n += 1; o = old[t['bekker']]; p = BK[str(o['book'])]['base'][o['chapter'].split('.')[1]] + o['i']; s = status(t, vs)[0]; b, m, _, m2 = tally(vs); W = BK[str(o['book'])]['words']
        if s != 'done' or abs(b['i'] - p) > 2: mv.append((t['bekker'], s, ' '.join(W[p:p + 4]), b['i'] - p, f'{m}-{m2}', {v['reader']: v['i'] - p for v in vs}))
    print(k, n, 'reread; not simply confirmed', len(mv)); [print('  ', *x) for x in mv]
