"""After the first end check: python3 -I reread.py WORK OUT READ PARTS_X PARTS_Y
x packets (two fresh readers, d and e): every number a third reader decided. y packets (one fresh reader, d): numbers two readers agreed on under R4 or R7.
Written like the end check's packet: each line alone, no options, the excerpt cut off-centre."""
import json, os, random, sys
K, O, R = sys.argv[1:4]; NX, NY = map(int, sys.argv[4:6]); H = os.path.dirname(os.path.abspath(__file__)); rows = json.load(open(f'{H}/{K}/result-first.json')); C = json.load(open(f'{O}/chapters.json')); g = random.Random(f'{K} reread')
def block(r):
    c = C[r['chapter']]; L = [x[0] for x in c['greek']]; j = L.index(r['n']); lo = max(0, r['i'] - g.randint(60, 120)); hi = min(len(c['words']), r['i'] + g.randint(60, 120)); e, p = '', c['wstart'][lo]
    for i in range(lo, hi): e += c['raw'][p:c['wstart'][i]] + (f'‹{i}›' if i % 5 == 0 else ''); p = c['wstart'][i]
    e += c['raw'][p:c['wend'][hi - 1]]; s = c['greek'][j][3]
    return '\n'.join([f"## {r['n']}   (chapter {r['chapter']}){'   COLUMN START' if r['n'].endswith(('a1', 'b1')) else ''}{'   THE CHAPTER OPENS HERE' if j == 0 else ''}", ''] + [('* ' if q == j else '  ') + f'{L[q]}  {c["greek"][q][1]}' for q in range(max(0, j - 5), min(len(L), j + 6))] + ['', f'Sentence count: [{s[0]}/{s[1]}]', '', ('… ' if lo else '') + e + (' …' if hi < len(c['words']) else ''), ''])
if __name__ == '__main__':
    X = [r for r in rows if r['how'] in ('third', 'unsettled')]; Y = [r for r in rows if r['how'] == 'two' and r['rule'] in ('R4', 'R7')]
    for t, S, N in (('x', X, NX), ('y', Y, NY)):
        for k in range(N):
            b = S[k * len(S) // N:(k + 1) * len(S) // N]; open(f'{R}/packets/{t}{k + 1}.md', 'w').write('\n'.join(map(block, b))); json.dump([r['n'] for r in b], open(f'{R}/packets/{t}{k + 1}.json', 'w')); print(K, f'{t}{k + 1}', len(b))
