"""Numbers of the shape the end check found weak: R7's count is close or against the place, or R6's step back is in question, going by the word links.
python3 -I weak.py AUDIT READ [KEY ...]           prints how many        python3 -I weak.py AUDIT READ --packets SIZE KEY ...    writes them as packets w1x<m> for readers g (Opus) and h (Sonnet)
With --missed only what the end checks put elsewhere (packets m1x<m>, readers i and j).
John's own, and those with four readings or more, are left out. A block shows the place and the other place the shape suggests, unnamed."""
import glob, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from packets import english; from state import load, WORKS, tally
STRONG = re.compile(r"[.;:?!—–\n]"); PUNCT = re.compile(r"[.;:,?!—–\n(\"“‘]")
def shapes(bk, n, p):
    """(what, other place) for the place p of line n, from the links"""
    L = [g[0] for g in bk['greek']]; o = {l: i for i, l in enumerate(L)}; me = o[n]; names = list(bk['base']); c = next(c for c in reversed(names) if bk['base'][c] <= p); s0 = bk['base'][c]; N = len(bk['wst'][c]); raw = bk['raw'][c]
    gap = lambda q: raw[bk['wen'][c][q - s0 - 1]:bk['wst'][c][q - s0]] if q > s0 else '\n'; ln = lambda q: [o[l] for l in bk['links'].get(str(q), []) if l in o]
    own = early = 0; last = None; at = None
    for q in range(p, min(s0 + N, p + 30)):
        if q > p and STRONG.search(gap(q)): break
        x = ln(q)
        if any(i > me for i in x): break
        if me in x: own += 1
        elif x: early += 1; at = (q + 1, own, early)
    out = []
    if at and at[2] >= at[1] - 1 and at[2] >= 2:
        after = 0
        for q in range(at[0], s0 + N):
            if q > at[0] and STRONG.search(gap(q)): break
            after += me in ln(q)
        if after >= 2: out.append(('R7', at[0]))
    s = p
    while s > s0 and not PUNCT.search(gap(s)) and p - s < 15: s -= 1
    if p - s > 2 and any(me in ln(q) for q in range(s, p)): out.append(('R6', s))
    return out
if __name__ == '__main__':
    AU, RD = sys.argv[1:3]; pk = '--packets' in sys.argv; only = '--missed' in sys.argv; run = 'm' if only else 'w'; args = [x for x in sys.argv[3:] if x not in ('--packets', '--missed')]; size = int(args.pop(0)) if pk else 0; tot = 0
    for k in args or WORKS:
        f = f'{H}/{k}/result.json'
        if not os.path.exists(f): continue
        T, BK, V, J = load(k, AU, RD); T_ = {t['bekker']: t for t in T}; todo = []
        miss = {}                                                 # what the end checks put elsewhere
        for a in glob.glob(f'{RD}/{k}/answers/s*-s.json'):
            s_ = os.path.basename(a)[:-7]; q0 = json.load(open(f'{AU}/{k}/starts-{s_}.json'))[s_]; by = {r['n']: r for r in json.load(open(f))}
            for y in json.load(open(a)):
                r = by[y['n']]; i = y['i'] + q0[y['n']][1]
                if abs(i - BK[str(r['book'])]['base'][r['chapter'].split('.')[1]] - r['i']) > 2: miss[r['book'], r['n']] = i
        for r in json.load(open(f)):
            if r['how'] in ('John', 'open') or (only and 'i' in r['readers']) or ('g' in r['readers'] and not only) or (len(r['readers']) >= 4 and (r['book'], r['n']) not in miss): continue
            bk = BK[str(r['book'])]; p = bk['base'][r['chapter'].split('.')[1]] + r['i']
            x = [] if only else shapes(bk, r['n'], p)
            if (r['book'], r['n']) in miss: x = x + [('missed', miss[r['book'], r['n']])]
            if x: todo.append((r, p, x))
        import collections; print(k, len(todo), dict(collections.Counter(a for _, _, x in todo for a, _ in x))); tot += len(todo)
        if not pk or not todo: continue
        O, R = f'{AU}/{k}', f'{RD}/{k}'; no = 1 + len(glob.glob(f'{O}/starts-{run}*.json')); parts = max(1, round(len(todo) / size)); words = json.load(open(f'{R}/words.json')); where = json.load(open(f'{O}/where.json')); st = {}
        for g in range(parts):
            mine = todo[g * len(todo) // parts:(g + 1) * len(todo) // parts]; q_ = f'{run}{no}x{g + 1}'; out = []; words[q_] = {}; st[q_] = {}
            for r, p, x in mine:
                n, b = r['n'], str(r['book']); bk = BK[b]; opt = {p} | {i for _, i in x}
                for v in V[r['book'], n]:
                    if abs(v['i'] - p) < 40: opt.add(v['i'])
                ks = sorted(opt); lo, hi = max(0, ks[0] - 60), min(len(bk['words']), ks[-1] + 60); L = bk['greek']; j = next(i for i, l in enumerate(L) if l[0] == n); words[q_][n] = bk['words'][lo:hi]; st[q_][n] = [b, lo]; mark = {i: 'ABCDEFGH'[i_] for i_, i in enumerate(ks)}
                src = next(q for q, (b_, _) in where.items() if b_ == b and n in json.load(open(f'{R}/packets/{q}.json')))
                out += [f"## {n}   (chapter {r['greek_chapter']}; whole packet: packets/{src}.md)", ''] + [('* ' if i == j else '  ') + f'{L[i][0]}  {L[i][1]}' + (f'   === chapter {L[i][3]} opens ===' if i and L[i][3] != L[i - 1][3] else '') for i in range(max(0, j - 4), min(len(L), j + 5))]
                out += ['', f'Sentence count: [s {L[j][2][0]}/{L[j][2][1]}]', '', english(bk, lo, hi, mark).strip(), '', 'Options:'] + [f"- [{mark[i]}] {i - lo} “{' '.join(bk['words'][i:i + 5])}”" for i in ks] + ['']
            open(f'{R}/packets/{q_}.md', 'w').write('\n'.join(out)); json.dump([r['n'] for r, _, _ in mine], open(f'{R}/packets/{q_}.json', 'w')); print('  ', q_, len(mine), os.path.getsize(f'{R}/packets/{q_}.md'))
        json.dump(words, open(f'{R}/words.json', 'w')); json.dump(st, open(f'{O}/starts-{run}{no}.json', 'w'))
    print(tot)
