"""python3 -I check.py answers/<packet>-<reader>.json : every line there once, in order, and each `i` standing on `w`."""
import json, re, sys
f = sys.argv[1]; p = re.search(r'([^/-]+)-[^/]+\.json$', f).group(1); H = f.rsplit('/answers/', 1)[0] if '/answers/' in f else '.'
A = json.load(open(f)); want = json.load(open(f'{H}/packets/{p}.json')); C = json.load(open(f'{H}/words/{p}.json')); CH = dict(want); want = [n for n, _ in want]; bad = []
low = lambda s: [w.lower().replace('’', "'") for w in re.findall(r"[A-Za-z’'-]+", s)]
got = [x['n'] for x in A]; last = (None, -1)
if got != want: bad.append(f'missing {[n for n in want if n not in got]} extra {[n for n in got if n not in want]} (or out of order, or twice)')
for x in A:
    if x['n'] not in CH: continue
    W = C[CH[x['n']]]
    for o in [x] + [x[k] for k in ('objection', 'better') if x.get(k)]:
        w = low(o['w']); i = o['i']
        if not w or low(' '.join(W[i:i + len(w)])) != w:
            near = [j for j in range(max(0, i - 40), i + 41) if low(' '.join(W[j:j + len(w)])) == w]
            bad.append(f"{x['n']}: word {i} is {' '.join(W[i:i + 5])!r}, not {o['w']!r}; those words stand at {near}")
    if x.get('rule') not in ('R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7'): bad.append(f"{x['n']}: rule {x.get('rule')}")
    if last[0] == CH[x['n']] and x['i'] <= last[1]: print('runs backwards, look again:', x['n'], x['i'], 'after', last[1])
    last = (CH[x['n']], x['i'])
print('\n'.join(bad) if bad else f'OK {len(A)}'); sys.exit(bool(bad))
