"""Packets for the blind readers: Greek and English, no places. python3 -I packets.py OUT READ PREFIX PARTS WHOLE
READ is a folder of its own holding nothing but packets, the check and the answers, so a reader has no answer in reach.
Packets PREFIX<book>p<k>.md (o = Ostwald, r = Ross), split between chapters; a book of WHOLE numbers or fewer stays in one. Counts run to every stop."""
import json, os, re, shutil, sys
O, RD, PX, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); C = json.load(open(f'{O}/chapters.json')); T = json.load(open(f'{O}/ticks.json'))
for d in ('packets', 'answers', 'words'): os.makedirs(f'{RD}/{d}', exist_ok=True)
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check.py'), RD)
for b in range(1, 11):
    ks = [k for k in C if C[k]['book'] == b]; size = {k: sum(t['chapter'] == k for t in T) for k in ks}; tot = sum(size.values()); groups, done = [[]], 0; NN = 1 if tot <= int(sys.argv[5]) else N
    for k in ks:
        if groups[-1] and done + size[k] / 2 > tot * len(groups) / NN and len(groups) < NN: groups.append([])
        groups[-1].append(k); done += size[k]
    for g, kk in enumerate(groups, 1):
        out, mine, name = [], [], f'{PX}{b}p{g}'
        for k in kk:
            c = C[k]; star = {t['bekker'] for t in T if t['chapter'] == k}; out.append(f"# Book {k.split('.')[0]}, chapter {k.split('.')[1]}\n\n## Greek\n")
            for l, text, first, _, (s, n) in c['greek']:
                here = ' '.join(text.split()[first:]) if first else text
                if l in star: mine.append([l, k]); out.append(f'* {l}  {here}  [s {s}/{n}]')
                else: out.append(f'  {l}  {here}')
            raw, e, p = c['raw'], '', 0
            for i, s in enumerate(c['wstart']):
                if i % 5 == 0: e += raw[p:s] + f'‹{i}›'; p = s
            out.append('\n## English\n\n' + e + raw[p:] + '\n')
        open(f'{RD}/packets/{name}.md', 'w').write('\n'.join(out)); json.dump(mine, open(f'{RD}/packets/{name}.json', 'w')); json.dump({k: C[k]['words'] for k in kk}, open(f'{RD}/words/{name}.json', 'w')); print(name, kk, len(mine), os.path.getsize(f'{RD}/packets/{name}.md'))
