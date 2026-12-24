"""Packets for the blind readers: Greek and English, no places.   python3 -I packets.py OUT READ PARTS_FOR_BOOK_1 [BOOK_2 ...]
READ is a folder apart from the repository: BRIEF.md, check.py, words.json, packets/, answers/. Nothing in it shows a place."""
import json, os, shutil, sys
O, R = sys.argv[1:3]; H = os.path.dirname(os.path.abspath(__file__)); C = json.load(open(f'{O}/chapters.json')); T = json.load(open(f'{O}/ticks.json'))
for d in ('packets', 'answers'): os.makedirs(f'{R}/{d}', exist_ok=True)
for f in ('BRIEF.md', 'THIRD.md', 'check.py'):
    if os.path.exists(f'{H}/{f}'): shutil.copy(f'{H}/{f}', R)
json.dump(dict(ch={t['bekker']: t['chapter'] for t in T}, words={k: c['words'] for k, c in C.items()}), open(f'{R}/words.json', 'w'))
star = {(t['chapter'], t['bekker']) for t in T}; size = {k: sum(t['chapter'] == k for t in T) for k in C}; seen = []
for b, N in enumerate(map(int, sys.argv[3:]), 1):
    ks_ = [k for k in C if k.startswith(f'{b}.')]; tot = sum(size[k] for k in ks_); groups, run, done = [[]], 0, 0
    for k in ks_:
        if run and done + run + size[k] / 2 > tot * len(groups) / N and len(groups) < N: done += run; run = 0; groups.append([])
        groups[-1].append(k); run += size[k]
    for g, ks in enumerate(groups, 1):
        out, mine = [], []
        for k in ks:
            c = C[k]; out.append(f"# Book {k.split('.')[0]}, chapter {k.split('.')[1]}\n\n## Greek\n")
            for l, text, first, (s, n), _ in c['greek']:
                here = ' '.join(text.split()[first:]) if first else text
                if (k, l) in star: mine.append(l); out.append(f'* {l}  {here}  [s {s}/{n}]')
                else: out.append(f'  {l}  {here}')
            raw = c['raw']; e = ''; p = 0
            for i, s in enumerate(c['wstart']):
                if i % 5 == 0: e += raw[p:s] + f'‹{i}›'; p = s
            out.append('\n## English\n\n' + e + raw[p:] + '\n')
        open(f'{R}/packets/{b}p{g}.md', 'w').write('\n'.join(out)); json.dump(mine, open(f'{R}/packets/{b}p{g}.json', 'w')); seen += mine; print(f'{b}p{g}', ks, len(mine), os.path.getsize(f'{R}/packets/{b}p{g}.md'))
assert seen == [t['bekker'] for t in T], 'the packets do not hold every number once, in order'
