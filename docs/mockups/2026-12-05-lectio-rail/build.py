"""rail.json for the lectio-rail mock-up. Args: the folder holding greek.txt, and De anima's chapters.json (from the site's data).
Reads ../2026-12-04-division-views/finder/division.json (the division, reading order) and sources/aquinas-da/aquinas-de-anima.json."""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.abspath(f'{here}/../../..')
S, CH = sys.argv[1], json.load(open(sys.argv[2]))
lines = [l.split('  ', 1)[0] for l in open(f'{S}/greek.txt', encoding='utf-8') if l.strip()]
pos = {}
for i, l in enumerate(lines): pos.setdefault(l, i)
D = json.load(open(f'{here}/../2026-12-04-division-views/finder/division.json'))
A = json.load(open(f'{root}/sources/aquinas-da/aquinas-de-anima.json'))
by = {n['id']: n for n in D}
def dep(n): return -1 if n['p'] is None else dep(by[n['p']]) + 1
# chapter starts in reading order: (line index, "I.2")
ROM = {'1': 'I', '2': 'II', '3': 'III'}
starts = sorted((pos[c['column'] + c['line']], f'{ROM[b]}.{c["chapter"]}') for b, cs in CH.items() for c in cs)
def chap(i): return [c for s, c in starts if s <= i][-1]
parts = [n for n in D if n['p']]
keys = sorted({(p['book'], p['lectio']) for p in A})
lec = []
for k, key in enumerate(keys):
    mine = [n for n in parts if (n['b'], n['l']) == key]
    lo = min(pos[n['from']] for n in mine)
    nxt = [n for n in parts if (n['b'], n['l']) == keys[k + 1]] if k + 1 < len(keys) else []
    hi = min(pos[n['from']] for n in nxt) - 1 if nxt else len(lines) - 1
    c0, c1 = chap(lo), chap(hi)
    m = min(dep(n) for n in mine)
    ns = [p['n'] for p in A if (p['book'], p['lectio']) == key]
    lec.append({'b': key[0], 'l': key[1], 'ch': c0 if c0 == c1 else f'{c0}–{c1.split(".")[1] if c0.split(".")[0] == c1.split(".")[0] else c1}',
                'from': lines[lo], 'to': lines[hi], 'subj': next(n for n in mine if dep(n) == m)['en'], 'n0': min(ns), 'n1': max(ns)})
out = {'lectures': lec,
       'parts': [{'id': n['id'], 'p': n['p'], 'en': n['en'], 'n0': n['n0'], 'from': n['from'], 'to': n['to'], 'b': n['b'], 'l': n['l'], 'a': n['a'], 'd': dep(n)} for n in parts],
       'paras': [{'n': p['n'], 'b': p['book'], 'l': p['lectio'], 'en': p['en']} for p in A]}
json.dump(out, open(f'{here}/rail.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(lec), 'lectures;', len(out['parts']), 'parts;', len(out['paras']), 'paragraphs')
for x in lec[:16] + lec[-3:]: print(x['b'], x['l'], x['ch'], x['from'], x['to'], '|', x['subj'])
