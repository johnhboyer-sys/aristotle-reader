"""Rowan against the Latin. sheet B L [B L …] prints a reader's sheet; check <file> tests a reader's list; join writes ../rowan/against-latin.json."""
import collections, glob, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); J = H + '/../rowan/'; load = lambda p: json.load(open(p, encoding='utf-8')); ROWS = load(H + '/../aquinas-metaphysics.json'); R = {r['n']: r for r in ROWS}; ORD = {r['n']: i for i, r in enumerate(ROWS)}
KIND = ('sense', 'missing', 'added', 'repeated', 'slip', 'latin')
def check(p):
    e = []; L = load(p); last = -1
    for i, x in enumerate(L):
        w = f"{i + 1} (n. {x.get('n')})"; r = R.get(str(x.get('n')))
        if not r: e.append(f'{w}: no such paragraph'); continue
        if ORD[r['n']] < last: e.append(f'{w}: out of order')
        last = ORD[r['n']]
        if x.get('kind') not in KIND: e.append(f'{w}: kind')
        if x.get('sure') not in ('certain', 'likely', 'possible'): e.append(f'{w}: sure')
        if not x.get('note'): e.append(f'{w}: no note')
        if x.get('la') and x['la'] not in r['la']: e.append(f"{w}: «{x['la'][:60]}» is not in the Latin")
        if x.get('en') and x['en'] not in r['en']: e.append(f"{w}: «{x['en'][:60]}» is not in the English")
        if not x.get('la') and not x.get('en'): e.append(f'{w}: neither Latin nor English')
    return L, e
if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'sheet':
        ks = list(zip(map(int, sys.argv[2::2]), map(int, sys.argv[3::2])))
        for r in ROWS:
            if (r['book'], r['lectio']) in ks: print(f"### n. {r['n']}\nLATIN: {r['la']}\nROWAN: {r['en']}\n")
    elif c == 'check':
        L, e = check(sys.argv[2]); print('\n'.join(e) if e else f'OK: {len(L)} places ' + str(dict(collections.Counter(x['kind'] for x in L)))); sys.exit(bool(e))
    elif c == 'join':
        out = []
        for f in glob.glob(J + 'latin/*.json'):
            L, e = check(f); out += L
            if e: sys.exit(f'{f}: {e[0]}')
        if not out: sys.exit('nothing to join')
        out.sort(key=lambda x: ORD[x['n']]); json.dump(out, open(J + 'against-latin.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(len(out), collections.Counter((x['kind'], x['sure']) for x in out))
