"""Packets for the deciding reader: python3 -I third.py OUT AUDIT BOOK [per packet]   (after compare.py)
Every candidate word is a lettered option in the order of the text; the key to who or what gave it stays in OUT/third-key.json."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from packets import english
O, A, B = sys.argv[1:4]; PER = int(sys.argv[4]) if len(sys.argv) > 4 else 32; AZ = 'ABCDEFGHIJ'
C = json.load(open(f'{O}/chapters.json')); T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}; kf = f'{O}/third-key.json'
key = json.load(open(kf)) if os.path.exists(kf) else {}; blocks = []
def links(c, a, z):
    run = []
    for i in range(a, min(len(c['words']), z)):
        v = '+'.join(c['links'].get(str(i), []))
        if v and run and run[-1][2] == v: run[-1][1] = i
        elif v: run.append([i, i, v])
    return ', '.join(f"{p}{'-' + str(q) if q > p else ''}: {v}" for p, q, v in run)
def greek(c, j, up=3, down=3): L = c['greek']; return [('* ' if q == j else '  ') + f'{L[q][0]}  {L[q][1]}' for q in range(max(0, j - up), min(len(L), j + down + 1))]
if __name__ == '__main__':
    for x in json.load(open(f'{O}/first.json')):
        if not x['third'] or x['packet'].split('-')[0] != B: continue
        n = x['n']; t = T[n]; c = C[t['chapter']]; W = c['words']; j = [g[0] for g in c['greek']].index(n); opt = {}
        def add(i, who, why=None):
            if i is not None: o = opt.setdefault(i, dict(who=[], why=[])); o['who'].append(who); o['why'] += [why] if why else []
        for r in 'ab':
            add(x[r]['i'], 'reader ' + r, f"{x[r]['rule']}: {x[r]['why']}")
            if x[r].get('objection'): add(x[r]['objection']['i'], 'objection ' + r, 'against the rule: ' + str(x[r]['objection'].get('why')))
        add(t['rules'], 'script'); add(t['rules_dot'], 'script, full stop only'); add(t['links'], 'links')
        if t['now'] is not None and (t['real'] or abs(t['now'] - x['a']['i']) < 40): add(t['now'], 'now')
        ks = sorted(opt); key[n] = {AZ[k]: dict(i=i, **opt[i]) for k, i in enumerate(ks)}; lo, hi = max(0, ks[0] - 45), min(len(W), ks[-1] + 45); s = c['greek'][j][3]
        blocks.append((n, '\n'.join([f"## {n}   (chapter {t['chapter']}){'   COLUMN START' if x['column'] else ''}", ''] + greek(c, j) + ['', f'Sentence count: [s {s[0]}/{s[1]}]' + (f"   (the chapter opens at word {t['midline']} of this line; place the part from there)" if t['midline'] else ''), '',
            english(c, lo, hi, {i: AZ[k] for k, i in enumerate(ks)}), '', 'Word links (words: Greek line): ' + links(c, ks[0], ks[-1] + 26), '', 'Options:']
            + [f"- [{AZ[k]}] {i} “{' '.join(W[i:i + 5])}”" + (' — ' + ' / '.join(dict.fromkeys(opt[i]['why'])) if opt[i]['why'] else '') for k, i in enumerate(ks)] + [''])))
    json.dump(key, open(kf, 'w'), ensure_ascii=False, indent=0); N = max(1, round(len(blocks) / PER))
    for g in range(N):
        b = blocks[g * len(blocks) // N:(g + 1) * len(blocks) // N]; open(f'{A}/packets/t{B}-{g + 1}.md', 'w').write('\n'.join(x for _, x in b)); json.dump([n for n, _ in b], open(f'{A}/packets/t{B}-{g + 1}.json', 'w')); print(f't{B}-{g + 1}', len(b), sum(len(x) for _, x in b))
