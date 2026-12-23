"""The four lines whose English stands in the next or the last chapter, because the translation breaks the chapter elsewhere than the Greek:
python3 -I cross.py OUT AUD     writes packets/x1. Words are numbered through the BOOK here (chapter base + place in the chapter)."""
import json, sys
O, A = sys.argv[1:3]; C = json.load(open(f'{O}/chapters.json')); K = list(C); out = []
PAIR = {'1313a15': ('5.10', '5.11'), '1319b30': ('6.4', '6.5'), '1327b20': ('7.6', '7.7'), '1341b15': ('8.6', '8.7')}
for n, (p, q) in PAIR.items():
    G = [(g[0], g[1], g[2], g[4]) for k in (p, q) for g in C[k]['greek']]; L = [g[0] for g in G]; j = L.index(n); toks = [(g[0], w) for g in G for w in g[3]]
    out += [f'## {n}   (chapters {p} and {q})', ''] + [('* ' if g[0] == n else '  ') + f'{g[0]}  ' + ('(…) ' + ' '.join(g[3]) if g[2] else g[1]) for g in G[j - 7:j + 8]] + ['', 'The English of this line stands on the other side of the translation’s own chapter break. Words are numbered through the book.', '']
    for k, lo, hi in ((p, max(0, len(C[p]['words']) - 170), len(C[p]['words'])), (q, 0, 110)):
        c = C[k]; e, s0 = '', c['wstart'][lo]
        for i in range(lo, hi): s = c['wstart'][i]; e += c['raw'][s0:s] + (f"‹{c['base'] + i}›" if (c['base'] + i) % 5 == 0 else ''); s0 = s
        out += [f'[English chapter {k}] ' + ('… ' if lo else '') + e + c['raw'][s0:c['wend'][hi - 1]] + ('' if hi == len(c['words']) else ' …'), '']
open(f'{A}/packets/x1.md', 'w').write('\n'.join(out)); json.dump(list(PAIR), open(f'{A}/packets/x1.json', 'w')); print(len(PAIR))
