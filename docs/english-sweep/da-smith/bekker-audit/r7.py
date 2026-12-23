"""R7 as the rule code runs it (docs/level-columns/apply/rules.py `r7`), from any place, on chapters.json.
"Mostly" is measured up to the last earlier word, and the sentence that must hold three of the line's words is the one the number then stands in."""
import re
STRONG = re.compile(r"[.;:?!—–\n]")
def r7(c, n, p):
    L = [g[0] for g in c['greek']]; o = {l: i for i, l in enumerate(L)}; me = o[n]; ws, we, raw = c['wstart'], c['wend'], c['raw']; N = len(ws)
    stop = lambda q: q == 0 or bool(STRONG.search(raw[we[q - 1]:ws[q]])); lines = lambda q: [o[l] for l in c['links'].get(str(q), ()) if l in o]; seen = []
    for q in range(p, min(N, p + 25)):
        if q > p and stop(q): break
        ix = lines(q)
        if any(i > me for i in ix): break
        if ix: seen.append((q, me in ix))
    early = [q for q, m in seen if not m]
    if not early or len(early) <= sum(m and q < early[-1] for q, m in seen): return p
    z = early[-1]; k = 0
    for q in range(z + 1, N):
        if q > z + 1 and stop(q): break
        k += me in lines(q)
    return z + 1 if k >= 3 else p
