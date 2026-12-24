"""The text stage on the proposed anchors, in a scratch checkout where docs/bekker-rehearsal/apply.py has put them in.
PIPELINE_PYTHON trial.py CHECKOUT AUDIT KEY ...      runs stage1 for each work, then holds every number against result.json, by the words that follow it"""
import json, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from works import W
C, AU = sys.argv[1:3]; WRE = re.compile(r"[A-Za-z]+"); FILE = {'primary': 'english_chunks', 'secondary': 'ross_chunks', 'third': 'third_chunks'}; done = None; bad_all = 0
low = lambda s: [w.lower() for w in WRE.findall(re.sub(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]|\[\s*\d+\s*\]", ' ', s))]
for k in sorted(sys.argv[3:] or W, key=lambda k: W[k]['work']):
    w = W[k]
    if done != w['work']:
        r = subprocess.run([sys.executable, '-m', 'aristotle_pipeline', 'stage1', '--work', w['work'], '--public'], cwd=f'{C}/pipeline', capture_output=True, text=True); done = w['work']
        if r.returncode: print(k, 'STOPPED', r.stderr[-900:]); bad_all += 1; continue
    B = f'{C}/build/stage1/'; d = json.load(open(B + (FILE[w['mslot']] if w['mslot'] in FILE else 'overlays') + '.json')); got = {}
    if w['mslot'].startswith('overlays'): d = d[w['slot'][9:]]
    if w['mslot'] == 'primary': P = [(c['column'], c['book'], c['text'], c.get('bekker', [])) for c in d['chunks']]
    else:
        d = d.get('chunks', d) if isinstance(d, dict) else d; P = [(s.split(':')[1], s.split(':')[0], p['text'], p.get('bekker', [])) for s, ps in d.items() for p in ps]
    order = {}
    for i, (col, b, t, bek) in enumerate(P):
        rest = lambda o: t[o:] + ' ' + ' '.join(x[2] for x in P[i + 1:i + 4])
        for x in bek: got.setdefault((f"{col}{x['n']}"), []).append((low(rest(x['offset']))[:6], x.get('real')))
    R = json.load(open(f'{H}/{k}/result.json')); off = []; no = []; est = [n for n, v in got.items() if any(not r for _, r in v)]
    for r in R:
        g = got.pop(r['n'], None); want = low(' '.join(r['words'].split()))[r['half'] and 1 or 0:][:4]
        if not g: no.append(r['n'])
        elif len(g) > 1 or not any(want == x[j:j + len(want)] for x, _ in g for j in range(3 if r.get('early') or r['half'] else 1)): off.append((r['n'], ' '.join(want), ' '.join(g[0][0])))
    bad_all += len(off) + len(no); print(f"{k}: {len(R)} numbers, {len(R) - len(off) - len(no)} on the proposed word; elsewhere {off[:6]}; none built {no[:8]}; built but not proposed {[n for n in got][:10]}; estimates left {est[:8]}")
print('FAULTS', bad_all) if bad_all else print('0 faults'); sys.exit(bool(bad_all))
