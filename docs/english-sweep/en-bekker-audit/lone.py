"""Numbers that rest on fewer than three readings within two words of each other, for one more blind reading: python3 -I lone.py OUT READ PREFIX HERE NAME [PARTS] [--round2]
Readings are every place a reader gave (for a column start whose R3 word was left, a reader's own better word too). Packets PREFIXl<k> (round 2: PREFIXm<k>): no options, no reasons."""
import glob, json, os, random, re, sys
O, RD, PX, H, NAME = (sys.argv[1:6] + [''] * 5)[:5]; R2 = '--round2' in sys.argv; N = int(sys.argv[6]) if len(sys.argv) > 6 and sys.argv[6].isdigit() else 1; L = lambda p: json.load(open(p))
def readings(O, RD, PX):
    """{number: [(who, word)]}, John's lines left out"""
    G = {}
    for f in glob.glob(f'{O}/first-*.json'):
        for x in L(f):
            if x['tap']: continue
            G[x['n']] = v = [('a', x['a']['i']), ('b', x['b']['i'])]
            if x['n'].endswith(('a1', 'b1')): v += [(r + ' better', x[r]['objection']['i']) for r in 'ab' if x[r].get('objection')]
    for pat, who in (('[0-9]*t-c', 'third'), ('w-a', 'reread a'), ('w-b', 'reread b'), ('x-c', 'reread third'), ('l[0-9]-d', 'fourth'), ('m[0-9]-e', 'fifth')):
        for f in glob.glob(f'{RD}/answers/{PX}{pat}.json'):
            for y in L(f):
                if y['n'] in G:
                    G[y['n']].append((who, y['i']))
                    if y['n'].endswith(('a1', 'b1')) and y.get('objection'): G[y['n']].append((who + ' better', y['objection']['i']))
    return G
def support(v, i): return len({w.replace(' better', '') for w, p in v if abs(p - i) <= 2})
if __name__ == '__main__':
    R = L(f'{H}/result-{NAME}.json'); C = L(f'{O}/chapters.json'); G = readings(O, RD, PX); g = random.Random(5); pick = []
    for r in R:
        if r['how'] in ('John', 'no English', 'phrase', 'two', 'both left R3') or r['free'] or r['n'] not in G: continue
        v = G[r['n']]
        if R2:
            d = dict(v).get('fourth'); o = dict(v).get('fourth better')
            if d is None or support(v, r['i']) >= 3 or min(abs(d - r['i']), abs((o if o is not None else d) - r['i'])) <= 2: continue
        elif support(v, r['i']) >= 3: continue
        pick.append(r)
    print(NAME, len(pick), 'with fewer than three readings together'); 
    for k in range(N):
        part = pick[k * len(pick) // N:(k + 1) * len(pick) // N]; out, name = [], f"{PX}{'m' if R2 else 'l'}{k + 1}"
        for r in part:
            c = C[r['chapter']]; W = c['words']; G1 = [x[0] for x in c['greek']]; j = G1.index(r['n']); ps = [p for _, p in G[r['n']]]; lo = max(0, min(ps) - g.randint(40, 70)); hi = min(len(W), max(ps) + g.randint(45, 75)); e, p = '', c['wstart'][lo]
            for i in range(lo, hi): e += c['raw'][p:c['wstart'][i]] + (f'‹{i}›' if i % 5 == 0 else ''); p = c['wstart'][i]
            e += c['raw'][p:c['wend'][hi - 1]]; s = c['greek'][j][4]
            out.append('\n'.join([f"## {r['n']}   (chapter {r['chapter']}){'   COLUMN START' if r['first'] else ''}", ''] + [('* ' if q == j else '  ') + f'{G1[q]}  ' + ' '.join(c['greek'][q][1].split()[c['greek'][q][2]:]) for q in range(max(0, j - 3), min(len(G1), j + 4))] + ['', f'Sentence count: [{s[0]}/{s[1]}]', '', ('… ' if lo else '') + e + (' …' if hi < len(W) else ''), '']))
        open(f'{RD}/packets/{name}.md', 'w').write('\n'.join(out)); json.dump([[r['n'], r['chapter']] for r in part], open(f'{RD}/packets/{name}.json', 'w')); json.dump({r['chapter']: C[r['chapter']]['words'] for r in part}, open(f'{RD}/words/{name}.json', 'w')); print(' ', name, len(part), sum(map(len, out)))
