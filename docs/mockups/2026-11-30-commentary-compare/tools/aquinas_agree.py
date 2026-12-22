"""How often two placements of the same lectures agree. Usage: AQ_SITE=… python3 -I aquinas_agree.py <folder A> <folder B> [-v]
Compares every lecture both folders hold: Smith's words line by line, the Greek and the Smith of each start, the paragraphs' lines.
Exact: the same words. Within one line: B's words fall in the line before, the same, or the line after in A. Worse: further off."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aquinas_lecture as A
a, z = sys.argv[1:3]; v = '-v' in sys.argv; T = {}
names = sorted(f for f in os.listdir(a) if re.match(r'\d-\d\d\.json$', f) and os.path.exists(f'{z}/{f}'))
if not names: sys.exit('no lecture in both')
def tally(kind, d, what):
    t = T.setdefault(kind, [0, 0, 0]); t[0 if d == 0 else 1 if d <= 1 else 2] += 1
    if v and d or d > 1: print(f'  {kind}, {"within one" if d <= 1 else f"{d} lines off"}: {what}')
for f in names:
    x, y = A.load(f'{a}/{f}'), A.load(f'{z}/{f}'); b, l = x['book'], x['lecture']; ox, oy = A.smith_offsets(b, l, x), A.smith_offsets(b, l, y); S = A.SMITH[b]
    ks = list(ox); lo = lambda o: max((i for i, k in enumerate(ks) if ox[k] <= o), default=0)
    w = lambda o: f'«{S[max(0, o - 45):o]}|{S[o:o + 45]}»'
    for i, k in enumerate(ks):
        d = 0 if ox[k] == oy[k] else max(1, abs(lo(oy[k]) - i) if oy[k] >= ox[k] else i - lo(oy[k]) ); tally('Smith by line', d, f'{k} {w(ox[k])} / {w(oy[k])}')
    px = {i: s for s in x['starts'] for i in s['ids']}; done = set()
    for s in y['starts']:
        for i in s['ids']:
            r = px[i]; key = (r['line'], r['gr'], s['line'], s['gr'])
            if key in done: continue
            done.add(key); p, q = A.at_words(r['line'], r['gr']), A.at_words(s['line'], s['gr'])
            tally('start in the Greek', 0 if p == q else max(1, abs(p[0] - q[0])), f"{i}: {r['line']} «{r['gr']}» / {s['line']} «{s['gr']}»")
            g, h = A.smith_start(b, l, r, ox), A.smith_start(b, l, s, oy); tally('start in Smith', 0 if g == h else max(1, abs(lo(g) - lo(h))), f"{i}: {w(g)} / {w(h)}")
    for p, q in zip(x['paras'], y['paras']):
        if p.get('sets_out') or q.get('sets_out') or not p.get('from') or not q.get('from'): continue
        d = max(abs(A.IDX[p[e]] - A.IDX[q[e]]) for e in ('from', 'to')); tally('lines of a paragraph', d, f"n. {p['n']}: {p['from']}–{p['to']} / {q['from']}–{q['to']}")
print(f'{len(names)} lectures: ' + ', '.join(n[:-5] for n in names))
for k, (e, o, m) in T.items(): n = e + o + m; print(f'{k}: {n} compared; exact {e} ({100 * e / n:.0f}%), within one line {o} ({100 * o / n:.0f}%), worse {m} ({100 * m / n:.0f}%)')
