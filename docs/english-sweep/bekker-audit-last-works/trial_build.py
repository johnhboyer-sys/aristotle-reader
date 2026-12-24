"""Would the site place every number? python trial_build.py WORK READ PROPOSED|live   (repo root, pipeline's python). Runs the text stage on a copy of the manifest and the anchors held in memory; nothing in
sources/ or manifests/ is written. With the proposed file, column breaks come from the anchors (`anchor_cuts: true`), as in the works already done this way. Compares each tick with result.json."""
import json, os, re, sys, tempfile, shutil
from pathlib import Path
sys.path.insert(0, 'pipeline'); WK, R, MODE = sys.argv[1:4]; HERE = Path(__file__).resolve().parent
from aristotle_pipeline import config, stage1_archive, stage1_greek, stage1_chapters
tmp = Path(tempfile.mkdtemp()); config.BUILD_DIR = tmp
for m in (stage1_archive, stage1_greek, stage1_chapters):
    if hasattr(m, 'BUILD_DIR'): m.BUILD_DIR = tmp
man = config.Manifest.load(f'manifests/{WK}.yaml'); spine = json.loads(Path(stage1_greek.run(man)).read_text()); cc = man.data['chapters']
chs = stage1_chapters.extract_chapters_explicit(spine, cc['list']) if cc['source'] == 'explicit' else stage1_chapters.extract_chapters_grc(spine, cc['grc_tei'], cc.get('chapter_subtype', 'chapter'), cc.get('book_subtype', 'book'), cc.get('chapter_marker', 'div'), cc.get('grc_book'), cc.get('extra'), cc.get('skip'))
if cc.get('chapter_renumber') == 'sequential':
    for q, c in enumerate(chs, 1): c['chapter'] = str(q)
vb = {b['n'] for b in man.books}; chs = [c for c in chs if c['book'] in vb]; cfg = dict(man.data['english']['primary'])
if MODE != 'live': cfg['anchors'] = str((HERE / WK / 'anchors-proposed.yaml').resolve()); cfg['anchor_cuts'] = '--no-cuts' not in sys.argv      # an absolute path wins over SOURCES_DIR
import yaml
mvf = HERE / WK / 'moved-lines.yaml'
if MODE != 'live' and mvf.exists(): cfg['moved_lines'] = yaml.safe_load(mvf.read_text())['moved_lines']      # needs the pipeline of claude/ross-moved-lines
if '--whole' in sys.argv:          # what the pipeline would do if a phrase had to be found whole: a column that holds the end of one book and the start of the next is searched book by book, and
    f0 = stage1_archive._find_phrase            # "Why is it that ..." cut to four words is found in the wrong one
    stage1_archive._find_phrase = lambda text, phrase: (lambda m: m.start() if m else -1)(re.search(r'\s+'.join(re.escape(w) for w in phrase.split()), text))
cannot = []
while True:         # a column start the code cannot cut at is taken out and named; the rest must stand
    try: en = stage1_archive.build_english(man, spine, chs, cfg); break
    except ValueError as e:
        bad = re.findall(r"'(\d+[ab]1)\b", str(e))
        if not bad: raise
        import yaml; cannot += bad; f = tmp / 'anchors.yaml'; f.write_text(yaml.safe_dump([x for x in yaml.safe_load(open(cfg['anchors'])) if str(x['bekker']) not in cannot], allow_unicode=True)); cfg['anchors'] = str(f)
if cannot: print('  column starts the code cannot cut at:', cannot)
W = re.compile(r"[A-Za-z’'-]+"); words = sum(len(W.findall(c['text'])) for c in en['chunks'])
C = json.load(open(f'{R}/chapters.json'))['chapters']; allw = [w for c in C.values() for w in c['words']]; got = {}; k = 0; run = []
for c in en['chunks']:
    st = [m.start() for m in W.finditer(c['text'])]
    for t in c['bekker']: got[f"{t.get('column') or c['column']}{t['n'] % 1000}"] = (k + sum(s < t['offset'] for s in st), t['real'])
    k += len(st); run += W.findall(c['text'])
print(WK, MODE, 'words', words, 'the site has', len(allw), 'same text', [w.lower() for w in run] == [w.lower() for w in allw], '; ticks', len(got), 'estimated', sum(not v[1] for v in got.values()))
if MODE != 'live':
    res = json.load(open(HERE / WK / 'result.json')); want = {r['n']: C[r['chapter']]['base'] + r['i'] - len(W.findall(r.get('lead', ''))) for r in res if not r.get('dropped')}
    miss = [n for n in want if n not in got]; off = [(n, got[n][0] - want[n]) for n in want if n in got and got[n][0] != want[n]]; print('  proposed', len(want), 'on the proposed word', len(want) - len(miss) - len(off), '; not on the page', miss, '; elsewhere', off, '; ticks nobody proposed', [n for n in got if n not in want])
shutil.rmtree(tmp)
