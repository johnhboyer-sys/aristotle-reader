"""One more blind reading for the soft numbers: python3 -I soft.py OUT READ NAME WORKS [SIZE]
Taken: every number settle.py leaves open; and of those that rest on two or three readings with one deciding, close calls of R7 by the word links (the two sides within two words of each other and
a move over two words, or R7 on the links over two words away); and where the first Greek word of the line that has English is linked at least four words after the line's own earliest English, or either the script or a reader used R4,
and the number has fewer than three readings. Written in the form of sample.py, no options."""
import json, os, random, sys, unicodedata, re
O, D, NM = sys.argv[1:4]; H = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(f'{H}/result.json')); C = json.load(open(f'{O}/chapters.json')); T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}; g = random.Random('20261224' + NM); pick = []; WK = sys.argv[4].split(','); STRONG = re.compile(r"[.;:?!—–\n]")
def run(c, n, p):
    """(earlier, own) up to the last earlier word, and where R7 puts the number, by the links"""
    L = [g[0] for g in c['greek']]; o = {l: i for i, l in enumerate(L)}; me = o[n]; ws, we, raw = c['wstart'], c['wend'], c['raw']; stop = lambda q: q == 0 or bool(STRONG.search(raw[we[q - 1]:ws[q]])); at = lambda q: [o[l] for l in c['links'].get(str(q), ()) if l in o]; seen = []
    for q in range(p, min(len(ws), p + 25)):
        if q > p and stop(q): break
        ix = at(q)
        if any(i > me for i in ix): break
        if ix: seen.append((q, me in ix))
    early = [q for q, m in seen if not m]
    if not early: return 0, 0, p, p
    z = early[-1]; own = sum(m and q < z for q, m in seen); k = 0
    for q in range(z + 1, len(ws)):
        if q > z + 1 and stop(q): break
        k += me in at(q)
    return len(early), own, (z + 1 if len(early) > own and k >= 3 else p), (z + 1 if k >= 2 else p)
for r in R:
    n = r['n']
    if r['work'] not in WK or r['how'] in ('chapter opening', 'chapter edge', 'by hand'): continue
    if r['how'] == 'open': pick.append(r); continue
    if r['top'] or len(r['readings']) >= 3: continue
    b = T[n].get('before_r7'); close = False; k = C[r['chapter']]
    for p in {r['i']} | ({b[0]} if b and b[1] in ('R1', 'R6') else set()):
        if r['rule'] not in ('R1', 'R2', 'R6', 'R7'): break
        e, o, q, go = run(k, n, p); close |= bool(e and (abs(e - o) <= 1 and go - p > 2 or abs(q - r['i']) > 2))
    if close or T[n].get('late') or r['script_rule'] == 'R4' or r['rule'] == 'R4': pick.append(r)
out = []
def block(r):
    c = C[r['chapter']]; W = c['words']; L = [x[0] for x in c['greek']]; j = L.index(r['n']); q = 70; lo = max(0, r['i'] - g.randint(q, q + 50)); hi = min(len(W), r['i'] + g.randint(q - 30, q + 30)); e, p = '', c['wstart'][lo]
    for i in range(lo, hi): e += c['raw'][p:c['wstart'][i]] + (f'‹{i}›' if i % 5 == 0 else ''); p = c['wstart'][i]
    e += c['raw'][p:c['wend'][hi - 1]]; s = c['greek'][j][3]
    return '\n'.join([f"## {r['n']}   ({r['chapter']})" + ('   COLUMN START' if r['top'] else ''), ''] + [('* ' if z == j else '  ') + f'{L[z]}  {c["greek"][z][1]}' for z in range(max(0, j - 4), min(len(L), j + 4))] + ['', f'Sentence count: [s {s[0]}/{s[1]}]', '', ('… ' if lo else '') + e + (' …' if hi < len(W) else ''), ''])
P = max(1, round(len(pick) / int(sys.argv[5] if len(sys.argv) > 5 else 90)))
for k in range(P):
    b = pick[k * len(pick) // P:(k + 1) * len(pick) // P]; f = f'{D}/packets/{NM}-{k + 1}'; open(f + '.md', 'w').write('\n'.join(block(r) for r in b)); json.dump(dict(want=[r['n'] for r in b], chapter={r['n']: r['chapter'] for r in b}, words={r['chapter']: C[r['chapter']]['words'] for r in b}), open(f + '.json', 'w')); print(f'{NM}-{k + 1}', len(b), os.path.getsize(f + '.md'))
