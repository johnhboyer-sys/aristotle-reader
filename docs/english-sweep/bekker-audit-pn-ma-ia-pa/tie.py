"""The last reader's packet: python3 -I tie.py OUT READ NAME [NUMBER ...]
Every number where the R7 recount and the settled place are over two words apart, and any named. All the reasons given so far are shown, without who gave them."""
import glob, json, os, sys
O, D, NM = sys.argv[1:4]; H = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(f'{H}/result.json')); C = json.load(open(f'{O}/chapters.json')); AL = 'ABCDEFGHIJ'; RE, TH, RD, out, pick = {}, {}, {}, [], []
for f in glob.glob(f'{D}/c/r7-*.json'): RE.update({x['n']: x for x in json.load(open(f))})
for f in glob.glob(f'{D}/c/t-*.json'): TH.update({x['n']: x for x in json.load(open(f))})
for x in 'ab':
    for f in glob.glob(f'{D}/{x}/*.json'):
        for y in json.load(open(f)): RD.setdefault(y['n'], []).append(y)
for r in R:
    if r['how'] != 'recount differs' and r['n'] not in sys.argv[4:]: continue
    n = r['n']; pick.append(r); c = C[r['chapter']]; W = c['words']; L = [g[0] for g in c['greek']]; j = L.index(n); opt = {}
    for y in RD[n] + [TH[n]] * (n in TH) + [RE[n]] * (n in RE):
        opt.setdefault(y['i'], []).append(f"{y['rule']}: {y['why']}")
        b = y.get('objection') or y.get('better')
        if b: opt.setdefault(b['i'], []).append('better than the rule’s word: ' + str(b.get('why')))
    ks = sorted(opt); lo, hi = max(0, ks[0] - 60), min(len(W), ks[-1] + 60); e, p = '', c['wstart'][lo]
    for i in range(lo, hi): e += c['raw'][p:c['wstart'][i]] + (f'[{AL[ks.index(i)]}] ' if i in opt else '') + (f'‹{i}›' if i % 5 == 0 else ''); p = c['wstart'][i]
    e += c['raw'][p:c['wend'][hi - 1]]; s = c['greek'][j][3]
    out.append('\n'.join([f'## {n}   ({r["chapter"]})' + ('   COLUMN START' if r['top'] else ''), ''] + [('* ' if q == j else '  ') + f'{L[q]}  {c["greek"][q][1]}' for q in range(max(0, j - 4), min(len(L), j + 4))] + ['', f'Sentence count: [s {s[0]}/{s[1]}]', '', e, '', 'Options:'] + [f'- [{AL[k]}] {i} “{" ".join(W[i:i + 5])}” — ' + ' / '.join(dict.fromkeys(opt[i])) for k, i in enumerate(ks)] + ['']))
f = f'{D}/packets/{NM}'; open(f + '.md', 'w').write('\n'.join(out)); json.dump(dict(want=[r['n'] for r in pick], fields=['settled', 'better'], chapter={r['n']: r['chapter'] for r in pick}, words={r['chapter']: C[r['chapter']]['words'] for r in pick}), open(f + '.json', 'w')); print(NM, len(pick), [r['n'] for r in pick])
