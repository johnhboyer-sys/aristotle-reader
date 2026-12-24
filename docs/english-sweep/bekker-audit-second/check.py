"""python3 -I check.py answers/<packet>-<reader>.json : every line there, and every `i` and `w` agree. It says nothing about whether a place is right."""
import json, os, re, sys
low = lambda s: [w.lower().replace('’', "'") for w in re.findall(r"[A-Za-z’'-]+", s)]
def agrees(W, i, w):                      # `w` may begin with the second part of a run joined by a dash
    t = low(' '.join(W[max(i, 0):max(i, 0) + len(w)])); return bool(w) and len(t) == len(w) and t[1:] == w[1:] and (t[0] == w[0] or t[0].endswith('-' + w[0]))
if __name__ == '__main__':
    f = os.path.abspath(sys.argv[1]); R = os.path.dirname(os.path.abspath(__file__)); p = os.path.basename(f).rsplit('-', 1)[0]; WS = json.load(open(f'{R}/words.json'))[p]
    A = json.load(open(f)); want = json.load(open(f'{R}/packets/{p}.json')); bad = []; got = [x['n'] for x in A]; last = -1; third = 'settled' in (A or [{}])[0]
    if got != want: bad.append(f'missing {[n for n in want if n not in got]} extra {[n for n in got if n not in want]} (or out of order)')
    for x in A:
        W = WS[x['n']] if isinstance(WS, dict) else WS
        for o in [x] + [x[k] for k in ('objection', 'better') if x.get(k)]:
            w = low(o['w']); i = o['i']
            if type(i) is not int or not agrees(W, i, w): bad.append(f"{x['n']}: word {i} is {' '.join(W[i:i + 5]) if type(i) is int else '?'!r}, not {o['w']!r}; those words stand at {[j for j in range(len(W)) if agrees(W, j, w)][:6]}")
        if x.get('rule') not in ('R1', 'R2', 'R4', 'R5', 'R6', 'R7'): bad.append(f"{x['n']}: rule {x.get('rule')}")
        if type(x.get('settled' if third else 'free')) is not bool or not x.get('why'): bad.append(f"{x['n']}: a field is missing")
        if not isinstance(WS, dict):
            if x['i'] <= last: print('runs backwards, look again:', x['n'], x['i'], 'after', last)
            last = x['i']
    print('\n'.join(bad) if bad else f'OK {len(A)}'); sys.exit(bool(bad))
