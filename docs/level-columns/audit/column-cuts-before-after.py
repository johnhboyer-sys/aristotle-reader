import json, sys, statistics as st, glob
sys.path.insert(0, '/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/column-cuts/pipeline')
from pathlib import Path
from aristotle_pipeline import stage1_archive as sa
from aristotle_pipeline.config import Manifest
DIST = Path('/Users/johnboyer/Developer/aristotle-reader/build/dist')
ROOT = Path('/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/column-cuts')
def score(chunks):
    tested = flagged = f3 = 0
    for c in chunks:
        tk = sorted(c.get('bekker') or [], key=lambda t: t['offset'])
        if not tk or tk[0]['n'] != 1: continue
        R = [t for t in tk if t['real'] and t['n'] > 1]
        pairs = [(b['offset']-a['offset'])/(b['n']-a['n']) for a, b in zip(R, R[1:]) if b['n']-a['n'] >= 4 and b['offset'] > a['offset']]
        if len(pairs) < 2: continue
        r = st.median(pairs); a = R[0]
        late = (a['n']-1) - (a['offset']-tk[0]['offset'])/r
        tested += 1; flagged += abs(late) >= 2; f3 += abs(late) >= 3
    return tested, flagged, f3
for work, mf in [(w, None) for w in sys.argv[1:]]:
    p = ROOT/'manifests'/f'{work}-public.yaml'
    if not p.exists(): p = ROOT/'manifests'/f'{work}.yaml'
    m = Manifest.load(p)
    segs = []
    for f in sorted(glob.glob(str(DIST/work/'book-*.json'))):
        d = json.load(open(f))
        for s in d['segments']:
            segs.append({'id': s['id'], 'book': d['book'], 'column': s['column'], 'lines': [{'n': l['n'], 'text': ''} for l in s['greek']]})
    spine = {'segments': segs}
    chs = []
    for b, lst in json.load(open(DIST/work/'chapters.json')).items():
        for c in lst: chs.append({**c, 'book': int(b), 'line': int(c['line']) if str(c['line']).isdigit() else c['line']})
    cfg = m.data['english']['primary']
    orig = sa._extrapolated_starts
    sa._extrapolated_starts = lambda rel, prose, spine, amap: amap
    before = score(sa.build_english(m, spine, chs, cfg)['chunks'])
    sa._extrapolated_starts = orig
    after = score(sa.build_english(m, spine, chs, cfg)['chunks'])
    print(work, 'tested/flag>=2/flag>=3 before', before, 'after', after)
