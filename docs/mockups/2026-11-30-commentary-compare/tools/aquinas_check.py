"""Checks on the finished lectures (data/commentary-B-L.js, and commentary.json for Book I, lect. 1) against the sources.
It shares no code with aquinas_lecture.py, which makes them: it reads only what a reader would be shown, the site's data, Aquinas's
source file, and the division.

  AQ_SITE=<folder> python3 -I aquinas_check.py              every lecture held; fails if anything is wrong or nothing was examined
  AQ_SITE=<folder> python3 -I aquinas_check.py --selftest   breaks a copy of the data once for each check and wants that check to fail"""
import copy, glob, json, os, re, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(f'{HERE}/../../../..'); DATA = os.environ.get('AQ_DATA') or os.path.abspath(f'{HERE}/../data')
SITE = os.environ.get('AQ_SITE') or sys.exit('set AQ_SITE to the folder of the site’s data')
load = lambda p: json.load(open(p, encoding='utf-8'))
js = lambda p: json.loads(open(p, encoding='utf-8').read().split(' = ', 1)[1].rstrip().rstrip(';'))
nfc = lambda s: ''.join(unicodedata.normalize('NFC', c) for c in s).replace("'", '’')
letters = lambda s: re.sub(r'[\W_]+', '', s)           # for Smith: every letter and figure, no spaces or signs
greek = lambda s: re.sub(r'\s+', '', nfc(s))           # for the Greek: everything but the spaces
strip = lambda s: re.sub(r'<[^>]+>', '', s)
HAND = {(1, 1), (2, 16)}   # made by hand before the script; their Latin came before 'idest' was corrected to 'id est' in the source

SRC = {p['n']: p for p in load(f'{ROOT}/sources/aquinas-da/aquinas-de-anima.json')}
DIV = {o['id']: o for b in (1, 2, 3) for o in load(f'{ROOT}/sources/aquinas-da/division/berquist/out-{b}.json')}
LECT = sorted({(p['book'], p['lectio']) for p in SRC.values()})
LINES, SMITH = [], {}
for b in (1, 2, 3):
    t = []
    for s in load(f'{SITE}/DA-book-0{b}.json')['segments']:
        LINES += [(f"{s['column']}{g['n']}", g.get('sub'), nfc(g['text']), b) for g in s['greek']]; t.append(s['english']['text'])
    SMITH[b] = ' '.join(t)
FIRST = {}
for i, x in enumerate(LINES): FIRST.setdefault(x[0], i)

FIXED = {12: ('aud', 'and')}   # slips of the transcription the hand-made lect. 1 corrects and logs (data/CHANGES.md, 2026-12-02)
def held():
    out = {}
    for b, l in LECT:
        f = f'{DATA}/commentary-{b}-{l}.js'
        if (b, l) == (1, 1): out[b, l] = load(f'{DATA}/commentary.json')
        elif os.path.exists(f): out[b, l] = js(f)
    return out
lec = lambda d, k: d['lectures']['aquinas']['lectio'][str(k[1])]
def nodes(d, k):
    out = []
    def w(n, up):
        out.append((n, up))
        for c in n.get('kids', []): w(c, n)
    w(lec(d, k)['div'], None); return out
live = lambda d, k: [(n, up) for n, up in nodes(d, k) if 'start' in n]
bare = lambda s: re.findall(r'\w+', nfc(s))
def cut(line, start):
    """the character where the words of `start` first stand in a line, as the page looks for them, word by word"""
    ws, ts = bare(start), [(m.group(), m.start()) for m in re.finditer(r'\w+', nfc(line))]
    for i in range(len(ts)):
        if [t for t, _ in ts[i:i + len(ws)]] == ws: return ts[i][1] if i else 0
    return None
def linetext(d, loc): return next((x['gr'] for x in d['aristotle']['lines'] if x['loc'] == loc), None)
def smith_at(d, sm):
    o = 0; r = 0
    for x in d['aristotle']['lines']:
        r += x['loc'] == sm['loc']
        if x['loc'] == sm['loc'] and r == sm.get('row', 1):   # five numbers stand on more than one line of the site; `row` says which
            i = x['en'].find(sm['at']); return o + i if i >= 0 else None
        o += len(x['en'])
def first(d, k): return min((n for n, _ in live(d, k)), key=lambda n: (FIRST[n['from']], cut(linetext(d, n['from']) or '', n['start']) or 0))

def check_paragraphs(H, bad):
    seen = {}
    for k, d in H.items():
        for p in lec(d, k)['paras']:
            seen[p['n']] = seen.get(p['n'], 0) + 1; s = SRC.get(p['n'])
            if not s or (s['book'], s['lectio']) != k: bad(f"n. {p['n']} is in Book {k[0]}, lect. {k[1]}"); continue
            la, en = strip(p['la']), p.get('fh') or p['en']; same = (lambda a, b: a == b) if k not in HAND else (lambda a, b: letters(a).lower() == letters(b).lower())
            if not same(la, s['la']): bad(f"n. {p['n']}: the Latin is not the source's")
            if k != (1, 1) and (not same(p['en'], s['en']) or p['fh'] != p['en']): bad(f"n. {p['n']}: the English is not the source's")
            if k == (1, 1) and letters(strip(en)).lower() != letters(re.sub(r'\b%s\b' % FIXED[p['n']][0], FIXED[p['n']][1], s['en']) if p['n'] in FIXED else s['en']).lower(): bad(f"n. {p['n']}: Foster–Humphries is not the source's")
    for n, s in SRC.items():
        want = 1 if (s['book'], s['lectio']) in H else 0
        if seen.get(n, 0) != want: bad(f'n. {n} appears {seen.get(n, 0)} times')
    return sum(seen.values())

def runs(H):
    """the lectures held, in unbroken runs within a book"""
    out = []
    for i, k in enumerate(LECT):
        if k not in H: continue
        if out and out[-1][-1] == LECT[i - 1] and out[-1][-1][0] == k[0]: out[-1].append(k)
        else: out.append([k])
    return out
def check_greek(H, bad):
    n = 0
    for run in runs(H):
        got, a = '', None
        for k in run:
            d = H[k]; L = lec(d, k); ls = d['aristotle']['lines']; f = first(d, k); i0 = next(i for i, x in enumerate(ls) if x['loc'] == f['from']); c = cut(ls[i0]['gr'], f['start'])
            if c is None: bad(f'Book {k[0]}, lect. {k[1]}: «{f["start"]}» is not in {f["from"]}'); continue
            if a is None: a = (FIRST[f['from']], c)
            tail = L.get('tail'); end = len(ls)
            if tail:
                j = next((i for i, x in enumerate(ls) if x['loc'] == tail['from']), None)
                if j is not None: end = j
            got += greek(ls[i0]['gr'][c:]) + ''.join(greek(x['gr']) for x in ls[i0 + 1:end])
            if end < len(ls): got += greek(ls[end]['gr'][:cut(ls[end]['gr'], tail['start'])])
            n += len(ls)
            own = [(x['loc'], x.get('sub'), greek(x['gr'])) for x in ls]; p = FIRST[ls[0]['loc']]   # the lines are one unbroken run of the site's (430b20 stands twice there, so numbers alone will not do)
            if not any(own == [(x[0], x[1], greek(x[2])) for x in LINES[q:q + len(own)]] for q in range(p, p + 6)): bad(f'Book {k[0]}, lect. {k[1]}: lines out of order, twice, or missing')
        b, l = run[-1]; nx = LECT.index((b, l)) + 1; lastbook = nx == len(LECT) or LECT[nx][0] != b
        want = greek(LINES[a[0]][2][a[1]:]) + ''.join(greek(x[2]) for x in LINES[a[0] + 1:] if x[3] == b)
        ok = got == want if lastbook else want.startswith(got)
        if not ok:
            i = next((i for i, (x, y) in enumerate(zip(got, want)) if x != y), min(len(got), len(want))); bad(f'Book {b}, lect. {run[0][1]}–{l}: the Greek is not Aristotle’s, line for line: …{got[max(0, i - 30):i + 30]}… for …{want[max(0, i - 30):i + 30]}…')
        if run[0] in ((1, 1), (2, 1), (3, 1)) and a[0] != next(i for i, x in enumerate(LINES) if x[3] == b): bad(f'Book {b} does not begin at its first line')
    return n
def check_smith(H, bad):
    n = 0
    for run in runs(H):
        got = ''; b = run[0][0]
        for k in run:
            d = H[k]; T = ''.join(x['en'] for x in d['aristotle']['lines']); s = smith_at(d, first(d, k)['smith']); tail = lec(d, k).get('tail'); e = len(T)
            if tail: e = smith_at(d, tail['smith']); e = len(T) if e is None and tail['smith']['loc'] not in [x['loc'] for x in d['aristotle']['lines']] else e
            if s is None or e is None: bad(f'Book {k[0]}, lect. {k[1]}: a start of Smith is not in his line'); continue
            got += letters(T[s:e]); n += 1
        want = letters(SMITH[b]); i = want.find(got[:60]); last = LECT.index(run[-1]) + 1; end = last == len(LECT) or LECT[last][0] != b
        if i < 0 or not want.startswith(got, i) or (end and want[i:] != got) or (run[0][1] == 1 and i != 0):
            w = want[max(i, 0):]; j = next((j for j, (x, y) in enumerate(zip(got, w)) if x != y), min(len(got), len(w))); bad(f'Book {b}, lect. {run[0][1]}–{run[-1][1]}: Smith is not whole and in order: …{got[max(0, j - 40):j + 40]}… for …{w[max(0, j - 40):j + 40]}…')
    return n
def check_order(H, bad):
    n = 0
    for k, d in H.items():
        ls = {x['loc'] for x in d['aristotle']['lines']}; at = {}; prev = None; T = [x['loc'] for x in d['aristotle']['lines']]
        for x, up in live(d, k):
            n += 1; who = f"Book {k[0]}, lect. {k[1]}, {x['id']}"
            if x['from'] not in ls: bad(f"{who}: begins at {x['from']}, outside the lecture"); continue
            r = x.get('row', 1); c = [cut(y['gr'], x['start']) for y in d['aristotle']['lines'] if y['loc'] == x['from']]; c = c[r - 1] if r <= len(c) else None; s = smith_at(d, x['smith'])
            if c is None: bad(f"{who}: «{x['start']}» is not in {x['from']}"); continue
            if s is None: bad(f"{who}: Smith’s «{x['smith']['at']}» is not in {x['smith']['loc']}"); continue
            p = (FIRST[x['from']] + r - 1, c, s); at[id(x)] = p
            if prev and (p[:2] < prev[:2] or s < prev[2]): bad(f"{who}: begins before the part before it")
            prev = p
            if FIRST[x['to']] < FIRST[x['from']]: bad(f"{who}: ends before it begins")
            if up is not None and 'start' in up and FIRST[x['to']] > FIRST[up['to']]: bad(f"{who}: runs past the part it belongs to")
            if abs(T.index(x['smith']['loc']) - T.index(x['from'])) > 3: bad(f"{who}: Greek at {x['from']}, Smith at {x['smith']['loc']}")
    return n
def check_division(H, bad):
    n = 0; seen = {}
    for k, d in H.items():
        if k == (1, 1): continue     # its division was drawn by hand before the redraw, with ids of its own
        for x, up in nodes(d, k):
            o = DIV.get(x['id']); n += 1
            if not o: bad(f"Book {k[0]}, lect. {k[1]}: {x['id']} is not in John's division"); continue
            if any(x[f] != o[f] for f in ('la', 'en', 'said')): bad(f"{x['id']}: its words are not the division's")
            if up is not None and o['parent'] != up['id']: bad(f"{x['id']}: moved to another part")
            if 'start' in x: seen.setdefault(x['id'], []).append(k)
    for i, o in DIV.items():
        k = (o['book'], o['lectio'])
        if k in H and k != (1, 1) and o['parent'] is not None:
            above = [h for h in seen.get(i, [])]
            if above != [k] and not (not above and all((DIV[j]['book'], DIV[j]['lectio']) != k or j in tops(H, k) for j in [i])): bad(f"{i} is in {above}, not once in Book {k[0]}, lect. {k[1]}")
    return n
def tops(H, k):
    """parts that begin in the lecture but stand above the top the page shows, because the lecture is wholly inside them"""
    r = lec(H[k], k)['div']['id']; out = set(); p = DIV[r]['parent']
    while p: out.add(p); p = DIV[p]['parent']
    return out
def preamble(d, k):
    """the paragraphs before the first note: they set out the lecture, so they point to its first note but stand outside it, as in the hand-made lectures"""
    ns = min((u['paras'][0] for u in d['notes'] if u['by'] == 'aquinas' and u['paras']), default=0); return {p['n'] for p in lec(d, k)['paras'] if p['n'] < ns}
def check_cover(H, bad):
    n = 0
    for k, d in H.items():
        pre = preamble(d, k)   # a preamble may take the whole lecture's lines, so it does not count: it would hide any gap
        a = FIRST[first(d, k)['from']]; ls = [FIRST[x['loc']] for x in d['aristotle']['lines'] if FIRST[x['loc']] >= a]; got = set()
        for p in lec(d, k)['paras']:
            if p['from'] and p['to']:
                n += 1
                if FIRST[p['from']] > FIRST[p['to']]: bad(f"n. {p['n']}: its lines run backwards")
                if p['n'] in pre: continue
                got |= set(range(FIRST[p['from']], FIRST[p['to']] + 1))
        miss = [LINES[i][0] for i in ls if i not in got]
        if miss: bad(f"Book {k[0]}, lect. {k[1]}: no paragraph is placed on {', '.join(miss)}")
    return n
def check_notes(H, bad):
    n = 0
    for k, d in H.items():
        P = {p['n']: p for p in lec(d, k)['paras']}; got = []
        for u in d['notes']:
            if u['by'] != 'aquinas': continue
            n += 1; got += u['paras']
            if k != (1, 1) and (u['orig'] != '\n\n'.join(P[m]['la'] for m in u['paras']) or u['en'] != '\n\n'.join(P[m]['en'] for m in u['paras'])): bad(f"{u['id']}: its text is not its paragraphs'")
            if any(P[m]['unit'] != u['id'] for m in u['paras']): bad(f"{u['id']}: a paragraph points to another note")
        if len(got) != len(set(got)): bad(f'Book {k[0]}, lect. {k[1]}: a paragraph is in two notes')
        one = next((u['id'] for u in d['notes'] if u['by'] == 'aquinas'), None); pre = preamble(d, k)
        lost = [m for m in P if m not in got and not (m in pre and (P[m]['unit'] == one or k in HAND))]
        if lost: bad(f'Book {k[0]}, lect. {k[1]}: n. {lost} in no note')
    return n
_G = {}
def workgreek(w):
    if w not in _G: _G[w] = {f"{s['column']}{g['n']}": nfc(g['text']) for f in sorted(glob.glob(f'{SITE}/w/{w}/*.json')) for s in load(f)['segments'] for g in s['greek']}
    return _G[w]
_E = {}
def workenglish(w, k):
    if (w, k) not in _E:
        t = []
        for f in sorted(glob.glob(f'{SITE}/w/{w}/*.json')):
            for s in load(f)['segments']: e = s.get(k); t.append(e['text'] if isinstance(e, dict) else ' '.join(x['text'] for x in e or []))
        _E[w, k] = letters(re.sub(r'\[\^?[\w.]+\]|\[\[\w+\]\]', '', ' '.join(t)))
    return _E[w, k]
IN_COPYRIGHT = ('Ostwald', 'Tredennick', 'Ackrill', 'Irwin', 'Rackham')
def check_marks(H, bad):
    n = 0; T = {}
    for loc, _, g, _ in LINES: T.setdefault(loc, []).append(g)
    for k, d in H.items():
        if k in HAND: continue
        tg = d['lectures']['aquinas']['targets']
        for p in lec(d, k)['paras']:
            for m in p.get('marks', []):
                n += 1
                if m['la'] not in p['la']: bad(f"n. {p['n']}: «{m['la']}» is not in the Latin")
                if m.get('nth') and p['la'].count(m['la']) < m['nth']: bad(f"n. {p['n']}: «{m['la']}» does not stand {m['nth']} times")
                if 'en' in m and m['en'] not in p['en']: bad(f"n. {p['n']}: «{m['en']}» is not in the English")
                if not tg.get(m['k']): bad(f"n. {p['n']}: «{m['la']}» has no Greek"); continue
                for t in tg[m['k']]:
                    if not any(nfc(t['gr']) in g for g in T.get(t['loc'], [])): bad(f"n. {p['n']}: «{t['gr']}» is not in {t['loc']}")
        P = {p['n']: p for p in lec(d, k)['paras']}
        for u in d['notes']:
            for q in u.get('quotes', []):
                n += 1; p = P[q['n']]
                if (q.get('after') or q['orig']) not in p['la'] or ('en' in q and q['en'] not in p['en']): bad(f"n. {q['n']}: the words of {q['ref']} are not in the paragraph")
                if p['unit'] != u['id']: bad(f"n. {q['n']}: {q['ref']} is on another note")
                if q['ref'].startswith('De an.'):
                    for t in q['aristotle']:
                        if not any(nfc(t['gr']) in g for g in T.get(t['loc'], [])): bad(f"n. {q['n']}: «{t['gr']}» is not in {t['loc']}")
                else:
                    o = d['others'].get(q['ref']); w = re.split(r'[. ]', q['ref'])[0]
                    if not o: bad(f"n. {q['n']}: no passage for {q['ref']}"); continue
                    if any(workgreek(w).get(x['loc']) != nfc(x['gr']) for x in o['lines']) or not set(o['cited']) <= {x['loc'] for x in o['lines']}: bad(f"n. {q['n']}: {q['ref']} is not the Greek of that place")
                    if letters(o['en']) not in workenglish(w, 'ross' if w in ('EN', 'Pol') else 'english'): bad(f"n. {q['n']}: the English of {q['ref']} is not the site's")
                    if any(x in o['tr'] for x in IN_COPYRIGHT): bad(f"n. {q['n']}: {o['tr']} is in copyright")
    return n
CHECKS = [('every paragraph once, words unchanged', check_paragraphs), ('every line of the Greek once, in order', check_greek), ('every word of Smith once, in order', check_smith),
          ('starts in order, each found in its line', check_order), ("John's division unchanged, each part once", check_division), ('every line has a paragraph', check_cover),
          ('notes hold their paragraphs', check_notes), ('marks and references found where they say', check_marks)]
def run(H, only=None):
    res = []
    for name, f in CHECKS:
        if only and name != only: continue
        errs = []; n = f(H, errs.append)
        if not n: errs.append('examined nothing')
        res.append((name, n, errs))
    return res

def selftest(H):
    """break a copy once for each check; the check named must fail, and must have passed before"""
    k = next(x for x in H if x not in HAND and any(p.get('marks') for p in lec(H[x], x)['paras'])); L = lambda h: lec(h[k], k); ls = lambda h: h[k]['aristotle']['lines']
    def leaf(h): return [n for n, _ in live(h[k], k) if not n.get('kids')]
    def swap(h): a = leaf(h); a[0]['start'], a[-1]['start'] = a[-1]['start'], a[0]['start']; a[0]['from'], a[-1]['from'] = a[-1]['from'], a[0]['from']; a[0]['smith'], a[-1]['smith'] = a[-1]['smith'], a[0]['smith']
    def dup(h): p = L(h)['paras']; p.append(copy.deepcopy(p[0]))
    def ref(h):
        for x in h.values():
            for o in x.get('others', {}).values() if x is not h.get((1, 1)) else []: o['lines'][0]['gr'] += ' καὶ'; return
        L(h)['paras'][0].setdefault('marks', []).append({'k': 'zz', 'la': 'xyz'})
    def bare_line(h):
        i = FIRST[ls(h)[len(ls(h)) // 2]['loc']]
        for p in L(h)['paras']:
            if p['from'] and p['n'] not in preamble(h[k], k) and FIRST[p['from']] <= i <= FIRST[p['to']]: p.update({'from': None, 'to': None})
    n0, n1, n2, n3, n4, n5, n6, n7 = [c[0] for c in CHECKS]
    T = [(n0, 'a paragraph twice', dup), (n0, 'a paragraph dropped', lambda h: L(h)['paras'].pop(1)), (n0, 'a word of Latin changed', lambda h: L(h)['paras'][1].update(la=L(h)['paras'][1]['la'].replace(' et ', ' ac ', 1) + '')),
         (n0, 'a word of English dropped', lambda h: L(h)['paras'][1].update(en=L(h)['paras'][1]['en'].replace(' the ', ' ', 1))),
         (n1, 'a line of Greek dropped', lambda h: ls(h).pop(len(ls(h)) // 2)), (n1, 'a line of Greek twice', lambda h: ls(h).insert(3, copy.deepcopy(ls(h)[3]))), (n1, 'a word of Greek changed', lambda h: ls(h)[4].update(gr=ls(h)[4]['gr'][1:])),
         (n2, 'a word of Smith lost', lambda h: ls(h)[5].update(en=ls(h)[5]['en'].split(' ', 1)[1])), (n2, 'two lines of Smith exchanged', lambda h: (lambda a, c: (a.update(en=c['en']), c.update(en=ls(H)[5]['en'])))(ls(h)[5], ls(h)[6])),
         (n3, 'two starts exchanged', swap), (n3, 'a start in words not on its line', lambda h: leaf(h)[0].update(start='οὐκ ἔστιν ἐνταῦθα')),
         (n4, 'a part dropped', lambda h: next(n for n, _ in reversed(live(h[k], k)) if n.get('kids'))['kids'].pop()), (n4, 'a heading changed', lambda h: leaf(h)[0].update(en='Something else')),
         (n5, 'a line without a paragraph', bare_line), (n6, 'a paragraph in no note', lambda h: next(u for u in h[k]['notes'] if len(u['paras']) > 1)['paras'].pop()), (n6, 'a note short of a paragraph', lambda h: next(u for u in h[k]['notes'] if len(u['paras']) > 1).update(orig='x')),
         (n7, 'a mark on the wrong line', lambda h: next(iter(h[k]['lectures']['aquinas']['targets'].values()))[0].update(loc='435b1')), (n7, 'a passage of another work altered', ref)]
    miss = 0
    for name, what, f in T:
        h = dict(H); h[k] = copy.deepcopy(H[k])
        if f is ref: h = copy.deepcopy(H)
        f(h); before = run(H, name)[0][2]; after = run(h, name)[0][2]; ok = len(after) > len(before); miss += not ok
        print(f"{'fails as it should' if ok else 'DID NOT FAIL'}: {what} ({name})" + (f': {[e for e in after if e not in before][0][:150]}' if ok else ''))
    return miss
if __name__ == '__main__':
    H = held()
    if '--selftest' in sys.argv: sys.exit(selftest(H))
    print(f'{len(H)} of {len(LECT)} lectures held'); wrong = 0
    for name, n, errs in run(H):
        wrong += len(errs); print(f"{'ok  ' if not errs else 'FAIL'} {name} ({n} examined)"); [print('     ' + e) for e in errs[:40]]
    sys.exit(bool(wrong))
