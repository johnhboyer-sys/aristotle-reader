"""Packets for the deciding reader: python3 -I third.py OUT READ BOOK PARTS   (after compare.py)
Every candidate word is a lettered option in the order of the text; OUT/third-key-BOOK.json keeps who or what gave it. The live place is not an option."""
import json, sys
O, D, B, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); C = json.load(open(f'{O}/chapters.json')); T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}; LET = 'ABCDEFGHIJ'
key, blocks = {}, []
for x in [x for x in json.load(open(f'{O}/first-{B}.json')) if x['third']]:
    n = x['n']; t = T[n]; c = C[t['chapter']]; W = c['words']; L = [g[0] for g in c['greek']]; j = L.index(n); opt = {}
    def add(i, who, why=None):
        if i is not None and 0 <= i < len(W): o = opt.setdefault(i, dict(who=[], why=[])); o['who'].append(who); o['why'] += [why] if why else []
    for r in 'ab' if x['third'] != ['read in the wrong chapter'] else '':
        add(x[r]['i'], 'reader ' + r, f"{x[r]['rule']}: {x[r]['why']}" + (' (English too free)' if x[r]['free'] else ''))
        if x[r].get('objection'): add(x[r]['objection']['i'], 'objection ' + r, 'against the rule: ' + str(x[r]['objection'].get('why')))
    add(t['rules'], 'script'); add(t['rules_full'], 'script, full stops only'); add(t['links'], 'links')
    # a line read in the wrong chapter has no options: show the head of its chapter
    ks = sorted(opt); span = ks or [0, 40]; key[n] = {LET[k]: dict(i=i, **opt[i]) for k, i in enumerate(ks)}; lo, hi = max(0, span[0] - 50), min(len(W), span[-1] + 50); e, p = '', c['wstart'][lo]
    for i in range(lo, hi):
        s = c['wstart'][i]; e += c['raw'][p:s]; p = s
        if i in opt: e += f'[{LET[ks.index(i)]}] '
        if i % 5 == 0: e += f'‹{i}›'
    e += c['raw'][p:c['wend'][hi - 1]]; run = []; s1 = c['greek'][j][3]
    for i in range(max(0, span[0] - 12), min(len(W), span[-1] + 26)):
        v = '+'.join(c['links'].get(str(i), []))
        if v and run and run[-1][2] == v: run[-1][1] = i
        elif v: run.append([i, i, v])
    out = [f"## {n}   (chapter {t['chapter']}){'   COLUMN START' if n.endswith(('a1', 'b1')) else ''}", ''] + [('* ' if q == j else '  ') + f'{L[q]}  {c["greek"][q][1]}' for q in range(max(0, j - 4), min(len(L), j + 5))]
    out += ['', f'Sentence count: [s {s1[0]}/{s1[1]}]', '', e, '', 'Word links (words: Greek line): ' + (', '.join(f"{a}{'-' + str(z) if z > a else ''}: {v}" for a, z, v in run) or 'none'), '', 'Options:']
    out += [f"- [{LET[k]}] {i} “{' '.join(W[i:i + 5])}”" + (' — ' + ' / '.join(dict.fromkeys(opt[i]['why'])) if opt[i]['why'] else '') for k, i in enumerate(ks)] + ['']; blocks.append((n, '\n'.join(out)))
json.dump(key, open(f'{O}/third-key-{B}.json', 'w'), ensure_ascii=False, indent=0)
for g in range(N):
    b = blocks[g * len(blocks) // N:(g + 1) * len(blocks) // N]; open(f'{D}/packets/t{B}{g + 1}.md', 'w').write('\n'.join(x for _, x in b)); json.dump([n for n, _ in b], open(f'{D}/packets/t{B}{g + 1}.json', 'w')); print(f't{B}{g + 1}', len(b), sum(len(x) for _, x in b))
