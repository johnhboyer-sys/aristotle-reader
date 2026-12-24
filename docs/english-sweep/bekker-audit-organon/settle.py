"""The audit's result for one translation. python3 settle.py WORK OUT READ [--books 1]      (needs PyYAML and the repo's pipeline; run at the root)
A number's place, in this order: John's ruling; the word both blind readers prefer to R3's; the word two blind readers share; a deciding reader's word, once a further
blind reader (d) comes to it too; else three of five readers (a, b, the decider, d, e). Where a better word than the rules' was offered, both are kept: rule_word, reader_word.
Writes <WORK>/result.json and <WORK>/anchors-proposed.yaml beside this file, and checks the set as a whole. The live anchors file is read, never written."""
import collections, glob, json, os, re, sys
sys.path.insert(0, 'pipeline'); H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import yaml
from aristotle_pipeline import stage1_archive
from works import W as WORKS
from check import low, agrees
K, O, R = sys.argv[1:4]; w_ = WORKS[K]; B = sys.argv[sys.argv.index('--books') + 1] if '--books' in sys.argv else None
C = json.load(open(f'{O}/chapters.json')); T = [t for t in json.load(open(f'{O}/ticks.json')) if not B or t['chapter'][0] in B]; F = {}
for f in glob.glob(f'{O}/first-*.json'): F.update({x['n']: x for x in json.load(open(f))})
def answers(pat):
    Y = {}
    for f in sorted(glob.glob(f'{R}/answers/{pat}')): Y.update({x['n']: x for x in json.load(open(f))})
    return Y
third, D, E = answers('t*-c.json'), answers('d*-d.json'), answers('e*-e.json'); P6, P7 = answers('f*-f.json'), answers('f*-g.json'); Q1, Q2 = answers('r*-o.json'), answers('r*-s.json'); need = {t['bekker'] for t in T if F[t['bekker']]['third']}; assert need <= set(third), ('a number that needs a third reader has none', need - set(third))
FIX = json.load(open(f'{H}/{K}/later.json')) if os.path.exists(f'{H}/{K}/later.json') else {}         # {number: {i, w, rule, why, how}}, each with its reason
WRE = re.compile(r"[A-Za-z’'-]+"); prose = {f'{b}.{c}': t for (b, c), t in stage1_archive._load_prose({'dir': w_['dir'], 'books': w_['books'], 'chapter_marker': w_['marker']}).items()}; pos = {}
for k in C:
    m = [x for x in WRE.finditer(prose[k])]; assert [low(x.group()) for x in m] == [low(w) for w in C[k]['words']], ('the source text and the built text differ', k); pos[k] = [x.start() for x in m]
def part(k, i, w):                                  # letters into word i where `w` begins: a run joined by a dash may be entered at its second part
    a = re.match(r"[A-Za-z’'-]+", w[re.search(r"[A-Za-z’'-]", w).start():]).group(); full = C[k]['words'][i]; return 0 if low(a) == low(full) else len(full) - len(a)
rows, lone, wait = [], [], []
def carry(V, script):
    near = lambda v: [q for q in V if abs(q['i'] - v['i']) <= 2]; best = max(V, key=lambda v: (len(near(v)), sum(q['i'] == v['i'] for q in V), v['i'] == script)); rest = [q for q in V if q not in near(best)]
    return best, len(near(best)), (max(rest, key=lambda v: (sum(abs(q['i'] - v['i']) <= 2 for q in rest), v['i'] == script)) if rest else None)
for t in T:
    n, k = t['bekker'], t['chapter']; x = F[n]; a, b = x['a'], x['b']; W = C[k]['words']; split = None; oa, ob = a.get('objection'), b.get('objection'); word = None
    if x['r3'] is not None: o = oa if oa['i'] == x['r3'] else ob; base = b if b['i'] == t['rules'] else a; y = dict(o, rule='R3'); how = 'two, over R3'; word = (base, o)
    elif x['third']:
        c = third[n]; y = c; how = 'third'; word = (c, c['better']) if c.get('better') else None
        if n not in D: lone.append(n)
        elif abs(D[n]['i'] - c['i']) <= 2 and c['settled']: how = 'third, confirmed'
        elif n not in E: wait.append(n)
        else: y, m_, split = carry([a, b, c, D[n], E[n]], t['rules']); how = 'three of five' if m_ >= 3 else 'unsettled'; word = word if word and abs(word[0]['i'] - y['i']) <= 2 else None
    else: y = b if b['i'] == t['rules'] and a['i'] != t['rules'] else a; how = 'two'
    if n in P6 and n in P7:                       # some reader stood against the word: two more, one of another model; the word needs a lead of two readings over any other
        V = [a, b] + [q[n] for q in (third, D, E, P6, P7) if n in q]; y, m_, split = carry(V, t['rules']); m2 = sum(abs(q['i'] - split['i']) <= 2 for q in V if abs(q['i'] - y['i']) > 2) if split else 0
        how = f'{m_} of {len(V)}' if m_ >= m2 + 2 else 'unsettled'; word = word if word and abs(word[0]['i'] - y['i']) <= 2 else None; split = split if how == 'unsettled' else None
    if n in Q1 and n in Q2:                       # turns on R7's count: two counters, one of each model, made it word by word
        if abs(Q1[n]['i'] - Q2[n]['i']) <= 2: y = Q1[n]; how = 'counted'; split = None
        else: y, split = (Q1[n], Q2[n]) if sum(abs(q - Q1[n]['i']) <= 2 for q in (a['i'], b['i'])) >= sum(abs(q - Q2[n]['i']) <= 2 for q in (a['i'], b['i'])) else (Q2[n], Q1[n]); how = 'unsettled'
        word = word if word and abs(word[0]['i'] - y['i']) <= 2 else None
    if n in FIX: y = FIX[n]; how = y['how']; word = None; split = y.get('other')
    if t['john'] and n != '55b10':                # he meant to come back to 55b10
        j_ = min(t['john'], key=lambda q: min(abs(q - y['i']), abs(q - (t['rules'] if t['rules'] is not None else y['i'])))); y = dict(i=j_, w=' '.join(W[j_:j_ + 4]), rule=y['rule'], why='his ruling'); how = 'John'; word = None; split = None
    assert agrees(W, y['i'], low(y['w'])), (n, y['i'], y['w']); g = lambda q: dict(i=q['i'], w=q['w'], why=q.get('why'))
    rows.append(dict(n=n, chapter=k, i=y['i'], half=part(k, y['i'], y['w']), rule=y['rule'], how=how, why=y['why'], rule_word=word and g(word[0]), reader_word=word and g(word[1]), other=split and g(split), free=[a['free'], b['free']], moved=[bool(q.get('moved')) for q in (a, b)],
        readers=[a['i'], b['i']] + [q[n]['i'] for q in (third, D, E, P6, P7, Q1, Q2) if n in q], john=t['john'], sent=x['third'], script=t['rules'], script_rule=t['by'], script1=t['rules1'], now=t['now'], stored=t['stored'], greek=t['greek'], words=' '.join(W[y['i']:y['i'] + 6])))
json.dump([r['n'] for r in rows if r['how'] in ('third, confirmed', 'three of five', 'unsettled') and any(abs(q - r['i']) > 2 for q in r['readers'])], open(f'{R}/against.json', 'w')); json.dump(lone, open(f'{R}/lone.json', 'w')); json.dump(wait, open(f'{R}/wait.json', 'w'))
if lone: print('  rest on one deciding reader, to be read again:', len(lone))
if wait: print('  the further reader differs, one more is needed on:', wait)
bad = []; ns = [r['n'] for r in rows]; cur = {str(e['bekker']) for e in yaml.safe_load(open(f"sources/{w_['dir']}/anchors.yaml", encoding='utf-8'))}; ch = lambda k: not B or k[0] in B
where = {l: k for k in C for l, *_ in C[k]['greek'] if ch(k)}; miss = {n for n in cur if n in where and C[where[n]]['greek'][[g[0] for g in C[where[n]]['greek']].index(n)][1].strip()} - set(ns)
if miss: bad.append(f'numbers of the live file missing: {miss}')
if len(set(ns)) != len(ns): bad.append('a number twice')
want = [g[0] for k in C if ch(k) for g in C[k]['greek'] if re.fullmatch(r'\d+[ab](1|\d*[05])', g[0])]
if set(want) - set(ns): bad.append(f'Greek lines 1, 5, 10 ... with no number: {set(want) - set(ns)}')
back = [(p['n'], p['i'], r['n'], r['i']) for p, r in zip(rows, rows[1:]) if p['chapter'] == r['chapter'] and (r['i'], r['half']) <= (p['i'], p['half'])]
if back: bad.append(f'runs backwards or shares a word: {back}')
for r in rows:
    if r['n'] not in [g[0] for g in C[r['chapter']]['greek']]: bad.append(f"{r['n']} is not in chapter {r['chapter']}")
order = lambda n: (int(re.match(r'\d+', n).group()), re.search('[ab]', n).group(), int(re.search(r'\d+$', n).group()))
if ns != sorted(ns, key=order): bad.append('not in Bekker order')
# a column that opens below line 1 (APr 24b10), not at a book's start: its first line carries the column break
col = lambda n: re.match(r'\d+[ab]', n).group(); firsts = {}
for k in C:
    for l, x, *_ in C[k]['greek']:
        if x.strip(): firsts.setdefault((k.split('.')[0], col(l)), l)
book1 = {}
for (b_, c_), l in firsts.items(): book1.setdefault(b_, l)
OPENS = {l for (b_, c_), l in firsts.items() if not re.fullmatch(r'\d+[ab]1', l) and l != book1[b_] and l in ns}
if [l for (b_, c_), l in firsts.items() if not re.fullmatch(r'\d+[ab]1', l) and l != book1[b_] and l not in ns]: bad.append('a column opens on a line with no number')
rx = lambda p: re.compile(r'\s+'.join(re.escape(w) for w in p.split())); out = []
for r in rows:
    k = r['chapter']; t = prose[k]; o = pos[k][r['i']] + r['half']
    while o and not r['half'] and t[o - 1] in '(\'"‘“[': o -= 1
    w = t[o:].split()
    for m in range(8, 60):
        at = ' '.join(w[:m]); hits = [(q, h.start()) for q, s in prose.items() for h in rx(at).finditer(s)]
        if len(hits) == 1 or m >= len(w): break
    if len(hits) > 1 and (k, o) in hits and not [q for q, _ in hits if q != k and any(g[0].startswith(re.match(r'\d+[ab]', r['n']).group()) for g in C[q]['greek'])] and sum(q == k for q, _ in hits) == 1:
        print('  note:', r['n'], 'stands on the last words of its chapter, and they occur elsewhere too, but only once in its column, where the build looks:', at); hits = [(k, o)]
    if hits != [(k, o)]: bad.append(f"{r['n']}: phrase stands at {hits}, wanted {(k, o)}")
    r['at'] = at; out.append(f'- bekker: "{r["n"]}"\n  at: {json.dumps(at, ensure_ascii=False)}\n' + ('  cut: true\n' if r['n'] in OPENS else ''))
os.makedirs(f'{H}/{K}', exist_ok=True); sfx = f'-book{B}' if B else ''
if not B:
    json.dump(rows, open(f'{H}/{K}/result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    open(f'{H}/{K}/anchors-proposed.yaml', 'w', encoding='utf-8').write(f"# PROPOSED places for the Bekker numbers of {w_['who']}'s {w_['title']} (audit of 2026-12-23). Nothing reads this file.\n" + ''.join(out))
print(K, B or 'all', len(rows), 'numbers;', len(bad), 'faults in the set'); [print('  FAULT', b_) for b_ in bad]
def tell(name, key, rs=rows):
    d = [abs(r['i'] - r[key]) for r in rs if r[key] is not None]; print(f'  {name} ({len(d)}): same word {sum(v == 0 for v in d)}, 1-2 {sum(1 <= v <= 2 for v in d)}, 3-5 {sum(3 <= v <= 5 for v in d)}, 6-11 {sum(6 <= v <= 11 for v in d)}, over 11 {sum(v > 11 for v in d)}, furthest {max(d)}')
print('  how settled:', dict(collections.Counter(r['how'] for r in rows))); print('  unsettled:', [r['n'] for r in rows if r['how'] == 'unsettled'])
tell('against the site now', 'now'); cs = [r for r in rows if re.search('[ab]1$', r['n'])]; tell('  its column starts', 'now', cs); tell('  the other numbers', 'now', [r for r in rows if r not in cs]); tell('against the script, every stop', 'script'); tell('against the script, full stop only', 'script1')
print('  script overturned (over 2 words), by the script’s rule:', {q: f"{sum(r['script_rule'] == q and abs(r['i'] - r['script']) > 2 for r in rows)} of {sum(r['script_rule'] == q for r in rows)}" for q in ('R1', 'R3', 'R4', 'R5', 'R6', 'R7')})
print('  both words kept (rule’s, readers’):', [(r['n'], r['rule'], r['rule_word']['i'], r['reader_word']['i'], r['how']) for r in rows if r['reader_word']]); print('  rule that fixed the place:', dict(collections.Counter(r['rule'] for r in rows))); print('  marked as moved by a reader:', [r['n'] for r in rows if any(r['moved'])])
J = [r for r in rows if r['how'] == 'John']; print('  John’s lines', len(J), '; blind readings within 2 of him', sum(min(abs(q - z) for z in r['john']) <= 2 for r in J for q in r['readers'][:2]), 'of', 2 * len(J))
sys.exit(bool(bad))
