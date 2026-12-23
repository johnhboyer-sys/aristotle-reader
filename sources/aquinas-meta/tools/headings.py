"""Finds Kenny's own headings in the commentary on Isidore's two pages: short unnumbered lines whose words the third copy of Rowan lacks,
or that have no stop at the end. Writes ../kenny-headings.json. Needs AQM_PRINT (see third_copy.py)."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/..']
import build, third_copy
build.HEADS.clear(); C = third_copy.third(); w = lambda s: ' '.join(re.findall(r'[a-z]+|\d+', s.lower())); big = {}
for n in C:
    if n in build.where: big[build.where[n]] = big.get(build.where[n], '') + ' ' + w(C[n][1])
SENTENCES = ('In regard', 'In the first part', 'He accordingly', '(2) ', 'Or again it may mean', 'Here he', 'He argues', 'Now ', 'The first ', '(1) ')
out = []
for page in ('en', 'la-en'):
    for n, xs in build.parse(page).items():
        for la, x, num in xs:
            if x and not num and not la and not x.startswith(SENTENCES) and len(x) < 160 and (w(x) not in big[build.where[n]] or len(x) < 40 and x[-1] not in '.:;?”)'):
                if [n, x] not in out: out.append([n, x])
json.dump(out, open(H + '/../kenny-headings.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print(len(out)); print([x for x in out if x[1].endswith('.')])
