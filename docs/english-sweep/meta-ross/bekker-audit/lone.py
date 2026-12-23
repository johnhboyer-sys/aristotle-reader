"""One more blind reading of every number that rests on a single deciding reader: python3 -I lone.py OUT AUDIT [--second]
Packets d1.. for the first; with --second, packet e1 for those where that reading is over two words from the settled place. No options, no places; the excerpt is cut off-centre."""
import glob, json, os, random, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from packets import english, greek
O, A = sys.argv[1:3]; two = '--second' in sys.argv; C = json.load(open(f'{O}/chapters.json')); R = json.load(open(f'{H}/result.json')); f = f'{O}/lone.json'; g = random.Random(20261227 if two else 20261226)
if two:
    P = dict(json.load(open(f))); D = {x['n']: x for p in glob.glob(f'{A}/answers/d*-a.json') for x in json.load(open(p))}; assert set(P) == set(D); pick = [r for r in R if r['n'] in P and abs(D[r['n']]['i'] - P[r['n']]) > 2]
else: pick = [r for r in R if r['how'] in ('third', 'again, third') and not r['card']]; json.dump([[r['n'], r['i']] for r in pick], open(f, 'w'))
N = max(1, round(len(pick) / 48))
for k in range(N):
    part = pick[k * len(pick) // N:(k + 1) * len(pick) // N]; out = []; t = f"{'e' if two else 'd'}{k + 1}"
    for r in part:
        c = C[r['chapter']]; j = [x[0] for x in c['greek']].index(r['n']); lo = max(0, r['i'] - g.randint(60, 130)); hi = min(len(c['words']), r['i'] + g.randint(60, 130)); s = c['greek'][j][3]
        out.append('\n'.join([f"## {r['n']}   (chapter {r['chapter']}){'   COLUMN START' if r['column'] else ''}", ''] + greek(c, j, 4, 4) + ['', f'Sentence count: [s {s[0]}/{s[1]}]' + (f'   (the chapter opens at word {c["greek"][j][2]} of this line; place the part from there)' if c['greek'][j][2] else ''), '', ('… ' if lo else '') + english(c, lo, hi) + (' …' if hi < len(c['words']) else ''), '']))
    open(f'{A}/packets/{t}.md', 'w').write('\n'.join(out)); json.dump([r['n'] for r in part], open(f'{A}/packets/{t}.json', 'w')); print(t, len(part))
