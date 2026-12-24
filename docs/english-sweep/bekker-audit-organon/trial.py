"""The text stage on the proposed anchors: python3 trial.py ROOT WORK ANCHORS|- [cuts]      ROOT: a checkout that may be written to.
Prints where every number stands afterwards, against result.json when given."""
import json, sys, re
from pathlib import Path
ROOT = Path(sys.argv[1]); W = sys.argv[2]; A = sys.argv[3]; sys.path.insert(0, str(ROOT / 'pipeline'))
import yaml
from aristotle_pipeline import config, __main__ as M
mf = next(p for p in (ROOT / 'manifests' / f'{W}-public.yaml', ROOT / 'manifests' / f'{W}.yaml') if p.exists())
t = mf.read_text(); d = yaml.safe_load(t); cfg = d['english']['primary']; src = ROOT / 'sources' / cfg['anchors']; keep = src.read_text()
try:
    if A != '-': src.write_text(Path(A).read_text())
    if 'cuts' in sys.argv: cfg['anchor_cuts'] = True
    tmp = ROOT / 'manifests' / f'_trial-{W}.yaml'; tmp.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False))
    m = config.Manifest.load(tmp)
    M._stage1(m)
finally: src.write_text(keep); tmp.unlink(missing_ok=True)
if '--against' in sys.argv:
    res, chf = sys.argv[sys.argv.index('--against') + 1:][:2]; R = json.load(open(res)); C = json.load(open(chf)); WRE = re.compile(r"[A-Za-z’'-]+"); base = {}; k = {}
    for c in C: b = c.split('.')[0]; base[c] = k.get(b, 0); k[b] = base[c] + len(C[c]['words'])
    B = json.load(open(ROOT / 'build/stage1/english_chunks.json'))['chunks']; at = {}; seen = {}; words = {}
    for ch in B:
        b = str(ch['book']); ms = [x.start() for x in WRE.finditer(ch['text'])]; o = seen.get(b, 0)
        for t in ch.get('bekker', []):
            i = next((q for q, s in enumerate(ms) if s + len(ch['text'][s:].split()[0]) > t['offset'] or s >= t['offset']), len(ms)); at[b, f"{ch['column']}{t['n']}"] = (o + i, t.get('real'))
        words.setdefault(b, []).extend(WRE.findall(ch['text'])); seen[b] = o + len(ms)
    same = all(words[b] == [w for c in C if c.split('.')[0] == b for w in C[c]['words']] for b in words); print('English words the same as the book files:', same, {b: len(w) for b, w in words.items()})
    off, no = [], []
    for r in R:
        b = r['chapter'].split('.')[0]; n = re.match(r'\d+[ab]\d+', r['n']).group(); w = base[r['chapter']] + r['i']; g = at.pop((b, n), None)
        if g is None: no.append(r['n'])
        elif abs(g[0] - w) > (1 if r['half'] else 0): off.append((r['n'], r['chapter'], 'proposed', w, 'built', g[0]))
    print(len(R), 'numbers;', len(R) - len(off) - len(no), 'built on the proposed word; elsewhere', len(off), off[:40], '; no number built', no); print('numbers built that are not in the proposal:', [f'{n}' for (b, n) in at][:40])
