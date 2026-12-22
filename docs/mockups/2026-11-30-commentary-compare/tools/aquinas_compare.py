"""Every difference between what aquinas_lecture.py builds and the two lectures made by hand (I.1 in commentary.json, II.16 in
commentary-2-16.js). Usage: python3 -I aquinas_compare.py B L built.js. Lists each place where the two differ; prints how much was compared."""
import json, os, sys
D = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../data')
js = lambda p: json.loads(open(p, encoding='utf-8').read().split(' = ', 1)[1].rstrip().rstrip(';'))
b, l, f = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
new = js(f); old = json.load(open(f'{D}/commentary.json')) if (b, l) == (1, 1) else js(f'{D}/commentary-{b}-{l}.js')
if (b, l) == (1, 1): old['notes'] = [n for n in old['notes'] if n['by'] == 'aquinas']; old['commentators'] = [c for c in old['commentators'] if c['id'] == 'aquinas']
n = d = 0
def cmp(a, c, path):
    global n, d
    if isinstance(a, dict) and isinstance(c, dict):
        for k in list(a) + [k for k in c if k not in a]:
            if k not in c: d += 1; print(f'hand only  {path}.{k}: {json.dumps(a[k], ensure_ascii=False)[:150]}')
            elif k not in a: d += 1; print(f'built only {path}.{k}: {json.dumps(c[k], ensure_ascii=False)[:150]}')
            else: cmp(a[k], c[k], f'{path}.{k}')
    elif isinstance(a, list) and isinstance(c, list):
        if len(a) != len(c): d += 1; print(f'length     {path}: hand {len(a)}, built {len(c)}')
        for i, (x, y) in enumerate(zip(a, c)): cmp(x, y, f'{path}[{x.get("loc") or x.get("id") or x.get("n") or i}]' if isinstance(x, dict) else f'{path}[{i}]')
    else:
        n += 1
        if a != c and isinstance(a, str) and isinstance(c, str) and len(a) > 120:
            d += 1; i = next((i for i, (x, y) in enumerate(zip(a, c)) if x != y), min(len(a), len(c))); print(f'differs    {path}, from character {i}: hand …{a[max(0, i - 40):i + 60]!r} | built …{c[max(0, i - 40):i + 60]!r}')
        elif a != c: d += 1; print(f'differs    {path}: hand {json.dumps(a, ensure_ascii=False)[:220]} | built {json.dumps(c, ensure_ascii=False)[:220]}')
cmp(old, new, ''); print(f'{n} values compared, {d} differences')
if not n: sys.exit('compared nothing')
