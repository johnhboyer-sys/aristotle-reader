"""Any lecture of Aquinas's commentary on De anima, in the shape of data/commentary-2-16.js, for the book view (D).

  python3 -I aquinas_lecture.py worksheet B L          what a reader needs to place lecture B.L (to stdout)
  python3 -I aquinas_lecture.py validate  B L [file]   check a placement file without building
  python3 -I aquinas_lecture.py build     B L [outdir] write commentary-B-L.js (default: ../data)
  python3 -I aquinas_lecture.py passage W FROM TO      lines of another work (or DA) with the English near them
  python3 -I aquinas_lecture.py find W WORDS           where words stand in the Greek or the English of a work (or DA)
  python3 -I aquinas_lecture.py lectures               write ../data/lectures-all.js, the 56 lectures with their addresses

It generalises lecture_2_16.py. What that script held by hand (Smith's English by the Greek line, each section's start in
both, each paragraph's lines) is read from sources/aquinas-da/placement/B-LL.json, one file a lecture; the form of those
files is in the README beside them. Everything else is taken from the sources and never typed: the Greek and Smith from the
site's data, Aquinas from aquinas-de-anima.json, the division from division/berquist/out-N.json.

The site's data is read from the folder named by $AQ_SITE: DA-book-01.json, DA-book-02.json, DA-book-03.json, DA-chapters.json
(https://aristotle-data.johnhboyer.com/DA/..., fetched with curl), and w/<Work>/NN.json for the works Aquinas cites."""
import json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(f'{HERE}/../../../..')
AQD = f'{ROOT}/sources/aquinas-da'; PLACE = os.environ.get('AQ_PLACE', f'{AQD}/placement'); DATA = os.path.abspath(f'{HERE}/../data')
SITE = os.environ.get('AQ_SITE', '')
ROMAN = {1: 'I', 2: 'II', 3: 'III'}
load = lambda p: json.load(open(p, encoding='utf-8'))
class Bad(Exception): pass
def same(s):
    """Greek for matching only: the raised stop and the accents each have two codes. Letter by letter, so places stay the same."""
    return ''.join(c if len(n := unicodedata.normalize('NFC', c)) != 1 else n for c in s).replace("'", '’')
def need(ok, msg):
    if not ok: raise Bad(msg)

# ---------- the texts ----------
# Smith's text on the site has one sign, -, for the hyphen and for the dash. These are the hyphens; every other one is a dash.
HYPHEN = set('''sense-organ starting-point self-nutrition sense-organs well-being self-identical snub-nosed hard-eyed this-somewhat
self-moving self-movement self-maintenance non-sanguineous sense-perception starting-points pre-eminently Animal-itself
counter-movement re-enter broad-bosomed self-nutritive self-same self-generation ill-endowed well-endowed water-animals
land-animals over-brilliant over-loud over-bright non-liquid pre-existent air-envelope signet-ring the-acting and-being
acted-upon sense-illusion non-existence co-presence two-ness writing-tablet quasi-unity not-white half-lines
quasi-affirmation so-called last-mentioned not-working not-good soul-substance form-and and-matter'''.split())
def tidy(s):
    """Smith as the reader prints him: one space between words, curly quotation marks, a dash where the site has -."""
    s = re.sub(r'\s+', ' ', s)
    s = re.sub(r"(^|[\s(\[—-])'(?=\S)", '\\1‘', s).replace("'", '’')
    def dash(m):
        a = re.search(r'\w+$', s[max(0, m.start() - 30):m.start()]); b = re.match(r'\w+', s[m.end():m.end() + 30])
        return '-' if a and b and f'{a.group()}-{b.group()}' in HYPHEN else '—'
    return re.sub('-', dash, s)

def texts():
    """LINES: every line of De anima in the site's order; SMITH: his text by book; marks: where the site puts his line numbers."""
    lines, smith, marks = [], {}, {}
    for b in (1, 2, 3):
        raw, mk = '', []
        for s in load(f'{SITE}/DA-book-0{b}.json')['segments']:
            for g in s['greek']:
                loc = f"{s['column']}{g['n']}"
                lines.append({'key': loc + (g.get('sub') or ''), 'loc': loc, 'sub': g.get('sub'), 'b': b, 'gr': g['text'].replace("'", '’')})
            t = s['english']['text']; base = len(raw) + (1 if raw else 0)
            raw = f'{raw} {t}' if raw else t
            mk += [(f"{s['column']}{m['n']}", base + m['offset']) for m in s['english']['bekker']]
        smith[b] = tidy(raw)
        flat = [0]     # how long the text is up to each character, once its runs of space are single spaces (tidy changes nothing else in length)
        for i, c in enumerate(raw): flat.append(flat[-1] + (0 if c.isspace() and i and raw[i - 1].isspace() else 1))
        marks[b] = [(l, flat[o]) for l, o in mk]
    # a label the site uses twice with a letter on one of them only (417a30, 417a30a) keeps the bare label for the other;
    # one it uses twice with no letter (430b20, before and after 430b20a and b) gets the next letter here, for the placement files only
    seen = {}
    for x in lines:
        if x['key'] in seen: x['key'] = x['loc'] + chr(max([ord(y['sub']) for y in lines if y['loc'] == x['loc'] and y['sub']] + [96]) + 1)
        need(x['key'] not in seen, f"two lines share the key {x['key']}"); seen[x['key']] = 1
    return lines, smith, marks
LINES, SMITH, MARKS = texts() if SITE else ([], {}, {})
IDX = {l['key']: i for i, l in enumerate(LINES)}
AQ = {p['n']: p for p in load(f'{AQD}/aquinas-de-anima.json')}
DIV = [o for b in (1, 2, 3) for o in load(f'{AQD}/division/berquist/out-{b}.json')]
BY = {o['id']: o for o in DIV}
LECT = sorted({(p['book'], p['lectio']) for p in AQ.values()})
paras_of = lambda b, l: [n for n, p in sorted(AQ.items()) if (p['book'], p['lectio']) == (b, l)]
words = lambda s: re.findall(r'[^\s]+', s)

def at_words(line, start):
    """(line index, character) where the words `start` stand in a line; they must be there once and begin a word."""
    i = IDX.get(line); need(i is not None, f'no line {line}')
    g = LINES[i]['gr']; hits = [m.start() for m in re.finditer(r'(?<![^\s<\[(†—–“«])' + re.escape(same(start)), same(g))]
    need(len(hits) >= 1, f'«{start}» is not in {line}: {g}'); need(len(hits) == 1, f'«{start}» is in {line} {len(hits)} times: {g}')
    return i, (0 if not re.search(r'\w', g[:hits[0]]) else hits[0])

def placement(b, l, path=None):
    p = path or f'{PLACE}/{b}-{l:02d}.json'
    return load(p) if os.path.exists(p) else None

def starts_default(b, l):
    """The starts of a lecture's parts as the division has them: (line key, Greek) -> the ids that begin there."""
    out = {}
    for o in DIV:
        if (o['book'], o['lectio']) == (b, l):
            out.setdefault((o['from'], o['greek']), []).append(o['id'])
    # a part that begins at the same place may be quoted with more or fewer words
    merged = []
    for (loc, gr), ids in out.items():
        i = IDX[loc]; k = next((j for j in range(i, i + 4) if same(gr) in same(LINES[j]['gr']) and LINES[j]['loc'] == loc), None)
        need(k is not None, f'division: «{gr}» is not in {loc}'); pos = (k, same(LINES[k]['gr']).index(same(gr)))
        m = next((x for x in merged if x['pos'] == pos), None)
        if m: m['ids'] += ids; m['gr'] = max(m['gr'], gr, key=len)
        else: merged.append({'pos': pos, 'line': LINES[k]['key'], 'gr': gr, 'ids': list(ids)})
    return sorted(merged, key=lambda x: x['pos'])

def first_pos(b, l):
    p = placement(b, l)
    if p: return min(at_words(s['line'], s['gr']) for s in p['starts'])
    return starts_default(b, l)[0]['pos']

def extent(b, l):
    """(first position, position where the next lecture begins, or None at the end of a book)"""
    k = LECT.index((b, l)); nx = LECT[k + 1] if k + 1 < len(LECT) else None
    return first_pos(b, l), (first_pos(*nx) if nx else None), nx

def own_lines(b, l):
    """The lines a lecture places Smith against: those that begin inside it. (A line shared with the lecture before is that one's.)"""
    a, z, nx = extent(b, l)
    lo = a[0] + (1 if a[1] else 0); hi = (z[0] + (1 if z[1] else 0)) if z else len(LINES)
    if (b, l) == LECT[0]: lo = 0
    return [LINES[i] for i in range(lo, hi)]

OPEN = '(‘[“'
def back(T, i):
    """a line of the English begins with the bracket or quotation mark that opens its first words"""
    while i and T[i - 1] in OPEN: i -= 1
    return i
def smith_offsets(b, l, pl):
    """key -> offset in Smith's text of the book, for the lines the lecture places."""
    out, prev = {}, -1; mk = MARKS[b]; T = SMITH[b]; own = own_lines(b, l); rows = pl['smith']
    need([r[0] for r in rows] == [x['key'] for x in own], f"smith: the lines are not {own[0]['key']} to {own[-1]['key']} in order: " + str(sorted(set(x['key'] for x in own) ^ {r[0] for r in rows})[:12]))
    for r in rows:
        need(len(r) == 5, f'smith {r[0]}: five fields wanted'); key, anchor, ev, conf, why = r
        need(conf in ('high', 'medium', 'low'), f'smith {key}: confidence {conf!r}'); need(ev, f'smith {key}: no evidence'); need(conf == 'high' or why, f'smith {key}: {conf} with no reason')
        g = re.findall(r'\w+', same(LINES[IDX[key]]['gr'])); lost = [w for w in re.findall(r'\w+', same(ev)) if re.search('[Ͱ-Ͽἀ-῿]', w) and w not in g]
        need(not lost, f"smith {key}: {', '.join(lost)} not on the line")
        if anchor == '=': out[key] = None; need(why, f'smith {key}: no English of its own, and no reason'); continue   # no English of its own
        lo = prev + 1 if prev >= 0 else max(0, approx(b, key) - 900)
        i = T.find(anchor, lo); need(i >= 0 and i < lo + 3000, f'smith {key}: «{anchor}» not found after the line before')
        j = T.find(anchor, i + 1); need(not (0 <= j < i + 400), f'smith {key}: «{anchor}» comes twice close together; give more words')
        need(i == 0 or not (T[i - 1].isalnum() and T[i].isalnum()), f'smith {key}: «{anchor}» begins inside a word')
        out[key] = prev = back(T, i)
    nxt = None
    for k in reversed([r[0] for r in rows]):   # a line with no English of its own starts where the next one does
        if out[k] is None: need(nxt is not None, f'smith {k}: the last line needs words'); out[k] = nxt
        nxt = out[k]
    return out

def approx(b, key):
    """A rough offset in Smith for a line, from the site's marks."""
    i = IDX[key]; pts = [(IDX[k], o) for k, o in MARKS[b] if k in IDX]
    lo = max((p for p in pts if p[0] <= i), default=pts[0]); hi = min((p for p in pts if p[0] > i), default=(IDX[[x for x in LINES if x['b'] == b][-1]['key']] + 1, len(SMITH[b])))
    return int(lo[1] + (hi[1] - lo[1]) * (i - lo[0]) / max(1, hi[0] - lo[0]))

# ---------- validate ----------
def flat_quotes(s): return s
def validate(b, l, pl, quiet=False):
    errs = []
    def t(f, *a):
        try: return f(*a)
        except Bad as e: errs.append(str(e))
    off = t(smith_offsets, b, l, pl)
    ns = paras_of(b, l); inlect = {o['id'] for o in DIV if (o['book'], o['lectio']) == (b, l)}
    ids = [i for s in pl['starts'] for i in s['ids']]
    if sorted(ids) != sorted(inlect): errs.append(f'starts: ids differ from the division: {sorted(inlect ^ set(ids))}, or one is given twice')
    pos = {}
    for s in pl['starts']:
        p = t(at_words, s['line'], s['gr'])
        for f in ('smith_line', 'smith_at', 'moerbeke', 'conf', 'why'):
            if f not in s: errs.append(f"starts {s['line']}: no {f}")
        if s.get('conf') not in ('high', 'medium', 'low'): errs.append(f"starts {s['line']}: conf")
        if not s.get('why'): errs.append(f"starts {s['line']}: no reason")
        if s.get('moerbeke') and not moer_find(b, l, s['moerbeke']): errs.append(f"starts {s['line']}: «{s['moerbeke']}» is not in Moerbeke's Latin for the lecture")
        if s.get('pointer'):
            q = s['pointer']
            if q[1] not in AQ[q[0]]['la']: errs.append(f"starts {s['line']}: pointer «{q[1]}» is not in n. {q[0]}")
        for i in s['ids']: pos[i] = p
    seq = [pos.get(s['ids'][0]) for s in pl['starts']]
    if None not in seq and any(x >= y for x, y in zip(seq, seq[1:])): errs.append('starts: not in order: ' + ' '.join(s['line'] for s in pl['starts']))
    for i in ids:
        par = BY[i]['parent'] if i in BY else None
        if par in pos and pos.get(i) and pos[par] and pos[i] < pos[par]: errs.append(f'starts: {i} begins before the part it belongs to')
    if off:
        full = dict(off)
        so = [t(smith_start, b, l, s, off) for s in pl['starts']]
        if None not in so and any(x > y for x, y in zip(so, so[1:])): errs.append('starts: Smith’s starts are not in order')
    own = own_lines(b, l); j = IDX[own[-1]['key']] + 1
    if off and j < len(LINES) and LINES[j]['b'] == b:   # where the line after the lecture's last begins in Smith
        e = pl.get('smith_end'); last = max(off.values()); i = SMITH[b].find(e, last) if e else -1
        if not e or not last <= i < last + 900: errs.append(f"smith_end: want Smith’s first words for {LINES[j]['key']}, the line after the last")
        npl = placement(*LECT[LECT.index((b, l)) + 1])
        if npl and i >= 0:
            w = smith_offsets(*LECT[LECT.index((b, l)) + 1], npl)[LINES[j]['key']]
            if w != i: errs.append(f"smith_end: the next lecture places {LINES[j]['key']} at «{SMITH[b][w:w + 30]}»")
    if [p['n'] for p in pl['paras']] != ns: errs.append(f'paras: want n. {ns[0]}–{ns[-1]}, each once, in order')
    prev = -1
    for p in pl['paras']:
        if p.get('conf') not in ('high', 'medium', 'low') or not p.get('why'): errs.append(f"paras {p['n']}: confidence and reason")
        nodes = p.get('nodes') or []
        for x in nodes:
            if x not in inlect: errs.append(f"paras {p['n']}: {x} is not a part of this lecture")
        if p.get('from') is None:
            continue
        f, z = t(line_i, p['from']), t(line_i, p['to'])
        if f is None or z is None: continue
        if f > z: errs.append(f"paras {p['n']}: {p['from']} comes after {p['to']}")
        if not p.get('sets_out'):
            if f < prev: errs.append(f"paras {p['n']}: goes back before the paragraph before it")
            prev = f
    for m in pl.get('marks', []):
        if m['la'] not in AQ[m['n']]['la']: errs.append(f"marks n. {m['n']}: «{m['la']}» is not in the Latin")
        if m.get('en') and m['en'] not in AQ[m['n']]['en']: errs.append(f"marks n. {m['n']}: «{m['en']}» is not in the English")
        if m.get('en') and AQ[m['n']]['en'].count(m['en']) < m.get('nth_en', 1): errs.append(f"marks n. {m['n']}: nth_en")
        if AQ[m['n']]['la'].count(m['la']) < m.get('nth', 1): errs.append(f"marks n. {m['n']}: nth")
        for x in m['greek']:
            t(at_words_any, x[0], x[1])
    for q in pl.get('refs', []):
        if q['la'] not in AQ[q['n']]['la']: errs.append(f"refs n. {q['n']}: «{q['la']}» is not in the Latin")
        if q.get('en') and q['en'] not in AQ[q['n']]['en']: errs.append(f"refs n. {q['n']}: «{q['en']}» is not in the English")
        if q.get('work') == 'DA':
            for x in q['aristotle']: t(at_words_any, x[0], x[1])
        elif q.get('work'): t(other, q)
    return errs
def line_i(k): need(k in IDX, f'no line {k}'); return IDX[k]
def at_words_any(line, gr): need(line in IDX, f'no line {line}'); need(same(gr) in same(LINES[IDX[line]]['gr']), f"«{gr}» is not in {line}: {LINES[IDX[line]]['gr']}")

def smith_start(b, l, s, off):
    """Offset of a section's first words in Smith. The line named may be one the lecture before placed."""
    k = s['smith_line']; need(k in IDX, f'starts: no line {k}')
    if k not in off:
        pv = LECT[LECT.index((b, l)) - 1]; pp = placement(*pv); base = smith_offsets(*pv, pp).get(k) if pp and pv[0] == b else None
        if base is None: base = max(0, approx(b, k) - 700); lim = base + 1500
        else: lim = base + 400
        i = SMITH[b].find(s['smith_at'], base)
    else:
        base = off[k]; later = sorted(v for v in off.values() if v > base); lim = later[0] if later else base + 400
        i = SMITH[b].find(s['smith_at'], base)
    need(0 <= i < lim, f"starts {s['line']}: Smith’s «{s['smith_at']}» is not in the English of {k}")
    return i

MOER = load(f'{ROOT}/sources/moerbeke/DA.json')
# the file follows the older division, which begins Book III at 429a10: Book III, lect. 1–6 are its Liber 2, 25–30, and 7–18 its Liber 3, 1–12
def moer(b, l):
    if b == 3: b, l = (2, l + 24) if l <= 6 else (3, l - 6)
    return [r for r in MOER if r['book'] == f'Liber {b}' and r['lecture'] == f'Lectio {l}']
def moer_find(b, l, s): return any(s in r['la'] for r in moer(b, l))

# ---------- the passages of other works ----------
WORK = {  # id: (title, edition of the Greek, English and its year, the key of that English in the site's data)
 'Phys': ('Physics', 'Ross (Oxford 1950)', 'Hardie and Gaye (Oxford 1930)', 'english'), 'Meta': ('Metaphysics', 'Ross (Oxford 1953)', 'Ross (Oxford 1928)', 'english'),
 'EN': ('Nicomachean Ethics', 'Bywater (Oxford 1894)', 'Ross (Oxford 1925)', 'ross'), 'GC': ('On Generation and Corruption', 'Mugler (Paris 1966)', 'Joachim (Oxford 1922)', 'english'),
 'Cael': ('On the Heavens', 'Moraux (Paris 1965)', 'Stocks (Oxford 1922)', 'english'), 'Mete': ('Meteorology', 'Fobes (Cambridge, Mass. 1919)', 'Webster (Oxford 1923)', 'english'),
 'Sens': ('On Sense and Sensible Objects', 'Ross (Oxford 1955)', 'Beare (Oxford 1908)', 'english'), 'Mem': ('On Memory', 'Ross (Oxford 1955)', 'Beare (Oxford 1908)', 'english'),
 'Somn': ('On Sleep', 'Ross (Oxford 1955)', 'Beare (Oxford 1908)', 'english'), 'Insomn': ('On Dreams', 'Ross (Oxford 1955)', 'Beare (Oxford 1908)', 'english'),
 'DivSomn': ('On Divination in Sleep', 'Ross (Oxford 1955)', 'Beare (Oxford 1908)', 'english'), 'PA': ('Parts of Animals', 'Louis (Paris 1956)', 'Ogle (Oxford 1912)', 'english'),
 'GA': ('Generation of Animals', 'Drossaart Lulofs (Oxford 1965)', 'Platt (Oxford 1910)', 'english'), 'HA': ('History of Animals', 'Louis (Paris 1964–69)', 'Thompson (Oxford 1910)', 'english'),
 'MA': ('Movement of Animals', 'Jaeger (Leipzig 1913)', 'Farquharson (Oxford 1912)', 'english'), 'IA': ('Progression of Animals', 'Jaeger (Leipzig 1913)', 'Farquharson (Oxford 1912)', 'english'),
 'Cat': ('Categories', 'Minio-Paluello (Oxford 1949)', 'Edghill (Oxford 1928)', 'english'), 'Int': ('On Interpretation', 'Minio-Paluello (Oxford 1949)', 'Edghill (Oxford 1928)', 'english'),
 'APo': ('Posterior Analytics', 'Ross (Oxford 1964)', 'Mure (Oxford 1928)', 'english'), 'APr': ('Prior Analytics', 'Ross (Oxford 1964)', 'Jenkinson (Oxford 1928)', 'english'),
 'Top': ('Topics', 'Ross (Oxford 1958)', 'Pickard-Cambridge (Oxford 1928)', 'english'), 'SE': ('Sophistical Refutations', 'Ross (Oxford 1958)', 'Pickard-Cambridge (Oxford 1928)', 'english'),
 'Pol': ('Politics', 'Ross (Oxford 1957)', 'Jowett, rev. Ross (Oxford 1921)', 'ross'), 'Rhet': ('Rhetoric', 'Ross (Oxford 1959)', 'Freese (London 1926)', 'english'),
 'Long': ('On Length of Life', 'Ross (Oxford 1955)', 'Ross (Oxford 1908)', 'english'), 'Juv': ('On Youth and Old Age', 'Ross (Oxford 1955)', 'Ross (Oxford 1908)', 'english'),
}
_W = {}
def work(w):
    if w not in _W:
        need(w in WORK, f'refs: work {w} is not in the list'); gl, en = [], []
        for f in sorted(os.listdir(f'{SITE}/w/{w}')):
            for s in load(f'{SITE}/w/{w}/{f}')['segments']:
                gl += [(f"{s['column']}{g['n']}", g['text'].replace("'", '’')) for g in s['greek']]
                e = s.get(WORK[w][3]); en.append(e['text'] if isinstance(e, dict) else ' '.join(x['text'] for x in (e or [])))
        t = re.sub(r'\[\^?[\w.]+\]|\[\[\w+\]\]', '', ' '.join(en))
        t = re.sub(r"(^|[\s(\[—-])'(?=\S)", '\\1‘', re.sub(r'\s+', ' ', t)).replace("'", '’')
        _W[w] = (gl, re.sub(r'(?<=[a-z])\.(?=[A-Z])', '. ', t))
    return _W[w]
def other(q):
    """A passage of another work: its Greek by line, and the English between the first and last words named."""
    gl, en = work(q['work']); keys = [k for k, _ in gl]; f, z = q['lines']
    need(f in keys and z in keys, f"refs n. {q['n']}: {q['work']} {f}–{z} not in the site's data"); i, j = keys.index(f), len(keys) - 1 - keys[::-1].index(z)
    need(i <= j <= i + 14, f"refs n. {q['n']}: {f}–{z} is {j - i + 1} lines"); need(q['cited'] in keys[i:j + 1], f"refs n. {q['n']}: {q['cited']} is outside {f}–{z}")
    a = en.find(q['en_from']); need(a >= 0, f"refs n. {q['n']}: English «{q['en_from']}» not found"); need(en.find(q['en_from'], a + 1) < 0, f"refs n. {q['n']}: «{q['en_from']}» comes twice; give more words")
    c = en.find(q['en_to'], a); need(0 <= c < a + 2600, f"refs n. {q['n']}: English «{q['en_to']}» not found after it")
    w = WORK[q['work']]
    return {'work': w[0], 'ed': w[1], 'tr': w[2], 'cited': [q['cited']], 'lines': [{'loc': k, 'gr': g} for k, g in gl[i:j + 1]], 'en': en[a:c + len(q['en_to'])]}

# ---------- build ----------
def all_starts():
    """Where every part of the division begins: from the placements made so far, else from the division."""
    pos = {}
    for (b, l) in LECT:
        p = placement(b, l)
        for s in (p['starts'] if p else starts_default(b, l)):
            q = at_words(s['line'], s['gr']) if p else s['pos']
            for i in s['ids']: pos[i] = q
    return pos

def build(b, l, pl=None):
    pl = pl or placement(b, l); need(pl, f'no placement for {b}-{l}')
    e = validate(b, l, pl); need(not e, '; '.join(e))
    P = all_starts()
    kids = {}
    for o in DIV: kids.setdefault(o['parent'], []).append(o)
    for k in kids.values(): k.sort(key=lambda o: (P[o['id']], o['first']))
    first_lect = lambda o: (o['book'], o['lectio'])
    def inside(o): return first_lect(o) == (b, l) or any(inside(k) for k in kids.get(o['id'], []))
    def after(o):   # where the next part outside o begins
        while o:
            sib = kids[o['parent']]; i = sib.index(o)
            if i + 1 < len(sib): return P[sib[i + 1]['id']]
            o = BY.get(o['parent'])
        return None
    def rng(o):
        a, z = P[o['id']], after(o)
        end = len(LINES) - 1 if z is None else z[0] if z[1] else z[0] - 1
        return LINES[a[0]]['loc'], LINES[end]['loc']
    # paragraphs, and the parts they expound
    own = {}
    for p in pl['paras']:
        for x in p.get('nodes') or []: own.setdefault(x, []).append(p['n'])
    sets_out = {p['n'] for p in pl['paras'] if p.get('sets_out')}
    ST = {i: s for s in pl['starts'] for i in s['ids']}
    off = smith_offsets(b, l, pl)
    parts = lambda o: kids.get(o['id'], [])   # numbered arguments and other counted series are listed as parts, marked arg (John, 2026-12-04 and 12-05)
    def grey(k): f, t = rng(k); return {'id': k['id'], 'la': k['la'], 'en': k['en'], 'from': f, 'to': t, 'said': k['said'], 'lectio': k['lectio'], **({'book': k['book']} if k['book'] != b else {})}
    def node(o):
        here = first_lect(o) == (b, l); f, t = rng(o); ks = parts(o)
        x = {'id': o['id'], 'la': o['la'], 'en': o['en'], 'from': f, 'to': t, 'said': o['said']}
        if here:
            s = ST[o['id']]; sub = [node(k) if inside(k) else grey(k) for k in ks]
            go = own.get(o['id']) or next((k['go'] for k in sub if k.get('go')), None) and [next(k['go'] for k in sub if k.get('go'))[0]] or [max(o['first'], paras_of(b, l)[0])]
            x.update({'go': go, 'start': short(s['line'], s['gr']), **row(s['line']), 'smith': {'loc': LINES[IDX[s['smith_line']]]['loc'], 'at': s['smith_at'], **row(s['smith_line'])}})
            if o['ibi']: x['ibi'] = o['ibi']
        else:           # a part that began in an earlier lecture and runs on into this one
            sub = [node(k) if inside(k) else grey(k) for k in ks]; x.update({'go': [], 'begun': o['lectio']})
        if o.get('arg'): x['arg'] = True
        if sub: x['kids'] = sub
        return x
    # the top: the smallest part that holds everything the lecture expounds
    top = next(o for o in DIV if o['parent'] is None)
    while True:
        ins = [k for k in parts(top) if inside(k)]
        if len(ins) != 1 or own.get(top['id']): break
        top = ins[0]
    div = node(top)
    # sections in order: each smallest part, and a part whose own paragraphs expound lines before its first subpart
    flat = []
    def walk(x):
        if 'lectio' in x: return
        flat.append(x)
        for k in x.get('kids', []): walk(k)
    walk(div)
    secs = [x for x in flat if x['go'] and (not x.get('kids') or (own.get(x['id']) and P[x['id']] < P[x['kids'][0]['id']] and any(n not in sets_out for n in own[x['id']])))]
    if not secs: secs = [x for x in flat if x['go']][-1:]
    # one note to a section; a paragraph that sets out a division goes with the note after it
    units, seen, waiting = [], set(), []
    pof = {p['n']: p for p in pl['paras']}
    secof = {}
    for x in secs:
        for n in own.get(x['id'], []): secof.setdefault(n, []).append(x)
    unit_of = {}
    for n in paras_of(b, l):
        if n not in secof: waiting.append(n); continue
        x = secof[n][0]; last = secof[n][-1]
        u = next((u for u in units if u['id'] == x['id']), None)
        if not u: u = {'id': x['id'], 'from': x['from'], 'to': last['to'], 'ps': []}; units.append(u)
        else: u['to'] = last['to']
        k = units.index(u) + 1
        # a paragraph with no lines of its own in the middle of a section stays in it
        if u['ps'] and waiting: u['ps'] += waiting; [unit_of.__setitem__(m, k) for m in waiting]; waiting = []
        for m in waiting: unit_of[m] = k
        if len(units) > 1: u['ps'] += waiting     # before the first note it only points to it, as in the hand-made lectures
        waiting = []; u['ps'].append(n); unit_of[n] = k
    if units:
        for m in waiting: units[-1]['ps'].append(m); unit_of[m] = len(units)
    uid = lambda k: f'aq{b}-{l}-{k}'
    lem = {}
    for s in pl['starts']:
        if s.get('pointer'):
            for i in s['ids']: lem[i] = s['pointer'][1]
    # marks and references
    targets, marks, nk = {}, {}, 0
    for m in pl.get('marks', []):
        nk += 1; k = f'q{nk}'; targets[k] = [{'loc': LINES[IDX[a]]['loc'], 'gr': g} for a, g in m['greek']]
        marks.setdefault(m['n'], []).append({'k': k, 'la': m['la'], **({'en': m['en']} if m.get('en') else {}), **{f: m[f] for f in ('nth', 'nth_en') if m.get(f)}})
    quotes, others = {}, {}
    for q in pl.get('refs', []):
        if not q.get('work'): continue
        if q['work'] == 'DA':
            r = {'n': q['n'], 'ref': 'De an. ' + LINES[IDX[q['aristotle'][0][0]]]['loc'], 'orig': q['la'], 'aristotle': [{'loc': LINES[IDX[a]]['loc'], 'gr': g} for a, g in q['aristotle']]}
        else:
            r = {'n': q['n'], 'ref': f"{q['work']}. {q['cited']}" if q['work'] not in ('EN', 'GC', 'PA', 'GA', 'HA', 'MA', 'IA') else f"{q['work']} {q['cited']}", 'after': q['la']}
            others[r['ref']] = other(q)
        if q.get('en'): r['en'] = q['en']
        quotes.setdefault(unit_of[q['n']], []).append(r)
    span = lambda ps: f'n. {ps[0]}' if len(ps) == 1 else f'n. {ps[0]}–{ps[-1]}'
    notes = [{'id': uid(k), 'by': 'aquinas', 'from': u['from'], 'to': u['to'], 'lemma': cap(lem[u['id']]) + ' …' if u['id'] in lem else None,
              'lemmaNote': 'the words of Moerbeke Aquinas quotes' if u['id'] in lem else None, 'cite': f"In De an., Book {ROMAN[b]}, lect. {l}, {span(u['ps'])}",
              'status': 'full', 'lectio': str(l), 'para': u['ps'][0], 'paras': u['ps'], 'orig': '\n\n'.join(AQ[n]['la'] for n in u['ps']),
              'en': '\n\n'.join(AQ[n]['en'] for n in u['ps']), **({'quotes': quotes[k]} if k in quotes else {})} for k, u in enumerate(units, 1)]
    loc = lambda k: LINES[IDX[k]]['loc'] if k else None
    paras = [{'n': n, 'from': loc(pof[n].get('from')), 'to': loc(pof[n].get('to')), 'la': AQ[n]['la'], 'en': AQ[n]['en'], 'fh': AQ[n]['en'],
              'unit': uid(unit_of[n]) if n in unit_of else None, 'cuts': [], **({'marks': marks[n]} if n in marks else {})} for n in paras_of(b, l)]
    # Aristotle: the lines from the lecture's first to its last, each with the English that renders it
    a, z, nx = extent(b, l); hi = z[0] if z and z[1] else (z[0] - 1 if z else len(LINES) - 1)
    s0 = smith_start(b, l, pl['starts'][0], off); lo = min([a[0]] + [IDX[pl['starts'][0]['smith_line']]])
    full = {}
    if lo < IDX[own_lines(b, l)[0]['key']]:
        pv = LECT[LECT.index((b, l)) - 1]; pp = placement(*pv); need(pp, f'{b}-{l} shares a line with the lecture before, which is not placed yet'); full.update(smith_offsets(*pv, pp))
    full.update(off)
    npl = placement(*nx) if nx and nx[0] == b else None
    if npl: full.update({k: v for k, v in smith_offsets(*nx, npl).items() if k not in full})
    vals = sorted(set(full.values()))
    def piece(i):
        k = LINES[i]['key']; s = full[k]; j = i + 1
        if j < len(LINES) and LINES[j]['b'] == b and LINES[j]['key'] in full: e = full[LINES[j]['key']]
        elif j < len(LINES) and LINES[j]['b'] == b: need(pl.get('smith_end'), f'{b}-{l}: smith_end wanted, where the next lecture’s first line begins in Smith'); e = back(SMITH[b], SMITH[b].index(pl['smith_end'], s))
        else: e = len(SMITH[b])
        return SMITH[b][s:e]
    lines = [{'loc': LINES[i]['loc'], **({'sub': LINES[i]['sub']} if LINES[i]['sub'] else {}), 'gr': LINES[i]['gr'], 'en': piece(i)} for i in range(lo, hi + 1)]
    lines[-1]['en'] += ' ' if not lines[-1]['en'].endswith(' ') else ''
    tail = None
    if z and nx[0] == b and npl:
        s = npl['starts'][0]
        if z[1] or IDX[s['smith_line']] <= hi: tail = {'from': loc(s['line']), 'start': short(s['line'], s['gr']), **row(s['line']), 'smith': {'loc': loc(s['smith_line']), 'at': s['smith_at'], **row(s['smith_line'])}}
    # the page looks for a start's English inside its line: cut the words there where they run on into the next line
    def clip(x):
        sm = x.get('smith')
        if sm:
            L = [y for y in lines if y['loc'] == sm['loc']]
            if len(L) >= sm.get('row', 1):
                en = L[sm.get('row', 1) - 1]['en']
                if sm['at'] not in en:
                    w = sm['at'].split(' '); sm['at'] = next((' '.join(w[:n]) for n in range(len(w), 0, -1) if en.rstrip().endswith(' '.join(w[:n]))), '')
                    need(sm['at'] and en.count(sm['at']) == 1, f"{x.get('id', 'tail')}: its English cannot be found in {sm['loc']}: {en}")
                j = en.index(sm['at'])
                if j and en[j - 1] in OPEN: sm['at'] = en[j - 1] + sm['at']   # a bracket or quotation mark goes with the words it opens
        for k in x.get('kids', []): clip(k)
    clip(div)
    if tail: clip(tail)
    base = load(f'{DATA}/commentary.json'); chs = load(f'{SITE}/DA-chapters.json')
    ch = [c for c in chs[str(b)] if IDX[c['column'] + c['line']] <= hi]; cs = [c['chapter'] for c in ch if not any(IDX[d['column'] + d['line']] <= a[0] and IDX[d['column'] + d['line']] > IDX[c['column'] + c['line']] for d in ch)]
    rail = load(f'{HERE}/../../2026-12-05-lectio-rail/rail.json')
    out = {
     '_about': f'Book {ROMAN[b]}, lectio {l} for the D mock-up. Aristotle: Ross (Greek), J. A. Smith 1931 (English, placed by line). Aquinas: Marietti, ed. Pirotta (1959), Latin from the Corpus Thomisticum; English Foster–Humphries (1951). Division: the Berquist redraw.',
     'aristotle': {'work': 'De anima', 'book': ROMAN[b], 'chapter': cs[0] if len(cs) == 1 else f'{cs[0]}–{cs[-1]}', 'chapterTitle': '', 'lines': lines, 'sentences': [],
                   'translations': [t for t in base['aristotle']['translations'] if t['id'] == 'smith'], 'wallace': [],
                   'chapters': [{'n': int(c['chapter']), 'from': c['bekker'].split('–')[0], 'to': c['bekker'].split('–')[1]} for c in chs[str(b)]]},
     'commentators': [c for c in base['commentators'] if c['id'] == 'aquinas'],
     'notes': notes, 'lens': {'_about': '', 'words': []},
     'lectures': {'aquinas': {'_about': f'Aquinas, Book {ROMAN[b]}, lectio {l}.', 'books': base['lectures']['aquinas']['books'], 'book': b, 'open': l,
                              'lectiones': [{'l': x['l'], 'start': x['from'], 'end': x['to'], 'la': '', 'en': x['subj'], 'held': x['l'] == l} for x in rail['lectures'] if x['b'] == b],
                              'lectio': {str(l): {'paras': paras, 'div': div, 'moerbeke': [], **({'tail': tail} if tail else {})}}, 'targets': targets}},
     'others': others}
    return out
cap = lambda s: s[:1].upper() + s[1:]
def row(key):
    """{} for most lines; {'row': 2} for the second of the lines the site gives one number (416b25, 417a30, 428b20, 430b20, 434a30)"""
    i = IDX[key]; n = sum(LINES[j]['loc'] == LINES[i]['loc'] for j in range(max(0, i - 6), i + 1)); return {'row': n} if n > 1 else {}
def short(line, gr):
    """The words D cuts a shared line at: the first two or three of the section, and more if the same words stand earlier in the line."""
    w = gr.split(' '); k = 2; g = LINES[IDX[line]]['gr']; at = at_words(line, gr)[1]; bare = lambda t: re.findall(r'\w+', same(t))
    while k < len(w) and (len(' '.join(w[:k])) < 9 or any(bare(g[m.start():])[:len(bare(' '.join(w[:k])))] == bare(' '.join(w[:k])) for m in re.finditer(r"\w+", g[:at]))): k += 1
    return ' '.join(w[:k]).rstrip(',.·;·')

def var(b, l): return f'DATA{b}{l}'
def write(b, l, outdir):
    out = build(b, l); s = f'window.{var(b, l)} = ' + json.dumps(out, ensure_ascii=False) + ';\n'
    open(f'{outdir}/commentary-{b}-{l}.js', 'w', encoding='utf-8').write(s)
    L = out['lectures']['aquinas']['lectio'][str(l)]
    print(f"commentary-{b}-{l}.js: {len(out['aristotle']['lines'])} lines, {len(L['paras'])} paragraphs, {len(out['notes'])} notes, {sum(len(p.get('marks', [])) for p in L['paras'])} marks, {sum(len(n.get('quotes', [])) for n in out['notes'])} references")

# ---------- worksheet ----------
def worksheet(b, l):
    a, z, nx = extent(b, l); own = own_lines(b, l); hi = z[0] if z else len(LINES) - 1
    print(f'# Book {ROMAN[b]}, lect. {l}\n\n## Greek (site). Lines to place: {own[0]["key"]} to {own[-1]["key"]}')
    for i in range(a[0], min(hi, len(LINES) - 1) + 1):
        note = '   <- begins in the lecture before; not yours to place' if LINES[i]['key'] == LINES[a[0]]['key'] and a[1] else ''
        if z and i == z[0]: note = '   <- the next lecture begins at «' + LINES[i]['gr'][z[1]:][:30] + '»' + ('' if z[1] else '; not yours to place')
        print(LINES[i]['key'], LINES[i]['gr'] + note)
    s = max(0, approx(b, own[0]['key']) - 350); e = min(len(SMITH[b]), approx(b, own[-1]['key']) + 550); T = SMITH[b]; o = ''; p = s
    for k, m in MARKS[b]:
        if s < m < e: o += T[p:m] + f'[[{k}?]]'; p = m
    print('\n## Smith (the [[line?]] marks are the site’s, every five lines, and are loose; leave them out of anchors)\n' + o + T[p:e])
    print('\n## Moerbeke\n' + '\n'.join(f"[{r['ref']}] {r['la']}" for r in moer(b, l)))
    print('\n## Parts of the division that begin in this lecture, by where the division puts their start')
    for x in starts_default(b, l):
        print(f"\n{x['line']} «{x['gr']}»")
        for i in x['ids']:
            o = BY[i]; print(f"  {i}{' (numbered argument)' if o.get('arg') else ''} | {o['en']} | said n. {o['said']}, first n. {o['first']} | ibi: {o['ibi']} | {o['la'][:160]}")
    print('\n## Aquinas')
    for n in paras_of(b, l): print(f"\nn. {n}\nLA {AQ[n]['la']}\nEN {AQ[n]['en']}")

def any_work(w):
    if w == 'DA': return [(x['key'], x['gr']) for x in LINES], ' '.join(SMITH[b] for b in (1, 2, 3))
    return work(w)
def passage(w, f, z):
    gl, en = any_work(w); ks = [k for k, _ in gl]; [need(x in ks, f'no line {x} in {w}; near it: ' + ', '.join(k for k in ks if k.startswith(x[:-1]))[:200]) for x in (f, z)]; i, j = ks.index(f), ks.index(z)
    for k, g in gl[i:j + 1]: print(k, g)
    a, c = (int(len(en) * x / len(gl)) for x in (i, j + 1)); print('\nEnglish, somewhere near (widen the lines if you do not see it):\n…' + en[max(0, a - 1800):c + 1800] + '…')
def find(w, q):
    gl, en = any_work(w); bare = lambda t: ''.join(c for c in unicodedata.normalize('NFD', t.lower()) if not unicodedata.combining(c)); n = 0
    for k, (loc, g) in enumerate(gl):
        run = g + ' ' + (gl[k + 1][1] if k + 1 < len(gl) else '')
        if bare(q) in bare(run) and bare(run).index(bare(q)) < len(bare(g)): print(loc, g); n += 1
        if n > 25: break
    for m in list(re.finditer(re.escape(q), en, re.I))[:12]: print(f'[English, {100 * m.start() // len(en)}% of the way, near {gl[int(len(gl) * m.start() / len(en))][0]}] …{en[max(0, m.start() - 160):m.end() + 200]}…')

if __name__ == '__main__':
    need(SITE, 'set AQ_SITE to the folder of the site’s data'); cmd = sys.argv[1]
    if cmd == 'lectures':
        rail = load(f'{HERE}/../../2026-12-05-lectio-rail/rail.json')['lectures']
        for x in rail:
            f = 'commentary.js' if (x['b'], x['l']) == (1, 1) else f"commentary-{x['b']}-{x['l']}.js"; ok = os.path.exists(f'{DATA}/{f}')
            n = 'aq-1' if (x['b'], x['l']) == (1, 1) else f"aq{x['b']}-{x['l']}-1"
            x.update({'href': f"#by=aquinas&note={n}&n={x['n0']}" if ok else None, 'file': f if ok else None, 'var': 'DATA' if f == 'commentary.js' else var(x['b'], x['l'])})
        open(f'{DATA}/lectures-all.js', 'w', encoding='utf-8').write('window.LECTURES = ' + json.dumps(rail, ensure_ascii=False) + ';\n'); print(sum(1 for x in rail if x['file']), 'of', len(rail), 'lectures held')
        sys.exit()
    if cmd == 'passage': passage(*sys.argv[2:5]); sys.exit()
    if cmd == 'find': find(sys.argv[2], ' '.join(sys.argv[3:])); sys.exit()
    b, l = int(sys.argv[2]), int(sys.argv[3])
    if cmd == 'worksheet': worksheet(b, l)
    elif cmd == 'validate':
        e = validate(b, l, placement(b, l, sys.argv[4] if len(sys.argv) > 4 else None)); 
        p = placement(b, l, sys.argv[4] if len(sys.argv) > 4 else None) or {}
        print('\n'.join(e) if e else f"OK: {len(p['smith'])} lines, {len(p['starts'])} starts, {len(p['paras'])} paragraphs, {len(p.get('marks', []))} marks, {len(p.get('refs', []))} references"); sys.exit(bool(e))
    elif cmd == 'build': write(b, l, sys.argv[4] if len(sys.argv) > 4 else DATA)
    else: sys.exit(__doc__)
