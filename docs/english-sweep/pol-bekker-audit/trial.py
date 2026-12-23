"""Do the site's own build steps put every proposed number on its word? Run in a scratch copy of the repo (writes its build/ and sources/pol-*), never in the checkout:
python trial.py TREE OUT RESULT.json ANCHORS.yaml SLOT [--cuts]      --cuts: with `anchor_cuts: true`, so that a column's English begins at its line 1"""
import json, os, re, shutil, sys
TREE, O, RF, AN, SLOT = sys.argv[1:6]; TREE = os.path.abspath(TREE); assert 'scratchpad' in TREE; O, RF, AN = map(os.path.abspath, (O, RF, AN)); os.chdir(TREE); sys.path.insert(0, TREE + '/pipeline')
from pathlib import Path
from aristotle_pipeline import stage1_greek, stage1_chapters, stage1_archive
from aristotle_pipeline.config import Manifest
m = Manifest.load(Path('manifests/Pol-public.yaml')); c = m.data['chapters']; spine = json.loads(stage1_greek.run(m).read_text()); chs = stage1_chapters.extract_chapters_grc(spine, c['grc_tei'], c.get('chapter_subtype', 'chapter'), c.get('book_subtype', 'book'), c.get('chapter_marker', 'div'), c.get('grc_book'), c.get('extra'), c.get('skip'))
cfg = m.data['english']['primary' if SLOT == 'english' else 'secondary']; name = 'pol-jowett' if SLOT == 'english' else 'pol-ellis'; shutil.copy(AN, f'sources/{name}/anchors.yaml'); cfg['anchors'] = f'{name}/anchors.yaml'
if '--cuts' in sys.argv: cfg['anchor_cuts'] = True
W = re.compile(r"[A-Za-z’'-]+"); low = lambda s: [w.lower().replace('’', "'") for w in W.findall(s)]; got = {}
if SLOT == 'english' or '--cuts' in sys.argv:       # a secondary has no anchor_cuts of its own: this shows what the primary's code would do for it
    e = stage1_archive.build_english(m, spine, chs, cfg)
    for x in e['chunks']:
        for t in x.get('bekker', []) or x.get('ticks', []): got[f"{x['column']}{t['n']}"] = (x['text'][t['offset']:], t.get('real'))
else:
    for sid, ps in stage1_archive.build_overlay(spine, chs, cfg, 'Pol').items():
        for x in ps:
            for t in x['bekker']: got[f"{sid.split(':')[1]}{t['n']}"] = (x['text'][t['offset']:], t.get('real'))
C = json.load(open(f'{O}/chapters.json')); R = [r for r in json.load(open(RF)) if r['how'] != 'no English']; off = []; gone = []
for r in R:
    if r['n'] not in got: gone.append(r['n']); continue
    w = low(C[r['chapter']]['raw'][C[r['chapter']]['wstart'][r['i']]:][:200])[:4]; k = min(len(w), 4)
    g = low(got[r['n']][0][:200])[:k]
    if not g or g != w[:len(g)] or len(g) < k and len(got[r['n']][0]) > 60: off.append(r['n'])
print(f"{len(R)} proposed; on their word {len(R) - len(off) - len(gone)}; elsewhere {len(off)} {off[:40]}; no tick {len(gone)} {gone[:20]}")
