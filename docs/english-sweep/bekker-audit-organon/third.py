"""Packets for the deciding reader: python3 -I third.py OUT READ BOOKS PARTS   (after compare.py)
Every candidate is a lettered option in the order of the text. What gave it stays in OUT/third-key-<books>.json."""
import json, sys
O, R, B = sys.argv[1:4]; C = json.load(open(f'{O}/chapters.json')); T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}
F = [x for x in json.load(open(f"{O}/first-{B}.json")) if x["third"]]; N = int(sys.argv[4]) if len(sys.argv) > 4 else max(1, round(len(F) / 32)); key, blocks = {}, []
def block(n, opt, C=C, T=T):
    t = T[n]; c = C[t['chapter']]; W = c['words']; L = [g[0] for g in c['greek']]; j = L.index(n); ks = sorted(opt); lo, hi = max(0, min(ks) - 45), min(len(W), max(ks) + 45); e, p = '', c['wstart'][lo]
    for i in range(lo, hi):
        s = c['wstart'][i]; e += c['raw'][p:s]; p = s
        if i in opt: e += f'[{"ABCDEFGHIJKL"[ks.index(i)]}] '
        if i % 5 == 0: e += f'‹{i}›'
    e += c['raw'][p:c['wend'][hi - 1]]; run = []
    for i in range(max(0, min(ks) - 12), min(len(W), max(ks) + 26)):
        v = '+'.join(c['links'].get(str(i), []))
        if v and run and run[-1][2] == v: run[-1][1] = i
        elif v: run.append([i, i, v])
    out = [f"## {n}   (chapter {t['chapter']}){'   COLUMN START' if n.endswith(('a1', 'b1')) else ''}{'   THE CHAPTER OPENS HERE' if j == 0 else ''}", ''] + [('* ' if q == j else '  ') + f'{L[q]}  {c["greek"][q][1]}' for q in range(max(0, j - 3), min(len(L), j + 4))]
    s = c['greek'][j][3]; out += ['', f'Sentence count: [{s[0]}/{s[1]}]', '', e, '', 'Word links (words: Greek line): ' + ', '.join(f"{a}{'-' + str(z) if z > a else ''}: {v}" for a, z, v in run), '', 'Options:']
    return '\n'.join(out + [f"- [{'ABCDEFGHIJKL'[k]}] {i} “{' '.join(W[i:i + 5])}”" + (' — ' + ' / '.join(dict.fromkeys(opt[i]['why'])) if opt[i]['why'] else '') for k, i in enumerate(ks)] + [''])
if __name__ == '__main__':
    for x in F:
        n = x['n']; t = T[n]; opt = {}
        def add(i, who, why=None):
            if i is not None: o = opt.setdefault(i, dict(who=[], why=[])); o['who'].append(who); o['why'] += [why] if why else []
        for r in 'ab':
            add(x[r]['i'], 'reader ' + r, f"{x[r]['rule']}: {x[r]['why']}" + (' (says the English is too free here)' if x[r]['free'] else ''))
            if x[r].get('objection'): add(x[r]['objection']['i'], 'objection ' + r, 'a better word than the rule’s: ' + str(x[r]['objection'].get('why')))
        add(t['rules'], 'script'); add(t['rules1'], 'script, full stop only'); add(t['links'], 'links'); add(t['now'] if abs(t['now'] - x['a']['i']) < 40 else None, 'now')
        key[n] = {str(i): o['who'] for i, o in sorted(opt.items())}; blocks.append((n, block(n, opt)))
    json.dump(key, open(f'{O}/third-key-{B}.json', 'w'), ensure_ascii=False, indent=0)
    for g in range(N):
        b = blocks[g * len(blocks) // N:(g + 1) * len(blocks) // N]; f = f'{R}/packets/t{B}x{g + 1}'; open(f + '.md', 'w').write('\n'.join(x for _, x in b)); json.dump([n for n, _ in b], open(f + '.json', 'w')); print(f't{B}x{g + 1}', len(b), sum(len(x) for _, x in b))
