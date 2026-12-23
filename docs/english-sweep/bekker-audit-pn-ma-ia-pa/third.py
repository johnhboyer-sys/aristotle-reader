"""Packets for the deciding reader: python3 -I third.py OUT READ GROUP SIZE   (after compare.py)
Every candidate word is a lettered option in the order of the text; who or what gave it stays in OUT/third-key-GROUP.json."""
import json, os, sys
O, D, G, N = *sys.argv[1:4], int(sys.argv[4]); C = json.load(open(f'{O}/chapters.json')); T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}; AL = 'ABCDEFGHIJKL'
F = [x for x in json.load(open(f'{O}/first-{G}.json')) if x['third']]; key, blocks = {}, []
for x in F:
    n = x['n']; t = T[n]; c = C[t['chapter']]; W = c['words']; L = [g[0] for g in c['greek']]; j = L.index(n); opt = {}
    def add(i, who, why=None):
        if i is not None and 0 <= i < len(W): o = opt.setdefault(i, dict(who=[], why=[])); o['who'].append(who); o['why'] += [why] if why else []
    for r in 'ab':
        add(x[r]['i'], 'reader ' + r, f"{x[r]['rule']}: {x[r]['why']}" + (' (says the English is too free to fix it)' if x[r]['free'] else ''))
        if x[r].get('objection'): add(x[r]['objection']['i'], 'objection ' + r, 'better than the rule’s word: ' + str(x[r]['objection'].get('why')))
    add(t['rules'], 'script'); add(t['rules_fs'], 'script, full stops only'); add(t['links'], 'links')
    if t['now_chapter'] == t['chapter']: add(t['now'], 'now')
    ks = sorted(opt); key[n] = {AL[k]: dict(i=i, **opt[i]) for k, i in enumerate(ks)}
    core = [i for i in ks if opt[i]['who'] != ['now']] ; lo, hi = max(0, min(ks) - (110 if t.get('top') or t['by'] in ('R4', 'R5') else 45)), min(len(W), max(ks) + (110 if t.get('top') or t['by'] in ('R4', 'R5') else 45)); e, p = '', c['wstart'][lo]
    for i in range(lo, hi):
        s = c['wstart'][i]; e += c['raw'][p:s]; p = s
        if i in opt: e += f'[{AL[ks.index(i)]}] '
        if i % 5 == 0: e += f'‹{i}›'
    e += c['raw'][p:c['wend'][hi - 1]]
    out = [f"## {n}   ({t['chapter']}){'   COLUMN START' if t.get('top') else ''}", '']
    for q in range(max(0, j - 4), min(len(L), j + 4)): out.append(('* ' if q == j else '  ') + f'{L[q]}  {c["greek"][q][1]}')
    s = c['greek'][j][3]; out += ['', f'Sentence count: [s {s[0]}/{s[1]}]']; run = []
    for i in range(max(0, min(core) - 12), min(len(W), max(core) + 26)):       # which Greek line each stretch of English renders, by the word links
        v = '+'.join(c['links'].get(str(i), [])) or None
        if v is None: continue
        if run and run[-1][2] == v: run[-1][1] = i
        else: run.append([i, i, v])
    out += ['', e, '', 'Word links (words: Greek line): ' + ', '.join(f"{a}{'-' + str(z) if z > a else ''}: {v}" for a, z, v in run), '', 'Options:'] + [f"- [{AL[k]}] {i} “{' '.join(W[i:i + 5])}”" + (' — ' + ' / '.join(dict.fromkeys(opt[i]['why'])) if opt[i]['why'] else '') for k, i in enumerate(ks)] + ['']
    blocks.append((n, '\n'.join(out)))
json.dump(key, open(f'{O}/third-key-{G}.json', 'w'), ensure_ascii=False, indent=0); P = max(1, round(len(blocks) / N))
for g in range(P):
    b = blocks[g * len(blocks) // P:(g + 1) * len(blocks) // P]; f = f'{D}/packets/t-{G}-{g + 1}'; ns = [n for n, _ in b]; open(f + '.md', 'w').write('\n'.join(x for _, x in b))
    json.dump(dict(want=ns, fields=['settled', 'better'], chapter={n: T[n]['chapter'] for n in ns}, words={T[n]['chapter']: C[T[n]['chapter']]['words'] for n in ns}), open(f + '.json', 'w')); print(f't-{G}-{g + 1}', len(b), sum(len(x) for _, x in b))
