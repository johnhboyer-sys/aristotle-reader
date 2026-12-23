#!/usr/bin/env python3
"""Pairs the two readers' whole-work questions and reports how far they agree. Writes readers/pairs.json.
A pair needs a place where both say the question is raised (within one line); wording settles which of several."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = H + '/../readers'
L = lambda p: json.load(open(p, encoding='utf-8')); IX = {r['id']: i for i, r in enumerate(L(H + '/../base.json'))}
A, B = L(D + '/a/questions-all.json'), L(D + '/b/questions-all.json')
STOP = set('the a an is it of to in or and does do what why how are be by not if there that which as for with than from can one so any its his he they this'.split())
W = lambda s: {w.rstrip('s') for w in re.findall(r'[a-z]+', s.lower()) if w not in STOP}
def sp(x): return IX[x['from']], IX[x['to']]
def over(p, q, g=1): return any(a[0] <= b[1] + g and b[0] <= a[1] + g for a in map(sp, p) for b in map(sp, q))
def score(x, y):
    if not over(x['raised'], y['raised']): return 0
    a, b = W(x['q']), W(y['q']); s = len(a & b) / max(1, len(a | b))
    return s + .5 * (IX[x['raised'][0]['line']] == IX[y['raised'][0]['line']]) + .3 * any(r['gr'] == t['gr'] for r in x['raised'] for t in y['raised'])
c = sorted(((score(x, y), i, j) for i, x in enumerate(A) for j, y in enumerate(B)), reverse=True); ua, ub, P = set(), set(), []
for s, i, j in c:
    if s < .22: break
    if i in ua or j in ub: continue
    ua.add(i); ub.add(j); P.append((i, j, s))
P.sort()
def ov_all(p, q): return sum(any(over([x], [y], 0) for y in q) for x in p)
n = len(P); st = sum(A[i]['status'] == B[j]['status'] for i, j, _ in P); print(f'A {len(A)}, B {len(B)}, paired {n}')
f = sum(over([A[i]['raised'][0]], [B[j]['raised'][0]], 0) for i, j, _ in P); print(f'first raised at the same lines: {f} of {n}')
print(f'same status: {st} of {n}')
both = [(i, j) for i, j, _ in P if A[i]['answers'] and B[j]['answers']]; print(f'both give an answer: {len(both)}; at least one answer place shared: {sum(over(A[i]["answers"], B[j]["answers"], 0) for i, j in both)}; all of A\'s places shared: {sum(ov_all(A[i]["answers"], B[j]["answers"]) == len(A[i]["answers"]) for i, j in both)}')
print('one gives an answer and the other none:', sum(bool(A[i]['answers']) != bool(B[j]['answers']) for i, j, _ in P))
pa = sum(len(A[i]['answers']) for i, j, _ in P); print(f'answer places: A {pa}, of which B also has {sum(ov_all(A[i]["answers"], B[j]["answers"]) for i, j, _ in P)}; B {sum(len(B[j]["answers"]) for i, j, _ in P)}, of which A also has {sum(ov_all(B[j]["answers"], A[i]["answers"]) for i, j, _ in P)}')
json.dump({'pairs': [[i, j, round(s, 2)] for i, j, s in P], 'only_a': [i for i in range(len(A)) if i not in ua], 'only_b': [j for j in range(len(B)) if j not in ub]}, open(D + '/pairs.json', 'w'))
if '-v' in sys.argv:
    for i, j, s in P:
        d = '' if A[i]['status'] == B[j]['status'] else f"   ** {A[i]['status']} / {B[j]['status']}"
        print(f"{i}/{j} {s:.2f} {A[i]['raised'][0]['line']} A: {A[i]['q']}" + (f" | B: {B[j]['q']}" if s < .9 or d else '') + d)
    for i in range(len(A)):
        if i not in ua: print('only A', i, A[i]['raised'][0]['line'], A[i]['q'], A[i]['status'])
    for j in range(len(B)):
        if j not in ub: print('only B', j, B[j]['raised'][0]['line'], B[j]['q'], B[j]['status'])
