"""Packets for the deciding reader: python3 -I third.py OUT AUD BOOK [most in a packet]   (after compare.py)
Every candidate word is a lettered option in the order of the text; who or what gave it stays in AUD/third-key-<book>.json."""
import json, math, os, sys
O, A, B = sys.argv[1:4]; MOST = int(sys.argv[4]) if len(sys.argv) > 4 else 45; AB = 'ABCDEFGHIJ'
C = json.load(open(f'{O}/chapters.json')); T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}; F = [x for x in json.load(open(f'{A}/first-{B}.json')) if x['third']]; key, blocks = {}, []
for x in F:
    n = x['n']; t = T[n]; c = C[t['chapter']]; W = c['words']; L = [g[0] for g in c['greek']]; j = L.index(n); opt = {}
    def add(i, who, why=None):
        if i is not None and 0 <= i < len(W): o = opt.setdefault(i, dict(who=[], why=[])); o['who'].append(who); o['why'] += [why] if why else []
    for r in 'ab':
        add(x[r]['i'], 'reader ' + r, f"{x[r]['rule']}: {x[r]['why']}" + (' (English too free, says this reader)' if x[r]['free'] else ''))
        if x[r].get('objection'): add(x[r]['objection']['i'], 'objection ' + r, 'against the rule: ' + str(x[r]['objection'].get('why')))
    add(t['rules'], 'script'); add(t['rules_plain'], 'script, full stop only'); add(t['links'], 'links')
    p = min(x['a']['i'], x['b']['i'])
    if t['now'] is not None and abs(t['now'] - p) <= 90: add(t['now'], 'now')
    ks = sorted(opt); key[n] = {AB[k]: dict(i=i, **opt[i]) for k, i in enumerate(ks)}; lo, hi = max(0, ks[0] - 45), min(len(W), ks[-1] + 45); s1 = c['greek'][j][3]
    # show the whole Greek sentence and its English, which the fraction runs over
    at = sum(len(g[4]) for g in c['greek'][:j]); sent = [w for g, ws in c['tok'][max(0, at - s1[0]):at - s1[0] + s1[1]] for w in ws]
    if sent: lo, hi = max(lo - 160, min(lo, min(sent) - 5), 0), min(hi + 160, max(hi, max(sent) + 6), len(W))
    up = j; k0 = s1[0]
    while up > 0 and k0 > 0: up -= 1; k0 -= len(c['greek'][up][4])
    e, p = '', c['wstart'][lo]
    for i in range(lo, hi):
        s = c['wstart'][i]; e += c['raw'][p:s]; p = s
        if i in opt: e += f'[{AB[ks.index(i)]}] '
        if i % 5 == 0: e += f'‹{i}›'
    e += c['raw'][p:c['wend'][hi - 1]]; lk, run = c['links'], []
    out = [f"## {n}   (chapter {t['chapter']}){'   COLUMN START' if n.endswith(('a1', 'b1')) else ''}", ''] + [('* ' if q == j else '  ') + f'{L[q]}  {c["greek"][q][1]}' for q in range(max(0, min(up, j - 4)), min(len(L), j + 4))] + ['', f'Sentence count: [{s1[0]}/{s1[1]}]']
    for i in range(max(0, ks[0] - 12), min(len(W), ks[-1] + 26)):
        v = '+'.join(lk.get(str(i), [])) or None
        if v and run and run[-1][2] == v: run[-1][1] = i
        elif v: run.append([i, i, v])
    out += ['', e, '', 'Word links (words: Greek line): ' + ', '.join(f"{a}{'-' + str(z) if z > a else ''}: {v}" for a, z, v in run), '', 'Options:'] + [f"- [{AB[k]}] {i} “{' '.join(W[i:i + 5])}”" + (' — ' + ' / '.join(dict.fromkeys(opt[i]['why'])) if opt[i]['why'] else '') for k, i in enumerate(ks)] + ['']
    blocks.append((n, '\n'.join(out)))
json.dump(key, open(f'{A}/third-key-{B}.json', 'w'), ensure_ascii=False, indent=0); N = max(1, math.ceil(len(blocks) / MOST))
for g in range(N):
    b = blocks[g * len(blocks) // N:(g + 1) * len(blocks) // N]; open(f'{A}/packets/t{B}-{g + 1}.md', 'w').write('\n'.join(x for _, x in b)); json.dump([n for n, _ in b], open(f'{A}/packets/t{B}-{g + 1}.json', 'w')); print(f't{B}-{g + 1}', len(b), sum(len(x) for _, x in b))
