"""Packets for the blind readers, from prep.py's chapters.json and ticks.json: Greek and English, no places.
python3 -I packets.py OUT READ      writes READ/packets/<g>.md and <g>.json (the numbers wanted and the words, for check.py)"""
import json, os, sys
O, D = sys.argv[1:3]; C = json.load(open(f'{O}/chapters.json')); T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}
for x in ('packets', 'a', 'b', 'c'): os.makedirs(f'{D}/{x}', exist_ok=True)
# pn-1 to pn-4 went out first; the later packets are larger, so that fewer readers are needed
W1 = 'Sens Mem Somn Insomn DivSomn Long Juv'.split(); inn = lambda *ks: lambda k: k in ks
SETS = [('pn', 1, 1, inn('Sens.1.1', 'Sens.1.2', 'Sens.1.3')), ('pn', 2, 1, inn('Sens.1.4', 'Sens.1.5')), ('pn', 3, 1, inn('Sens.1.6', 'Sens.1.7')), ('pn', 4, 1, lambda k: k.startswith('Mem.')),
        ('pn', 5, 4, lambda k: k.split('.')[0] in W1[2:]), ('mi', 1, 2, lambda k: k[:3] in ('MA.', 'IA.')), ('pa1', 1, 1, lambda k: k.startswith('PA.1.')),
        ('pa2', 1, 2, lambda k: k.startswith('PA.2.')), ('pa3', 1, 2, lambda k: k.startswith('PA.3.')), ('pa4', 1, 3, lambda k: k.startswith('PA.4.'))]
of = {}
for t in T.values(): of.setdefault(t['chapter'], []).append(t['bekker'])
tot = 0
for name, start, N, fit in SETS:
    ks = [k for k in C if fit(k)]; total = sum(len(of.get(k, ())) for k in ks); groups, run = [[]], 0
    for k in ks:
        size = len(of.get(k, ()))
        if groups[-1] and run + size / 2 > total * len(groups) / N and len(groups) < N: groups.append([])
        groups[-1].append(k); run += size
    for g, gs in enumerate(groups, start):
        out, mine = [], []
        for k in gs:
            c = C[k]; w, b, ch = k.split('.'); out.append(f'# {w}, book {b}, chapter {ch}\n\n## Greek\n')
            for l, text, first, (s, n), _, _ in c['greek']:
                if l in of.get(k, ()):
                    mine.append(l); t = T[l]
                    if t.get('inside'): out.append(f"* {l}  … {' '.join(text.split()[first:])}  CHAPTER OPENS INSIDE THIS LINE"); continue
                    out.append(f"* {l}  {text}  [s {s}/{n}]" + ('  COLUMN START' if t.get('top') else ''))
                else: out.append(f'  {l}  {text}' + (f'   (the chapter opens inside this line, {first} words in)' if first else ''))
            raw = c['raw']; e = ''; p = 0
            for i, s in enumerate(c['wstart']):
                if i % 5 == 0: e += raw[p:s] + f'‹{i}›'; p = s
            out.append('\n## English\n\n' + e + raw[p:] + '\n')
        f = f'{D}/packets/{name}-{g}'; open(f + '.md', 'w').write('\n'.join(out)); tot += len(mine)
        json.dump(dict(want=mine, chapter={n: T[n]['chapter'] for n in mine}, words={k: C[k]['words'] for k in gs}), open(f + '.json', 'w')); print(f'{name}-{g}', gs, len(mine), os.path.getsize(f + '.md'))
assert tot == len(T), (tot, len(T))
