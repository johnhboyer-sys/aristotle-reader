"""Packets for the deciding reader: python3 -I third.py OUT AUDIT PARTS   (after compare.py)
Every candidate word is a lettered option in the order of the text; the key to who or what gave it stays in third-key.json."""
import json, os, re, sys
O, A, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); HERE = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(f'{O}/chapters.json')); T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}; S = {t['bekker']: t for t in json.load(open(f'{O}-stops/ticks.json'))}
C2 = json.load(open(f'{O}-stops/chapters.json')); ORD = json.load(open(f'{O}/order.json')); NOTES = json.load(open(f'{HERE}/smith-notes.json'))['notes']
F = [x for x in json.load(open(f'{O}/first.json')) if x['third']]; key, blocks = {}, []
for x in F:
    n = x['n']; t = T[n]; c = C[t['chapter']]; W = c['words']; L = [g[0] for g in c['greek']]; j = L.index(n); opt = {}
    def add(i, who, why=None):
        if i is not None: o = opt.setdefault(i, dict(who=[], why=[])); o['who'].append(who); o['why'] += [why] if why else []
    for r in 'ab':
        add(x[r]['i'], 'reader ' + r, f"{x[r]['rule']}: {x[r]['why']}")
        if x[r].get('objection'): add(x[r]['objection']['i'], 'objection ' + r, 'against the rule: ' + str(x[r]['objection'].get('why')))
    add(t['rules'], 'script'); add(S[n]['rules'], 'script, all stops'); add(t['links'], 'links'); add(t['now'], 'now'); add(t['live'], 'live')
    ks = sorted(opt); key[n] = {'ABCDEFGHIJ'[k]: dict(i=i, **opt[i]) for k, i in enumerate(ks)}
    lo, hi = max(0, min(ks) - 45), min(len(W), max(ks) + 45); P = t['printed_line']
    if P: lo, hi = max(0, min(lo, P[0] - 5)), min(len(W), max(hi, P[1] + 5))
    e, p = '', c['wstart'][lo]
    for i in range(lo, hi):
        s = c['wstart'][i]; e += c['raw'][p:s]; p = s
        if i in opt: e += f'[{"ABCDEFGHIJ"[ks.index(i)]}] '
        if i % 5 == 0: e += f'‹{i}›'
    e += c['raw'][p:c['wend'][hi - 1]]
    out = [f"## {n}   (chapter {t['chapter']}){'   COLUMN START' if n.endswith(('a1', 'b1')) else ''}", '']
    for q in range(max(0, j - 3), min(len(L), j + 4)): out.append(('* ' if q == j else '  ') + f'{L[q]}  {c["greek"][q][1]}')
    s1, s2 = c['greek'][j][3], C2[t['chapter']]['greek'][j][3]
    out += ['', f'Sentence count: [{s1[0]}/{s1[1]}] to the full stop' + ('' if s1 == s2 else f'; [{s2[0]}/{s2[1]}] if `·` and `;` end it too')]
    nb = [f'l. {k}: {v}' for k, v in NOTES.items() if k in L and abs(L.index(k) - j) <= 3]
    if nb: out.append('Smith’s notes on his Greek: ' + '; '.join(nb))
    if P: out.append(f"The print’s number stands beside this line: “{' '.join(W[P[0]:P[1] + 1])}” (words {P[0]}-{P[1]})" + ('  REORDERED HERE' if ORD.get(n, {}).get('reordered') else ''))
    lk, run = c['links'], []                                # which Greek line each stretch of English renders, by the word links
    for i in range(min(ks), min(len(W), max(ks) + 26)):
        v = '+'.join(lk.get(str(i), [])) or None
        if v is None: continue
        if run and run[-1][2] == v: run[-1][1] = i
        else: run.append([i, i, v])
    out += ['', e, '', 'Word links (words: Greek line): ' + ', '.join(f"{a}{'-' + str(z) if z > a else ''}: {v}" for a, z, v in run), '', 'Options:'] + [f"- [{'ABCDEFGHIJ'[k]}] {i} “{' '.join(W[i:i + 5])}”" + (' — ' + ' / '.join(dict.fromkeys(opt[i]['why'])) if opt[i]['why'] else '') for k, i in enumerate(ks)] + ['']
    blocks.append((n, '\n'.join(out)))
json.dump(key, open(f'{O}/third-key.json', 'w'), ensure_ascii=False, indent=0); os.makedirs(f'{A}/third', exist_ok=True)
for g in range(N):
    b = blocks[g * len(blocks) // N:(g + 1) * len(blocks) // N]; open(f'{A}/third/{g + 1}.md', 'w').write('\n'.join(x for _, x in b)); json.dump([n for n, _ in b], open(f'{A}/packets/t{g + 1}.json', 'w')); print(g + 1, len(b), sum(len(x) for _, x in b))
