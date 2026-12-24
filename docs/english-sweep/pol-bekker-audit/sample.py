"""The end check: python3 -I sample.py OUT AUD RESULT.json [--score] [--again | --third] [N]. N settled numbers at random, no options shown; the excerpt is cut off-centre, so the
place cannot be guessed from the middle. Column starts set by reading against R3 are asked for by R3 and by reading (`objection`), and either answer is compared as such."""
import json, random, sys
O, A, RF = sys.argv[1:4]; N = next((int(x) for x in sys.argv[4:] if x.isdigit()), 60); R = json.load(open(RF)); C = json.load(open(f'{O}/chapters.json')); RD = 3 if '--third' in sys.argv else 2 if '--again' in sys.argv else 1; g = random.Random(20261222 + RD)
if RD > 1: OLD = {n for k in range(1, RD) for n in json.load(open(f'{A}/packets/s{k}.json'))}      # a second check, after a rereading: none of the first check's numbers
else: OLD = set()
CK = [r for r in R if r['how'] not in ('unsettled', 'open R3', 'no English', 'John') and r['n'] not in OLD]; pick = sorted(g.sample([r['n'] for r in CK], N), key=[r['n'] for r in R].index); D = {r['n']: r for r in R}; pick = [D[n] for n in pick]
if '--score' in sys.argv:
    Y = {x['n']: x for x in json.load(open(f'{A}/answers/s{RD}-a.json'))}; bad = []; same = 0
    for r in pick:
        y = Y[r['n']]; i = y['objection']['i'] if r['rule'] == 'R3, read' and y.get('objection') else y['i']; d = i - r['i']; w = C[r['chapter']]['words']; same += d == 0
        if abs(d) > 2: bad.append(r); print(r['n'], r['how'], r['rule'], r['i'], ' '.join(w[r['i']:r['i'] + 5]), '| fresh', y['rule'], i, ' '.join(w[i:i + 5]), 'free' if y['free'] else '', '|', r['greek'], '|', y['why'], '|', y.get('objection'))
    print(f"same word {same}, within 2 {len(pick) - len(bad)}, apart {len(bad)} of {len(pick)} ({100 * len(bad) / len(pick):.0f}%)"); sys.exit()
out = []
for r in pick:
    c = C[r['chapter']]; L = [x[0] for x in c['greek']]; j = L.index(r['n']); lo = max(0, r['i'] - g.randint(60, 140)); hi = min(len(c['words']), r['i'] + g.randint(60, 140)); e, p = '', c['wstart'][lo]
    for i in range(lo, hi): e += c['raw'][p:c['wstart'][i]] + (f'‹{i}›' if i % 5 == 0 else ''); p = c['wstart'][i]
    e += c['raw'][p:c['wend'][hi - 1]]; s = c['greek'][j][3]
    out.append('\n'.join([f"## {r['n']}   (chapter {r['chapter']}){'   COLUMN START' if r['n'].endswith(('a1', 'b1')) else ''}", ''] + [('* ' if q == j else '  ') + f'{L[q]}  {c["greek"][q][1]}' for q in range(max(0, j - 5), min(len(L), j + 6))] + ['', f'Sentence count: [{s[0]}/{s[1]}]', '', ('… ' if lo else '') + e + (' …' if hi < len(c['words']) else ''), '']))
open(f'{A}/packets/s{RD}.md', 'w').write('\n'.join(out)); json.dump([r['n'] for r in pick], open(f'{A}/packets/s{RD}.json', 'w')); print(len(out), sum(map(len, out)))
