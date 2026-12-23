"""Packets for the blind readers, from prep.py's chapters.json and ticks.json: Greek and English, no places.
python3 -I packets.py OUT [batches]        python3 -I packets.py OUT --check ANSWERS.json"""
import json, os, re, sys
O = sys.argv[1]; C = json.load(open(f'{O}/chapters.json')); T = json.load(open(f'{O}/ticks.json')); CH = {t['bekker']: t['chapter'] for t in T}
low = lambda s: [w.lower().replace('’', "'") for w in re.findall(r"[A-Za-z’'-]+", s)]
if '--check' in sys.argv:
    f = sys.argv[-1]; A = json.load(open(f)); want = json.load(open(re.sub(r'answers/([^/-]+)-[^/]+$', r'packets/\1.json', f))); bad = []
    got = [x['n'] for x in A]
    if got != want: bad.append(f'missing {[n for n in want if n not in got]} extra {[n for n in got if n not in want]} (or out of order)')
    last = (None, -1)
    for x in A:
        for o in [x] + ([x['objection']] if x.get('objection') else []):
            W = C[CH[x['n']]]['words']; w = low(o['w']); i = o['i']
            if not w or low(' '.join(W[i:i + len(w)])) != w:
                near = [j for j in range(max(0, i - 25), i + 26) if low(' '.join(W[j:j + len(w)])) == w]
                bad.append(f"{x['n']}: word {i} is {' '.join(W[i:i + 5])!r}, not {o['w']!r}; those words stand at {near}")
        if x.get('rule') not in ('R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7'): bad.append(f"{x['n']}: rule {x.get('rule')}")
        if last[0] == CH[x['n']] and x['i'] <= last[1]: print('runs backwards, look again:', x['n'], x['i'], 'after', last[1])
        last = (CH[x['n']], x['i'])
    print('\n'.join(bad) if bad else f'OK {len(A)}'); sys.exit(bool(bad))
N = int(sys.argv[2]) if len(sys.argv) > 2 else 8; os.makedirs(f'{O}/packets', exist_ok=True); os.makedirs(f'{O}/answers', exist_ok=True)
star = {t['bekker'] for t in T}; size = {k: sum(t['chapter'] == k for t in T) for k in C}; groups, run, done = [[]], 0, 0
for k in C:
    if run and done + run + size[k] / 2 > len(T) * len(groups) / N and len(groups) < N: done += run; run = 0; groups.append([])
    groups[-1].append(k); run += size[k]
for g, ks in enumerate(groups, 1):
    out = []; mine = []
    for k in ks:
        c = C[k]; out.append(f"# Book {k.split('.')[0]}, chapter {k.split('.')[1]}\n\n## Greek\n")
        for l, text, first, (s, n) in c['greek']:
            here = ' '.join(text.split()[first:]) if first else text
            if l in star: mine.append(l); out.append(f'* {l}  {here}  [s {s}/{n}]')
            else: out.append(f'  {l}  {here}')
        raw = c['raw']; e = ''; p = 0
        for i, s in enumerate(c['wstart']):
            if i % 5 == 0: e += raw[p:s] + f'‹{i}›'; p = s
        out.append('\n## English\n\n' + e + raw[p:] + '\n')
    open(f'{O}/packets/{g}.md', 'w').write('\n'.join(out)); json.dump(mine, open(f'{O}/packets/{g}.json', 'w')); print(g, ks, len(mine), os.path.getsize(f'{O}/packets/{g}.md'))
