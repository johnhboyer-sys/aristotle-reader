"""The end check: python3 -I sample.py OUT READ HERE SLOT COUNT [--score] [--second|--third]. Settled numbers at random for a fresh reader; the excerpt is cut off-centre, so the place cannot be guessed from the middle."""
import json, random, sys
O, D, H, SL, N = sys.argv[1:6]; Q = 's3' if '--third' in sys.argv else 's2' if '--second' in sys.argv else 's1'      # s2: after the reread, from numbers s1 did not draw
old = {n for q in ('s1', 's2') if q < Q for n in json.load(open(f'{D}/packets/{q}.json'))}; R = json.load(open(f'{H}/{SL}/result.json')); C = json.load(open(f'{O}/chapters.json')); g = random.Random(20261223 + int(Q[1]) - 1); pos = {r['n']: k for k, r in enumerate(R)}
pick = sorted(g.sample([r for r in R if r['how'] not in ('unsettled', 'open') and r['n'] not in old], int(N)), key=lambda r: pos[r['n']]) if '--score' not in sys.argv else [R[pos[n]] for n in json.load(open(f'{D}/packets/{Q}.json'))]
if '--score' in sys.argv:
    Y = {x['n']: x for x in json.load(open(f'{D}/answers/{Q}-d.json'))}; bad = []
    for r in pick:
        y = Y[r['n']]; ys = [y['i']] + ([y['objection']['i']] if y.get('objection') and r['how'].startswith('R3') else []); d = min(abs(i - r['i']) for i in ys); w = C[r['chapter']]['words']
        if d > 2: bad.append(r); print(r['n'], r['how'], r['rule'], r['i'], ' '.join(w[r['i']:r['i'] + 5]), '| fresh', y['rule'], y['i'], ' '.join(w[y['i']:][:5]), y['free'], '|', r['greek'], '|', y['why'], '|| ours:', r['why'])
    import collections; k = collections.Counter(r['how'] for r in pick); m = collections.Counter(r['how'] for r in bad); print('apart, by how settled:', {q: f'{m[q]} of {k[q]}' for q in k}, '; counted as agreeing by the objection to R3:', [r['n'] for r in pick if r not in bad and abs(Y[r['n']]['i'] - r['i']) > 2])
    print(f"same word {sum(Y[r['n']]['i'] == r['i'] for r in pick)}, within 2 {len(pick) - len(bad)}, apart {len(bad)} of {len(pick)}"); sys.exit()
if SL == 'english' and Q == 's1': pick = sorted(pick + [R[pos['1365b20']]] * (R[pos['1365b20']] not in pick), key=lambda r: pos[r['n']])      # beside the sample: it has had one reader only
out = []
for r in pick:
    c = C[r['chapter']]; W = c['words']; L = [x[0] for x in c['greek']]; j = L.index(r['n']); lo = max(0, r['i'] - g.randint(55, 130)); hi = min(len(W), r['i'] + g.randint(55, 130)); e, p = '', c['wstart'][lo]
    for i in range(lo, hi): e += c['raw'][p:c['wstart'][i]] + (f'‹{i}›' if i % 5 == 0 else ''); p = c['wstart'][i]
    e += c['raw'][p:c['wend'][hi - 1]]; s = c['greek'][j][3]
    out.append('\n'.join([f"## {r['n']}   (chapter {r['chapter']}){'   COLUMN START' if r['n'].endswith(('a1', 'b1')) else ''}", ''] + [('* ' if q == j else '  ') + f'{L[q]}  {c["greek"][q][1]}' for q in range(max(0, j - 4), min(len(L), j + 5))] + ['', f'[s {s[0]}/{s[1]}]', '', ('… ' if lo else '') + e + (' …' if hi < len(W) else ''), '']))
open(f'{D}/packets/{Q}.md', 'w').write('\n'.join(out)); json.dump([r['n'] for r in pick], open(f'{D}/packets/{Q}.json', 'w')); print(len(out), sum(map(len, out)))
