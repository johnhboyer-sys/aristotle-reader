"""The disputed numbers of the other two folders here (bekker-audit-pn-ma-ia-pa, bekker-audit-ee-mm) that no second model has read, as RESULTS files for `draw.py … rest`: python3 -I own.py SWEEP RESULTS
In dispute: the first two readers over two words apart, or settled only by three or more readings against others. Left out: open, by hand, chapter edges and openings, column starts."""
import json, sys
R = [r for d in ('bekker-audit-pn-ma-ia-pa', 'bekker-audit-ee-mm') for r in json.load(open(f'{sys.argv[1]}/{d}/result.json'))]
for w in ('Sens', 'Mem', 'Somn', 'Insomn', 'Juv', 'MA', 'IA', 'PA', 'EE', 'MM'):
    out = []
    for r in R:
        v = r['readings']
        if r['work'] != w or r['top'] or r['how'] in ('open', 'by hand', 'chapter edge', 'chapter opening') or any('other model' in k for k in v) or not (abs(v['a'] - v['b']) > 2 or r['how'].startswith('three or more')): continue
        out.append(dict(n=r['n'], chapter=r['chapter'].split('.', 1)[1], i=r['i'], rule=r['rule'], script_rule=r['script_rule'], how=r['how'], at=r['at'], readers=list(v.values()), dispute=True))
    json.dump(out, open(f'{sys.argv[2]}/{w}.json', 'w'), ensure_ascii=False); print(w, len(out))
