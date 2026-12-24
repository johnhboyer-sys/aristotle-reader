"""Move the level columns' word numbers to the corrected text.

pipeline/data/level/<WORK>/book-NN.json ties Greek words to English ones by their
place in the chapter. A word added or lost moves every later place in the chapter by
one. level-shift.json holds the runs of words that changed; this applies them to the
translation they belong to. Safe to run twice. A place whose word was cut goes to the
word now standing there; none is dropped.

usage (repo root): python3 docs/english-sweep/text-faults/level.py [--check]
   (once, to write level-shift.json: ... level.py --record <old.json> <new.json> <records.json>)"""
import difflib, json, re, sys
from pathlib import Path

HERE = Path(__file__).parent
SHIFT = HERE / 'level-shift.json'
words = lambda t: [w.lower().replace('’', "'") for w in re.findall(r"[A-Za-z’'-]+", t)]   # the reader's resolveWords
fold = lambda w: w.lower().replace('’', "'")

if sys.argv[1:2] == ['--record']:
    old, new, recs = (json.load(open(p, encoding='utf-8')) for p in sys.argv[2:5])
    out = {}
    for d in sorted({r['dir'] for r in recs}):
        key = next(k for k in old if k.split('|')[0] == d)
        work = next(r['work'] for r in recs if r['dir'] == d)
        for ch in old[key]:
            if old[key][ch] == new[key][ch]:
                continue
            o, n = words(old[key][ch]), words(new[key][ch])
            ops = [[i1, i2, j1, j2, n[j1:j2]] for tag, i1, i2, j1, j2 in
                   difflib.SequenceMatcher(None, o, n, autojunk=False).get_opcodes() if tag != 'equal']
            if ops:
                out.setdefault(d, {'work': work, 'chapters': {}})['chapters'][ch] = {'was': len(o), 'now': len(n), 'runs': ops}
    SHIFT.write_text(json.dumps({'about': 'By translation and chapter: words before and after, and the runs that differ: old [from, to), new [from, to), the new words. Words are the reader\'s own ([A-Za-z\u2019\'-]+), counted from 0 in the chapter.',
                                 'translations': out}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(sum(len(v['chapters']) for v in out.values()), 'chapters recorded in', len(out), 'translations')
    sys.exit()

check = '--check' in sys.argv
sys.path.insert(0, 'pipeline')
import yaml
from aristotle_pipeline import stage1_archive


def slots():
    out = {}
    for p in sorted(Path('manifests').glob('*.yaml'), key=lambda p: '-public' not in p.name):
        for cfg in ((yaml.safe_load(p.read_text(encoding='utf-8')) or {}).get('english') or {}).values():
            for c in cfg if isinstance(cfg, list) else [cfg]:
                if isinstance(c, dict) and c.get('dir'):
                    out.setdefault(c['dir'], c)
    return out


def place(runs, i):
    """Old word place -> new one; a word that changed goes to the matching word of its run."""
    move = 0
    for i1, i2, j1, j2, _ in runs:
        if i < i1:
            break
        if i < i2:
            return min(j1 + i - i1, max(j1, j2 - 1))
        move = j2 - i2
    return i + move


cfgs, bad = slots(), 0
for d, t in json.loads(SHIFT.read_text(encoding='utf-8'))['translations'].items():
    prose = {f'{b}:{c}': words(x) for (b, c), x in stage1_archive._load_prose(dict(cfgs[d], books=cfgs[d].get('books', 1))).items()}
    for book in sorted({int(k.split(':')[0]) for k in t['chapters']}):
        p = Path(f"pipeline/data/level/{t['work']}/book-{book:02d}.json")
        if not p.exists():
            print(d, book, 'no level file')
            continue
        raw = p.read_text(encoding='utf-8')
        data = json.loads(raw)
        hit = lambda rows: sum(r[4] < len(prose.get(f'{book}:{r[3]}', [])) and prose[f'{book}:{r[3]}'][r[4]] == fold(r[5]) for r in rows)
        # the translation this slot holds is the one its words fit
        name = max(data['t'], key=lambda s: hit(data['t'][s]['a']) / max(1, len(data['t'][s]['a'])))
        A = data['t'][name]['a']
        if hit(A) == len(A):
            print(f'{d} {book} {name}: in place, {len(A)} words')
            continue
        if check:
            bad += 1
            print(f'{d} {book} {name}: {len(A) - hit(A)} of {len(A)} words out of place')
            continue
        moved, changed = [], 0
        for col, line, tok, ch, i, w in A:
            r = t['chapters'].get(f'{book}:{ch}')
            j = place(r['runs'], i) if r else i
            now = prose[f'{book}:{ch}']
            j = min(j, len(now) - 1)
            if now[j] != fold(w):
                if not (r and any(i1 <= i < i2 for i1, i2, *_ in r['runs'])):
                    sys.exit(f'{p}: {ch} word {i} {w!r} is {now[j]!r} in the new text and no run covers it; nothing written')
                w, changed = now[j], changed + 1
            moved.append([col, line, tok, ch, j, w])
        assert hit(moved) == len(A)
        data['t'][name]['a'] = moved
        for style in (dict(ensure_ascii=False, separators=(',', ':')), dict(separators=(',', ':')), dict(ensure_ascii=False), {}):
            if json.dumps(json.loads(raw), **style) == raw.rstrip('\n'):
                break
        else:
            sys.exit(f'layout of {p}')
        p.write_text(json.dumps(data, **style) + raw[len(raw.rstrip('\n')):], encoding='utf-8')
        print(f'{d} {book} {name}:', sum(a != m for a, m in zip(A, moved)), 'of', len(A), 'moved;', changed, 'on a changed word')
sys.exit(bool(bad))
