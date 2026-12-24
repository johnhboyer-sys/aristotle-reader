"""The end check: 60 settled numbers a translation, drawn at random and read blind again by the second model.
python3 -I sample.py draw AUDIT READ RUN KEY [N]     READ/KEY/packets/s<RUN>x1.md: no options, no places; the window is off centre by chance, so it gives nothing away
python3 -I sample.py score AUDIT READ RUN KEY        against KEY/result.json; a miss is over two words"""
import glob, json, os, random, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from packets import english
do, AU, RD, RUN, K = sys.argv[1:6]; O, R = f'{AU}/{K}', f'{RD}/{K}'; p = f's{RUN}x1'; BK = json.load(open(f'{O}/book.json')); rows = json.load(open(f'{H}/{K}/result.json')); G = json.load(open(f'{O}/ticks.json'))
abs_ = lambda r, i: BK[str(r['book'])]['base'][r['chapter'].split('.')[1]] + i
if do == 'draw':
    seen = {n for f in glob.glob(f'{O}/starts-s*.json') for q in json.load(open(f)).values() for n in q}; pool = [r for r in rows if r['how'] not in ('John', 'open') and r['n'] not in seen]; rnd = random.Random(f'{K}{RUN}'); N = int(sys.argv[6]) if len(sys.argv) > 6 else 60
    pick = {r['n'] for r in rnd.sample(pool, min(N, len(pool)))}; out, ws, st = [], {}, {}
    for r in rows:
        if r['n'] not in pick: continue
        b = str(r['book']); bk = BK[b]; i = abs_(r, r['i']); lo, hi = max(0, i - rnd.randint(55, 130)), min(len(bk['words']), i + rnd.randint(60, 130)); L = bk['greek']; j = next(q for q, l in enumerate(L) if l[0] == r['n'])
        src = next(os.path.basename(f)[:-5] for f in glob.glob(f'{R}/packets/{b}p*.json') if r['n'] in json.load(open(f))); ws[r['n']] = bk['words'][lo:hi]; st[r['n']] = [b, lo]
        out += [f"## {r['n']}   (chapter {r['greek_chapter']}; whole packet, if this is too short: packets/{src}.md)", ''] + [('* ' if q == j else '  ') + f'{L[q][0]}  {L[q][1]}' + (f"  [s {L[j][2][0]}/{L[j][2][1]}]" if q == j else '') + (f'   === chapter {L[q][3]} opens ===' if q and L[q][3] != L[q - 1][3] else '') for q in range(max(0, j - 5), min(len(L), j + 6))] + ['', english(bk, lo, hi).strip(), '']
    open(f'{R}/packets/{p}.md', 'w').write('\n'.join(out)); json.dump(list(ws), open(f'{R}/packets/{p}.json', 'w')); w = json.load(open(f'{R}/words.json')); w[p] = ws; json.dump(w, open(f'{R}/words.json', 'w')); json.dump({p: st}, open(f'{O}/starts-{p}.json', 'w')); print(K, p, len(ws), os.path.getsize(f'{R}/packets/{p}.md'))
else:
    st = json.load(open(f'{O}/starts-{p}.json'))[p]; A = json.load(open(glob.glob(f'{R}/answers/{p}-*.json')[0])); by = {r['n']: r for r in rows}; miss = []
    for x in A:
        r = by[x['n']]; W = BK[str(r['book'])]['words']; mine = abs_(r, r['i']); his = x['i'] + st[x['n']][1]
        if abs(mine - his) > 2: miss.append((x['n'], r['how'], r['rule'], ' '.join(W[mine:mine + 5]), '|', x['rule'], ' '.join(W[his:his + 5]), his - mine, x['why'][:230], 'readers', {a: abs_(r, v) - mine for a, v in r['readers'].items()}))
    print(K, 'run', RUN, ':', len(A), 'read,', len(miss), f'over two words off ({len(miss) / len(A):.1%})'); [print('  ', *m) for m in miss]
