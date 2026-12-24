"""The numbers where R7 turns on a few words: python3 -I again.py WORK READ HERE [BOOKS]. Adapted from meta-ross/bekker-audit/again.py.
A number is taken when the line opens with words after which English of an earlier line stands before the sentence ends, and own and earlier words are within two of each
other by the word links, or the links' R7 and the settled place differ. Writes packets rWORK-1, -2 ... for two fresh readers: options without reasons or sources."""
import json, os, re, sys
STRONG = re.compile(r"[.;:?!—–\n]"); AZ = 'ABCDEFGHIJ'
def r7(c, n, p):
    """-> (place after the last earlier word, earlier words, own words before it, own words after it in that sentence), or None: apply/rules.py `r7`, from any place"""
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
def block(c, r, opt, ch):
    n = r['n']; W = c['words']; L = [g[0] for g in c['greek']]; j = L.index(n); s = c['greek'][j][3]; lo, hi = max(0, opt[0] - 40), min(len(W), opt[-1] + 45); e, p = '', c['wstart'][lo]; run = []
    for i in range(lo, hi):
        e += c['raw'][p:c['wstart'][i]]; p = c['wstart'][i]
        if i in opt: e += f'[{AZ[opt.index(i)]}] '
        if i % 5 == 0 or i == lo: e += f'‹{i}›'
    e += c['raw'][p:c['wend'][hi - 1]]
    for i in range(opt[0], min(len(W), opt[-1] + 26)):
        v = '+'.join(c['links'].get(str(i), []))
        if v and run and run[-1][2] == v: run[-1][1] = i
        elif v: run.append([i, i, v])
    cl = lambda g: ' '.join(g[1].split()[g[2]:]) if g[2] else g[1]
    return '\n'.join([f"## {n}   (chapter {ch})", ''] + [('* ' if q == j else '  ') + f'{L[q]}  {cl(c["greek"][q])}' for q in range(max(0, j - 3), min(len(L), j + 4))] + ['', f'[s {s[0]}/{s[1]}]', '', e, '',
        'Word links (words: Greek line): ' + ', '.join(f"{a}{'-' + str(z) if z > a else ''}: {v}" for a, z, v in run), '', 'Options: ' + '; '.join(f"[{AZ[k]}] {i} “{' '.join(W[i:i + 4])}”" for k, i in enumerate(opt)), ''])
if __name__ == '__main__':
    W_, R, H = sys.argv[1:4]; lo, hi = map(int, sys.argv[4].split('-')) if len(sys.argv) > 4 else (1, 99); C = json.load(open(f'{R}/chapters.json'))['chapters']; res = json.load(open(f'{H}/{W_}/result.json')); T = {t['bekker']: t for t in json.load(open(f'{H}/{W_}/data/ticks.json'))}; ns, rows = [], []
    for r in res:
        n = r['n']
        if not lo <= int(r['chapter'].split('.')[0]) <= hi or r['how'] in ('chapter opening', 'seam') or r['untranslated'] or re.search(r'[ab]1$', n) or r['rule'] not in ('R1', 'R2', 'R6', 'R7'): continue
        c = C[r['chapter']]; starts = {r['i']} if r['rule'] != 'R7' else {T[n]['links'], *(q for q in r['readers'] if q < r['i'])} - {None}; hit = set()
        for p in starts:
            v = r7(c, n, p)
            if v and v[3] >= 3 and abs(v[0] - p) > 2 and (abs(v[1] - v[2]) <= 2 or (r['rule'] != 'R7' and v[1] > v[2]) or (r['rule'] == 'R7' and v[1] <= v[2])): hit |= {p, v[0]}
        if hit: ns.append(n); rows.append(block(c, r, sorted(hit | {r['i']} | set(r['readers']) | ({r['script']} - {None})), r['chapter']))
    N = max(1, round(len(ns) / 90))
    for g in range(N):
        a, b = g * len(ns) // N, (g + 1) * len(ns) // N; open(f'{R}/packets/r{W_}-{g + 1}.md', 'w').write('\n'.join(rows[a:b])); json.dump(ns[a:b], open(f'{R}/packets/r{W_}-{g + 1}.json', 'w')); print(f'r{W_}-{g + 1}', b - a, sum(map(len, rows[a:b])))
