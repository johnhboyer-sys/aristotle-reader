"""The report's tables, from the results: python3 -I tables.py READ KEY WORK... > tables.md   (READ and KEY hold each work's folder; end checks are scored as sample.py does)"""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); R_, K_ = sys.argv[1:3]; WS = sys.argv[3:]; T = {}; tot = {}
NAME = dict(Prob='Problems', RhetAl='Rhetoric to Alexander', Oec='Economics', Mech='Mechanics', Phgn='Physiognomonics', Mirab='On Marvellous Things Heard', Plant='On Plants', VV='On Virtues and Vices', MXG='Melissus, Xenophanes, Gorgias', Col='On Colours', Aud='On Things Heard', Lin='On Indivisible Lines', Spir='On Breath', Vent='The Winds')
def row(n, *v): print('| ' + ' | '.join([str(n)] + [str(x) for x in v]) + ' |')
RES = {w: json.load(open(f'{H}/{w}/result.json')) for w in WS}
F = {}
for w in WS:
    d = {}
    for f in os.listdir(f'{K_}/{w}'):
        if f.startswith('first-') and f.endswith('.json'): d.update({x['n']: x for x in json.load(open(f'{K_}/{w}/{f}'))})
    F[w] = d
print('| Work | Numbers | Read by two blind readers | Within two words of each other | Sent to a deciding reader | Unsettled |\n|---|---|---|---|---|---|'); A = [0] * 5
for w in WS:
    f = F[w].values(); v = [len(RES[w]), len(f), sum(abs(x['a']['i'] - x['b']['i']) <= 2 for x in f), sum(bool(x['third']) for x in f), sum(r['how'] == 'unsettled' for r in RES[w])]; A = [a + b for a, b in zip(A, v)]; row(NAME[w], *v[:2], f'{v[2]} ({100 * v[2] / v[1]:.0f}%)', *v[3:])
row('**All**', A[0], A[1], f'{A[2]} ({100 * A[2] / A[1]:.0f}%)', *A[3:])
def dist(rows): 
    d = [abs(r['i'] - r['live']) for r in rows if r['live'] is not None and r['how'] not in ('unsettled', 'chapter opening')]
    return [len(d), d.count(0), sum(1 <= v <= 2 for v in d), sum(3 <= v <= 5 for v in d), sum(6 <= v <= 11 for v in d), sum(v > 11 for v in d), max(d, default=0)]
for t, cond in (('every number', lambda r: True), ('column starts only', lambda r: re.search('[ab]1$', r['n']))):
    print(f'\n**Against the live site, {t}**\n\n| Work | compared | same word | 1-2 words | 3-5 | 6-11 | over 11 | furthest |\n|---|---|---|---|---|---|---|---|'); A = [0] * 7
    for w in WS: v = dist([r for r in RES[w] if cond(r)]); A = [a + b for a, b in zip(A[:6], v[:6])] + [max(A[6], v[6])]; row(NAME[w], *v)
    row('**All**', *A)
print('\n**End checks: numbers over two words from the file’s place**\n\n| Work | the readers’ model | a second model | which |\n|---|---|---|---|'); A = [0] * 4
for w in WS:
    out, which = [], []
    for k in (1, 2):
        p = f'{R_}/{w}/answers/s{k}{w}-c.json'
        if not os.path.exists(p): out += [0, 0]; continue
        at = {r['n']: r['i'] for r in RES[w]}; Y = json.load(open(p)); b = [y['n'] for y in Y if abs(y['i'] - at[y['n']]) > 2]; out += [len(b), len(Y)]; which += [n + ('' if k == 1 else '*') for n in b]
    A = [a + b for a, b in zip(A, out)]; row(NAME[w], f'{out[0]} of {out[1]}', f'{out[2]} of {out[3]}', ', '.join(which) or '–')
row('**All**', f'{A[0]} of {A[1]} ({100 * A[0] / A[1]:.1f}%)', f'{A[2]} of {A[3]} ({100 * A[2] / A[3]:.1f}%)', '* by the second model')
print('\n**The script overturned by over two words, by its rule**\n\n| Work | R1 | R3 | R4 | R5 | R6 | R7 |\n|---|---|---|---|---|---|---|'); A = {q: [0, 0] for q in ('R1', 'R3', 'R4', 'R5', 'R6', 'R7')}
for w in WS:
    v = []
    for q in A: m = [r for r in RES[w] if r['script_rule'] == q and r['script'] is not None and r['how'] not in ('unsettled', 'chapter opening')]; o = sum(abs(r['i'] - r['script']) > 2 for r in m); A[q][0] += o; A[q][1] += len(m); v.append(f'{o} of {len(m)}')
    row(NAME[w], *v)
row('**All**', *[f'{a} of {b} ({100 * a / max(b, 1):.0f}%)' for a, b in A.values()])
print('\nrules in the file:', {q: sum(r['rule'] == q for w in WS for r in RES[w]) for q in ('R1', 'R2', 'R3', 'R3 overruled', 'R4', 'R5', 'R6', 'R7', 'opening')})
