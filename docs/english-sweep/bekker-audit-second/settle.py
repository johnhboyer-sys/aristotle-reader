"""The result for one translation.   python settle.py KEY AUDIT READ SOURCES      (the pipeline's python; SOURCES: sources/ of d0f86473)
Writes KEY/result.json and KEY/anchors-proposed.yaml beside this file, and checks the set as a whole. The live anchors are never read or written.
result.json counts words inside the chapter whose ENGLISH holds the number (`chapter`, `i`); `greek_chapter` is the line's own."""
import bisect, collections, json, os, re, sys
from pathlib import Path
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '../../../pipeline')]
from aristotle_pipeline import stage1_archive
from state import load, status, tally, WORKS
from check import low, agrees
K, AU, RD, SRC = sys.argv[1:5]; w_ = WORKS[K]; T, BK, V, J = load(K, AU, RD); stage1_archive.SOURCES_DIR = Path(SRC)
FIX = json.load(open(f'{H}/later.json')).get(K, {}) if os.path.exists(f'{H}/later.json') else {}       # {number: {i or words, rule, why, how}}: set by hand, each with its reason
BREAKS = json.load(open(f'{H}/later.json')).get('_breaks', {}).get(K, {})          # a column that opens on a line without a number: its page break
NOTE = re.compile(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]|\[\s*\d+\s*\]"); WRE = re.compile(r"[A-Za-z’'-]+")
prose = {f'{b}.{c}': t for (b, c), t in stage1_archive._load_prose({'dir': w_['dir'], 'books': w_['books'], 'chapter_marker': w_['marker']}).items()}; pos = {}
for b, bk in BK.items():
    for c in bk['base']:
        k = f'{b}.{c}'; m = list(WRE.finditer(NOTE.sub(lambda x: ' ' * len(x.group()), prose[k]))); W = bk['words'][bk['base'][c]:bk['base'][c] + len(bk['wst'][c])]
        assert [low(x.group()) for x in m] == [low(x) for x in W], ('the source and the built text differ', k); pos[k] = [x.start() for x in m]
def half(b, i, w):                                   # letters into word i where `w` begins: a run joined by a dash may be entered at its second part
    a = re.match(r"[A-Za-z’'-]+", w[re.search(r"[A-Za-z’'-]", w).start():]).group(); full = BK[b]['words'][i]; return 0 if low(a) == low(full) else len(full) - len(a)
rows, short = [], []
for t in T:
    n, b = t['bekker'], str(t['book']); vs = V[t['book'], n]; j = J.get((t['book'], n)); s, sent = status(t, vs, j); W = BK[b]['words']; r = {v['reader']: v for v in vs}
    if s not in ('done', 'open'): short.append((n, s)); continue
    y, m, riv, m2 = tally(vs)
    if s == 'open' and m == m2:                                   # evenly split over R7: the number stays where it stood before the move
        r7 = lambda q: sum(v['rule'] == 'R7' for v in vs if abs(v['i'] - q['i']) <= 2)
        if r7(y) > r7(riv): y, riv = riv, y
    how = 'two readers' if not sent else f'{m} of {len(vs)}' if s == 'done' else 'open'; two = other = None; near = [v for v in vs if abs(v['i'] - y['i']) <= 2]
    rule = collections.Counter(v['rule'] for v in near).most_common(1)[0][0]; y = next(v for v in near if v['i'] == y['i']); why = y['why']
    o = [v['other'] for v in near if v['other'] and abs(v['other']['i'] - y['i']) > 2]
    if s == 'open': other = riv
    if j:
        q = min(j['js'], key=lambda q: min(abs(q - y['i']), abs(q - (t['rules'] if t['rules'] is not None else y['i'])))); y = dict(i=q, w=' '.join(W[q:q + 5]), other=None); how = rule = 'John'; why = 'his tap'; o = []; other = None
    if n in FIX:
        f = FIX[n]; y = dict(f, i=f['book_i'], other=None); assert agrees(W, y['i'], low(y['w'])), (n, y); rule, why, how = f['rule'], f['why'], f['how']; o = [f['other']] if f.get('other') else []; other = f.get('open')
    if o: x = max(o, key=lambda q: sum(abs(q['i'] - z['i']) <= 2 for z in o)); two = (x, sum(abs(x['i'] - z['i']) <= 2 for z in o))
    names = list(BK[b]['base']); at = [BK[b]['base'][c] for c in names]; c = names[bisect.bisect_right(at, y['i']) - 1]; base = BK[b]['base'][c]; g = lambda q: q and dict(i=q['i'] - base, w=' '.join(W[q['i']:q['i'] + 5]), why=q.get('why'))
    text = [v['text'] for v in vs if v.get('text')]
    rows.append(dict(n=n, book=t['book'], chapter=f'{b}.{c}', greek_chapter=t['chapter'], i=y['i'] - base, half=half(b, y['i'], y['w']), rule=rule, how=how, why=why, rule_word=g(y) if two and rule in ('R4', 'R5', 'R6') else None, reader_word=g(two[0]) if two and rule in ('R4', 'R5', 'R6') else None,
        reader_votes=two and two[1], better=g(two[0]) if two and rule not in ('R4', 'R5', 'R6') else None, other=g(other), text=text or None, moved=[bool(v.get('moved')) for v in vs], free=[bool(v.get('free')) for v in vs], readers={v['reader']: v['i'] - base for v in vs}, rules_said={v['reader']: v['rule'] for v in vs},
        john=j and [q - base for q in j['js']], sent=sent, script=None if t['rules'] is None else t['rules'] - base, script_rule=t['by'], now=None if t['now'] is None else t['now'] - base, words=' '.join(W[y['i']:y['i'] + 6])))
if short: print(K, 'not finished:', len(short), short[:12]); sys.exit(1)
bad = []; ab = lambda r: BK[str(r['book'])]['base'][r['chapter'].split('.')[1]] + r['i']
back = [(p['n'], p['words'], r['n'], r['words'], ab(p) - ab(r)) for p, r in zip(rows, rows[1:]) if p['book'] == r['book'] and (ab(r), r['half']) <= (ab(p), p['half'])]
MOVES = json.load(open(f'{H}/later.json')).get('_moves', {}).get(K, {}); told = [x for x in back if x[0] in MOVES or x[2] in MOVES]; back = [x for x in back if x not in told]
if told: print('  out of order, as the translator has it:', [(x[0], x[2]) for x in told])
if back: bad.append(f'runs back or shares a word: {back}')
if len({(r['book'], r['n']) for r in rows}) != len(T) or len({r['n'] for r in rows}) != len(T): bad.append('a number twice or missing')
col = lambda n: re.match(r'\d+[ab]', n).group(); OPENS = set()
for b, bk in BK.items():
    firsts = {}
    for l, x, *_ in bk['greek']: firsts.setdefault(col(l), l)
    for c_, l in list(firsts.items())[1:]:
        if not re.fullmatch(r'\d+[ab]1', l):
            if l in BREAKS: continue
            r1 = next((r['n'] for r in rows if col(r['n']) == c_), None); print('  column opens below line 1:', c_, l, 'first number', r1); OPENS.add(r1)
def phrase(k, o):
    w = prose[k][o:].split()
    for m in range(6, 90):
        at = ' '.join(w[:m]); hits = [q for q, s in flat.items() for _ in range(s.count(at))]
        if len(hits) == 1 or m >= len(w): return at, hits
flat = {k: re.sub(r'\s+', ' ', t) for k, t in prose.items()}; out = []
for r in rows:
    k = r['chapter']; t = prose[k]; o = pos[k][r['i']] + r['half']
    while o and not r['half'] and t[o - 1] in '(\'"‘“[': o -= 1
    w = t[o:].split(); hits = []
    for m in range(6, 90):
        at = ' '.join(w[:m]); hits = [q for q, s in flat.items() for _ in range(s.count(at))]
        if len(hits) == 1 or m >= len(w): break
    if len(hits) != 1:                                # the chapter's last words, and they stand elsewhere too: start up to three words early
        st = [x.start() for x in re.finditer(r'\S+', t[:o])]
        for e in range(1, 4):
            at = ' '.join(t[st[-e]:].split()[:14])
            if sum(s.count(at) for s in flat.values()) == 1: r['early'] = e; print('  phrase starts', e, 'early:', r['n'], at); break
        else: bad.append(f"{r['n']}: no phrase found once: {' '.join(w[:12])}")
    r['at'] = at; out.append(f'- bekker: "{r["n"]}"\n  at: {json.dumps(at, ensure_ascii=False)}\n' + ('  cut: true\n' if r['n'] in OPENS else ''))
for n, x in BREAKS.items():
    W = BK[x['book']]['words']; s = x['w'].split(); at = [i for i in range(len(W)) if W[i:i + len(s)] == s]; assert len(at) == 1, x; c = next(c for c in reversed(BK[x['book']]['base']) if BK[x['book']]['base'][c] <= at[0]); p_, h_ = phrase(f"{x['book']}.{c}", pos[f"{x['book']}.{c}"][at[0] - BK[x['book']]['base'][c]]); assert len(h_) == 1
    q = next(i for i, r in enumerate(rows) if col(r['n']) == col(n)); assert ab(rows[q]) > at[0] > ab(rows[q - 1]); out.insert(q, f'- bekker: "{n}"\n  at: {json.dumps(p_, ensure_ascii=False)}\n  cut: true\n  number: false\n')
os.makedirs(f'{H}/{K}', exist_ok=True); json.dump(rows, open(f'{H}/{K}/result.json', 'w'), ensure_ascii=False, indent=0)
open(f'{H}/{K}/anchors-proposed.yaml', 'w').write(f"# PROPOSED places for the Bekker numbers of {w_['who']}'s {w_['title']} (audit of 2026-12-24, docs/english-sweep/bekker-audit-second). Nothing reads this file.\n" + ''.join(out))
print(K, len(rows), 'numbers;', len(bad), 'faults'); [print('  FAULT', x) for x in bad]
D = [abs(r['i'] - r['now']) for r in rows if r['now'] is not None]; q = lambda D: f"same {sum(v == 0 for v in D)}, 1-2 {sum(1 <= v <= 2 for v in D)}, 3-5 {sum(3 <= v <= 5 for v in D)}, 6-11 {sum(6 <= v <= 11 for v in D)}, 12-30 {sum(12 <= v <= 30 for v in D)}, over 30 {sum(v > 30 for v in D)}, furthest {max(D)}"
print('  site:', q(D)); print('  script:', q([abs(r['i'] - r['script']) for r in rows if r['script'] is not None])); print('  how:', dict(collections.Counter(r['how'] for r in rows))); print('  open:', [r['n'] for r in rows if r['how'] == 'open'])
print('  both words, by rule:', dict(collections.Counter(r['rule'] for r in rows if r['reader_word'])), '; a better word outside R4-R6:', sum(bool(r['better']) for r in rows)); print('  other text:', sum(bool(r['text']) for r in rows), '; no English or too free by two readers:', [r['n'] for r in rows if sum(r['free']) >= 2])
print('  English in a neighbouring chapter:', [(r['n'], r['greek_chapter'], r['chapter']) for r in rows if r['chapter'] != r['greek_chapter']]); print('  set out of order, by two readers:', [r['n'] for r in rows if sum(r['moved']) >= 2])
