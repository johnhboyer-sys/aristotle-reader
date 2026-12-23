"""Rowan against the Latin. sheet B L [B L …] prints a reader's sheet; check <file> tests a reader's list; join (AQM_PRINT set)
writes ../rowan/against-latin.json, saying of each place whether the third copy has the same words."""
import collections, glob, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); J = H + '/../rowan/'; load = lambda p: json.load(open(p, encoding='utf-8')); ROWS = load(H + '/../aquinas-metaphysics.json'); R = {r['n']: r for r in ROWS}; ORD = {r['n']: i for i, r in enumerate(ROWS)}
letters = lambda s: re.sub(r'[^a-z]', '', re.sub(r'\([^()]{0,40}\d[^()]{0,40}\)?', '', re.sub(r'\[\d+\]', '', s.lower())))
even = lambda s: re.sub(r'\s+', '', re.sub('[“”"]', '"', re.sub('[‘’]', "'", s)))      # a slip may be a stop, a capital, or a figure, so there nothing is left out
ROWAN_DONE = lambda: [x['old'] for x in load(H + '/../../aquinas-meta-rowan/corrections.json')]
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
        sys.path[:0] = [H, H + '/..']; import third_copy; C = third_copy.third(); out = []; done = ROWAN_DONE()
        for f in sorted(glob.glob(J + 'latin/*.json')):
            L, e = check(f)
            if e: sys.exit(f'{f}: {e[0]}')
            for x in L:
                if f.endswith('by-hand.json'): x['by'] = 'second pass'
                # is the fault the translation's, or only this web page's? The third copy was typed out apart from it
                if x['en'] and x['kind'] != 'latin': f_ = even if x['kind'] == 'slip' else letters; x['third'] = 'the same' if x['n'] in C and f_(x['en']) and f_(x['en']) in f_(C[x['n']][1]) else 'otherwise'
                if x['kind'] == 'slip' and any(o in x['en'] or x['en'] in o for o in done): x['done'] = 'in corrections.json already'
                out.append(x)
        if not out or not any(x.get('third') == 'the same' for x in out) or not any(x.get('third') == 'otherwise' for x in out): sys.exit('nothing was joined, or the third copy was not compared')
        out.sort(key=lambda x: ORD[x['n']]); json.dump(out, open(J + 'against-latin.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(len(out), dict(collections.Counter((x['kind'], x['sure']) for x in out))); print(dict(collections.Counter((x['kind'], x.get('third')) for x in out)))
