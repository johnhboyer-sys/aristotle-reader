"""python3 -I check.py answers/<packet>-<reader>.json : every line there, in order, and each word number agreeing with its words."""
import json, os, re, sys
f = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(f'{H}/words.json')); A = json.load(open(f)); bad = []
low = lambda s: re.sub(r"[^a-z' ]+", ' ', s.lower().replace('’', "'")).split()
want = json.load(open(f"{H}/packets/{re.sub(r'-[a-z][.]json$', '', os.path.basename(f))}.json")); got = [x['n'] for x in A]
if got != want: bad.append(f'missing {[n for n in want if n not in got]} extra {[n for n in got if n not in want]} (or out of order)')
last = (None, -1)
for x in A:
    if x['n'] not in D['ch']: continue
    W = D['words'][D['ch'][x['n']]]
    for o in [x] + [x[k] for k in ('objection', 'better') if x.get(k)]:
        w = low(o['w']); i = o['i']; here = low(' '.join(W[i:i + len(w) + 3]))[:len(w)]
        if not w or here != w:
            near = [j for j in range(max(0, i - 40), i + 41) if low(' '.join(W[j:j + len(w) + 3]))[:len(w)] == w]
            bad.append(f"{x['n']}: word {i} is {' '.join(W[i:i + 5])!r}, not {o['w']!r}; those words stand at {near}")
    if x.get('rule') not in ('R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7'): bad.append(f"{x['n']}: rule {x.get('rule')}")
    for k in ('free', 'settled'):
        if k in x and not isinstance(x[k], bool): bad.append(f"{x['n']}: {k} must be true or false")
    if last[0] == D['ch'][x['n']] and x['i'] <= last[1]: print('runs backwards, look again:', x['n'], x['i'], 'after', last[1])
    last = (D['ch'][x['n']], x['i'])
print('\n'.join(bad) if bad else f'OK {len(A)}'); sys.exit(bool(bad))
