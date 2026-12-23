"""Places a lecture of Aquinas's commentary on the Metaphysics against Aristotle's Greek lines and Ross's English.

  python3 -I place.py worksheet B L             what a reader needs to place lecture B.L (to stdout)
  python3 -I place.py validate  B L [file]      check a placement file
  python3 -I place.py passage W FROM TO         lines of a work (Meta, Phys, EN, DA …) with the English near them
  python3 -I place.py find W WORDS              where words stand in the Greek or the English of a work

Made from docs/mockups/2026-11-30-commentary-compare/tools/aquinas_lecture.py, the De anima's tool. What differs: a placement
hangs on Aquinas's own words, not on the division, so that a ruling on the division changes headings and nothing here.

AQM_SITE is a folder with the site's data (https://aristotle-data.johnhboyer.com/<Work>/book-NN.json, fetched with curl):
Meta-book-01.json … Meta-book-12.json, and w/<Work>/NN.json for the works Aquinas cites. AQM_PLACE is the folder of placements
(default ../placement). AQM_DIV is the draft division (Meta.json of sources/aquinas-divisions, branch claude/gifted-hawking-miqo0s)."""
import json, os, re, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.normpath(HERE + '/..'); SRC = os.path.normpath(TOP + '/..')
SITE = os.environ.get('AQM_SITE') or sys.exit('set AQM_SITE'); PLACE = os.environ.get('AQM_PLACE') or TOP + '/placement'; DIVF = os.environ.get('AQM_DIV')
load = lambda p: json.load(open(p, encoding='utf-8'))
class Bad(Exception): pass
def need(ok, msg):
    if not ok: raise Bad(msg)
def same(s):
    """Greek for matching only: the raised stop and the accents each have two codes. Letter by letter, so places stay the same."""
    return ''.join(c if len(n := unicodedata.normalize('NFC', c)) != 1 else n for c in s).replace("'", '’')
CONF = ('high', 'medium', 'low')

# ---------- the texts ----------
def texts():
    lines, ross, marks = [], {}, {}
    for b in range(1, 13):
        raw, mk = '', []
        for s in load(f'{SITE}/Meta-book-{b:02d}.json')['segments']:
            lines += [{'key': f"{s['column']}{g['n']}{g.get('sub') or ''}", 'b': b, 'gr': g['text'].replace("'", '’')} for g in s['greek'] if g['text'].strip()]
            t = s['english']['text']; base = len(raw) + (1 if raw else 0); raw = f'{raw} {t}' if raw else t
            mk += [(f"{s['column']}{m['n']}", base + m['offset']) for m in s['english']['bekker']]
        flat = [0]
        for i, c in enumerate(raw): flat.append(flat[-1] + (0 if c.isspace() and i and raw[i - 1].isspace() else 1))
        ross[b] = re.sub(r'\s+', ' ', raw); marks[b] = [(l, flat[o]) for l, o in mk]
    need(len({x['key'] for x in lines}) == len(lines), 'two lines share a number'); return lines, ross, marks
LINES, ROSS, MARKS = texts(); IDX = {l['key']: i for i, l in enumerate(LINES)}
ROWS = load(TOP + '/aquinas-metaphysics.json'); AQ = {p['n']: p for p in ROWS}; ORDER = {p['n']: i for i, p in enumerate(ROWS)}
LECT = sorted({(p['book'], p['lectio']) for p in ROWS if p['book']})
paras_of = lambda b, l: [p['n'] for p in ROWS if (p['book'], p['lectio']) == (b, l)]
EXT = load(TOP + '/placement/lecture-starts.json')       # "B-LL": [line, first Greek words]
MOER = load(SRC + '/moerbeke/Meta.json')
def moer(b, l): return [r for r in MOER if r['book'] == f'Liber {b}' and r['lecture'] == f'Lectio {l}']
def moer_find(b, l, s): return any(s in r['la'] for r in moer(b, l))
CT = {}
for _p in ROWS: CT.setdefault((_p['book'], _p['lectio'], _p['ct_n']), []).append(_p['n'])
def key2n(k, words=None):
    """the draft's paragraph keys, "lib.lectio.n", to Cathala's numbers"""
    hits = CT[tuple(map(int, k.split('.')))]
    return next((n for n in hits if words and words in AQ[n]['la']), hits[0])
DIV = [dict(o, said=key2n(o['said'], o['la']), first=key2n(o['first'])) for o in load(DIVF) if not o['said'].startswith('pr')] if DIVF else []
def parts_of(b, l): return [o for o in DIV if o['lectio'] == f'{b}.{l}' and o['id'] != 'W']

def at_words(line, start):
    """(line index, character) where the words `start` stand in a line; they must be there once and begin a word."""
    i = IDX.get(line); need(i is not None, f'no line {line}')
    g = LINES[i]['gr']; hits = [m.start() for m in re.finditer(r'(?<![^\s<\[(†—–“«"*])' + re.escape(same(start)), same(g))]
    need(len(hits) >= 1, f'«{start}» is not in {line}: {g}'); need(len(hits) == 1, f'«{start}» is in {line} {len(hits)} times: {g}')
    return i, (0 if not re.search(r'\w', g[:hits[0]]) else hits[0])
def placement(b, l, path=None):
    p = path or f'{PLACE}/{b}-{l:02d}.json'; return load(p) if os.path.exists(p) else None
def first_pos(b, l): return at_words(*EXT[f'{b}-{l:02d}'])
def extent(b, l):
    k = LECT.index((b, l)); nx = LECT[k + 1] if k + 1 < len(LECT) and LECT[k + 1][0] == b else None
    return first_pos(b, l), (first_pos(*nx) if nx else None), nx
def all_lines(b, l):
    """every line any part of which the lecture has"""
    a, z, nx = extent(b, l); hi = (z[0] + (1 if z[1] else 0)) if z else max(i for i, x in enumerate(LINES) if x['b'] == b) + 1
    return LINES[a[0]:hi]
def own_lines(b, l):
    """The lines whose English the lecture places: those that begin inside it. (A line shared with the lecture before is that one's.)"""
    a = extent(b, l)[0]; return all_lines(b, l)[1 if a[1] else 0:]
def approx(b, key):
    i = IDX[key]; pts = sorted((IDX[k], o) for k, o in MARKS[b] if k in IDX)
    lo = max((p for p in pts if p[0] <= i), default=pts[0]); hi = min((p for p in pts if p[0] > i), default=(max(j for j, x in enumerate(LINES) if x['b'] == b) + 1, len(ROSS[b])))
    return int(lo[1] + (hi[1] - lo[1]) * (i - lo[0]) / max(1, hi[0] - lo[0]))
OPEN = '(‘[“'
def back(T, i):
    while i and (T[i - 1] in OPEN or T[i - 1] in '\'"' and (i == 1 or T[i - 2] in ' (-')): i -= 1
    return i
def ross_offsets(b, l, pl):
    """key -> offset in Ross's text of the book, for the lines the lecture places."""
    out, prev = {}, -1; T = ROSS[b]; own = own_lines(b, l); rows = pl['ross']
    need([r[0] for r in rows] == [x['key'] for x in own], f"ross: the lines are not {own[0]['key']} to {own[-1]['key']} in order: " + str(sorted({x['key'] for x in own} ^ {r[0] for r in rows})[:12]))
    for r in rows:
        need(len(r) == 5, f'ross {r[0]}: five fields wanted'); key, anchor, ev, conf, why = r
        need(conf in CONF, f'ross {key}: confidence {conf!r}'); need(ev, f'ross {key}: no evidence'); need(conf == 'high' or why, f'ross {key}: {conf} with no reason')
        g = re.findall(r'\w+', same(LINES[IDX[key]]['gr'])); lost = [w for w in re.findall(r'\w+', same(ev)) if re.search('[Ͱ-Ͽἀ-῿]', w) and w not in g]
        need(not lost, f"ross {key}: {', '.join(lost)} not on the line")
        if anchor == '=': out[key] = None; need(why, f'ross {key}: no English of its own, and no reason'); continue
        lo = prev + 1 if prev >= 0 else max(0, approx(b, own[0]['key']) - 1200)
        i = T.find(anchor, lo); need(i >= 0 and i < lo + 3500, f'ross {key}: «{anchor}» not found after the line before')
        j = T.find(anchor, i + 1); need(not (0 <= j < i + 400), f'ross {key}: «{anchor}» comes twice close together; give more words')
        need(i == 0 or not (T[i - 1].isalnum() and T[i].isalnum()), f'ross {key}: «{anchor}» begins inside a word')
        out[key] = back(T, i); prev = i
    nxt = None
    for k in reversed([r[0] for r in rows]):
        if out[k] is None: need(nxt is not None, f'ross {k}: the last line needs words'); out[k] = nxt
        nxt = out[k]
    return out

# ---------- validate ----------
def line_i(k): need(k in IDX, f'no line {k}'); return IDX[k]
def at_words_any(line, gr): need(line in IDX, f'no line {line}'); need(gr and same(gr) in same(LINES[IDX[line]]['gr']), f"«{gr}» is not in {line}: {LINES[IDX[line]]['gr']}")
def ross_start(b, l, s, off):
    """Offset of a passage's first words in Ross. The line named may be one the lecture before placed."""
    k = s['ross_line']; need(k in IDX, f'starts: no line {k}')
    if k not in off: base = max(0, approx(b, k) - 900); lim = base + 1900
    else: base = off[k]; later = sorted(v for v in off.values() if v > base); lim = later[0] if later else base + 500
    i = ROSS[b].find(s['ross_at'], base); need(0 <= i < lim, f"starts {s['line']}: Ross’s «{s['ross_at']}» is not in the English of {k}"); return i
def validate(b, l, pl):
    errs = []
    def t(f, *a):
        try: return f(*a)
        except Bad as e: errs.append(str(e))
    if (pl.get('book'), pl.get('lecture')) != (b, l): errs.append('book and lecture')
    off = t(ross_offsets, b, l, pl); ns = paras_of(b, l); all_ = all_lines(b, l); lo, hi = IDX[all_[0]['key']], IDX[all_[-1]['key']]; a0 = extent(b, l)[0]
    ids = [i for s in pl['starts'] for i in s.get('ids', [])]
    if DIV:
        want = {o['id'] for o in parts_of(b, l)}
        if sorted(ids) != sorted(want): errs.append(f'starts: ids missing, unknown, or twice: {sorted(want ^ set(ids)) or [i for i in ids if ids.count(i) > 1]}')
    seq = []
    for s in pl['starts']:
        w = s.get('line'); p = t(at_words, w, s.get('gr') or '?'); seq.append(p)
        if p and not (a0 <= p and p[0] <= hi): errs.append(f'starts {w}: outside the lecture')
        for f in ('ross_line', 'ross_at', 'moerbeke', 'conf', 'why', 'ids'):
            if f not in s: errs.append(f'starts {w}: no {f}')
        if s.get('conf') not in CONF: errs.append(f'starts {w}: conf')
        if not s.get('why'): errs.append(f'starts {w}: no reason')
        if s.get('moerbeke') and not moer_find(b, l, s['moerbeke']): errs.append(f"starts {w}: «{s['moerbeke']}» is not in Moerbeke's Latin for the lecture")
        if not s.get('ids') and not s.get('pointer'): errs.append(f'starts {w}: neither ids nor pointer')
        if s.get('pointer'):
            q = s['pointer']; n = str(q[0])
            if n not in AQ or q[1] not in AQ[n]['la']: errs.append(f'starts {w}: pointer «{q[1]}» is not in n. {n}')
    if None not in seq and any(x > y for x, y in zip(seq, seq[1:])): errs.append('starts: not in the order of the Greek: ' + ' '.join(s['line'] for s in pl['starts']))
    if None not in seq and len(set(seq)) < len(seq): errs.append('starts: two rows begin at the same words; join them (one row, all the ids)')
    if off and None not in seq:
        so = [t(ross_start, b, l, s, off) for s in pl['starts']]
        if None not in so and any(x > y for x, y in zip(so, so[1:])): errs.append('starts: Ross’s starts are not in order')
    j = hi + 1
    if off and j < len(LINES) and LINES[j]['b'] == b:
        e = pl.get('ross_end'); last = max(off.values()); i = ROSS[b].find(e, last) if e else -1
        if not e or not last <= i < last + 1200: errs.append(f"ross_end: want Ross’s first words for {LINES[j]['key']}, the line after the last")
        nx = LECT[LECT.index((b, l)) + 1]; npl = placement(*nx)
        if npl and i >= 0:
            w = t(ross_offsets, *nx, npl)
            if w and w[LINES[j]['key']] != back(ROSS[b], i): v = w[LINES[j]['key']]; errs.append(f"ross_end: the next lecture places {LINES[j]['key']} at «{ROSS[b][v:v + 40]}»")
    if [str(p['n']) for p in pl['paras']] != ns: errs.append(f'paras: want n. {ns[0]}–{ns[-1]}, each once, in order')
    prev = -1; got = set()
    for p in pl['paras']:
        n = p['n']
        if p.get('conf') not in CONF or not p.get('why'): errs.append(f'paras {n}: confidence and reason')
        if p.get('from') is None: continue
        f, z = t(line_i, p['from']), t(line_i, p.get('to'))
        if f is None or z is None: continue
        if f > z: errs.append(f"paras {n}: {p['from']} comes after {p['to']}")
        if f < lo or z > hi: errs.append(f"paras {n}: {p['from']}–{p['to']} is outside the lecture, {all_[0]['key']}–{all_[-1]['key']}")
        if p.get('sets_out'): continue
        if f < prev and not p.get('back'): errs.append(f'paras {n}: goes back before the paragraph before it')
        prev = max(prev, f) if not p.get('back') else prev; got |= set(range(f, z + 1))
    for u in pl.get('uncovered', []):
        f, z = t(line_i, u[0]), t(line_i, u[1])
        if len(u) != 3 or not u[2]: errs.append(f'uncovered {u}: want [from, to, reason]')
        elif f is not None and z is not None: got |= set(range(f, z + 1))
    miss = [LINES[i]['key'] for i in range(lo, hi + 1) if i not in got]
    if miss: errs.append(f"no paragraph covers {', '.join(miss)}: give them to the paragraph beside them, or list them in `uncovered`")
    for m in pl.get('marks', []):
        n = str(m['n']); d = AQ.get(n)
        if n not in ns: errs.append(f'marks n. {n}: not in this lecture'); continue
        if m['la'] not in d['la'] or d['la'].count(m['la']) < m.get('nth', 1): errs.append(f"marks n. {n}: «{m['la']}» is not in the Latin")
        if m.get('en') and d['en'].count(m['en']) < m.get('nth_en', 1): errs.append(f"marks n. {n}: «{m['en']}» is not in the English")
        if not m.get('greek'): errs.append(f"marks n. {n}: «{m['la']}» has no Greek")
        for x in m.get('greek', []): t(at_words_any, x[0], x[1])
    for q in pl.get('refs', []):
        n = str(q['n']); d = AQ.get(n)
        if n not in ns: errs.append(f'refs n. {n}: not in this lecture'); continue
        if q['la'] not in d['la']: errs.append(f"refs n. {n}: «{q['la']}» is not in the Latin")
        if q.get('en') and q['en'] not in d['en']: errs.append(f"refs n. {n}: «{q['en']}» is not in the English")
        if q.get('work') == 'Meta' and q.get('aristotle'):
            for x in q['aristotle']: t(at_words_any, x[0], x[1])
        elif q.get('work'): t(other, q)
        elif not q.get('why'): errs.append(f"refs n. {n}: «{q['la']}» has no work and no reason")
    if not isinstance(pl.get('doubts'), list): errs.append('doubts: a list is wanted')
    return errs

# ---------- other works ----------
ENG = {'EN': 'ross', 'Pol': 'ross'}; WORKS = 'Meta DA Phys EN GC Cael Mete Sens Mem Somn Insomn DivSomn PA GA HA MA IA Cat Int APr APo Top SE Pol Rhet Long Juv'.split(); _W = {}
def work(w):
    if w not in _W:
        need(w in WORKS, f'work {w} is not one of {" ".join(WORKS)}'); gl, en, mk, n = [], [], [], 0
        fs = [f'{SITE}/Meta-book-{b:02d}.json' for b in range(1, 15)] if w == 'Meta' else [f'{SITE}/w/{w}/{f}' for f in sorted(os.listdir(f'{SITE}/w/{w}'))]
        for f in fs:
            for s in load(f)['segments']:
                gl += [(f"{s['column']}{g['n']}{g.get('sub') or ''}", g['text'].replace("'", '’')) for g in s['greek']]; e = s.get(ENG.get(w, 'english'))
                x = e['text'] if isinstance(e, dict) else ' '.join(y['text'] for y in (e or [])); x = re.sub(r'\s+', ' ', re.sub(r'\[\^?[\w.]+\]|\[\[\w+\]\]', '', x)).strip()
                mk.append((s['column'], n)); en.append(x); n += len(x) + 1
        _W[w] = (gl, ' '.join(en), mk)
    return _W[w]
def other(q):
    gl, en, _ = work(q['work']); keys = [k for k, _ in gl]; n = q['n']; need(q.get('lines') and q.get('cited') and q.get('en_from') and q.get('en_to'), f"refs n. {n}: a work needs cited, lines, en_from, en_to"); f, z = q['lines']
    need(f in keys and z in keys, f"refs n. {n}: {q['work']} {f}–{z} not in the site's data"); i, j = keys.index(f), len(keys) - 1 - keys[::-1].index(z)
    need(i <= j <= i + 19, f'refs n. {n}: {f}–{z} is {j - i + 1} lines; at most 20'); need(q['cited'] in keys[i:j + 1], f"refs n. {n}: {q['cited']} is outside {f}–{z}")
    a = en.find(q['en_from']); need(a >= 0, f"refs n. {n}: English «{q['en_from']}» not found"); need(en.find(q['en_from'], a + 1) < 0, f"refs n. {n}: «{q['en_from']}» comes twice; give more words")
    c = en.find(q['en_to'], a); need(0 <= c < a + 3500, f"refs n. {n}: English «{q['en_to']}» not found after it"); return en[a:c + len(q['en_to'])]
def passage(w, f, z):
    gl, en, mk = work(w); keys = [k for k, _ in gl]; i, j = keys.index(f), len(keys) - 1 - keys[::-1].index(z)
    print('\n'.join(f'{k}  {g}' for k, g in gl[i:j + 1])); col = lambda k: re.match(r'\d+[ab]', k)[0]
    p = [o for c, o in mk if c == col(f)][0]; e = next((o for c, o in mk if o > max(o2 for c2, o2 in mk if c2 == col(z))), len(en))
    tot = [k for k in keys if col(k) == col(f)]; tz = [k for k in keys if col(k) == col(z)]; ps = [o for _, o in mk] + [len(en)]
    a = p + int((min(x for x in ps if x > p) - p) * tot.index(f) / len(tot)); q = [o for c, o in mk if c == col(z)][-1]; b = q + int((e - q) * (tz.index(z) + 1) / len(tz))
    print('\nEnglish near it: …' + en[max(0, a - 500):b + 500] + '…')
def find(w, s):
    gl, en, mk = work(w); fl = lambda x: ''.join(c for c in unicodedata.normalize('NFD', x.lower()) if not unicodedata.combining(c)).replace('ς', 'σ'); n = 0
    if re.search('[Ͱ-Ͽἀ-῿]', s):
        big = ''; at = []
        for i, (k, g) in enumerate(gl): x = fl(g) + ' '; at += [i] * len(x); big += x
        for m in re.finditer(re.escape(fl(s)), big):
            n += 1
            if n <= 25: i = at[m.start()]; print(gl[i][0], gl[i][1], '/', gl[min(i + 1, len(gl) - 1)][1])
    else:
        for m in re.finditer(re.escape(s), en, re.I):
            n += 1
            if n <= 25: print([c for c, o in mk if o <= m.start()][-1], '…' + en[max(0, m.start() - 90):m.end() + 90] + '…')
    print(n, 'found')

# ---------- worksheet ----------
def sections(b, l):
    """Rowan's numbered sections of Aristotle for the lesson: number, first words of the Greek Isidore sets beside it, first words of his English"""
    import html; clean = lambda x: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', x))).strip()
    s = open(f'{SRC}/aquinas-meta-rowan/la-en/Metaphysics{b}.htm', encoding='utf-8').read(); les, on, out = 0, False, []
    for r in re.split(r'<tr\b', s)[1:]:
        c = [clean('<td' + x) for x in re.split(r'<td\b', r)[1:]]; x = c[-1] if c else ''
        if re.match(r'^ARISTOTLE.S TEXT', x): les += 1; on = les == l; continue
        if x.startswith('COMMENTARY'): on = False
        m = re.match(r'^(\d+)\.\s*(.*)', x)
        if on and m and len(c) > 1: out.append((m[1], ' '.join(c[0].split()[:12]), ' '.join(m[2].split()[:9])))
    return out
def worksheet(b, l):
    al, own = all_lines(b, l), own_lines(b, l); T = ROSS[b]; last = IDX[al[-1]['key']]; P = lambda *a: print(*a)
    P(f'# Metaphysics, Book {b}, lecture {l}: {al[0]["key"]} to {al[-1]["key"]}; n. {paras_of(b, l)[0]} to {paras_of(b, l)[-1]}\n')
    P('## 1. The Greek by line' + (f' (the line {al[0]["key"]} is shared: this lecture begins in it at «{EXT[f"{b}-{l:02d}"][1]}»; the lecture before places its English, so it gets no row in `ross`)' if len(al) > len(own) else ''))
    for x in al: P(f"{x['key']}  {x['gr']}")
    if last + 1 < len(LINES) and LINES[last + 1]['b'] == b: P(f"\nthe line after the last, for `ross_end`: {LINES[last + 1]['key']}  {LINES[last + 1]['gr']}" + ('' if not extent(b, l)[1] or not extent(b, l)[1][1] else f"\n(the last line is shared: the next lecture begins in it at «{EXT[f'{b}-{l + 1:02d}'][1]}»; this lecture places its English)"))
    a = max(0, approx(b, al[0]['key']) - 700); z = min(len(T), (approx(b, LINES[last + 1]['key']) if last + 1 < len(LINES) and LINES[last + 1]['b'] == b else len(T)) + 900)
    s = T[a:z]
    for k, o in sorted(MARKS[b], key=lambda x: -x[1]):
        if a <= o < z and k in IDX: s = s[:o - a] + f'[[{k}]]' + s[o - a:]
    P(f'\n## 2. Ross (1928), somewhat more than the lecture; [[ ]] are the site’s own loose marks, not part of the text\n{s}')
    P('\n## 3. The Latin Aristotle (Moerbeke), as printed with this lecture'); [P(f"[{r['ref'] or '…'}] {r['la']}") for r in moer(b, l)]
    P('\n## 4. Rowan’s numbered sections of Aristotle: the numbers his English points to, e.g. (145). A help only: the Greek beside a number is sometimes a section out'); [P(f'{n}: {g} … / {e} …') for n, g, e in sections(b, l)]
    P('\n## 5. The draft division: every part that begins in this lecture. Give each id a start')
    for o in parts_of(b, l): P(f"{'  ' * max(0, o['depth'] - min(x['depth'] for x in parts_of(b, l)))}{o['id']} — {o['en']}\n{'  ' * max(0, o['depth'] - min(x['depth'] for x in parts_of(b, l)))}    said in n. {o['said']}: «{o['la']}»" + (f"; ibi «{o['ibi']}»" if o['ibi'] else '; no ibi') + f"; expounded from n. {o['first']}; the draft’s rough place {o['from']}" + ('; a counted member of a list' if o.get('arg') else ''))
    P('\n## 6. Aquinas, by paragraph')
    for n in paras_of(b, l): P(f"\n### n. {n}\nLATIN: {AQ[n]['la']}\nROWAN: {AQ[n]['en']}")
if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    c = sys.argv[1]
    try:
        if c == 'passage': passage(*sys.argv[2:5])
        elif c == 'find': find(sys.argv[2], ' '.join(sys.argv[3:]))
        elif c == 'worksheet': worksheet(int(sys.argv[2]), int(sys.argv[3]))
        elif c == 'validate':
            b, l = int(sys.argv[2]), int(sys.argv[3]); p = placement(b, l, sys.argv[4] if len(sys.argv) > 4 else None); need(p, 'no placement file'); e = validate(b, l, p)
            print('\n'.join(e) if e else f"OK: {len(p['ross'])} lines, {len(p['starts'])} starts, {len(p['paras'])} paragraphs, {len(p.get('marks', []))} marks, {len(p.get('refs', []))} references"); sys.exit(bool(e))
        else: sys.exit(__doc__)
    except Bad as e: sys.exit(str(e))
