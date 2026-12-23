"""The numbers where R7 turns on a word or two: python3 -I again.py OUT AUDIT
From the line's first word up to the last earlier word, own and earlier words are within one of each other (or the script's R7 and the settled place differ).
Writes packets r1, r2 for two fresh readers: options without reasons or sources."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from packets import english, greek
STRONG = re.compile(r"[.;:?!—–\n]")
def r7(c, n, p):
    """-> (place after the last earlier word, earlier words, own words before it, own words after it in that sentence), or None. The reading of apply/rules.py `r7`."""
    L = [g[0] for g in c['greek']]; o = {l: i for i, l in enumerate(L)}; me = o[n]; ws, we, raw = c['wstart'], c['wend'], c['raw']; N = len(ws); dash = set(c['dash'])
    stop = lambda q: q == 0 or q in dash or bool(STRONG.search(raw[we[q - 1]:ws[q]])); lines = lambda q: [o[l] for l in c['links'].get(str(q), ()) if l in o]; seen = []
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
if __name__ == '__main__':
    O, A = sys.argv[1:3]; R = json.load(open(f'{H}/result.json')); C = json.load(open(f'{O}/chapters.json')); T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}; ns, rows = [], []
    for r in R:
        if r['card'] or r['column']: continue
        n = r['n']; c = C[r['chapter']]; W = c['words']; starts = {r['i']} if r['rule'] in ('R1', 'R2', 'R6') else {T[n]['links']} - {None} if r['rule'] == 'R7' else set(); hit = set()
        for p in starts:
            v = r7(c, n, p)
            if v and v[3] >= 3 and abs(v[0] - p) > 2 and abs(v[1] - v[2]) <= 1: hit |= {p, v[0]}
            if v and v[3] >= 3 and r['rule'] != 'R7' and v[1] > v[2] and abs(v[0] - p) > 2: hit |= {p, v[0]}
        if not hit: continue
        opt = sorted(hit | {r['i']} | set(r['readers']) | ({r['script']} - {None})); ns.append(n); j = [g[0] for g in c['greek']].index(n); s = c['greek'][j][3]; run = []
        for i in range(opt[0], min(len(W), opt[-1] + 26)):
            v = '+'.join(c['links'].get(str(i), []))
            if v and run and run[-1][2] == v: run[-1][1] = i
            elif v: run.append([i, i, v])
        rows.append('\n'.join([f"## {n}   (chapter {r['chapter']})", ''] + greek(c, j) + ['', f'Sentence count: [s {s[0]}/{s[1]}]', '', english(c, max(0, opt[0] - 40), min(len(W), opt[-1] + 40), {i: 'ABCDEFGHIJ'[k] for k, i in enumerate(opt)}), '',
            'Word links (words: Greek line): ' + ', '.join(f"{a}{'-' + str(z) if z > a else ''}: {v}" for a, z, v in run), '', 'Options: ' + '; '.join(f"[{'ABCDEFGHIJ'[k]}] {i} “{' '.join(W[i:i + 4])}”" for k, i in enumerate(opt)), '']))
    N = max(1, round(len(ns) / 40))
    for g in range(N):
        a, b = g * len(ns) // N, (g + 1) * len(ns) // N; open(f'{A}/packets/r{g + 1}.md', 'w').write('\n'.join(rows[a:b])); json.dump(ns[a:b], open(f'{A}/packets/r{g + 1}.json', 'w')); print(f'r{g + 1}', b - a, sum(map(len, rows[a:b])))
    json.dump(ns, open(f'{O}/again.json', 'w')); print([n for n in ('996b10', '1012a25', '1022a10', '980a25') if n in ns])
