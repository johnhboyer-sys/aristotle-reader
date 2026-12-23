"""Isidore's Rowan (aquinas-metaphysics.json, as saved) against the third copy (third_copy.py), word by word. Writes ../rowan/copies-raw.json:
[{id, n, isidore, third, other, around}], `other` being what Isidore's second page (Latin beside English) has there: "isidore", "third", or its own words.
Bracketed references are compared apart, as numbers: refs-raw.json. Capitals, punctuation, spacing, and Kenny's headings are not compared."""
import difflib, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/..']
import build, third_copy
ROW = {r['n']: r for r in json.load(open(H + '/../aquinas-metaphysics.json', encoding='utf-8'))}; C = third_copy.third(); B = build.parse('la-en')
REF = re.compile(r'\(\s*(?=[^()]{0,40}\d)[^()“”"]{0,60}\)')
def split(s):
    """the text with its references blanked, and the references' numbers"""
    rs = [re.findall(r'\d+', re.sub(r'^\(\s*\d+\s*[:;.]\s*C', '(C', m[0])) for m in REF.finditer(s) if not re.fullmatch(r'\(\s*\d\s*\)', m[0])]
    return REF.sub(lambda m: ' ' * len(m[0]), s), rs
tok = lambda s: [(re.sub(r"[’']", '', m.group().lower()), m.start(), m.end()) for m in re.finditer(r"[^\W\d_]+(?:['’][^\W\d_]+)*|\d+", s)]
def diffs(a, c):
    A, Z = tok(a), tok(c)
    for op, i, j, k, l in difflib.SequenceMatcher(None, [x[0] for x in A], [x[0] for x in Z], autojunk=False).get_opcodes():
        if op == 'equal': continue
        x, y = (a[A[i][1]:A[j - 1][2]] if j > i else ''), (c[Z[k][1]:Z[l - 1][2]] if l > k else '')
        if re.sub(r'\W', '', x).lower() == re.sub(r'\W', '', y).lower(): 
            if ' ' in x.strip() or ' ' in y.strip(): yield x, y, 'spacing', a[A[max(0, i - 6)][1]:A[min(len(A) - 1, j + 5)][2]]
            continue
        yield x, y, '', a[A[max(0, i - 6)][1]:A[min(len(A) - 1, j + 5)][2]] if A else ''
if __name__ == '__main__':
    out, refs = [], []
    for n in build.LABELS:
        a, ra = split(ROW[n]['en']); c, rc = split(C.get(n, ('', ''))[1]); b, _ = split('\n\n'.join(x[1] for x in B.get(n, []) if x[1])); bc = {(x, y) for x, y, _, _ in diffs(b, c)}
        for x, y, kind, ar in diffs(a, c): out.append({'n': n, 'page': C[n][0] if n in C else None, 'isidore': x, 'third': y, **({'kind': kind} if kind else {}), 'other': 'isidore' if (x, y) in bc else 'third', 'around': re.sub(r'\s+', ' ', ar)})
        fa, fc = [k[-1] if len(k) == 1 else '-'.join(k) for k in ra if k], ['-'.join(k) for k in rc if k]
        if fa != fc: refs.append({'n': n, 'isidore': fa, 'third': fc})
    for i, x in enumerate(out, 1): x['id'] = i
    if len(out) < 100: sys.exit('almost nothing differs: something was not compared')
    json.dump(out, open(H + '/../rowan/copies-raw.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0); json.dump(refs, open(H + '/../rowan/refs-raw.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(len(out), 'differences,', sum(x.get('kind') == 'spacing' for x in out), 'of spacing;', sum(x['other'] == 'third' for x in out), 'where Isidore’s other page goes with the third copy;', len(refs), 'paragraphs whose reference numbers differ')
