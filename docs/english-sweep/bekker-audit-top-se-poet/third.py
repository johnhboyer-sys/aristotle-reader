"""Packets for the deciding reader, after compare.py: python3 -I third.py OUT READ TAG PARTS [BOOKS]
Every candidate word is a lettered option in the order of the text; what gave it stays in OUT/third-key-TAG.json."""
import json, os, sys
O, R, TAG, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); work = os.path.basename(O); C = json.load(open(f'{O}/chapters.json')); T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}
bs = sys.argv[5].split(',') if len(sys.argv) > 5 else None; F = [x for x in json.load(open(f'{O}/first.json')) if x['third'] and (not bs or T[x['n']]['chapter'].split('.')[0] in bs)]; key, blocks = {}, []
for x in F:
    n = x['n']; t = T[n]; c = C[t['chapter']]; W = c['words']; L = [g[0] for g in c['greek']]; j = L.index(t['line']); opt = {}
    def add(i, who, why=None):
        if i is not None: o = opt.setdefault(i, dict(who=[], why=[])); o['who'].append(who); o['why'] += [why] if why else []
    for r in 'ab':
        add(x[r]['i'], 'reader ' + r, f"{x[r]['rule']}: {x[r]['why']}")
        if x[r].get('other'): add(x[r]['other']['i'], 'other ' + r, f"without {x[r]['rule']}'s word")
        if x[r].get('objection'): add(x[r]['objection']['i'], 'objection ' + r, 'against the rule: ' + str(x[r]['objection'].get('why')))
    for k in ('rules', 'rules_dot', 'links', 'now'): add(t[k], k)
    ks = sorted(opt); AB = 'ABCDEFGHIJ'; key[n] = {AB[k]: dict(i=i, **opt[i]) for k, i in enumerate(ks)}
    e = ''; lo, hi = max(0, ks[0] - 45), min(len(W), ks[-1] + 45); p = c['wstart'][lo]
    for i in range(lo, hi):
        s = c['wstart'][i]; e += c['raw'][p:s] + (f'[{AB[ks.index(i)]}] ' if i in opt else '') + (f'‹{i}›' if i % 5 == 0 else ''); p = s
    e += c['raw'][p:c['wend'][hi - 1]]; g = c['greek'][j]
    out = [f"## {n}   (chapter {t['chapter']}){'   COLUMN START' if n.endswith(('a1', 'b1')) else ''}", ''] + [('* ' if q == j else '  ') + f'{L[q].replace("~2", "")}  {c["greek"][q][1]}' for q in range(max(0, j - 4), min(len(L), j + 5))]
    out += ['', f'Sentence count: [{g[3][0]}/{g[3][1]}]']; lk, run = c['links'], []
    for i in range(ks[0], min(len(W), ks[-1] + 26)):
        v = '+'.join(l for l in lk.get(str(i), []) if '~' not in l)
        if v and run and run[-1][2] == v: run[-1][1] = i
        elif v: run.append([i, i, v])
    blocks.append((n, '\n'.join(out + ['', e, '', 'Word links (words: Greek line): ' + ', '.join(f"{a}{'-' + str(z) if z > a else ''}: {v}" for a, z, v in run), '', 'Options:'] + [f"- [{AB[k]}] {i} “{' '.join(W[i:i + 5])}”" + (' — ' + ' / '.join(dict.fromkeys(opt[i]['why'])) if opt[i]['why'] else '') for k, i in enumerate(ks)] + [''])))
json.dump(key, open(f'{O}/third-key-{TAG}.json', 'w'), ensure_ascii=False, indent=0)
for g in range(N):
    b = blocks[g * len(blocks) // N:(g + 1) * len(blocks) // N]; f = f'{R}/packets/{work}t{TAG}{chr(97 + g)}'; open(f + '.md', 'w').write('\n'.join(x for _, x in b)); json.dump([n for n, _ in b], open(f + '.json', 'w')); print(os.path.basename(f), len(b), sum(len(x) for _, x in b))
