"""Packets for the blind readers: Greek and English, no places, no links. python3 -I packets.py OUT READ BOOK PARTS   (READ: the readers' folder)"""
import json, os, sys
O, D, B, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); C = json.load(open(f'{O}/chapters.json')); T = json.load(open(f'{O}/ticks.json'))
for x in ('packets', 'answers'): os.makedirs(f'{D}/{x}', exist_ok=True)
json.dump({k: c['words'] for k, c in C.items()}, open(f'{D}/words.json', 'w')); json.dump({t['bekker']: t['chapter'] for t in T}, open(f'{D}/chapter-of.json', 'w'))
star = {t['bekker'] for t in T}; ks = [k for k in C if k.split('.')[0] == B]; size = {k: sum(t['chapter'] == k for t in T) for k in ks}; tot = sum(size.values()); groups, run, done = [[]], 0, 0
for k in ks:
    if run and done + run + size[k] / 2 > tot * len(groups) / N and len(groups) < N: done += run; run = 0; groups.append([])
    groups[-1].append(k); run += size[k]
for g, gs in enumerate(groups, 1):
    out, mine = [], []
    for k in gs:
        c = C[k]; out.append(f"# Book {k.split('.')[0]}, chapter {k.split('.')[1]}\n\n## Greek\n")
        for l, text, first, (s, n), _ in c['greek']:
            here = ' '.join(text.split()[first:]) if first else text
            if l in star: mine.append(l); out.append(f'* {l}  {here}  [s {s}/{n}]')
            else: out.append(f'  {l}  {here}')
        raw = c['raw']; e = ''; p = 0
        for i, s in enumerate(c['wstart']):
            if i % 5 == 0: e += raw[p:s] + f'‹{i}›'; p = s
        out.append('\n## English\n\n' + e + raw[p:] + '\n')
    open(f'{D}/packets/{B}{g}.md', 'w').write('\n'.join(out)); json.dump(mine, open(f'{D}/packets/{B}{g}.json', 'w')); print(f'{B}{g}', gs, len(mine), os.path.getsize(f'{D}/packets/{B}{g}.md'))
