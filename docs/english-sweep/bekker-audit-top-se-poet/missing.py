"""A packet for lines that have no number on the site, or need reading again: python3 -I missing.py OUT READ NAME line,line,...  (whole chapters, only those lines starred)"""
import json, os, sys
O, R, NAME, L = sys.argv[1:5]; L = L.split(','); W = os.path.basename(O); C = json.load(open(f'{O}/chapters.json')); K = json.load(open(f'{R}/check.json')); out, mine = [], []
for k, c in C.items():
    ls = [g[0] for g in c['greek']]; me = [l for l in ls if l in L]
    if not me: continue
    out.append(f"# Book {k.split('.')[0]}, chapter {k.split('.')[1]}\n\n## Greek\n"); K['words'][W + k] = c['words']
    for l, t, f, (s, n), _ in c['greek']:
        t = ' '.join(t.split()[f:]) if f else t; out.append(f"{'*' if l in me else ' '} {l.replace('~2', '')}  {t}" + (f'  [s {s}/{n}]' if l in me else ''))
        if l in me: mine.append(l); K['lines'][W + l] = [W + k, s, n]
    e = ''; p = 0
    for i, s in enumerate(c['wstart']):
        if i % 5 == 0: e += c['raw'][p:s] + f'‹{i}›'; p = s
    out.append('\n## English\n\n' + e + c['raw'][p:] + '\n')
assert sorted(mine) == sorted(L), set(L) - set(mine)
open(f'{R}/packets/{NAME}.md', 'w').write('\n'.join(out)); json.dump(mine, open(f'{R}/packets/{NAME}.json', 'w')); json.dump(K, open(f'{R}/check.json', 'w')); print(NAME, mine, os.path.getsize(f'{R}/packets/{NAME}.md'))
