"""Checks the whole placement against its sources by its own route: it shares no code with place.py, reads the site's data, Corpus
Thomisticum's file, and Isidore's pages afresh, and looks across lectures, which place.py does not.

  python3 -I check.py           (AQM_SITE and AQM_DIV set) exits 1 if anything is wrong, or if any check examined nothing
  python3 -I check.py --test    plants one fault for each check, in memory, and says which are caught"""
import collections, copy, glob, json, os, re, sys, unicodedata
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.normpath(H + '/..'); SRC = os.path.normpath(T + '/..'); SITE = os.environ.get('AQM_SITE') or sys.exit('set AQM_SITE')
def load(p):
    with open(p, encoding='utf-8') as f: return json.load(f)
def plain(s): return re.sub(r'\s+', ' ', ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if c.isalnum() or c.isspace())).strip()
squash = lambda s: re.sub(r'\s+', '', s)
LINE, ORDER, ENG, BOOK = {}, [], {}, {}
for b in range(1, 13):
    e = ''
    for s in load(f'{SITE}/Meta-book-{b:02d}.json')['segments']:
        for g in s['greek']:
            if g['text'].strip(): k = f"{s['column']}{g['n']}{g.get('sub') or ''}"; LINE[k] = g['text']; BOOK[k] = b; ORDER.append(k)
        e += ' ' + s['english']['text']
    ENG[b] = re.sub(r'\s+', ' ', e).strip()
POS = {k: i for i, k in enumerate(ORDER)}
ROWS = load(T + '/aquinas-metaphysics.json'); LAT = load(SRC + '/aquinas-latin/Meta.json'); DIV = load(os.environ['AQM_DIV'])
NOTE = re.compile(r'\[\^?[\w.]+\]|\[\[\w+\]\]')      # the site's note and line marks inside the English
def works():
    W = {}
    for d in glob.glob(SITE + '/w/*'):
        L, E = [], ''
        for f in sorted(glob.glob(d + '/*.json')):
            for s in load(f)['segments']:
                L += [f"{s['column']}{g['n']}{g.get('sub') or ''}" for g in s['greek']]; x = s.get({'EN': 'ross', 'Pol': 'ross'}.get(os.path.basename(d), 'english')) or []; E += ' ' + ' '.join(y['text'] for y in ([x] if isinstance(x, dict) else x))
        W[os.path.basename(d)] = (set(L), squash(NOTE.sub('', E)))
    return W
WORK = works(); WORK['Meta'] = (set().union(*[{f"{s['column']}{g['n']}{g.get('sub') or ''}" for s in load(f)['segments'] for g in s['greek']} for f in glob.glob(SITE + '/Meta-book-*.json')]), squash(' '.join((s.get('english') or {}).get('text', '') for f in sorted(glob.glob(SITE + '/Meta-book-*.json')) for s in load(f)['segments'])))
def ct_words():
    out = []
    def walk(x):
        if isinstance(x, dict):
            for v in x.values(): walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
        elif isinstance(x, str): out.append(x)
    walk(LAT); return squash(' '.join(out))
CT = ct_words()
def run(P, rows=ROWS):
    """P: {(book, lecture): placement}. Gives {check: [examined, [faults]]}."""
    R = collections.OrderedDict()
    def ck(name, ok, what):
        r = R.setdefault(name, [0, []]); r[0] += 1
        if not ok: r[1].append(what)
    aq = {r['n']: r for r in rows}; keys = sorted(P)
    want = sorted({(r['book'], r['lectio']) for r in rows if r['n'] != 'pr'}); ck('every lecture is placed', keys == want, 'lectures differ from the text')
    for r in rows: ck('the Latin is Corpus Thomisticum’s', squash(r['la'])[:60] in CT and squash(r['la'])[-60:] in CT, r['n'])
    seen, ids, nxt = collections.Counter(), collections.Counter(), {}
    for b in range(1, 13):                                     # Ross is cut into pieces that follow one another, book by book
        at = 0; prev = -1
        for (bb, l) in keys:
            if bb != b: continue
            p = P[bb, l]; o0 = None
            for i, (k, words, gr, conf, why) in enumerate(p['ross']):
                ck('a line of Ross stands in its book, in the Greek order', k in POS and BOOK[k] == b and POS[k] >= prev and (POS[k] > prev or i == 0), f'{b}.{l} {k}'); prev = POS.get(k, prev)
                seen[k] += 1
                if words == '=': continue
                o = ENG[b].find(words, at); ck('Ross’s words are found in order', o >= 0, f'{b}.{l} {k} {words}')
                ck('no English is lost between two lectures', i > 0 or l == min(x[1] for x in keys if x[0] == b) or (b, l - 1) not in P or P[b, l - 1].get('ross_end') is None or ENG[b].find(P[b, l - 1]['ross_end'], at) == o or p['ross'][0][0] == P[b, l - 1]['ross'][-1][0], f'{b}.{l}: {words}')
                if o >= 0: at = o
                ck('Ross’s line has its Greek', unicodedata.normalize('NFC', gr).replace("'", '’') in unicodedata.normalize('NFC', LINE.get(k, '')).replace("'", '’'), f'{b}.{l} {k} {gr}')
                ck('a doubt has a reason', conf == 'high' or (conf in ('medium', 'low') and why), f'{b}.{l} {k}')
    for k in ORDER: ck('every Greek line has its piece of Ross', seen[k] >= 1, k)
    placed = collections.Counter(); wide = collections.Counter()
    for (b, l) in keys:
        p = P[b, l]; mine = {r[0] for r in p['ross']}; lo, hi = POS[p['ross'][0][0]], POS[p['ross'][-1][0]]; cov = set(); last = -1
        # two lectures may share a line: its piece of Ross stands with the earlier one, and the later one may begin in it
        shared = ORDER[lo - 1] if (b, l - 1) in P and lo and P[b, l - 1]['ross'][-1][0] == ORDER[lo - 1] and p['starts'] and p['starts'][0]['line'] == ORDER[lo - 1] else None
        if shared: mine.add(shared); lo -= 1
        for s in p['starts']:
            ck('a start is in its lecture, with its Greek', s['line'] in mine and unicodedata.normalize('NFC', s['gr']) in unicodedata.normalize('NFC', LINE[s['line']]).replace("'", '’'), f"{b}.{l} {s['line']} {s['gr']}")
            for i in s['ids']: ids[i] += 1
            if s.get('pointer'): ck('Aquinas’s pointer is in his paragraph', s['pointer'][0] in aq and squash(s['pointer'][1]).lower() in squash(aq[s['pointer'][0]]['la']).lower(), f"{b}.{l} {s['pointer']}")
        for x in p['paras']:
            placed[x['n']] += 1; ck('a paragraph is in its own lecture', x['n'] in aq and (aq[x['n']]['book'], aq[x['n']]['lectio']) == (b, l), f"{b}.{l} n. {x['n']}")
            if not x.get('from'): continue
            f, t = POS.get(x['from'], -9), POS.get(x['to'], -9); ck('a paragraph’s lines lie in its lecture', lo <= f <= t <= hi, f"{b}.{l} n. {x['n']} {x['from']}–{x['to']}")
            ck('a paragraph goes back only when marked', x.get('back') or f >= last, f"{b}.{l} n. {x['n']}"); last = f if not x.get('back') else last
            if not x.get('sets_out'): cov |= set(range(f, t + 1))
        for u in p.get('uncovered', []): cov |= set(range(POS[u[0]], POS[u[1]] + 1))
        gap = [ORDER[i] for i in range(lo, hi + 1) if i not in cov]; ck('every line has a paragraph or a reason', not gap, f'{b}.{l}: {gap[:4]}')
        for m in p.get('marks', []):
            ck('marked words are in the Latin and in Rowan', m['la'] in aq[m['n']]['la'] and (not m.get('en') or m['en'] in aq[m['n']]['en']), f"{b}.{l} n. {m['n']} {m['la']}")
            for k, g in m['greek']: ck('marked Greek is on its line', k in WORK['Meta'][0] and (k not in LINE or plain(g) in plain(LINE[k])), f"{b}.{l} n. {m['n']} {k} {g}")
        for q in p.get('refs', []):
            ck('a reference’s Latin is in the paragraph', q['la'] in aq[q['n']]['la'], f"{b}.{l} n. {q['n']} {q['la']}")
            if q.get('work') and q.get('lines'): L, E = WORK[q['work']]; ck('a reference’s lines and English are in the work', set(q['lines']) <= L and q['cited'] in L and squash(q['en_from']) in E and squash(q['en_to']) in E, f"{b}.{l} n. {q['n']} {q['work']} {q['lines']}")
    for r in rows:
        if r['n'] != 'pr': ck('every paragraph is placed once', placed[r['n']] == 1, r['n'])
    for d in DIV:
        if d['lectio'] != 'pr': ck('every part of the draft has one start', ids[d['id']] == 1, d['id'])
    for i in ids: ck('no start has a part the draft lacks', i in KNOWN, i)
    return R
KNOWN = {d['id'] for d in DIV}
def report(R):
    bad = 0
    for n, (e, f) in R.items(): print(f"{'OK  ' if e and not f else 'FAIL'} {n}: {e} examined, {len(f)} wrong", *f[:6], sep='\n       ' if f else ' '); bad += bool(f) or not e
    return bad
def read(): return {(d['book'], d['lecture']): d for d in (load(f) for f in glob.glob(T + '/placement/[0-9]*-[0-9]*.json'))}
def tests(P0):
    A, B = (2, 1), (2, 2)
    def t(name, f, rows=None):
        P = copy.deepcopy(P0); r = copy.deepcopy(ROWS) if rows else ROWS; f(P, r) if rows else f(P); R = run(P, r); return name, R[name][1]
    par = lambda p, i=1: p['paras'][i]
    yield t('every lecture is placed', lambda P: P.pop((7, 9)))
    yield t('the Latin is Corpus Thomisticum’s', lambda P, r: r[50].update(la='Non est ita ' + r[50]['la']), 1)
    yield t('a line of Ross stands in its book, in the Greek order', lambda P: P[A]['ross'].insert(2, P[A]['ross'].pop(4)))
    yield t('Ross’s words are found in order', lambda P: P[A]['ross'][3].__setitem__(1, 'no such words'))
    yield t('no English is lost between two lectures', lambda P: P[A].update(ross_end='For the end of theoretical'))
    yield t('Ross’s line has its Greek', lambda P: P[A]['ross'][3].__setitem__(2, P[A]['ross'][9][2]))
    yield t('a doubt has a reason', lambda P: (P[A]['ross'][3].__setitem__(3, 'low'), P[A]['ross'][3].__setitem__(4, '')))
    yield t('every Greek line has its piece of Ross', lambda P: P[A]['ross'].pop(5))
    yield t('a start is in its lecture, with its Greek', lambda P: P[A]['starts'][0].update(line=P[B]['ross'][5][0]))
    yield t('Aquinas’s pointer is in his paragraph', lambda P: next(s for s in P[B]['starts'] if s.get('pointer'))['pointer'].__setitem__(1, 'quid est veritas haec'))
    yield t('a paragraph is in its own lecture', lambda P: par(P[A]).update(n=par(P[B])['n']))
    yield t('a paragraph’s lines lie in its lecture', lambda P: par(P[A], -1).update(to=P[B]['ross'][8][0]))
    yield t('a paragraph goes back only when marked', lambda P: P[4, 10]['paras'][-1].update({'from': P[4, 10]['ross'][0][0], 'back': False}))
    yield t('every line has a paragraph or a reason', lambda P: [x.update({'from': None}) for x in P[A]['paras'][-3:]])
    yield t('marked words are in the Latin and in Rowan', lambda P: P[A]['marks'][0].update(la='verba non dicta'))
    yield t('marked Greek is on its line', lambda P: P[A]['marks'][0]['greek'][0].__setitem__(1, 'οὐδαμοῦ γε'))
    yield t('a reference’s Latin is in the paragraph', lambda P: P[1, 1]['refs'][0].update(la='in libro nullo'))
    yield t('a reference’s lines and English are in the work', lambda P: next(q for q in P[1, 1]['refs'] if q.get('lines')).update(en_to='never said.'))
    yield t('every paragraph is placed once', lambda P: P[A]['paras'].pop(2))
    yield t('every part of the draft has one start', lambda P: P[A]['starts'][0]['ids'].pop())
    yield t('no start has a part the draft lacks', lambda P: P[A]['starts'][0]['ids'].append('M9:9'))
if __name__ == '__main__':
    P = read()
    if '--test' in sys.argv:
        names = list(run(P)); done = [(n, f) for n, f in tests(P)]; [print('caught' if f else 'MISSED', n, f[:1]) for n, f in done]
        left = [n for n in names if n not in {x for x, _ in done}]; print(f'{sum(bool(f) for _, f in done)} of {len(done)} planted faults caught; checks with no planted fault: {left}'); sys.exit(any(not f for _, f in done) or bool(left))
    sys.exit(bool(report(run(P))))
