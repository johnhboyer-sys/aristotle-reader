"""Numbers that turn on R7's count, found from the word links. python3 -I r7shape.py WORK OUT READ      (after settle.py) writes packets/r1..: both words as options.
A number at an R1, R2 or R6 place whose following words are, by the links, at least as many earlier as own (one word's grace), with three own words after them; and an R7 number whose count is as close."""
import json, os, re, sys
K, O, R = sys.argv[1:4]; H = os.path.dirname(os.path.abspath(__file__)); rows = json.load(open(f'{H}/{K}/result.json')); C = json.load(open(f'{O}/chapters.json')); STRONG = re.compile(r"[.;:?!—–\n]")
def test(c, n, p):
    L = [g[0] for g in c['greek']]; o = {l: i for i, l in enumerate(L)}; me = o[n]; ws, we, raw = c['wstart'], c['wend'], c['raw']; N = len(ws); stop = lambda q: q == 0 or bool(STRONG.search(raw[we[q - 1]:ws[q]])); lines = lambda q: [o[l] for l in c['links'].get(str(q), ()) if l in o]; seen = []
    for q in range(p, min(N, p + 25)):
        if q > p and stop(q): break
        ix = lines(q)
        if any(i > me for i in ix): break
        if ix: seen.append((q, me in ix))
    early = [q for q, m in seen if not m]
    if not early: return None
    z = early[-1]; own = sum(m and q < z for q, m in seen); k = 0
    for q in range(z + 1, N):
        if q > z + 1 and stop(q): break
        k += me in lines(q)
    return z + 1, own, len(early), k
out = {}
for r in rows:
    if r['how'] == 'John' or r['rule'] not in ('R1', 'R2', 'R6', 'R7'): continue
    c = C[r['chapter']]
    if r['rule'] == 'R7':          # from the line's own first word, as the other readers or the links had it
        for p in {q for q in r['readers'] if q < r['i'] - 2}:
            t = test(c, r['n'], p)
            if t and abs(t[2] - t[1]) <= 1: out[r['n']] = {r['i'], p}
    else:
        t = test(c, r['n'], r['i'])
        if t and t[2] >= t[1] and t[3] >= 2 and t[0] - r['i'] > 2: out[r['n']] = {r['i'], t[0]}
src = open(f'{H}/third.py').read(); a, b = src.index('C = json.load'), src.index("F = [x for x"); ns = dict(json=json, O=O); exec(src[a:b], ns); exec(src[src.index('def block'):src.index("if __name__")], ns); X = list(out); N = max(1, round(len(X) / 40)) if X else 0
for k in range(N):
    b = X[k * len(X) // N:(k + 1) * len(X) // N]; open(f'{R}/packets/r{k + 1}.md', 'w').write('\n'.join(ns['block'](n, {q: dict(why=[]) for q in sorted(out[n])}) for n in b)); json.dump(b, open(f'{R}/packets/r{k + 1}.json', 'w'))
print(K, len(X), 'turn on the count;', N, 'packets;', X)
