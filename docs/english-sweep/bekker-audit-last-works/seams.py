"""The numbers at a chapter seam: the line starts in one chapter and runs on into the next, or its English stands on the other side of the seam. The first readings saw one chapter at a time, so
these are read again with both chapters shown. python3 -I seams.py ROOT WORK NUMBER... --name=SEAM-WORK   (ROOT holds each work's folder, as prep.py's --read)
Writes ROOT/SEAM/chapters.json, one pseudo-chapter a seam, and ROOT/SEAM/seams.json: how its word numbers go back to the chapters."""
import json, os, re, sys
NAME = next((a[7:] for a in sys.argv if a.startswith('--name=')), 'SEAM'); ROOT, WK, *ns = [a for a in sys.argv[1:] if not a.startswith('--')]; out, back, star = {}, {}, []; os.makedirs(f'{ROOT}/{NAME}', exist_ok=True)
A = {w: json.load(open(f'{ROOT}/{w}/chapters.json'))['chapters'] for w in (WK,)}; groups = {}
for n in ns:
    w = WK; C = A[w]; ks = list(C); k = next(k for k in ks if any(g[0] == n and not g[2] for g in C[k]['greek'])); L = [g[0] for g in C[k]['greek']]; j = L.index(n)
    last = j == len(L) - 1 or (j > len(L) / 2 and len(L) > 12); p = (k, ks[ks.index(k) + 1]) if last else (ks[ks.index(k) - 1], k); groups.setdefault((w, *p), []).append(n)
for x, ((w, k1, k2), mine) in enumerate(sorted(groups.items(), key=lambda z: (z[0][0], [int(q) for q in z[0][1].split('.')])), 1):
    c1, c2 = A[w][k1], A[w][k2]; s1 = max(0, len(c1['words']) - 170); e2 = min(len(c2['words']), 150); a = c1['wstart'][s1]; t1 = c1['raw'][a:]; t2 = c2['raw'][:c2['wend'][e2 - 1] + 1]; o = len(t1) + 2
    g1, g2 = c1['greek'][-9:], c2['greek'][:9]; g2 = g2[1:] if g1[-1][0] == g2[0][0] else g2; key = f'1.{x}'; links = {}
    for c, s, e, d in ((c1, s1, len(c1['words']), -s1), (c2, 0, e2, len(c1['words']) - s1)):
        for i in range(s, e):
            if str(i) in c['links']: links[str(i + d)] = c['links'][str(i)]
    out[key] = dict(base=0, links=links, words=c1['words'][s1:] + c2['words'][:e2], raw=t1 + '\n\n' + t2, wstart=[q - a for q in c1['wstart'][s1:]] + [q + o for q in c2['wstart'][:e2]], wend=[q - a for q in c1['wend'][s1:]] + [q + o for q in c2['wend'][:e2]],
        greek=[[l if l in mine or l not in ns else l + ' ', t, 0, s, d] for l, t, f, s, d in g1 + g2]      # a number asked about in another block is not asked here
       ); star += [n for n in [g[0] for g in g1 + g2] if n in mine]; back[key] = dict(numbers=mine, work=w, first=k1, second=k2, start=s1, cut=len(c1['words']) - s1)
json.dump(dict(star=star, chapters=out), open(f'{ROOT}/{NAME}/chapters.json', 'w'), ensure_ascii=False); json.dump(back, open(f'{ROOT}/{NAME}/seams.json', 'w'), indent=0); print(len(star), 'numbers at', len(out), 'seams;', set(ns) - set(star))
