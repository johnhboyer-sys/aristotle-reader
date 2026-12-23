"""Move the level columns' word numbers for Smith's De anima to the corrected text.

pipeline/data/level/DA (on main) ties Greek words to Smith's by their place in the
chapter. A hyphen set right as a dash makes two words of one, so every later place
moves by one; left alone, the reader stops trusting I.3, II.8 and III.1. Safe to
run twice. Needed once, where this commit and pipeline/data/level first meet.

usage (repo root): python3 docs/english-sweep/da-smith/level.py
       (first time: ... level.py --record <old.json> writes level-shift.json)"""
import difflib, json, re, sys
from pathlib import Path

sys.path.insert(0, 'pipeline')
from aristotle_pipeline import stage1_archive

HERE = Path(__file__).parent
SHIFT = HERE / 'level-shift.json'
words = lambda t: [w.lower().replace('’', "'") for w in re.findall(r"[A-Za-z’'-]+", t)]   # the reader's resolveWords
new = {f'{b}:{c}': words(t) for (b, c), t in stage1_archive._load_prose({'dir': 'da-smith', 'books': 3, 'chapter_marker': 'part'}).items()}

if sys.argv[1:2] == ['--record']:
    old = next(v for k, v in json.load(open(sys.argv[2], encoding='utf-8')).items() if k.startswith('da-smith|'))
    out = {}
    for k in new:
        o = words(old[k])
        ops = [op for op in difflib.SequenceMatcher(None, o, new[k], autojunk=False).get_opcodes() if op[0] != 'equal']
        if ops:
            out[k] = [[i1, i2, j1, j2] for _, i1, i2, j1, j2 in ops]
    SHIFT.write_text(json.dumps({'about': 'Runs of words that differ, old [from, to) and new [from, to), by chapter.', 'chapters': out}, indent=None), encoding='utf-8')
    print(len(out), 'chapters recorded')
    sys.exit()

runs = json.loads(SHIFT.read_text(encoding='utf-8'))['chapters']


def place(k, i):
    """Old word place -> new one; a word that changed goes to the first word in its stead."""
    move = 0
    for i1, i2, j1, j2 in runs.get(k, []):
        if i < i1:
            break
        if i < i2:
            return min(j1 + i - i1, max(j1, j2 - 1))
        move = j2 - i2
    return i + move


fold = lambda w: w.lower().replace('’', "'")
for b in (1, 2, 3):
    p = Path(f'pipeline/data/level/DA/book-0{b}.json')
    raw = p.read_text(encoding='utf-8')
    d = json.loads(raw)
    A = d['t']['english']['a']
    exact = lambda rows: sum(0 <= r[4] < len(new[f'{b}:{r[3]}']) and new[f'{b}:{r[3]}'][r[4]] == fold(r[5]) for r in rows)
    if exact(A) == len(A):
        print(p.name, 'already done:', len(A), 'words in place')
        continue
    moved, split = [], 0
    for col, line, tok, ch, i, w in A:
        k = f'{b}:{ch}'
        j = place(k, i)
        if new[k][j] != fold(w):
            if new[k][j] not in fold(w).split('-'):
                sys.exit(f'{p.name}: {k} word {i} {w!r} is {new[k][j]!r} in the new text; nothing written')
            w, split = new[k][j], split + 1
        moved.append([col, line, tok, ch, j, w])
    assert exact(moved) == len(A)
    d['t']['english']['a'] = moved
    for style in (dict(ensure_ascii=False, separators=(',', ':')), dict(separators=(',', ':')), dict(ensure_ascii=False), {}):
        if json.dumps(json.loads(raw), **style) == raw.rstrip('\n'):
            break
    else:
        sys.exit(f'layout of {p}')
    p.write_text(json.dumps(d, **style) + raw[len(raw.rstrip('\n')):], encoding='utf-8')
    print(p.name, sum(a != m for a, m in zip(A, moved)), 'of', len(A), 'moved;', split, 'joined words split')
