"""Packets for the later readers.   python3 -I third.py AUDIT READ STAGE SIZE [KEY ...]     STAGE: c, d or ef
Every place so far is a lettered option in the order of the text, without its source. Writes READ/KEY/packets/<stage><n>x<m>.md; words are counted from the block's first."""
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from state import load, status, WORKS; from packets import english
AU, RD, ST, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); total = 0
for k in sys.argv[5:] or WORKS:
    T, BK, V, J = load(k, AU, RD); O, R = f'{AU}/{k}', f'{RD}/{k}'; todo = [t for t in T if status(t, V[t['book'], t['bekker']], J.get((t['book'], t['bekker'])))[0] == ST]
    if not todo: continue
    run = 1 + len(glob.glob(f'{O}/starts-{ST}*.json')); parts = max(1, round(len(todo) / N)); words = json.load(open(f'{R}/words.json')); where = json.load(open(f'{O}/where.json')); st = {}
    for g in range(parts):
        mine = todo[g * len(todo) // parts:(g + 1) * len(todo) // parts]; p = f'{ST}{run}x{g + 1}'; out = []; ws = {}; st[p] = {}
        for t in mine:
            n, b = t['bekker'], str(t['book']); bk = BK[b]; opt = {}
            def add(i, why=None): o = opt.setdefault(i, []); o += [why] if why else []
            for v in V[t['book'], n]:
                add(v['i'], f"{v['rule']}: {v['why']}" + (' (says the English is too free here)' if v.get('free') else '') + (f" (other text: {v['text']})" if v.get('text') else ''))
                if v['other']: add(v['other']['i'], 'a better word than the rule’s: ' + str(v['other'].get('why')))
            if t['rules'] is not None: add(t['rules'])
            if t['now'] is not None and min(abs(t['now'] - i) for i in opt) < 25: add(t['now'])
            ks = sorted(opt); lo, hi = max(0, ks[0] - 60), min(len(bk['words']), ks[-1] + 60); L = bk['greek']; j = next(q for q, l in enumerate(L) if l[0] == n); ws[n] = bk['words'][lo:hi]; st[p][n] = [b, lo]; mark = {i: 'ABCDEFGHIJKLMNOP'[q] for q, i in enumerate(ks)}
            src = next((q for q, (b_, l_) in where.items() if b_ == b and n in json.load(open(f'{R}/packets/{q}.json'))), '?')
            out += [f"## {n}   (chapter {t['chapter']}; whole packet: packets/{src}.md)", ''] + [('* ' if q == j else '  ') + f'{L[q][0]}  {L[q][1]}' + (f'   === chapter {L[q][3]} opens ===' if q and L[q][3] != L[q - 1][3] else '') for q in range(max(0, j - 4), min(len(L), j + 5))]
            links = []; run_ = None
            for i in range(max(lo, ks[0] - 14), min(hi, ks[-1] + 28)):
                v = '+'.join(bk['links'].get(str(i), []))
                if v and links and links[-1][2] == v and links[-1][1] >= i - 1: links[-1][1] = i
                elif v: links.append([i, i, v])
            out += ['', f"Sentence count: [s {L[j][2][0]}/{L[j][2][1]}]", '', english(bk, lo, hi, mark).strip(), '', 'Word links (words: Greek line): ' + ', '.join(f"{x - lo}{'-' + str(z - lo) if z > x else ''}: {v}" for x, z, v in links), '', 'Options:'] + [f"- [{mark[i]}] {i - lo} “{' '.join(bk['words'][i:i + 5])}”" + (' — ' + ' / '.join(dict.fromkeys(opt[i])) if opt[i] else '') for i in ks] + ['']
        open(f'{R}/packets/{p}.md', 'w').write('\n'.join(out)); json.dump([t['bekker'] for t in mine], open(f'{R}/packets/{p}.json', 'w')); words[p] = ws; print(k, p, len(mine), os.path.getsize(f'{R}/packets/{p}.md')); total += len(mine)
    json.dump(words, open(f'{R}/words.json', 'w')); json.dump(st, open(f'{O}/starts-{ST}{run}.json', 'w'))
print(total)
