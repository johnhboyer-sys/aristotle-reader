"""How often two placements of the same lectures agree. python3 -I agree.py <folder A> <folder B> [-v]
The De anima's measure (aquinas_agree.py): Ross line by line; the Greek and the Ross of each start, part by part; the lines of each paragraph.
Exact: the same words, or the same lines. Within one: a line off at most. Worse: further. Stops if it compared nothing."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import place as P
def compare(a, z, say=lambda *x: None, verbose=False):
    T = {}; names = sorted(f for f in os.listdir(a) if re.match(r'\d+-\d\d\.json$', f) and os.path.exists(f'{z}/{f}')); names.sort(key=lambda f: tuple(map(int, f[:-5].split('-'))))
    def tally(kind, d, what):
        t = T.setdefault(kind, [0, 0, 0]); t[0 if d == 0 else 1 if d <= 1 else 2] += 1
        if verbose and d or d > 1: say(f'  {kind}, {"within one" if d <= 1 else f"{d} lines off"}: {what}')
    for f in names:
        x, y = P.load(f'{a}/{f}'), P.load(f'{z}/{f}'); b, l = x['book'], x['lecture']; ox, oy = P.ross_offsets(b, l, x), P.ross_offsets(b, l, y); S = P.ROSS[b]; h = f'{b}.{l} '
        ks = list(ox); lo = lambda o: max((i for i, k in enumerate(ks) if ox[k] <= o), default=0); w = lambda o: f'«{S[max(0, o - 45):o]}|{S[o:o + 45]}»'
        for i, k in enumerate(ks):
            d = 0 if ox[k] == oy[k] else max(1, abs(lo(oy[k]) - i) if oy[k] >= ox[k] else i - lo(oy[k])); tally('Ross by line', d, f'{h}{k} {w(ox[k])} / {w(oy[k])}')
        px = {i: s for s in x['starts'] for i in s['ids']}
        for s in y['starts']:
            for i in s['ids']:
                r = px[i]; p, q = P.at_words(r['line'], r['gr']), P.at_words(s['line'], s['gr'])
                tally('start of a part in the Greek', 0 if p == q else max(1, abs(p[0] - q[0])), f"{h}{i}: {r['line']} «{r['gr']}» / {s['line']} «{s['gr']}»")
                g, e = P.ross_start(b, l, r, ox), P.ross_start(b, l, s, oy); tally('start of a part in Ross', 0 if g == e else max(1, abs(lo(g) - lo(e))), f'{h}{i}: {w(g)} / {w(e)}')
        for p, q in zip(x['paras'], y['paras']):
            if bool(p.get('from')) != bool(q.get('from')): tally('lines of a paragraph', 99, f"{h}n. {p['n']}: {p.get('from')}–{p.get('to')} / {q.get('from')}–{q.get('to')}"); continue
            if not p.get('from'): tally('lines of a paragraph', 0, ''); continue
            kind = 'lines of a paragraph that sets out a division' if p.get('sets_out') or q.get('sets_out') else 'lines of a paragraph'
            d = max(abs(P.IDX[p[e]] - P.IDX[q[e]]) for e in ('from', 'to')); tally(kind, d, f"{h}n. {p['n']}: {p['from']}–{p['to']} / {q['from']}–{q['to']}")
    return names, T
if __name__ == '__main__':
    names, T = compare(sys.argv[1], sys.argv[2], print, '-v' in sys.argv)
    if not names or not T: sys.exit('nothing compared')
    print(f'{len(names)} lectures: ' + ', '.join(n[:-5] for n in names))
    for k, (e, o, m) in T.items(): n = e + o + m; print(f'{k}: {n} compared; exact {e} ({100 * e / n:.0f}%), within one line {o} ({100 * o / n:.0f}%), worse {m} ({100 * m / n:.0f}%)')
