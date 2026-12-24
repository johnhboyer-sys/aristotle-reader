"""The end check, after settle.py: python3 -I sample.py WORK READ HERE [N] [--score]. N settled numbers at random for a fresh reader; no options shown, and the excerpt is
cut off-centre, so the place cannot be guessed from the middle. Adapted from da-smith/bekker-audit/sample.py."""
import glob, json, os, random, re, sys
W_, R, H = sys.argv[1:4]; N = next((int(a) for a in sys.argv[4:] if a.isdigit()), 60); res = json.load(open(f'{H}/{W_}/result.json')); C = json.load(open(f'{R}/chapters.json'))['chapters']; g = random.Random(20261223)
pick = g.sample([r for r in res if r['how'] not in ('unsettled', 'chapter opening') and not r['untranslated']], N); pick.sort(key=res.index); tag = f's{W_}'
# numbers of the earlier end checks are not drawn again
SEEN = {n for f in glob.glob(f'{H}/{W_}/data/end-check-*.json') if os.path.basename(f) != f"end-check-{next((a[7] for a in sys.argv if a.startswith('--set=s')), 0)}.json" for n in json.load(open(f))}
again = [a[6:] for a in sys.argv if a.startswith('--set=')]; more = [a[7:] for a in sys.argv if a.startswith('--need=')]      # --set=NAME: another random set; --need=KEY/need.json with --set=dGA-1: the numbers settle.py wants read once more
if again: tag = again[0]; g = random.Random(tag); 
if again and more: want = json.load(open(more[0]))[tag[0]]; pick = [r for r in res if r['n'] in want]
elif again: pick = g.sample([r for r in res if r['how'] not in ('unsettled', 'chapter opening', 'seam') and not r['untranslated'] and r['n'] not in SEEN], N); pick.sort(key=res.index)
if '--score' in sys.argv:
    want = json.load(open(f'{R}/packets/{tag}.json')); pick = [r for r in res if r['n'] in want]      # the numbers that went out, whatever has been settled since
    Y = {x['n']: x for x in json.load(open(f'{R}/answers/{tag}-c.json'))}; bad = []
    for r in pick:
        y = Y[r['n']]; d = y['i'] - r['i']; w = C[r['chapter']]['words']
        if abs(d) > 2: bad.append(r['n']); print(r['n'], r['how'], r['rule'], r['i'], ' '.join(w[r['i']:r['i'] + 5]), '| readers', r['readers'], 'script', r['script'], r['script_rule'], '| fresh', y['rule'], y['i'], ' '.join(w[y['i']:][:5]), '|', r['greek'], '|', y['why'])
    print(f"same word {sum(Y[r['n']]['i'] == r['i'] for r in pick)}, within 2 {len(pick) - len(bad)}, apart {len(bad)} of {len(pick)} = {100 * len(bad) / len(pick):.1f}%"); sys.exit()
out = []
for r in pick:
    c = C[r['chapter']]; W = c['words']; L = [x[0] for x in c['greek']]; j = L.index(r['n']); lo = max(0, r['i'] - g.randint(55, 130)); hi = min(len(W), r['i'] + g.randint(55, 130)); e, p = '', c['wstart'][lo]
    for i in range(lo, hi):
        e += c['raw'][p:c['wstart'][i]] + (f'‹{i}›' if i % 5 == 0 or i == lo else ''); p = c['wstart'][i]
    e += c['raw'][p:c['wend'][hi - 1]]; s = c['greek'][j][3]; cl = lambda x: ' '.join(x[1].split()[x[2]:]) if x[2] else x[1]
    out.append('\n'.join([f"## {r['n']}   (chapter {r['chapter']}){'   COLUMN START' if re.search('[ab]1$', r['n']) else ''}", ''] + [('* ' if q == j else '  ') + f'{L[q]}  {cl(c["greek"][q])}' for q in range(max(0, j - 6), min(len(L), j + 6))] + ['', f'[s {s[0]}/{s[1]}]', '', ('… ' if lo else '') + e + (' …' if hi < len(W) else ''), '']))
open(f'{R}/packets/{tag}.md', 'w').write('\n'.join(out)); json.dump([r['n'] for r in pick], open(f'{R}/packets/{tag}.json', 'w')); print(len(out), sum(map(len, out)))
