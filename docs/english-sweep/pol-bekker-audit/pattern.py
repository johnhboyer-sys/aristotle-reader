"""Which settled numbers fit the pattern the end check found, and so get two fresh readings: python3 -I pattern.py OUT AUD RESULT.json     writes AUD/again.json
 1. R7 from the settled R1/R2/R6 place, by the word links, goes over two words away; or the script says R7 and the place is elsewhere.
 2. The line closes a Greek clause (. · ; : or ,) within its first six words, stands at R1/R2/R6, and three or more words that are not the line's own stand between the
    English of that closing piece and the English of what follows: where R7 is easily passed over.
 3. R4 against R1: one of the readers or the script says R4, another R1, R2, R6 or R7, and their words are over two apart."""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from r7 import r7
O, A, RF = sys.argv[1:4]; R = json.load(open(RF)); C = json.load(open(f'{O}/chapters.json')); F = {}
for f in glob.glob(f'{A}/first-?.json'): F.update({x['n']: x for x in json.load(open(f))})
Y = {}
for f in glob.glob(f'{A}/answers/t*-c.json'): Y.update({x['n']: x for x in json.load(open(f))})
out = {}
for r in R:
    n = r['n']; c = C[r['chapter']]; why = []
    if r['how'].startswith(('two, across', 'order', 'no English')) or r['rule'].startswith('R3') or 'chapter opening' in r['how']: continue
    L = [g[0] for g in c['greek']]
    if n not in L: continue
    G = c['greek'][L.index(n)]; tok = dict(map(lambda x: (x[0], x[1]), c['tok']))
    if r['rule'] in ('R1', 'R2', 'R6'):
        q = r7(c, n, r['i'])
        if abs(q - r['i']) > 2 or r['script_rule'] == 'R7' and abs(r['script'] - r['i']) > 2: why.append('R7 by the links')
        text = G[1]; at = 0; k = None
        for z, w in enumerate(G[4][:6]):
            at = text.find(w, at) + len(w)
            if re.match(r"[\s)\]\"'”’»]*[.·\u0387;\u037e:,]", text[at:]) and z + 1 < len(G[4]): k = z + 1; break
        if k:
            ids = [f'{n}.{x}' for x in range(G[2], G[2] + len(G[4]))]; a = [w for g in ids[:k] for w in tok.get(g, []) if w >= r['i'] - 3]; b = [w for g in ids[k:] for w in tok.get(g, []) if w > r['i']]
            if b:
                lo = max([w for w in a if w < min(b)], default=r['i']); mid = [w for w in range(lo + 1, min(b)) if n not in c['links'].get(str(w), [])]
                if len(mid) >= 3: why.append('closing words, then a gap')
    rules = [(F[n]['a']['rule'], F[n]['a']['i']), (F[n]['b']['rule'], F[n]['b']['i']), (r['script_rule'], r['script'])] + ([(Y[n]['rule'], Y[n]['i'])] if n in Y else [])
    if r['rule'] != 'R5' and any(x == 'R4' for x, _ in rules) and any(x in ('R1', 'R2', 'R6', 'R7') and y is not None and any(p == 'R4' and q is not None and abs(q - y) > 2 for p, q in rules) for x, y in rules): why.append('R4 or R1')
    if r['rule'] == 'R4' and not why: why.append('R4')
    if why: out[n] = why
json.dump(out, open(f'{A}/again.json', 'w'), ensure_ascii=False, indent=0); import collections
print(len(out), collections.Counter(w for v in out.values() for w in v)); print([(n, n in out) for n in ('1285b35', '1315b35', '1316b15', '1327b10')])
