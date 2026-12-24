"""One more blind reading for the numbers where the line's first words come late: python3 -I moved.py OUT READ NAME [SIZE]
Taken where the first Greek word of the line that has English is linked at least four words after the line's own earliest English, or either the script or a reader used R4,
and the number has fewer than three readings. Written in the form of sample.py, no options."""
import json, os, random, sys, unicodedata, re
O, D, NM = sys.argv[1:4]; H = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(f'{H}/result.json')); C = json.load(open(f'{O}/chapters.json')); T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}; g = random.Random('20261224' + NM); pick = []
for r in R:
    if r['how'] in ('open', 'chapter opening', 'chapter edge', 'by hand') or r['top'] or len(r['readings']) >= 3: continue
    if T[r['n']].get('late') or r['script_rule'] == 'R4' or r['rule'] == 'R4': pick.append(r)
out = []
def block(r):
    c = C[r['chapter']]; W = c['words']; L = [x[0] for x in c['greek']]; j = L.index(r['n']); q = 110; lo = max(0, r['i'] - g.randint(q, q + 50)); hi = min(len(W), r['i'] + g.randint(q - 30, q + 30)); e, p = '', c['wstart'][lo]
    for i in range(lo, hi): e += c['raw'][p:c['wstart'][i]] + (f'‹{i}›' if i % 5 == 0 else ''); p = c['wstart'][i]
    e += c['raw'][p:c['wend'][hi - 1]]; s = c['greek'][j][3]
    return '\n'.join([f"## {r['n']}   ({r['chapter']})", ''] + [('* ' if z == j else '  ') + f'{L[z]}  {c["greek"][z][1]}' for z in range(max(0, j - 4), min(len(L), j + 4))] + ['', f'Sentence count: [s {s[0]}/{s[1]}]', '', ('… ' if lo else '') + e + (' …' if hi < len(W) else ''), ''])
P = max(1, round(len(pick) / int(sys.argv[4] if len(sys.argv) > 4 else 90)))
for k in range(P):
    b = pick[k * len(pick) // P:(k + 1) * len(pick) // P]; f = f'{D}/packets/{NM}-{k + 1}'; open(f + '.md', 'w').write('\n'.join(block(r) for r in b)); json.dump(dict(want=[r['n'] for r in b], chapter={r['n']: r['chapter'] for r in b}, words={r['chapter']: C[r['chapter']]['words'] for r in b}), open(f + '.json', 'w')); print(f'{NM}-{k + 1}', len(b), os.path.getsize(f + '.md'))
