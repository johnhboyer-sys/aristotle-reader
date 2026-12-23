"""Sorts rowan/refs-raw.json, the reference numbers in which Isidore's page and the third copy differ, into rowan/references.json.
A rule settles the kind; which number is right was not looked up one by one, except where the rule itself shows it."""
import collections, difflib, json, os, sys
J = os.path.dirname(os.path.abspath(__file__)) + '/../rowan/'; raw = json.load(open(J + 'refs-raw.json', encoding='utf-8')); out = []
dig = lambda l: ''.join(c for x in l for c in x if c.isdigit())
def kind(a, c):
    if not a: return 'number missing in Isidore'
    if not c: return 'Kenny’s numbering, or a number the third copy lacks'
    if dig(a) == dig(c): return 'number split in Isidore' if sum(x.count('-') + 1 for x in a) > sum(x.count('-') + 1 for x in c) and all(len(y) <= 4 for x in c for y in x.split('-')) else 'the third copy’s slip'
    A, C = {y for x in a for y in x.split('-')}, {y for x in c for y in x.split('-')}
    if A < C: return 'number missing in Isidore'
    if C < A: return 'a stray number in Isidore'
    return 'number differs'
for x in raw:
    for op, i, j, k, l in difflib.SequenceMatcher(None, x['isidore'], x['third'], autojunk=False).get_opcodes():
        if op != 'equal': a, c = x['isidore'][i:j], x['third'][k:l]; out.append({'n': x['n'], 'kind': kind(a, c), 'isidore': a, 'third': c})
if not out: sys.exit('nothing was compared')
json.dump(out, open(J + 'references.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print(len(out), dict(collections.Counter(x['kind'] for x in out)))
for k in ('a stray number in Isidore', 'number split in Isidore', 'the third copy’s slip'): print(k, [(x['n'], x['isidore'], x['third']) for x in out if x['kind'] == k])
