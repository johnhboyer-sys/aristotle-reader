#!/usr/bin/env python3
"""How far two readers agree. usage: compare.py <folder A> <folder B>"""
import json, os, re, sys, glob
H = os.path.dirname(os.path.abspath(__file__)); IX = {r['id']: i for i, r in enumerate(json.load(open(H + '/../base.json', encoding='utf-8')))}
A, B = sys.argv[1:3]; L = lambda p: json.load(open(p, encoding='utf-8')); tot = dict(lines=0, does=0, voice=0, near=0, a=0, b=0, exact=0, ca=0, cb=0, cboth=0, sure=0)
for f in sorted(glob.glob(A + '/[123]-*.json')):
    n = os.path.basename(f)
    if not os.path.exists(f'{B}/{n}'): continue
    a, b = L(f), L(f'{B}/{n}'); sa = {IX[p['from']] for p in a[1:]}; sb = {IX[p['from']] for p in b[1:]}
    tot['a'] += len(sa); tot['b'] += len(sb); tot['exact'] += len(sa & sb); tot['near'] += sum(any(abs(x - y) <= 1 for y in sb) for x in sa)
    M = lambda d: {i: p for p in d for i in range(IX[p['from']], IX[p['to']] + 1)}
    ma, mb = M(a), M(b)
    for i in ma:
        p, q = ma[i], mb[i]; tot['lines'] += 1; tot['does'] += p['does'] == q['does'] or p['does'] in q.get('also', []) or q['does'] in p.get('also', []); tot['voice'] += p['voice'] == q['voice']
    for d, e, k in ((a, mb, 'ca'), (b, ma, 'cb')):
        for p in d:
            for c in p['concepts']:
                if c['group'] == 1:
                    tot[k] += 1
                    if any(c['c'] == x['c'] for i in range(IX[p['from']], IX[p['to']] + 1) for x in e[i]['concepts']): tot['cboth'] += k == 'ca'
if not tot['lines']: sys.exit('nothing compared')
t = tot; print(f"lines compared {t['lines']}\nbreaks between passages: A {t['a']}, B {t['b']}, same line {t['exact']}, A's within one line of B's {t['near']}")
print(f"what the passage does: same on {t['does']/t['lines']:.0%} of lines\nvoice: same on {t['voice']/t['lines']:.0%} of lines\nconcepts A marks as directly discussed: {t['ca']}, of which B marks the same name there {t['cboth']}")
