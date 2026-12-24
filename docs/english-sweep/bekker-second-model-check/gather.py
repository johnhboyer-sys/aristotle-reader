"""Every reading an audit took of each number that had been in dispute: python3 -I gather.py REPO OUT READ     writes OUT/old.json, {number: [[file, word, rule, why, better, settled]]}
From the answer files at the commit in sources.json; for the other two folders here, from result.json. The sessions count words a little differently, so a reading is put on our count by its own words (`w`), looked for within 30 words."""
import json, os, re, subprocess, sys
R, O, D = sys.argv[1:4]; H = os.path.dirname(os.path.abspath(__file__)); K = {k: v for f in ('key.json', 'key-d.json', 'key-r.json') for k, v in json.load(open(f'{O}/{f}')).items() if (v['disputed'] or k == 'Mete 389b10') and not v['top']}
W = {}
for f in os.listdir(f'{D}/packets'):
    m = re.match(r'([A-Z]\w+)(-d|-r)?\.json$', f)
    if m and m[1] != 'f': W.update({f'{m[1]} {k}': v for k, v in json.load(open(f'{D}/packets/{f}'))['words'].items()})
low = lambda s: [w.lower().replace('’', "'") for w in re.findall(r"[A-Za-z’'-]+", s)]; out = {k: [] for k in K}; lost = []
sq = lambda ws: re.sub(r'[^a-z]', '', ' '.join(ws).lower())
def ours(ws, i, w):
    w = sq(low(w)[:4])      # letters only: "e.g." is one word in one count and two in another; a dash joins two words in ours
    hit = [j for j in range(max(0, i - 150), min(len(ws), i + 151)) if w and any(t and sq([t] + ws[j + 1:j + 9]).startswith(w) for t in [ws[j]] + ws[j].split('-')[-1:])]; return min(hit, key=lambda j: abs(j - i)) if hit else None
git = lambda *a: subprocess.run(['git', '-C', R, *a], capture_output=True, text=True, check=True).stdout; C = f'{O}/blobs.json'; B = json.load(open(C)) if os.path.exists(C) else {}
for nm, x in json.load(open(f'{H}/sources.json')).items():
    base = x['file'].rsplit('/', 1)[0]; base = base if nm in ('Meta', 'Rhet', 'Pol', 'DA', 'GC', 'Mete') else base.rsplit('/', 1)[0]; n = 0
    for f in git('ls-tree', '-r', '--name-only', x['commit'], base + '/').split():
        if '/answers/' not in f or not f.endswith('.json') or nm in ('Phys', 'Cael') and not os.path.basename(f).startswith(nm): continue
        q = f'{x["commit"]}:{f}'; B[q] = B.get(q) or git('show', q); A = json.loads(B[q])
        for a in A if isinstance(A, list) else []:
            k = f'{nm} {a.get("n")}'
            if k not in K or 'i' not in a: continue
            ws = W[f'{nm} {K[k]["chapter"]}']; i = ours(ws, a['i'], a.get('w') or ''); b = a.get('objection') or a.get('better')
            if i is None: lost.append((k, os.path.basename(f), a['i'], a.get('w'))); continue
            n += 1; out[k].append([os.path.basename(f), i, a.get('rule'), a.get('why'), ours(ws, b['i'], b.get('w') or '') if isinstance(b, dict) and 'i' in b else None, a.get('settled', True) and not a.get('free')])
    print(nm, n, 'readings of', sum(k.split()[0] == nm for k in K), 'numbers; fewest', min(len(v) for k, v in out.items() if k.split()[0] == nm))
json.dump(B, open(C, 'w'))
for d in ('bekker-audit-pn-ma-ia-pa', 'bekker-audit-ee-mm'):
    for r in json.load(open(f'{H}/../{d}/result.json')):
        k = f'{r["work"]} {r["n"]}'
        if k in K: out[k] = [[w, i, None, None, None, w not in r['unsure']] for w, i in r['readings'].items()]
json.dump(out, open(f'{O}/old.json', 'w'), ensure_ascii=False, indent=0); near = lambda k: sum(abs(a[1] - K[k]['i']) <= 2 for a in out[k])
print('none on the audit’s word:', [k for k in K if not near(k)]); print(len(K), 'numbers; readings not found by their words:', len(lost), lost[:30]); import collections; print('for the audit’s word / all readings:', sorted(collections.Counter((near(k), len(out[k])) for k in K).items()))
