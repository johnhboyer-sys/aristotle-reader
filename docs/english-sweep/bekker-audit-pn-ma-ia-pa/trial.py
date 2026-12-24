"""The proposed anchors through the real text stage: python3 trial.py CHECKOUT PROPOSED.yaml WORK [WORK ...]
CHECKOUT: a scratch checkout of claude/ross-moved-lines (pipeline/, manifests/, corpus/, sources/). Its manifests are not edited: `anchor_cuts: true` and the
proposed file are set in memory, with any `moved_lines` from moved-lines.json beside this file. For each work: does the stage run; does every number come out real,
on its phrase, in its own column; do numbers run back anywhere; is the English the same words as before."""
import contextlib, io, json, os, re, shutil, sys
from pathlib import Path
WT = Path(sys.argv[1]).resolve(); PROP = Path(sys.argv[2]).resolve(); HERE = Path(__file__).resolve().parent; os.chdir(WT); sys.path.insert(0, str(WT / 'pipeline'))
import yaml
from aristotle_pipeline import stage1_archive as sa, stage1_chapters as sc, stage1_greek as sg
from aristotle_pipeline.stage1_relineate import relineate
from aristotle_pipeline.config import Manifest, SOURCES_DIR
MOVED = json.load(open(HERE / 'moved-lines.json')) if (HERE / 'moved-lines.json').exists() else {}; bad = 0
def build(work, cfgmod):
    m = Manifest.for_work(work, public=True) if (WT / 'manifests' / f'{work}-public.yaml').exists() else Manifest.for_work(work); lin = (m.data.get('greek') or {}).get('lineation'); src_ = sg.spine_source(m); spine = sg._segments(relineate(src_, SOURCES_DIR / lin), [], m) if lin else sg.parse_spine(src_, m); c = m.data['chapters']
    ch = sc.extract_chapters_explicit(spine, c['list']) if c['source'] == 'explicit' else sc.extract_chapters_grc(spine, c['grc_tei'], c.get('chapter_subtype', 'chapter'), c.get('book_subtype', 'book'), c.get('chapter_marker', 'div'), c.get('grc_book'), c.get('extra'), c.get('skip'))
    if c.get('chapter_renumber') == 'sequential':
        for n, x in enumerate(ch, 1): x['chapter'] = str(n)
    books = {b['n'] for b in m.books}; ch = [x for x in ch if x['book'] in books]; cfg = dict(m.data['english']['primary']); cfg.update(cfgmod(cfg)); return sa.build_english(m, spine, ch, cfg), cfg
words = lambda e: ' '.join(c['text'] for c in e['chunks']).split(); letters = lambda e: ''.join(words(e))      # a column may open inside a token (Mem. 450b1, "figure-(so"), which adds a space and nothing else
for work in sys.argv[3:]:
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            old, cfg = build(work, lambda c: {}); src = PROP / f"{cfg['dir']}.yaml"; rel = f"{cfg['dir']}/anchors-trial.yaml"; shutil.copy(src, SOURCES_DIR / rel)
            new, _ = build(work, lambda c: dict(anchors=rel, anchor_cuts=True, **({'moved_lines': MOVED[work]} if work in MOVED else {})))
    except Exception as e: bad += 1; print(f'{work}: STOPPED: {type(e).__name__}: {str(e)[:600]}'); continue
    E = yaml.safe_load(open(src, encoding='utf-8')); got = {f"{t.get('column') or c['column']}{t['n']}": (c, t) for c in new['chunks'] for t in c['bekker']}; miss, off = [], []
    E = [e for e in E if e.get('number') is not False]      # `number: false` only opens a column
    for e in E:
        if e['bekker'] not in got or not got[e['bekker']][1]['real']: miss.append(e['bekker']); continue
        c, t = got[e['bekker']]
        want_ = e['at'].split()[:6]; rest = c['text'][t['offset']:].split()[:len(want_)]      # the column, or the phrase, may end within six words
        if not rest or rest != want_[:len(rest)]: off.append((e['bekker'], c['text'][t['offset']:][:40], e['at'][:40]))
    back = [(c['column'], a['n'], b['n']) for c in new['chunks'] for a, b in zip(c['bekker'], c['bekker'][1:]) if (a.get('column') == b.get('column') and b['n'] <= a['n']) or b['offset'] < a['offset']]; extra = [k for k, (c, t) in got.items() if k not in {e['bekker'] for e in E}]
    same = letters(old) == letters(new); bad += bool(miss or off or not same or back and work not in MOVED)
    print(f"{work}: {len(E)} in the file, {len(E) - len(miss) - len(off)} on their phrase; missing {miss}; elsewhere {off[:4]}{'…' if len(off) > 4 else ''}; run back {back}; numbers of the stage's own {extra}; same English {same} ({len(words(new))} words)")
sys.exit(bool(bad))
