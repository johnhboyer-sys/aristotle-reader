"""Writes anchors-NAME-proposed.yaml in the form the build reads: each phrase found exactly once in the pipeline's own prose, note marks included.
Run after settle.py, in a checkout whose pipeline has cut_at_anchors (claude/ross-moved-lines): python3 phrases.py NAME OUT HERE [--trial]"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, 'pipeline')
from aristotle_pipeline import stage1_archive, stage1_chapters, stage1_greek, stage1_ostwald
from aristotle_pipeline.config import Manifest
NAME, O, H = sys.argv[1:4]; R = json.load(open(f'{H}/result-{NAME}.json')); C = json.load(open(f'{O}/chapters.json')); FN = re.compile(r'\[\^[^\]]+\]|\[\[[^\]]+\]\]'); WRE = re.compile(r"[A-Za-z’'-]+")
STRAY = re.compile(r'fulfillment 25|collarbone 30|equitable 35|definitions 1143b|person 30|reaction 20|suchand|together 35')      # margin numbers about to come out of Ostwald's text
if NAME == 'ostwald':
    prose, *_, titles = stage1_ostwald.parse_ostwald(Path('sources/ostwald/ostwald-ethics.md')); stage1_ostwald.renumber_by_book(prose, titles, {})
elif NAME == 'peters':
    prose = stage1_archive._load_prose(next(c for c in Manifest.for_work('EN', public=True).data['english']['overlays'] if c['id'] == 'peters'))
elif NAME == 'rackham':
    from aristotle_pipeline import stage1_perseus
    prose = stage1_perseus.chapter_prose(Path('sources') / Manifest.for_work('EN', public=True).data['work']['english_source'], 'section', 'book')
else:
    from aristotle_pipeline.align.reference import default_target
    prose = default_target('EN')[1]
low = lambda w: w.lower().replace('’', "'"); at = {}
for k, c in C.items():
    b, chs = k.split('.'); P = [((int(b), int(x)), m) for x in chs.split('-') for m in WRE.finditer(FN.sub(lambda m: ' ' * len(m.group()), prose[int(b), int(x)]))]; W = c['words']; i = 0; ix = []
    for key, m in P:
        g = low(m.group())
        if low(W[i]) == g: ix.append((key, m.start())); i += 1
        else:                                                        # a word the live site cuts in two at a column break (III.1 "w" "ho")
            assert low(W[i] + W[i + 1]) == g, (k, i, W[i:i + 4], g); ix += [(key, m.start()), (key, m.start() + len(W[i]))]; i += 2
    assert i == len(W), (k, i, len(W)); at[k] = ix
hits = lambda ph: sum(len(re.findall(r'\s+'.join(re.escape(w) for w in ph.split()), t)) for t in prose.values()); out, faults, stepped = [], [], []
for r in R:
    key, o = at[r['chapter']][r['anchor']]; t = prose[key]
    def phrase(o):
        while o and t[o - 1] in '(\'"‘“[⟨*': o -= 1
        w = t[o:].split()
        for m in range(min(5, len(w)), min(40, len(w)) + 1):
            ph = ' '.join(w[:m])
            if STRAY.search(ph): return None
            if hits(ph) == 1: return ph
    ph = phrase(o)
    if ph is None:
        for d in (1, -1, 2, -2):
            k2, o2 = at[r['chapter']][r['anchor'] + d]
            if k2 == key and phrase(o2): ph = phrase(o2); stepped.append((r['n'], d)); break
    if ph is None: faults.append(r['n']); continue
    out.append(f'- bekker: "{r["n"]}"\n  at: {json.dumps(ph, ensure_ascii=False)}\n')
F = f'{H}/anchors-{NAME}-proposed.yaml'; open(F, 'w', encoding='utf-8').write(f'# PROPOSED places for the Bekker numbers of the Ethics in {NAME.title()} (docs/english-sweep/en-bekker-audit). Nothing reads this file.\n' + ''.join(out))
print(NAME, len(out), 'phrases, each once in the prose; none for', faults, '; stepped off a margin number', stepped)
if '--trial' in sys.argv:
    m = Manifest.for_work('EN', public=True); spine = stage1_greek.parse_spine(stage1_greek.spine_source(m), m); c = m.data['chapters']
    ch = stage1_chapters.extract_chapters_grc(spine, c['grc_tei'], c.get('chapter_subtype', 'chapter'), c.get('book_subtype', 'book'), c.get('chapter_marker', 'div'), c.get('grc_book'), c.get('extra'), c.get('skip')); skip = [a[7:] for a in sys.argv if a.startswith('--skip=')]
    src = Path(F).resolve()
    if skip: import yaml; E = [e for e in yaml.safe_load(open(F, encoding='utf-8')) if e['bekker'] not in skip[0].split(',')]; src = Path('/tmp') / f'trial-{NAME}.yaml'; src.write_text(yaml.safe_dump(E, allow_unicode=True), encoding='utf-8'); print(' trial without', skip)
    chunks = stage1_archive.cut_at_anchors(spine, ch, prose, str(src)); print(' landed', sum(len(p['bekker']) for v in chunks.values() for p in v))
