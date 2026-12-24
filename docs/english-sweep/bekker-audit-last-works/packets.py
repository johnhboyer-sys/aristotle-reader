"""Packets for the blind readers: Greek and English, no places. Adapted from da-smith/bekker-audit/packets.py; one set a book.
python3 -I packets.py READ BOOK SIZE            writes READ/packets/<book>-<k>.md
python3 -I packets.py READ --check ANSWERS.json"""
import json, os, re, sys
R = sys.argv[1]; J = json.load(open(f'{R}/chapters.json')); C = J['chapters']; star = set(J['star']); COL = re.compile(r'[ab]1$')
CH = {g[0]: k for k, c in C.items() for g in c['greek'] if g[0] in star and not g[2]}
low = lambda s: [w.lower().replace('’', "'") for w in re.findall(r"[A-Za-z’'-]+", s)]
if '--check' in sys.argv:
    f = sys.argv[-1]; A = json.load(open(f)); want = json.load(open(re.sub(r'answers/(.+)-[a-z]\.json$', r'packets/\1.json', f))); bad = []; got = [x['n'] for x in A]
    if got != want: bad.append(f'missing {[n for n in want if n not in got]} extra {[n for n in got if n not in want]} (or out of order)')
    last = (None, -1)
    for x in A:
        if x['n'] not in CH: continue
        W = C[CH[x['n']]]['words']
        for o in [x] + [x[k] for k in ('objection', 'better', 'r3') if x.get(k)]:
            w = low(o['w']); i = o['i']
            if not w or low(' '.join(W[i:i + len(w)])) != w:
                near = [j for j in range(max(0, i - 25), i + 26) if low(' '.join(W[j:j + len(w)])) == w]
                bad.append(f"{x['n']}: word {i} is {' '.join(W[i:i + 5])!r}, not {o['w']!r}; those words stand at {near}")
        if x.get('rule') not in ('R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7'): bad.append(f"{x['n']}: rule {x.get('rule')}")
        if last[0] == CH[x['n']] and x['i'] <= last[1]: print('runs backwards, look again:', x['n'], x['i'], 'after', last[1])
        last = (CH[x['n']], x['i'])
    print('\n'.join(bad) if bad else f'OK {len(A)}'); sys.exit(bool(bad))
B, SIZE = sys.argv[2], int(sys.argv[3])
IN = (lambda lo, hi: lambda k: lo <= int(k.split('.')[0]) <= hi)(*(int(q) for q in (B.split('-') * 2)[:2])) if '-' in B else lambda k: k.split('.')[0] == B      # B is a book, or a run of books such as 1-5
os.makedirs(f'{R}/packets', exist_ok=True); os.makedirs(f'{R}/answers', exist_ok=True)
# pieces: a chapter, or for a chapter of more than 1.4 SIZE numbers its halves, thirds ...; then pieces are put together up to SIZE
pieces = []
for k, c in C.items():
    if not IN(k): continue
    s = [i for i, g in enumerate(c['greek']) if CH.get(g[0]) == k]; m = max(1, round(len(s) / SIZE)) if len(s) > 1.4 * SIZE else 1
    for q in range(m): pieces.append((k, s[q * len(s) // m:(q + 1) * len(s) // m], q, m))
groups = [[]]; tot = sum(len(p[1]) for p in pieces); n = max(1, round(tot / SIZE)); done = 0
for p in pieces:
    if groups[-1] and done + len(p[1]) / 2 > tot * len(groups) / n and len(groups) < n: groups.append([])
    groups[-1].append(p); done += len(p[1])
for g, ps in enumerate(groups, 1):
    out, mine = [], []
    for k, s, q, m in ps:
        if not s and m == 1: continue
        c = C[k]; lk = c['links']; L = [x[0] for x in c['greek']]; a, z = 0, len(L)
        if m > 1: a, z = max(0, s[0] - 8 if q else 0), min(len(L), s[-1] + 12 if q < m - 1 else len(L))
        # a part of a chapter gets the English its Greek lines touch by the word links, and 60 words either side
        touch = [int(w) for w, v in lk.items() if any(l in L[a:z] for l in v)]; touch.sort(); t = len(touch) // 100
        lo = 0 if not q else max(0, touch[t] - 60); hi = len(c['words']) if q == m - 1 else min(len(c['words']), touch[-1 - t] + 60)
        out.append(f"# Book {k.split('.')[0]}, chapter {k.split('.')[1]}{f', part {q + 1} of {m}' if m > 1 else ''}\n\n## Greek\n")
        for i in range(a, z):
            l, text, first, (x, y), _ = c['greek'][i]; here = ' '.join(text.split()[first:]) if first else text
            if i in s: mine.append(l); out.append(f"* {l}  {here}  [s {x}/{y}]{'  COLUMN START' if COL.search(l) else ''}")
            else: out.append(f'  {l}  {here}')
        raw = c['raw']; e = '' if not lo else '… '; p = c['wstart'][lo] if lo else 0
        for i in range(lo, hi):
            if i % 5 == 0 or i == lo: e += raw[p:c['wstart'][i]] + f'‹{i}›'; p = c['wstart'][i]
        out.append('\n## English\n\n' + e + (raw[p:] if hi == len(c['words']) else raw[p:c['wend'][hi - 1]] + ' …') + '\n')
    open(f'{R}/packets/{B}-{g}.md', 'w').write('\n'.join(out)); json.dump(mine, open(f'{R}/packets/{B}-{g}.json', 'w'))
    print(f'{B}-{g}', [f'{k}/{q + 1}' if m > 1 else k for k, _, q, m in ps], len(mine), os.path.getsize(f'{R}/packets/{B}-{g}.md'))
