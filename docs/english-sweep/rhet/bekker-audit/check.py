"""python3 -I check.py ANSWERS.json   every line there, and each word number agrees with its words"""
import json, os, re, sys
f = os.path.abspath(sys.argv[1]); D = os.path.dirname(os.path.dirname(f)); C = json.load(open(f'{D}/words.json')); CH = json.load(open(f'{D}/chapter-of.json')); A = json.load(open(f)); bad = []
want = json.load(open(f"{D}/packets/{os.path.basename(f).rsplit('-', 1)[0]}.json")); got = [x['n'] for x in A]
low = lambda s: [w.lower().replace('’', "'") for w in re.findall(r"[A-Za-z’'-]+", s)]
if got != want: bad.append(f'missing {[n for n in want if n not in got]} extra {[n for n in got if n not in want]} (or out of order)')
last = (None, -1)
for x in A:
    if x['n'] not in CH: continue
    W = C[CH[x['n']]]
    for o in [x] + [x[k] for k in ('objection', 'better') if x.get(k)]:
        w = low(o['w']); i = o['i']
        if not w or low(' '.join(W[i:i + len(w)])) != w:
            near = [j for j in range(max(0, i - 25), i + 26) if low(' '.join(W[j:j + len(w)])) == w]
            bad.append(f"{x['n']}: word {i} is {' '.join(W[i:i + 5])!r}, not {o['w']!r}; those words stand at {near}")
    if x.get('rule') not in ('R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7'): bad.append(f"{x['n']}: rule {x.get('rule')}")
    if re.search(r'[ab]1$', x['n']) and x.get('rule') not in ('R3', 'R5'): bad.append(f"{x['n']}: a column's first line is R3 (or R5); a better word goes in objection/better")
    for k in ('free',) if 'free' in x else ('settled',):
        if not isinstance(x.get(k), bool): bad.append(f"{x['n']}: {k} must be true or false")
    if last[0] == CH[x['n']] and x['i'] <= last[1]: print('runs backwards, look again:', x['n'], x['i'], 'after', last[1])
    last = (CH[x['n']], x['i'])
print('\n'.join(bad) if bad else f'OK {len(A)}'); sys.exit(bool(bad))
