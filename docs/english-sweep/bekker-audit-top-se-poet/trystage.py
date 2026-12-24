"""Run a proposed anchors file through the text stage of claude/ross-moved-lines, with anchor_cuts on, and say what lands.
python3 trystage.py ML WORK SRC ANCHORS OUT [MOVES.json]
  ML       that branch's pipeline/, manifests/, sources/ and corpus/greek/, unpacked in a folder of its own (it is written to)
  MOVES    {"moved_lines": [...], "extra": [{"bekker", "at", "cut", "number"}, ...]}
  OUT      prep.py's folder, for the places we mean: a number lands when its tick stands on the proposed word in its own column"""
import collections, io, json, os, re, sys, contextlib
ML, W, SRC, ANCH, O = sys.argv[1:6]; MV = json.load(open(sys.argv[6])) if len(sys.argv) > 6 else {}
sys.path.insert(0, f'{ML}/pipeline'); import yaml
from aristotle_pipeline import config, stage1_archive, stage1_greek, stage1_chapters
from aristotle_pipeline.config import Manifest
A = yaml.safe_load(open(ANCH, encoding='utf-8')); X = MV.get('extra', []); have = {e['bekker'] for e in A}
for e in X:
    if e['bekker'] in have: next(a for a in A if a['bekker'] == e['bekker']).update({k: v for k, v in e.items() if k != 'at'})
    else: A.append(e)
yaml.safe_dump(A, open(f'{ML}/sources/{SRC}/anchors-try.yaml', 'w', encoding='utf-8'), allow_unicode=True, sort_keys=False)
m = Manifest.for_work(W); cfg = m.data['english']['primary']; cfg.update(anchors=f'{SRC}/anchors-try.yaml', anchor_cuts=True)
if MV.get('moved_lines'): cfg['moved_lines'] = MV['moved_lines']
spine = json.loads(stage1_greek.run(m).read_text(encoding='utf-8')); c = m.data['chapters']
chapters = stage1_chapters.extract_chapters_grc(spine, c['grc_tei'], c.get('chapter_subtype', 'chapter'), c.get('book_subtype', 'book'), c.get('chapter_marker', 'div'), c.get('grc_book'), c.get('extra'), c.get('skip'))
chapters = [x for x in chapters if x['book'] in {b['n'] for b in m.books}]
try: en = stage1_archive.build_english(m, spine, chapters, cfg)
except ValueError as e: print('STAGE REFUSES:', str(e)[:1500]); sys.exit(1)
# where each phrase stands in the joined prose, against where its tick landed
norm = lambda s: ' '.join(s.split()); joined = ''; at = []; spans = {}
for ch in en['chunks']:
    t = ch['text']; toks = [(x.start(), x.group()) for x in re.finditer(r'\S+', t)]; spans[ch['id']] = [o for o, _ in toks]
real = {}; est = []
for ch in en['chunks']:
    for t in ch['bekker']:
        ref = f"{t.get('column') or ch['column']}{t['n']}"; (real.__setitem__(ref, (ch, t['offset'])) if t['real'] else est.append(ref))
ok, off, lost = 0, [], []
for e in A:
    if e.get('number') is False: continue
    r = real.get(e['bekker'])
    if r is None: lost.append(e['bekker']); continue
    ph = norm(e['at']).split(); got = r[0]['text'][r[1]:].split()[:len(ph)]; k = min(len(got), len(ph))
    (ok := ok + 1) if got[:k] == ph[:k] and k else off.append((e['bekker'], ' '.join(ph[:4]), ' '.join(got[:4])))
print(W, len(A), 'entries;', ok, 'land on their word; elsewhere', off, '; no tick', lost, '; estimated numbers left', est)
back = []
for ch in en['chunks']:
    ns = [t['n'] for t in sorted(ch['bekker'], key=lambda t: t['offset']) if not t.get('column')]; back += [f"{ch['column']}: {a} then {b}" for a, b in zip(ns, ns[1:]) if b <= a]
print('numbers that run back in a column:', back)
# chapter breaks: the Greek line each chapter opens on here, against prep.py's
C = json.load(open(f'{O}/chapters.json')); mine = {k: (v['greek'][0][0], v['greek'][0][2]) for k, v in C.items()}; theirs = {f"{x['book']}.{x['chapter']}": x for x in chapters}
print('chapters', len(theirs), 'keys', list(chapters[0]) if chapters else None); d = [(k, mine.get(k), theirs.get(k)) for k in dict.fromkeys(list(mine) + list(theirs)) if not (k in mine and k in theirs and mine[k][0] == f"{theirs[k].get('column')}{theirs[k].get('line') or theirs[k].get('n') or theirs[k].get('before_line')}")]
print('chapter breaks that differ from ours:', d[:6], len(d))
