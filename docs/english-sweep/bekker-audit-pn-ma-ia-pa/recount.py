"""The close calls of R7, for a reading with the count spelled out (R7-COUNT.md): python3 -I recount.py OUT READ NAME WORKS SIZE [BOOKS]
A number is taken where the R1/R6 place is followed, before the sentence ends or a later line's English begins, by English of an earlier line, and by the word
links the two sides are within two words of each other and a move would be over two words, or R7 run on the links ends over two words from the settled place. Options carry no reasons and no source."""
import json, os, re, sys
O, D, NM, WK, N = sys.argv[1:6]; H = os.path.dirname(os.path.abspath(__file__)); BK = sys.argv[6].split(',') if len(sys.argv) > 6 else None
import glob; DONE = {x['n'] for f in glob.glob(f'{D}/c/r7-*.json') for x in json.load(open(f))} | {n for f in glob.glob(f'{D}/packets/r7-*.json') if not f.rsplit('/', 1)[1].startswith(NM) for n in json.load(open(f))['want']}
R = json.load(open(f'{H}/result.json')); T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}; C = json.load(open(f'{O}/chapters.json')); STRONG = re.compile(r"[.;:?!—–\n]"); AL = 'ABCDEFGHIJ'; blocks = []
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
    if r['n'] in DONE: continue
    if r['work'] not in WK.split(',') or BK and r['chapter'].split('.')[1] not in BK or r['how'] in ('chapter opening', 'later', 'chapter edge') or r['top'] or r['rule'] not in ('R1', 'R2', 'R6', 'R7'): continue
    n = r['n']; c = C[r['chapter']]; W = c['words']; b = T[n].get('before_r7'); starts = {r['i']} | ({b[0]} if b and b[1] in ('R1', 'R6') else set()) | set(r['readers']); hit = False; opt = {r['i']} | set(r['readers']) | ({r['third']} if r['third'] is not None else set()) | ({r['script']} if r['script'] is not None else set()) | ({b[0]} if b else set())
    for p in starts:
        e, o, q, go = run(c, n, p)      # go: the place if the number moved
        if e and (abs(e - o) <= 2 and go - p > 2 or abs(q - r['i']) > 2): hit = True; opt |= {p, q, go}
    if not hit: continue
    ks = sorted(opt); L = [g[0] for g in c['greek']]; j = L.index(n); lo, hi = max(0, ks[0] - 45), min(len(W), ks[-1] + 45); e, p = '', c['wstart'][lo]
    for i in range(lo, hi): e += c['raw'][p:c['wstart'][i]] + (f'[{AL[ks.index(i)]}] ' if i in opt else '') + (f'‹{i}›' if i % 5 == 0 else ''); p = c['wstart'][i]
    e += c['raw'][p:c['wend'][hi - 1]]; run_ = []
    for i in range(max(0, ks[0] - 8), min(len(W), ks[-1] + 26)):
        v = '+'.join(c['links'].get(str(i), []))
        if v and run_ and run_[-1][2] == v: run_[-1][1] = i
        elif v: run_.append([i, i, v])
    s = c['greek'][j][3]
    blocks.append((n, '\n'.join([f'## {n}   ({r["chapter"]})', ''] + [('* ' if q == j else '  ') + f'{L[q]}  {c["greek"][q][1]}' for q in range(max(0, j - 3), min(len(L), j + 3))] + ['', f'Sentence count: [s {s[0]}/{s[1]}]', '', e, '', 'Word links: ' + ', '.join(f"{a}{'-' + str(z) if z > a else ''}: {v}" for a, z, v in run_), '', 'Options: ' + '; '.join(f'[{AL[k]}] {i} “{" ".join(W[i:i + 4])}”' for k, i in enumerate(ks)), ''])))
P = max(1, round(len(blocks) / int(N)))
for g in range(P):
    b = blocks[g * len(blocks) // P:(g + 1) * len(blocks) // P]; f = f'{D}/packets/{NM}-{g + 1}'; ns = [n for n, _ in b]; ch = {r['n']: r['chapter'] for r in R}; open(f + '.md', 'w').write('\n'.join(x for _, x in b))
    json.dump(dict(want=ns, fields=['settled', 'better'], chapter={n: ch[n] for n in ns}, words={ch[n]: C[ch[n]]['words'] for n in ns}), open(f + '.json', 'w')); print(f'{NM}-{g + 1}', len(b), sum(len(x) for _, x in b))
