"""Every reading of a translation, its words counted in the book, and what each number still needs.   python3 -I state.py AUDIT READ [KEY ...]   prints the counts.
Readers a (Opus) and b (Sonnet) are blind and apart. c (Opus) and d (Sonnet) see the places so far, unnamed; so do e (Opus) and f (Sonnet), who make R7's count in writing where R7 is in question.
A number goes to c when a and b differ by over two words, or either found the English too free or objected to the rules' word, or the script is over two words from both.
It is settled by a lead of two readings (or a, b and c together, or all of them); 2 to 1 goes to d, 2 to 2 to e and f; after that a lead of under two is open, for John. His own taps stand."""
import collections, glob, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from works import W as WORKS
def load(k, AU, RD):
    O, R = f'{AU}/{k}', f'{RD}/{k}'; T = json.load(open(f'{O}/ticks.json')); BK = json.load(open(f'{O}/book.json')); where = json.load(open(f'{O}/where.json')); V = collections.defaultdict(list); S = collections.defaultdict(list)
    J = {(x['book'], x['n']): x for x in json.load(open(f'{H}/johns-taps.json')) if x['key'] == k}; starts = {}
    for f in glob.glob(f'{O}/starts-*.json'): starts.update(json.load(open(f)))
    for f in sorted(glob.glob(f'{R}/answers/*.json'), key=lambda f: f.rsplit('-', 1)[1]):
        p, r = os.path.basename(f)[:-5].rsplit('-', 1)
        U = S if p[0] == 's' else V                              # the end check is scored by sample.py; it votes only on a number it missed, once i and j have read that too
        for x in json.load(open(f)):
            b, lo = where[p] if p in where else (None, None)
            if b is None: b, lo = starts[p][x['n']]
            y = dict(x, i=x['i'] + lo, reader=r); q = x.get('objection') or x.get('better'); y['other'] = dict(q, i=q['i'] + lo) if q else None; U[int(b), x['n']].append(y)
    for q, vs in S.items():
        if {'i', 'j'} <= {v['reader'] for v in V[q]}: V[q] += vs[:1]
    return T, BK, V, J
def tally(vs):
    """(best reading, its votes, the strongest rival, its votes)"""
    near = lambda v, P: [q for q in P if abs(q['i'] - v['i']) <= 2]; same = lambda v, P: sum(q['i'] == v['i'] for q in P)
    best = max(vs, key=lambda v: (len(near(v, vs)), same(v, vs), v['reader'] == 'a')); rest = [q for q in vs if abs(q['i'] - best['i']) > 2]
    riv = max(rest, key=lambda v: (len(near(v, rest)), same(v, rest))) if rest else None
    return best, len(near(best, vs)), riv, len(near(riv, rest)) if riv else 0
def status(t, vs, john=None):
    """what the number needs: 'ab', 'c', 'd', 'ef', or 'done' / 'open'"""
    r = {v['reader']: v for v in vs}
    if not ('a' in r and 'b' in r): return 'ab', []
    if john: return 'done', []
    a, b = r['a'], r['b']; why = []
    if abs(a['i'] - b['i']) > 2: why.append('differ')
    if a['free'] or b['free']: why.append('free')
    if any(q['other'] and abs(q['other']['i'] - q['i']) > 2 for q in (a, b)): why.append('objection')
    if t['rules'] is not None and min(abs(t['rules'] - q['i']) for q in (a, b)) > 2: why.append('script elsewhere')
    if 'i' in r and 'j' in r:                                     # missed by an end check and read twice more: a lead of two, or open
        m, m2 = tally(vs)[1::2]; return ('done' if m - m2 >= 2 else 'open'), why + ['missed']
    if 'g' in r and 'h' in r:                                     # reread as a class after the end check: a lead of two readings, else e and f, else open
        m, m2 = tally(vs)[1::2]; why.append('reread')
        return ('done' if m - m2 >= 2 else 'open' if 'e' in r and 'f' in r else 'ef'), why
    if not why: return 'done', why
    if 'c' not in r: return 'c', why
    _, m, _, m2 = tally(vs)
    if m - m2 >= 2: return 'done', why
    if 'd' not in r: return 'd', why
    if not ('e' in r and 'f' in r): return 'ef', why
    return 'open', why
if __name__ == '__main__':
    AU, RD = sys.argv[1:3]; tot = collections.Counter()
    for k in sys.argv[3:] or WORKS:
        T, BK, V, J = load(k, AU, RD); S = [(t, V[t['book'], t['bekker']], J.get((t['book'], t['bekker']))) for t in T]; c = collections.Counter(status(t, v, j)[0] for t, v, j in S); tot += c
        AB = [(t, {q['reader']: q for q in v}, j) for t, v, j in S if {'a', 'b'} <= {q['reader'] for q in v}]
        if not AB: print(k, len(T), dict(c)); continue
        g = [abs(r['a']['i'] - r['b']['i']) for _, r, _ in AB]; w = collections.Counter(x for t, r, j in AB for x in status(t, list(r.values()), j)[1]); js = [(r, j) for _, r, j in AB if j]; off = lambda x, r: sum(min(abs(r[x]['i'] - q) for q in j['js']) <= 2 for r, j in js)
        now = [(min(abs(t['now'] - r['a']['i']), abs(t['now'] - r['b']['i']))) for t, r, _ in AB if t['now'] is not None and abs(r['a']['i'] - r['b']['i']) <= 2]
        print(f"{k} {len(T)}: {dict(c)}; a and b same {sum(x == 0 for x in g)}, within 2 {sum(x <= 2 for x in g)} of {len(g)}; why {dict(w)}; John's {len(js)}: a {off('a', '') if 0 else sum(min(abs(r['a']['i'] - q) for q in j['js']) <= 2 for r, j in js)}, b {sum(min(abs(r['b']['i'] - q) for q in j['js']) <= 2 for r, j in js)}; where they agree the site is within 2 on {sum(x <= 2 for x in now)} of {len(now)}; other text {sum(bool(r[x].get('text')) for _, r, _ in AB for x in 'ab')}")
    print(dict(tot))
