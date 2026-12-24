"""Blind packets. python3 -I draw.py READ POOL            the disputed numbers: packets q<WORK>-<k> (second model) and f<WORK>-<k> (fresh reader), the same blocks for both
python3 -I draw.py READ sample WORK=N ...                 z<WORK>-1: N settled numbers at random that the second model has not read
A block is the Greek round the line and a stretch of English cut off-centre, wider where a sentence fraction may be wanted. No place, option or dispute is named."""
import json, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from pool import WORKS, readings, where
R = sys.argv[1]
def write(w, ns, tag, names):
    C = json.load(open(f'{R}/{w}/chapters.json'))['chapters']; res = {r['n']: r for r in json.load(open(where(w)))}; g = random.Random(f'dispute-20261224-{tag}'); out = []
    for n in ns:
        r = res[n]; c = C[r['chapter']]; W = c['words']; L = [x[0] for x in c['greek']]
        if n not in L: print('left out, its line is in another chapter', w, n); continue
        q = 120 if r['rule'] in ('R4', 'R5', 'R3') or r['script_rule'] in ('R4', 'R5', 'R3') else 60; j = L.index(n); lo = max(0, r['i'] - g.randint(q, q + 70)); hi = min(len(W), r['i'] + g.randint(q, q + 70)); e, p = '', c['wstart'][lo]
        for i in range(lo, hi): e += c['raw'][p:c['wstart'][i]] + (f'‹{i}›' if i % 5 == 0 or i == lo else ''); p = c['wstart'][i]
        e += c['raw'][p:c['wend'][hi - 1]]; s = c['greek'][j][3]; cl = lambda x: ' '.join(x[1].split()[x[2]:]) if x[2] else x[1]
        out.append((n, '\n'.join([f"## {n}   (chapter {r['chapter']}){'   COLUMN START' if re.search('[ab]1$', n) else ''}", ''] + [('* ' if z == j else '  ') + f'{L[z]}  {cl(c["greek"][z])}' for z in range(max(0, j - 6), min(len(L), j + 6))] + ['', f'[s {s[0]}/{s[1]}]', '', ('… ' if lo else '') + e + (' …' if hi < len(W) else ''), ''])))
    for name in names: open(f'{R}/{w}/packets/{name}.md', 'w').write('\n'.join(b for _, b in out)); json.dump([n for n, _ in out], open(f'{R}/{w}/packets/{name}.json', 'w'))
    print(names, len(out), sum(len(b) for _, b in out))
if sys.argv[2] == 'sample':
    for a in sys.argv[3:]:
        w, k = a.split('='); V = readings(w); res = json.load(open(where(w)))
        pool = [r['n'] for r in res if r['how'] not in ('unsettled', 'chapter opening', 'seam') and not r['untranslated'] and not any(m == 'second' for _, m, _ in V[r['n']])]
        pick = set(random.Random(f'sample-20261224-{w}').sample(pool, int(k))); write(w, [r['n'] for r in res if r['n'] in pick], f'z{w}-1', [f'z{w}-1']); print(w, 'drawn from', len(pool))
else:
    for w, ns in json.load(open(sys.argv[2])).items():
        if not ns: continue
        k = max(1, round(len(ns) / 115))
        k = {'GA': 2, 'HA': 3, 'Prob': 2}.get(w, k)
        for x in range(k): write(w, ns[x * len(ns) // k:(x + 1) * len(ns) // k], f'{w}-{x + 1}', [f'q{w}-{x + 1}', f'f{w}-{x + 1}'])
