"""Packets for the blind readers, from prep.py's files: Greek and English, no places.
python3 -I packets.py OUT AUD [most numbers in a packet]     packets b<book>-<k>, whole chapters
python3 -I packets.py OUT AUD --check ANSWERS.json"""
import json, math, os, re, sys
O, A = sys.argv[1:3]; C = json.load(open(f'{O}/chapters.json')); T = json.load(open(f'{O}/ticks.json')); CH = {t['bekker']: t['chapter'] for t in T}
low = lambda s: [w.lower().replace('’', "'") for w in re.findall(r"[A-Za-z’'-]+", s)]
if '--check' in sys.argv:
    f = sys.argv[-1]; Y = json.load(open(f)); name = re.match(r'(.+)-[^-]+\.json$', os.path.basename(f)).group(1); want = json.load(open(f'{A}/packets/{name}.json')); bad = []; assert want, 'nothing to check'
    got = [x['n'] for x in Y]
    if got != want: bad.append(f'missing {[n for n in want if n not in got]} extra {[n for n in got if n not in want]} (or out of order)')
    last = (None, -1)
    for x in Y:
        if x['n'] not in CH: continue
        for o in [x] + [x[k] for k in ('objection', 'better') if x.get(k)]:
            W = C[CH[x['n']]]['words'] if name[0] != 'x' else [w for k in C if k[0] == CH[x['n']][0] for w in C[k]['words']]; w = low(o['w']); i = o['i']
            if not w or low(' '.join(W[i:i + len(w)])) != w:
                near = [j for j in range(max(0, i - 25), i + 26) if low(' '.join(W[j:j + len(w)])) == w]
                bad.append(f"{x['n']}: word {i} is {' '.join(W[i:i + 5])!r}, not {o['w']!r}; those words stand at {near}")
        if x.get('rule') not in ('R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7'): bad.append(f"{x['n']}: rule {x.get('rule')}")
        if not ('free' in x or 'settled' in x): bad.append(f"{x['n']}: no free/settled")
        if last[0] == CH[x['n']] and x['i'] <= last[1]: print('runs backwards, look again:', x['n'], x['i'], 'after', last[1])
        last = (CH[x['n']], x['i'])
    print('\n'.join(bad) if bad else f'OK {len(Y)}'); sys.exit(bool(bad))
MOST = int(sys.argv[3]) if len(sys.argv) > 3 else 92; [os.makedirs(f'{A}/{d}', exist_ok=True) for d in ('packets', 'answers')]
star = set(CH); size = {k: sum(t['chapter'] == k for t in T) for k in C}
for b in range(1, 9):
    ks = [k for k in C if k.startswith(f'{b}.')]; tot = sum(size[k] for k in ks); N = math.ceil(tot / MOST); groups = [[]]; done = 0
    for k in ks:
        if groups[-1] and len(groups) < N and done + size[k] / 2 > tot * len(groups) / N: groups.append([])
        groups[-1].append(k); done += size[k]
    for g, ks in enumerate(groups, 1):
        out = []; mine = []
        for k in ks:
            c = C[k]; out.append(f"# Book {b}, chapter {k.split('.')[1]}\n\n## Greek\n")
            for l, text, first, (s, n), toks in c['greek']:
                here = ('(…) ' + text[text.find(toks[0]):]) if first else text
                if l in star and not first: mine.append(l); out.append(f'* {l}  {here}  [s {s}/{n}]')
                else: out.append(f'  {l}  {here}')
            raw = c['raw']; e = ''; p = 0
            for i, s in enumerate(c['wstart']):
                if i % 5 == 0: e += raw[p:s] + f'‹{i}›'; p = s
            out.append('\n## English\n\n' + e + raw[p:] + '\n')
        open(f'{A}/packets/b{b}-{g}.md', 'w').write('\n'.join(out)); json.dump(mine, open(f'{A}/packets/b{b}-{g}.json', 'w')); print(f'b{b}-{g}', ks, len(mine), os.path.getsize(f'{A}/packets/b{b}-{g}.md'))
