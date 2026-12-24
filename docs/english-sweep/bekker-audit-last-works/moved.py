"""Lines printed out of order: python3 -I moved.py READ WORK...   A line is listed when most of the words linked to it alone stand after the next number, or before its own, by the word links."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
for w in sys.argv[2:]:
    C = json.load(open(f'{sys.argv[1]}/{w}/chapters.json'))['chapters']; R = json.load(open(f'{H}/{w}/result.json')); base = lambda r: C[r['chapter']]['base'] + r['i']; at = {}
    for k, c in C.items():
        for q, v in c['links'].items():
            if len(v) == 1: at.setdefault(v[0], []).append(c['base'] + int(q))
    for a, b in zip(R, R[1:] + [None]):
        if a['how'] == 'chapter opening' or a['untranslated']: continue
        P = sorted(at.get(a['n'], [])); nx = base(b) if b else 10 ** 9
        if len(P) < 4: continue
        late, early = sum(p >= nx for p in P), sum(p < base(a) - 2 for p in P)
        if late * 2 > len(P) or early * 3 > len(P) * 2: print(w, a['n'], a['chapter'], a['i'], a['rule'], 'later' if late * 2 > len(P) else 'earlier', f'{max(late, early)}/{len(P)}', '|', ' '.join(C[a['chapter']]['words'][max(0, a['i'] - 14):a['i']]), '[', a['words'], ']', '| next', b and b['n'], b and b['words'], '|', a['greek'])
