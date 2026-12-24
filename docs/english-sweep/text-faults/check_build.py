"""Compare two builds (before, after) of the works these corrections touch.

The Greek and everything else must be the same byte for byte; each translation's words,
joined over the book, must be the old ones with exactly the recorded runs changed; and
every number and marker must stand on the word it stood on, or the word that took its place.

usage (repo root): python3 docs/english-sweep/text-faults/check_build.py <old dist> <new dist>
It fails when it compared nothing, and a planted slip must be caught."""
import copy, json, re, sys
from pathlib import Path

A, B = Path(sys.argv[1]), Path(sys.argv[2])
REC = [c for c in json.load(open('sources/english-corrections.json', encoding='utf-8'))['corrections'] if '(2026-12-24)' in c.get('note', '')]
ENG = {'english', 'ross', 'overlays', 'third', 'secondary', 'chapterStarts'}
flat = lambda s: re.sub(r'\s+', '', s)


def pieces(book):
    """{slot: [(segment id, piece no, text, marks)]} for every English text in a book."""
    out = {}
    def add(slot, sid, i, p):
        if isinstance(p, dict) and isinstance(p.get('text'), str):
            out.setdefault(slot, []).append((sid, i, p['text'], (p.get('markers') or []) + [dict(m, kind='bekker' if m.get('real') else 'estimate') for m in p.get('bekker') or []]))
    for s in book['segments']:
        for k in ENG - {'chapterStarts'}:
            v = s.get(k)
            if isinstance(v, dict) and 'text' not in v:
                for n, x in v.items():
                    for i, p in enumerate(x if isinstance(x, list) else [x]):
                        add(f'{k}:{n}', s['id'], i, p)
            else:
                for i, p in enumerate(v if isinstance(v, list) else [v]):
                    add(k, s['id'], i, p)
    return out


def marks(ps):
    """[(kind, n, characters before it in the whole book, spaces left out)]"""
    done, out = 0, []
    for sid, i, text, ms in ps:
        for m in ms:
            if isinstance(m.get('offset'), int):
                out.append((m.get('kind'), str(m.get('n')), sid, done + len(flat(text[:m['offset']]))))
        done += len(flat(text))
    return out


def compare(a, b, note):
    bad, words, nmarks, moved = [], 0, 0, []
    for sa, sb in zip(a['segments'], b['segments']):
        if {k: v for k, v in sa.items() if k not in ENG} != {k: v for k, v in sb.items() if k not in ENG}:
            bad.append(f'{note} {sa["id"]}: something other than the English differs')
    pa, pb = pieces(a), pieces(b)
    if set(pa) != set(pb) or len(a['segments']) != len(b['segments']):
        bad.append(f'{note}: slots or segments differ')
    for slot in pa:
        ta, tb = (flat(' '.join(p[2] for p in x)) for x in (pa[slot], pb.get(slot, [])))
        words += sum(len(p[2].split()) for p in pa[slot])
        want, n = ta, 0
        if ta != tb:
            for r in REC:
                f, t = flat(r['find']), flat(r['replace'])
                if note.startswith(r['work'] + ' ') and int(note[-2:]) == r['book'] and want.count(f) == 1 and t in tb:
                    want, n = want.replace(f, t), n + 1
            if want != tb:
                i = next((i for i, (x, y) in enumerate(zip(want, tb)) if x != y), min(len(want), len(tb)))
                bad.append(f'{note} {slot}: the text is not the old one with the recorded changes: {want[i-20:i+20]!r} {tb[i-20:i+20]!r}')
        ma, mb = marks(pa[slot]), marks(pb.get(slot, []))
        nmarks += len(ma)
        ka, kb = [(x[0], x[1]) for x in ma], [(x[0], x[1]) for x in mb]
        if ka != kb:
            bad.append(f'{note} {slot}: markers differ: ' + str([(x, y) for x, y in zip(ka, kb) if x != y][:2]) + f' {len(ka)} {len(kb)}')
            continue
        for x, y in zip(ma, mb):
            wa, wb = ta[x[3]:x[3] + 12], tb[y[3]:y[3] + 12]
            if wa != wb:
                moved.append((note, slot, x[0], x[1], x[2], wa, wb))
    return bad, words, nmarks, moved


bad, W, M, moved, books = [], 0, 0, [], 0
sample = None
for f in sorted(B.glob('*/book-*.json')):
    g = A / f.relative_to(B)
    if not g.exists():
        continue
    a, b = (json.loads(x.read_text(encoding='utf-8')) for x in (g, f))
    r = compare(a, b, f'{f.parent.name} {f.stem}')
    bad += r[0]; W += r[1]; M += r[2]; moved += r[3]; books += 1
    sample = sample or (a, b)
if not books or not W or not M:
    sys.exit('nothing was compared')
a, b = sample
c = copy.deepcopy(b)
s = next(s for s in c['segments'] if s.get('english', {}) and s['english'].get('text'))
s['english']['text'] = s['english']['text'].replace(' the ', ' thee ', 1)
if not compare(a, c, 'control')[0]:
    sys.exit('the control was not caught')
print(books, 'books,', W, 'English words,', M, 'markers; control caught')
print(len(moved), 'markers with other words after them:')
for m in moved:
    print('  ', *m)
print(len(bad), 'problems', *bad[:20], sep='\n  ')
sys.exit(bool(bad))
