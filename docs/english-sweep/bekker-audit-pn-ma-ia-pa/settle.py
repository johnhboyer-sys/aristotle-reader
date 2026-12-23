"""The audit's result. Run at the repo root with a python that has yaml (sources/ holds the text the live files were built from).
python3 docs/english-sweep/bekker-audit-pn-ma-ia-pa/settle.py OUT READ GROUPS     GROUPS: pn,mi,pa1 ...
Writes result.json and proposed/<source dir>.yaml here for the works those groups cover, and checks the set as a whole. The live anchors are never written."""
import collections, glob, json, re, sys
from pathlib import Path
sys.path.insert(0, 'pipeline')
from aristotle_pipeline import stage1_archive
import yaml
O, D, G = sys.argv[1:4]; HERE = Path(__file__).parent; T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}; C = json.load(open(f'{O}/chapters.json')); G = G.split(',')
SRC = dict(Sens='sens-beare', Mem='mem-beare', Somn='somn-beare', Insomn='insomn-beare', DivSomn='divsomn-beare', Long='long-ross', Juv='juv-ross', MA='ma-farquharson', IA='ia-farquharson', PA='pa-ogle')
F, third = {}, {}
for g in G:
    F.update({x['n']: x for x in json.load(open(f'{O}/first-{g}.json'))})
    for f in sorted(glob.glob(f'{D}/c/t-{g}-*.json')): third.update({x['n']: x for x in json.load(open(f))})
need = {n for n, x in F.items() if x['third']}; assert need <= set(third), ('no third reading', need - set(third))
LATER = json.load(open(HERE / 'later.json')) if (HERE / 'later.json').exists() else {}      # {number: [word, rule, reason]}: changed after the end check, or to keep the order
# chapters.py: the numbers at a chapter's edge. The joined text's numbers go back to the chapter they fall in.
EDGE = {}; RE = {}; TIE = {}
for f in sorted(glob.glob(f'{D}/c/r7-*.json')): RE.update({x['n']: x for x in json.load(open(f))})
for f in sorted(glob.glob(f'{D}/c/tie-*.json')): TIE.update({x['n']: x for x in json.load(open(f))})
for y in (json.load(open(f'{D}/c/t-chap-1.json')) if Path(f'{D}/c/t-chap-1.json').exists() else []):
    p, k = json.load(open(f'{D}/packets/t-chap-1.json'))['chapter'][y['n']].split('+'); n_ = len(C[p]['words']); q = y['better']['i'] if y['n'] in ('673b1', '664a12') and y.get('better') else y['i']; EDGE[y['n']] = (q, y['rule'], y['why'], p) if q < n_ else (q - n_, y['rule'], y['why'], k)
rows = []
for n, t in T.items():
    if n not in F: continue
    x = F[n]; y = third.get(n); a, b = x['a'], x['b']; c = C[t['chapter']]; better = None
    objs = [o for o in (a.get('objection'), b.get('objection'), (y or {}).get('better')) if o]
    # both words, always: what the rules name, and what the readers think better (the third's word where there is one), so either can be applied later
    ruled = y['i'] if y else (b['i'] if b['i'] == t['rules'] else a['i']); bw = (y or {}).get('better') or (None if y and not x['stand'] else a.get('objection') if a.get('objection') and b.get('objection') else None); bw = bw and bw['i']
    # a short opener (up to six words) that a comma cuts off from the place, in the same English sentence and with no word of an earlier line in it
    W, raw, ws, we = c['words'], c['raw'], c['wstart'], c['wend']; L = [g_[0] for g_ in c['greek']]; me = L.index(n); q = ruled; gap = lambda q: raw[we[q - 1]:ws[q]]
    while q > 0 and ruled - q <= 6 and not re.search(r'[.;:?!—–\n]', gap(q)): q -= 1
    cut = ruled > 0 and ruled - 6 <= q < ruled and ',' in gap(ruled) and not any(L.index(l) < me for w_ in range(q, ruled) for l in c['links'].get(str(w_), []) if l in L); opener = q if cut else None
    if x['stand'] is not None: i, rule, how, why = x['stand'], 'R3', 'both readers over R3', a['objection']['why']
    elif y: i, rule, how, why, better = y['i'], y['rule'], 'third' if y['settled'] else 'unsettled', y['why'], y.get('better')
    else: q = b if b['i'] == t['rules'] else a; i, rule, how, why = q['i'], q['rule'], 'two', q['why']
    oa, ob = a.get('objection'), b.get('objection'); z = RE.get(n); open_ = None
    if z:                                   # R7 counted out: where it differs by over two words a last reader (tie-*) decides; `other` is the place if supplied words are counted the other way
        if n in TIE: i, rule, how, why, better = TIE[n]['i'], TIE[n]['rule'], 'last reader', TIE[n]['why'], TIE[n].get('better')
        elif abs(z['i'] - i) > 2: how = 'recount differs'
        elif not z['settled'] and z.get('better'): open_ = z['better']['i']
    # John's setting for a column's first line. Both blind readers object to R3's word: where they agree within two words theirs stands (compare.py);
    # where they differ the third reader decides between them. Only one objects: R3's word stays, and the page asks him if a third reader sides with the objector.
    if t.get('top') and how == 'third' and oa and ob and better:
        near = min(abs(better['i'] - oa['i']), abs(better['i'] - ob['i'])) <= 2
        if near: i, how, why, better = better['i'], 'readers over R3, the third deciding', better['why'], None
        else: how = 'unsettled'
    k = t['chapter']
    if n == c['greek'][0][0]: i, how, better = 0, 'chapter opening', None; why = 'the line opens the chapter' if ruled == 0 else f'the line opens the chapter; by the rules alone, word {ruled}'
    if n in EDGE: i, rule, why, k = EDGE[n]; how = 'chapter edge'; better = None
    if n in LATER: i, rule, why = LATER[n][:3]; k = LATER[n][3] if len(LATER[n]) > 3 else k; how = 'later'; better = None
    rows.append(dict(n=n, work=t['work'], chapter=k, greek_chapter=t['chapter'], i=i, rule=rule, how=how, why=why, rules_word=ruled, readers_better=bw, sentence_opener=opener, if_supplied_counts=open_, better=better, objections=[o['i'] for o in objs], readers=[a['i'], b['i']], reader_rules=[a['rule'], b['rule']], third=y and y['i'], free=bool(a['free'] or b['free']),
                     script=t['rules'] if k == t['chapter'] else None, script_rule=t['by'], script_full_stops=t['rules_fs'], now=t['now'] if k == t['chapter'] else t['now'] - len(c['words']) if list(C).index(k) > list(C).index(t['chapter']) else t['now'] + len(C[k]['words']), now_chapter=t['now_chapter'], top=bool(t.get('top')), closing=t.get('closing', 0), greek=t['greek'], words=' '.join(C[k]['words'][i:i + 6]), sent=x['third']))
bad = []
def fault(m): bad.append(m); print('  FAULT', m)
WRE = re.compile(r"[A-Za-z’'-]+"); low = lambda w: w.lower().replace('’', "'"); rx = lambda p: re.compile(r'\s+'.join(re.escape(w) for w in p.split())); order = lambda n: (int(n[:3]), n[3], int(n[4:])); (HERE / 'proposed').mkdir(exist_ok=True)
for wk in dict.fromkeys(r['work'] for r in rows):
    R = [r for r in rows if r['work'] == wk]; books = sorted({r['chapter'].rsplit('.', 1)[0] for r in R}); y = yaml.safe_load(open(f'manifests/{wk}.yaml', encoding='utf-8'))
    cfg = next(v for v in (y.values()) if isinstance(v, dict) and v.get('dir') == SRC[wk]) if any(isinstance(v, dict) and v.get('dir') == SRC[wk] for v in y.values()) else next(v for u in y.values() if isinstance(u, dict) for v in u.values() if isinstance(v, dict) and v.get('dir') == SRC[wk])
    prose = {f'{wk}.{b}.{c}': re.sub(r'\[\^[^\]]+\]', lambda m: ' ' * len(m[0]), t) for (b, c), t in stage1_archive._load_prose(cfg).items()}; pos = {}
    for k in prose:
        if k.rsplit('.', 1)[0] not in books: continue
        m = [x for x in WRE.finditer(prose[k])]
        if [low(x.group()) for x in m] != [low(w) for w in C[k]['words']]: fault(f'{k}: the source text and the live text differ in their words'); continue
        pos[k] = [x.start() for x in m]
    want = [n for n, t in T.items() if t['chapter'].rsplit('.', 1)[0] in books]; got = [r['n'] for r in R]
    if len(set(got)) != len(got): fault(f'{wk}: a number twice')
    if set(want) != set(got): fault(f'{wk}: missing {sorted(set(want) - set(got))}, extra {sorted(set(got) - set(want))}')
    if got != sorted(got, key=order): fault(f'{wk}: not in Bekker order')
    for p, r in zip(R, R[1:]):
        if p['chapter'] == r['chapter'] and r['i'] <= p['i']: fault(f"{r['n']} at {r['i']} does not come after {p['n']} at {p['i']}")
    out = []
    for r in R:
        k = r['chapter']
        if k != r['greek_chapter']: print('  in another chapter than its Greek line, on purpose:', r['n'], k)
        elif r['n'] not in [g[0] for g in C[k]['greek']]: fault(f"{r['n']} is not in {k}")
        if k not in pos: continue
        t = prose[k]; o = pos[k][r['i']]
        while o and t[o - 1] in '(\'"‘“[': o -= 1
        w = t[o:].split()
        for m in range(8, 60):
            at = ' '.join(w[:m]); hits = [(q, h.start()) for q, s in prose.items() for h in rx(at).finditer(s)]
            if len(hits) == 1 or m >= len(w): break
        if hits != [(k, o)]: fault(f"{r['n']}: its phrase stands at {hits}, wanted {(k, o)}")
        r['at'] = at; out.append(f'- bekker: "{r["n"]}"\n  at: {json.dumps(at, ensure_ascii=False)}\n')
    (HERE / 'proposed' / f'{SRC[wk]}.yaml').write_text(f'# PROPOSED places for the English Bekker numbers of {wk}. Nothing reads this file.\n' + ''.join(out), encoding='utf-8')
json.dump(rows, open(HERE / 'result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
def tell(R, name):
    d = [abs(r['i'] - r['now']) for r in R if r['now'] is not None]; e = [abs(r['i'] - r['script']) for r in R if r['script'] is not None]; q = lambda d: f"{sum(v == 0 for v in d)} | {sum(1 <= v <= 2 for v in d)} | {sum(3 <= v <= 5 for v in d)} | {sum(6 <= v <= 11 for v in d)} | {sum(v > 11 for v in d)} | {max(d)}"
    print(f"| {name} | {len(R)} | {q(d)} | {sum(r['now'] is None for r in R)} | {sum(r['how'] == 'unsettled' for r in R)} | {sum(v <= 2 for v in e)} of {len(e)} |")
print('| | numbers | same word | 1-2 | 3-5 | 6-11 | over 11 | furthest | none now | unsettled | within 2 of the script |'); [tell([r for r in rows if r['work'] == w], w) for w in dict.fromkeys(r['work'] for r in rows)]; tell(rows, 'all')
print('how:', dict(collections.Counter(r['how'] for r in rows)), '; unsettled', [r['n'] for r in rows if r['how'] == 'unsettled'])
print('script overturned (over 2 words), by its rule:', {q: f"{sum(r['script_rule'] == q and r['script'] is not None and abs(r['i'] - r['script']) > 2 for r in rows)} of {sum(r['script_rule'] == q for r in rows)}" for q in ('R1', 'R3', 'R4', 'R5', 'R6', 'R7')})
print('the same, chapter openings left out:', {q: f"{sum(r['script_rule'] == q and r['how'] != 'chapter opening' and r['script'] is not None and abs(r['i'] - r['script']) > 2 for r in rows)} of {sum(r['script_rule'] == q and r['how'] != 'chapter opening' for r in rows)}" for q in ('R1', 'R3', 'R4', 'R5', 'R6', 'R7')})
print('chapter openings where the rules name a later word:', [(r['n'], r['rules_word']) for r in rows if r['how'] == 'chapter opening' and r['rules_word']]); print('short opener cut off by a comma:', [(r['n'], ' '.join(C[r['greek_chapter']]['words'][r['sentence_opener']:r['rules_word'] + 3])) for r in rows if r['sentence_opener'] is not None])
print('better than the rules’ word, says the third:', [(r['n'], r['rule'], r['i'], r['better']['i']) for r in rows if r['better']]); print(len(rows), 'numbers,', len(bad), 'faults'); sys.exit(bool(bad))
