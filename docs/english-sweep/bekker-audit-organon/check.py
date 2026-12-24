"""python3 -I check.py answers/<packet>-<reader>.json : every line there, and every `i` and `w` agree."""
import json, os, re, sys
low = lambda s: [w.lower().replace('’', "'") for w in re.findall(r"[A-Za-z’'-]+", s)]
def agrees(W, i, w):                      # `w` may begin with the second part of a run joined by a dash
    t = low(' '.join(W[max(i, 0):max(i, 0) + len(w)])); return bool(w) and len(t) == len(w) and t[1:] == w[1:] and (t[0] == w[0] or t[0].endswith('-' + w[0]))
if __name__ == '__main__':
    f = os.path.abspath(sys.argv[1]); R = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(f'{R}/words.json')); CH, C = D['ch'], D['words']
    A = json.load(open(f)); want = json.load(open(f"{R}/packets/{os.path.basename(f).rsplit('-', 1)[0]}.json")); bad = []; got = [x['n'] for x in A]; last = (None, -1); third = 'settled' in (A or [{}])[0]
    if got != want: bad.append(f'missing {[n for n in want if n not in got]} extra {[n for n in got if n not in want]} (or out of order)')
    for x in A:
        W = C[CH[x['n']]]
        for o in [x] + [x[k] for k in ('objection', 'better') if x.get(k)]:
            w = low(o['w']); i = o['i']
            if not agrees(W, i, w): bad.append(f"{x['n']}: word {i} is {' '.join(W[i:i + 5])!r}, not {o['w']!r}; those words stand at {[j for j in range(max(0, i - 25), i + 26) if agrees(W, j, w)]}")
        if x.get('rule') not in ('R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7'): bad.append(f"{x['n']}: rule {x.get('rule')}")
        if type(x.get('settled' if third else 'free')) is not bool or not x.get('why'): bad.append(f"{x['n']}: a field is missing")
        if last[0] == CH[x['n']] and x['i'] <= last[1]: print('runs backwards, look again:', x['n'], x['i'], 'after', last[1])
        last = (CH[x['n']], x['i'])
    print('\n'.join(bad) if bad else f'OK {len(A)}'); sys.exit(bool(bad))
