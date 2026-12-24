"""Further blind readings: python3 -I lone.py WORK OUT READ [--second]      (after settle.py)
d packets: every number that rests on one deciding reader. e packets (--second): those where that reading is over two words from the decider's. f packets (--against): those where any reader still stands against the word. No options, no places; the excerpt is cut off-centre."""
import json, os, random, sys
K, O, R = sys.argv[1:4]; two = '--second' in sys.argv; six = '--against' in sys.argv; L = 'f' if six else 'e' if two else 'd'; H = os.path.dirname(os.path.abspath(__file__)); rows = {r['n']: r for r in json.load(open(f'{H}/{K}/result.json'))}; C = json.load(open(f'{O}/chapters.json')); g = random.Random(f'{K} {L}')
def block(r):
    c = C[r['chapter']]; L = [x[0] for x in c['greek']]; j = L.index(r['n']); lo = max(0, r['i'] - g.randint(60, 120)); hi = min(len(c['words']), r['i'] + g.randint(60, 120)); e, p = '', c['wstart'][lo]
    for i in range(lo, hi): e += c['raw'][p:c['wstart'][i]] + (f'‹{i}›' if i % 5 == 0 else ''); p = c['wstart'][i]
    e += c['raw'][p:c['wend'][hi - 1]]; s = c['greek'][j][3]
    return '\n'.join([f"## {r['n']}   (chapter {r['chapter']}){'   COLUMN START' if r['n'].endswith(('a1', 'b1')) else ''}{'   THE CHAPTER OPENS HERE' if j == 0 else ''}", ''] + [('* ' if q == j else '  ') + f'{L[q]}  {c["greek"][q][1]}' for q in range(max(0, j - 5), min(len(L), j + 6))] + ['', f'Sentence count: [{s[0]}/{s[1]}]', '', ('… ' if lo else '') + e + (' …' if hi < len(c['words']) else ''), ''])
if __name__ == '__main__':
    X = [rows[n] for n in json.load(open(f"{R}/{'against' if six else 'wait' if two else 'lone'}.json"))]; N = max(1, round(len(X) / 45))
    for k in range(N):
        b = X[k * len(X) // N:(k + 1) * len(X) // N]; open(f'{R}/packets/{L}{k + 1}.md', 'w').write('\n'.join(map(block, b))); json.dump([r['n'] for r in b], open(f'{R}/packets/{L}{k + 1}.json', 'w')); print(K, f'{L}{k + 1}', len(b))
