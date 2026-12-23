"""The numbers where R7 turns on a word or two, or where the words after the place are mostly the line before's: python3 -I again.py OUT READ PREFIX HERE NAME
Writes one packet PREFIXw for two fresh readers (R7-COUNT.md): options without reasons or sources. John's own lines are left out."""
import json, re, sys
O, RD, PX, H, NAME = sys.argv[1:6]; R = json.load(open(f'{H}/result-{NAME}.json')); C = json.load(open(f'{O}/chapters.json')); T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}; STRONG = re.compile(r"[.;:?!—–\n]"); want, blocks = [], []
def r7(c, n, p):
    """-> (place after the last earlier word, earlier words, own words before it, own words after it in that sentence), or None"""
    L = [g[0] for g in c['greek']]; o = {l: i for i, l in enumerate(L)}; me = o[n]; ws, we, raw = c['wstart'], c['wend'], c['raw']; N = len(ws)
    stop = lambda q: q == 0 or bool(STRONG.search(raw[we[q - 1]:ws[q]])); lines = lambda q: [o[l] for l in c['links'].get(str(q), ()) if l in o]; seen = []
    for q in range(p, min(N, p + 25)):
        if q > p and stop(q): break
        ix = lines(q)
        if any(i > me for i in ix): break
        if ix: seen.append((q, me in ix))
    early = [q for q, m in seen if not m]
    if not early: return None
    z = early[-1]; k = 0
    for q in range(z + 1, N):
        if q > z + 1 and stop(q): break
        k += me in lines(q)
    return z + 1, len(early), sum(m and q < z for q, m in seen), k
for r in R:
    if r['how'] in ('John', 'no English') or r['free'] or r['first']: continue
    n = r['n']; c = C[r['chapter']]; W = c['words']; t = T[n]; hit = set(); starts = {r['i']} if r['rule'] in ('R1', 'R2', 'R6') else {t['links']} - {None} if r['rule'] == 'R7' else set()
    for p in starts:
        v = r7(c, n, p)
        if v and v[3] >= 3 and abs(v[0] - p) > 2 and (abs(v[1] - v[2]) <= 1 or r['rule'] != 'R7' and v[1] > v[2] or r['rule'] == 'R7' and v[1] <= v[2]): hit |= {p, v[0]}
    if not hit: continue
    opt = sorted(hit | {r['i']} | set(r['readers']) | ({r['script_every_stop']} - {None})); L = [g[0] for g in c['greek']]; j = L.index(n); s = c['greek'][j][4]; lo, hi = max(0, opt[0] - 40), min(len(W), opt[-1] + 40); e, p, run = '', c['wstart'][lo], []
    for i in range(lo, hi):
        e += c['raw'][p:c['wstart'][i]] + (f"[{'ABCDEFGHIJ'[opt.index(i)]}] " if i in opt else '') + (f'‹{i}›' if i % 5 == 0 else ''); p = c['wstart'][i]
    e += c['raw'][p:c['wend'][hi - 1]]
    for i in range(opt[0], min(len(W), opt[-1] + 26)):
        v = '+'.join(c['links'].get(str(i), []))
        if v and run and run[-1][2] == v: run[-1][1] = i
        elif v: run.append([i, i, v])
    want.append([n, r['chapter']]); blocks.append('\n'.join([f"## {n}   (chapter {r['chapter']})", ''] + [('* ' if q == j else '  ') + f'{L[q]}  ' + ' '.join(c['greek'][q][1].split()[c['greek'][q][2]:]) for q in range(max(0, j - 3), min(len(L), j + 3))] + ['', f'Sentence count: [{s[0]}/{s[1]}]', '', ('… ' if lo else '') + e + ' …', '',
        'Word links (words: Greek line): ' + ', '.join(f"{a}{'-' + str(z) if z > a else ''}: {v}" for a, z, v in run), '', 'Options: ' + '; '.join(f"[{'ABCDEFGHIJ'[k]}] {i} “{' '.join(W[i:i + 4])}”" for k, i in enumerate(opt)), '']))
name = f'{PX}w'; open(f'{RD}/packets/{name}.md', 'w').write('\n'.join(blocks)); json.dump(want, open(f'{RD}/packets/{name}.json', 'w')); json.dump({k: C[k]['words'] for _, k in want}, open(f'{RD}/words/{name}.json', 'w')); print(name, len(want), sum(map(len, blocks)))
