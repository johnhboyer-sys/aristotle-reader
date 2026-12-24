"""Numbers whose R7 count is close: python3 -I close.py OUT HERE. By the word links, or by the counts the readers gave in `why` (own k, earlier m): earlier and own differ by at most two,
at the R1, R2 or R6 place, wherever the number stands now. Prints them, comma-separated."""
import json, os, re, sys
O, H = sys.argv[1:3]; W = os.path.basename(O); C = json.load(open(f'{O}/chapters.json')); T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}; F = {x['n']: x for x in json.load(open(f'{O}/first.json'))}; R = json.load(open(f'{H}/{W}/result.json')); S = re.compile(r"[.;:?!—–\n]"); out = []
def count(c, n, p):
    L = {g[0]: i for i, g in enumerate(c['greek'])}; me = L[n]; seen = []; ws, we, raw = c['wstart'], c['wend'], c['raw']
    for q in range(p, min(len(ws), p + 25)):
        if q > p and S.search(raw[we[q - 1]:ws[q]]): break
        ix = [L[l] for l in c['links'].get(str(q), ()) if l in L]
        if any(i > me for i in ix): break
        if ix: seen.append((q, me in ix))
    e = [q for q, m in seen if not m]
    return (len(e), sum(m and q < e[-1] for q, m in seen)) if e else None
for r in R:
    if r['rule'] not in ('R1', 'R2', 'R6', 'R7') or r['card']: continue
    c = C[r['chapter']]; x = F[r['n']]; ln = T[r['n']]['line']; ps = {r['i'], *r['readers'], T[r['n']]['links']} - {None}
    k = [v for v in (count(c, ln, p) for p in ps) if v]; said = [(int(b), int(a)) for w in (r['why'], x['a']['why'], x['b']['why']) for a, b in re.findall(r'own (\d+)[^;]*?earlier (\d+)', w or '')]
    if any(e >= 2 and abs(e - o) <= 2 for e, o in said) or any(e >= 2 and abs(e - o) <= 1 for e, o in k): out.append(r['n'])
print(','.join(out)); print(W, len(out), 'of', len(R), file=sys.stderr)
