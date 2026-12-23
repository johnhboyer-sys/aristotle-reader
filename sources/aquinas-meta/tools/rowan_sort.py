"""Sorts copies-raw.json into kinds, and writes ../rowan/copies.json. What a rule can settle is settled here; the rest takes its kind from
../rowan/judged.json ({id-free key: [kind, note]}), written by hand from the Latin. Fails if a difference has no kind."""
import collections, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/..']
import third_copy, build
J = H + '/../rowan/'; load = lambda p: json.load(open(p, encoding='utf-8')); raw = load(J + 'copies-raw.json'); judged = load(J + 'judged.json') if os.path.exists(J + 'judged.json') else {}
w = lambda s: re.findall(r'[a-z]+', s.lower().replace('’', '').replace("'", '')); C = third_copy.third(); AR = third_copy.third('a')
heads = {' '.join(w(t)[:k]) for _, t in AR.values() for k in range(1, 9)}; voc = collections.Counter(x for _, t in list(C.values()) + list(AR.values()) for x in w(t))
heads |= {' '.join(w(t)[1:k]) for _, t in AR.values() for k in range(3, 9)}
NOISE = re.compile(r'Vol 2 Bk|LIST OF WORKS|Click here|Ari Bk|^BOOK |^Book [IV]+$|Sct \d')
key = lambda x: f"{x['n']}|{x['isidore'][:60]}|{x['third'][:60]}"
def kind(x):
    a, c, n = x['isidore'], x['third'], x['n']
    if key(x) in judged: return judged[key(x)]
    if x.get('kind') == 'spacing': return ['spacing', '']
    if NOISE.search(c) or n in ('1', '369', '1161', '1188', '1405', '1485', '1618') or n == '368' and c.startswith('369'): return ['not a difference', 'headings, tags, or a paragraph the third copy numbers otherwise']
    if not c and re.fullmatch(r'\(?(i{1,3}|iv|v|[a-e]{1,2}|\d)\)?|Objection|objection|e\.?g|Question|Conclusion|N\.B|modes|more or less', a.strip()): return ['Kenny’s addition', '']
    if not a and ' '.join(w(c)) in heads and len(w(c)) > 1: return ['Aristotle’s words dropped', '']
    if not a and re.fullmatch(r'C [\dD]+|\d+:C', c): return ['reference', '']
    if not c and re.fullmatch(r'[\dioT]+:C [\dDB]+|\d+', a): return ['reference', '']
    if a and c and any(voc[y] == 0 for y in w(a)) and all(voc[y] for y in w(c)): return ['slip', '']
    if a and c and re.search(r'\d', a) and not re.search(r'\d', c): return ['slip', '']
    return None
if __name__ == '__main__':
    out, left = [], []
    for x in raw:
        k = kind(x); (out if k else left).append(dict(x, kind=k[0], note=k[1]) if k else x)
    for x in left: print(f"{x['id']} {x['n']}|{x['isidore'][:140]}|{x['third'][:140]}|{'L' if x['other'] == 'third' else ''}|{x['around'][:120]}")
    print(collections.Counter(x['kind'] for x in out), len(left), 'left')
    if left: sys.exit(1)
    json.dump(out, open(J + 'copies.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
