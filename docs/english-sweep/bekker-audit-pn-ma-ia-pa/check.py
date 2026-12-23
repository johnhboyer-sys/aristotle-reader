"""python3 -I check.py PACKET.json ANSWERS.json   every number there, in order, and each word number on its words"""
import json, re, sys
P, A = (json.load(open(f)) for f in sys.argv[1:3]); bad = []; low = lambda s: [w.lower().replace('’', "'") for w in re.findall(r"[A-Za-z’'-]+", s)]
got = [x['n'] for x in A]; want = P['want']; last = (None, -1)
if got != want: bad.append(f'missing {[n for n in want if n not in got]} extra {[n for n in got if n not in want]} (or out of order)')
for x in A:
    k = P['chapter'].get(x['n'])
    if not k: continue
    W = P['words'][k]
    for o in [x] + [x[q] for q in ('objection', 'better') if x.get(q)]:
        w = low(o['w']); i = o['i']
        if not w or low(' '.join(W[i:i + len(w)])) != w:
            near = [j for j in range(max(0, i - 25), i + 26) if low(' '.join(W[j:j + len(w)])) == w]
            bad.append(f"{x['n']}: word {i} is {' '.join(W[i:i + 5])!r}, not {o['w']!r}; those words stand at {near}")
    if x.get('rule') not in ('R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7'): bad.append(f"{x['n']}: rule {x.get('rule')}")
    for q in P.get('fields', ['free', 'objection']):
        if q not in x: bad.append(f"{x['n']}: no `{q}`")
    if last[0] == k and x['i'] <= last[1]: print('runs backwards, look again:', x['n'], x['i'], 'after', last[1])
    last = (k, x['i'])
print('\n'.join(bad) if bad else f'OK {len(A)}'); sys.exit(bool(bad))
