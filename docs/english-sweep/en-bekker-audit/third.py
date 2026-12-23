"""Packet for the deciding reader of a book: python3 -I third.py OUT READ PREFIX BOOK[,BOOK...] [--taps]   (after compare.py)
Every candidate word is a lettered option in the order of the text; who or what gave it stays in OUT/third-key-<book>.json.
--taps makes instead a packet of the lines John ruled on, those that would have needed a third reader, to test the deciding step."""
import json, os, sys
O, RD, PX, b = sys.argv[1:5]; TP = '--taps' in sys.argv; C = json.load(open(f'{O}/chapters.json')); T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}
F = [x for q in b.split(',') for x in json.load(open(f'{O}/first-{q}.json')) if (x['why'] and x['tap'] if TP else x['third'])]; key, blocks, name = {}, [], f"{PX}{b.replace(',', '_')}{'v' if TP else 't'}"
AZ = 'ABCDEFGHIJKL'
for x in F:
    n = x['n']; t = T[n]; c = C[t['chapter']]; W = c['words']; L = [g[0] for g in c['greek']]; j = L.index(n); opt = {}
    def add(i, who, why=None):
        if i is not None and 0 <= i < len(W): o = opt.setdefault(i, dict(who=[], why=[])); o['who'].append(who); o['why'] += [why] if why else []
    for r in 'ab':
        add(x[r]['i'], 'reader ' + r, f"{x[r]['rule']}{' (too free)' if x[r]['free'] else ''}: {x[r]['why']}")
        if x[r].get('objection'): add(x[r]['objection']['i'], 'objection ' + r, 'against the rule’s word: ' + str(x[r]['objection'].get('why')))
    add(t['rules'], 'script'); add(t['rules2'], 'script, every stop'); add(t['links'], 'links'); add(t['live'], 'live')
    ks = sorted(opt); key[n] = {AZ[k]: dict(i=i, **opt[i]) for k, i in enumerate(ks)}; lo, hi = max(0, min(ks) - 45), min(len(W), max(ks) + 45); e, p = '', c['wstart'][lo]
    for i in range(lo, hi):
        s = c['wstart'][i]; e += c['raw'][p:s]; p = s
        if i in opt: e += f'[{AZ[ks.index(i)]}] '
        if i % 5 == 0: e += f'‹{i}›'
    e += c['raw'][p:c['wend'][hi - 1]]; run = []
    for i in range(min(ks), min(len(W), max(ks) + 26)):
        v = '+'.join(c['links'].get(str(i), []))
        if v and run and run[-1][2] == v: run[-1][1] = i
        elif v: run.append([i, i, v])
    s2 = c['greek'][j][4]
    out = [f"## {n}   (chapter {t['chapter']}){'   COLUMN START' if t['first'] else ''}", ''] + [('* ' if q == j else '  ') + f'{L[q]}  ' + ' '.join(c['greek'][q][1].split()[c['greek'][q][2]:]) for q in range(max(0, j - 3), min(len(L), j + 4))]
    out += ['', f'Sentence count: [{s2[0]}/{s2[1]}]', '', ('… ' if lo else '') + e, '', 'Word links (words: Greek line): ' + ', '.join(f"{a}{'-' + str(z) if z > a else ''}: {v}" for a, z, v in run), '', 'Options:']
    out += [f"- [{AZ[k]}] {i} “{' '.join(W[i:i + 5])}”" + (' — ' + ' / '.join(dict.fromkeys(opt[i]['why'])) if opt[i]['why'] else '') for k, i in enumerate(ks)] + ['']; blocks.append((n, t['chapter'], '\n'.join(out)))
json.dump(key, open(f'{O}/third-key-{name}.json', 'w'), ensure_ascii=False, indent=0); open(f'{RD}/packets/{name}.md', 'w').write('\n'.join(x for _, _, x in blocks))
json.dump([[n, k] for n, k, _ in blocks], open(f'{RD}/packets/{name}.json', 'w')); json.dump({k: C[k]['words'] for _, k, _ in blocks}, open(f'{RD}/words/{name}.json', 'w')); print(name, len(blocks), sum(len(x) for _, _, x in blocks))
