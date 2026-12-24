"""Packets for the deciding reader, one book, after compare.py. Adapted from da-smith/bekker-audit/third.py.
python3 -I third.py KEY READ BOOK SIZE. The options carry no source; the key stays in KEY/third-key-BOOK.json. The live place is not an option."""
import json, os, re, sys
K, R, B, SIZE = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); C = json.load(open(f'{R}/chapters.json'))['chapters']; T = {t['bekker']: t for t in json.load(open(f'{K}/ticks.json'))}
F = [x for x in json.load(open(f'{K}/first-{B}.json')) if x['third']]; key, blocks = {}, []; AZ = 'ABCDEFGHIJ'
for x in F:
    n = x['n']; t = T[n]; c = C[t['chapter']]; W = c['words']; L = [g[0] for g in c['greek']]; j = L.index(n); opt = {}
    def add(i, who, why=None):
        if i is not None: o = opt.setdefault(i, dict(who=[], why=[])); o['who'].append(who); o['why'] += [why] if why else []
    for r in 'ab':
        add(x[r]['i'], 'reader ' + r, f"{x[r]['rule']}: {x[r]['why']}")
        if x[r].get('objection'): add(x[r]['objection']['i'], 'objection ' + r, 'against the rule: ' + str(x[r]['objection'].get('why')))
    add(t['rules'], 'script'); add(t['rules_dot'], 'script, full stop only'); add(t['links'], 'links')
    ks = sorted(opt); key[n] = {AZ[k]: dict(i=i, **opt[i]) for k, i in enumerate(ks)}; lo, hi = max(0, ks[0] - 45), min(len(W), ks[-1] + 45); e, p = '', c['wstart'][lo]
    for i in range(lo, hi):
        s = c['wstart'][i]; e += c['raw'][p:s]; p = s
        if i in opt: e += f'[{AZ[ks.index(i)]}] '
        if i % 5 == 0: e += f'‹{i}›'
    e += c['raw'][p:c['wend'][hi - 1]]; g0 = c['greek'][j]; run = []
    for i in range(max(0, ks[0] - 8), min(len(W), ks[-1] + 26)):
        v = '+'.join(c['links'].get(str(i), []))
        if v and run and run[-1][2] == v: run[-1][1] = i
        elif v: run.append([i, i, v])
    cutl = lambda g: ' '.join(g[1].split()[g[2]:]) if g[2] else g[1]
    out = [f"## {n}   (chapter {t['chapter']}){'   COLUMN START' if re.search(r'[ab]1$', n) else ''}", ''] + [('* ' if q == j else '  ') + f'{L[q]}  {cutl(c["greek"][q])}' for q in range(max(0, j - 4), min(len(L), j + 4))]
    out += ['', f'Sentence count: [s {g0[3][0]}/{g0[3][1]}]', '', e, '', 'Word links: ' + ', '.join(f"{a}{'-' + str(z) if z > a else ''}: {v}" for a, z, v in run), '', 'Options:']
    out += [f"- [{AZ[k]}] {i} “{' '.join(W[i:i + 5])}”" + (' — ' + ' / '.join(dict.fromkeys(opt[i]['why'])) if opt[i]['why'] else '') for k, i in enumerate(ks)] + ['']; blocks.append((n, '\n'.join(out)))
json.dump(key, open(f'{K}/third-key-{B}.json', 'w'), ensure_ascii=False, indent=0); N = max(1, round(len(blocks) / SIZE))
for g in range(N):
    b = blocks[g * len(blocks) // N:(g + 1) * len(blocks) // N]; open(f'{R}/packets/t{B}-{g + 1}.md', 'w').write('\n'.join(x for _, x in b)); json.dump([n for n, _ in b], open(f'{R}/packets/t{B}-{g + 1}.json', 'w')); print(f't{B}-{g + 1}', len(b), sum(len(x) for _, x in b))
