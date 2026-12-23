"""Do the print's Bekker numbers follow Smith's reordering of the Greek? python3 -I order.py OUT

A printed number fixes a line of English, about ten words. For every number: a = where the English of the line's first
words stands; b = where the main run of the line's English begins; c = where even spacing would put it, between the
places of its neighbours. The counts are of printed lines: which of the three stands on the printed line, or nearest it."""
import collections, json, statistics as st, sys, unicodedata, re
O = sys.argv[1]; T = json.load(open(f'{O}/ticks.json')); C = json.load(open(f'{O}/chapters.json'))
POST = {"δε", "γαρ", "μεν", "ουν", "τε", "γε", "δη", "αρα", "τοινυν", "μεντοι", "αν", "που", "δητα", "τοι", "γουν", "δηπου"}
norm = lambda t: re.sub(r"[^α-ω]", "", "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c)))
by = collections.defaultdict(list)
for t in T: by[t['chapter']].append(t)
rows = []
for k, ts in by.items():
    G = {}; n = 0
    for l, text, first, _ in C[k]['greek']: G[l] = n; n += len(text.split()) - first
    for i, t in enumerate(ts):
        cs = [ws for g, w, ws in t['line_links'] if ws and norm(w) not in POST]
        if not cs: continue
        a = min(cs[0]); near = [x for ws in cs[1:3] for x in ws if a - 6 <= x <= a + 10]; a = min([a] + near)
        allw = sorted({x for ws in cs for x in ws}); runs = [[allw[0]]]
        for x in allw[1:]: runs[-1].append(x) if x - runs[-1][-1] <= 4 else runs.append([x])
        b = max(runs, key=lambda r: (len(r), -r[0]))[0]
        prev = [x for g, w, ws in t['prev_links'] for x in ws if norm(w) not in POST]
        mixed = sum(x > a for x in prev) if prev else 0       # words of the line before that stand after this line's opening
        p, q = (ts[i - 1] if i else None), (ts[i + 1] if i + 1 < len(ts) else None)
        rows.append(dict(t=t, a=a, b=b, mixed=mixed, i=i, k=k, g=G[t['bekker']]))
R = {r['t']['bekker']: r for r in rows}
for k, ts in by.items():
    rs = [R[t['bekker']] for t in ts if t['bekker'] in R]
    for i, r in enumerate(rs):                                 # c: from the neighbours' openings, by the count of Greek words
        p, q = rs[i - 1] if i else None, rs[i + 1] if i + 1 < len(rs) else None
        r['c'] = round(p['a'] + (q['a'] - p['a']) * (r['g'] - p['g']) / (q['g'] - p['g'])) if p and q and q['g'] > p['g'] else None
P = [r for r in rows if r['t']['printed_line'] and r['c'] is not None]
print(len(P), 'numbers with a printed line and neighbours')
still = [r for r in P if abs(r['a'] - r['b']) <= 3 and r['mixed'] <= 2]; moved = [r for r in P if abs(r['a'] - r['b']) > 11]
# How the print sets a number where nothing is reordered: the opening usually stands on the printed line or late in the
# one before. The window, one printed line long, that holds most openings there is the test for every other set.
rel = lambda x, r: x - r['t']['printed_line'][0]
width = round(st.mean(r['t']['printed_line'][1] - r['t']['printed_line'][0] + 1 for r in P))
LO = max(range(-12, 6), key=lambda lo: sum(lo <= rel(r['a'], r) < lo + width for r in still)); hit = lambda x, r: LO <= rel(x, r) < LO + width
print(f'a printed line is {width} words; the usual window is from {LO} to {LO + width - 1} words from its first word')
def table(name, X):
    if not X: print(f'\n{name}: none'); return
    print(f'\n{name}: {len(X)}'); mid = LO + width / 2
    for z in 'abc': print(f"  {z}: in the window {sum(hit(r[z], r) for r in X)}, on the printed line itself {sum(r['t']['printed_line'][0] <= r[z] <= r['t']['printed_line'][1] for r in X)}, median distance {st.median(abs(rel(r[z], r) - mid) for r in X):.0f}")
    for x, y in ('ab', 'bc', 'ac'):
        Y = [r for r in X if abs(r[x] - r[y]) > 11 and hit(r[x], r) != hit(r[y], r)]
        if Y: print(f'  {x} and {y} over a line apart and only one of them in the window: {x} {sum(hit(r[x], r) for r in Y)}, {y} {sum(hit(r[y], r) for r in Y)}')
table('nothing reordered', still); table('reordered: opening and main run over a printed line apart', moved)
table('  opening later than the main run', [r for r in moved if r['a'] > r['b']]); table('  opening earlier than the main run', [r for r in moved if r['a'] < r['b']])
table('reordered or mixed: over 3 words between opening and main run, or English of the line before mixed in', [r for r in P if r not in still]); table('all', P)
flag = sorted({r['t']['bekker'] for r in rows if abs(r['a'] - r['b']) > 11 or r['mixed'] > 2 or r['t']['by'] in ('R4', 'R5', 'R6', 'R7')})
json.dump({r['t']['bekker']: dict(a=r['a'], b=r['b'], c=r['c'], mixed=r['mixed'], reordered=r['t']['bekker'] in flag, printed=r['t']['printed_line']) for r in rows}, open(f'{O}/order.json', 'w'))
print('\nmarked as reordered', len(flag)); 
if '-v' in sys.argv:
    for r in moved:
        W = C[r['k']]['words']; L = r['t']['printed_line']; f = lambda i: ' '.join(W[i:i + 6])
        print(r['t']['bekker'], r['t']['greek'][:48], '\n   a', r['a'], f(r['a']), '| b', r['b'], f(r['b']), '| c', r['c'], '| print', L, ' '.join(W[L[0]:L[1] + 1]))
