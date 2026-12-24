"""The audit's result. Run at the repo root with a python that has yaml (sources/ holds the text the live files were built from).
python3 docs/english-sweep/bekker-audit-pn-ma-ia-pa/settle.py OUT READ GROUPS     GROUPS: pn,mi,pa1 ...
Writes result.json and proposed/<source dir>.yaml here for the works those groups cover, and checks the set as a whole. The live anchors are never written."""
import collections, glob, json, re, sys
from pathlib import Path
sys.path.insert(0, 'pipeline')
from aristotle_pipeline import stage1_archive
import yaml
O, D, G = sys.argv[1:4]; HERE = Path(__file__).parent; T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}; C = json.load(open(f'{O}/chapters.json')); G = G.split(',')
CUTS = json.load(open(HERE / 'column-cuts.json')) if (HERE / 'column-cuts.json').exists() else {}      # mark: column starts that need `cut: true`; after: an entry that opens a column and places no number, and the number it follows
SRC = dict(Sens='sens-beare', Mem='mem-beare', Somn='somn-beare', Insomn='insomn-beare', DivSomn='divsomn-beare', Long='long-ross', Juv='juv-ross', MA='ma-farquharson', IA='ia-farquharson', PA='pa-ogle')
F, third = {}, {}
for g in G:
    F.update({x['n']: x for x in json.load(open(f'{O}/first-{g}.json'))})
    for f in sorted(glob.glob(f'{D}/c/t-{g}-*.json')): third.update({x['n']: x for x in json.load(open(f))})
need = {n for n, x in F.items() if x['third']}; assert need <= set(third), ('no third reading', need - set(third))
LATER = json.load(open(HERE / 'later.json')) if (HERE / 'later.json').exists() else {}      # {number: [word, rule, reason, chapter]}: set by hand, with the reason
def answers(pat):
    out = {}
    for f in sorted(glob.glob(f'{D}/{pat}')): out.update({x['n']: x for x in json.load(open(f))})
    return out
# the readings after the third: r7-* (R7 counted out), s-* (the end check, a blind reading like the rest), x1-*, x2-* (one more blind reading each, for what is not yet carried)
MORE = {'recount': answers('c/r7-*.json'), 'end check': answers('c/s-*.json'), 'extra 1': answers('c/x1-[0-9]*.json'), 'extra 2': answers('c/x2-[0-9]*.json'), 'extra 3': answers('c/x3-*.json'), 'end check, other model': answers('d/s*-*.json'), 'late words': answers('c/m1-*.json'), 'late words 2': answers('c/m2-*.json')}
EDGES = [answers('c/t-chap-1.json'), answers('c/x1-chap.json'), answers('c/x2-chap.json')]; ECH = json.load(open(f'{D}/packets/t-chap-1.json'))['chapter'] if EDGES[0] else {}
near = lambda V, w: [k for k, v in V.items() if abs(v['w'] - w) <= 2]
def carry(V, script):
    """the word three or more readings stand on within two words, or None. Of the words in that group: the script's if a reader named it, else the commonest, else the latest reading's"""
    ws = [v['w'] for v in V.values()]; m = max(len(near(V, w)) for w in ws); top_ = [w for w in ws if len(near(V, w)) == m]
    if m < 3: return None
    if any(len(near(V, w)) >= 3 and all(abs(w - z) > 2 for z in top_) for w in ws) or max(top_) - min(top_) > 4: return None      # a second place has three readings too: a true split
    return script if script in top_ else collections.Counter(reversed(top_)).most_common(1)[0][0]
rows = []
for n, t in T.items():
    if n not in F: continue
    x = F[n]; y = third.get(n); a, b = x['a'], x['b']; c = C[t['chapter']]; k = t['chapter']; oa, ob = a.get('objection'), b.get('objection'); opening = n == c['greek'][0][0]; better = None
    R3over = bool(t.get('top') and oa and ob)      # John's setting: both blind readers object to R3's word, so the choice is between the better words, not R3's
    word = lambda q: (q.get('objection') or q.get('better') or q) if R3over else q
    V = {}
    def put(who, q):
        if q: v = word(q); V[who] = dict(w=v['i'], rule=q['rule'], why=v.get('why') or q['why'], own=q['i'], sure=q.get('settled', True) and not q.get('free'), other=(q.get('better') or q.get('objection') or {}).get('i'))
    put('a', a); put('b', b); put('third', y)
    for who, A_ in MORE.items():
        q = A_.get(n)      # both blind readers' better word stands by John's setting; a later reader who gives R3's own word and no better one says nothing against it
        if R3over and q and not (q.get('objection') or q.get('better')) and abs(oa['i'] - ob['i']) <= 2: continue
        put(who, q)
    if n in LATER: i, rule, why = LATER[n][:3]; k = LATER[n][3] if len(LATER[n]) > 3 else k; how = 'by hand'
    elif n in ECH:
        p, q_ = ECH[n].split('+'); V = {f'edge {z}': dict(w=(e['better']['i'] if e.get('better') and n in ('673b1', '664a12') else e['i']), rule=e['rule'], why=e['why'], own=e['i'], sure=e['settled'], other=None) for z, E in enumerate(EDGES) for e in [E.get(n)] if e}; m = len(C[p]['words'])
        w = next((v['w'] for v in V.values() if len(near(V, v['w'])) >= 2), None); how = 'chapter edge' if w is not None else 'open'; i = list(V.values())[0]['w'] if w is None else w; q = next(v for v in V.values() if v['w'] == i); rule, why = q['rule'], q['why']; i, k = (i, p) if i < m else (i - m, q_)
    elif opening: i, rule, how = 0, a['rule'], 'chapter opening'; why = 'the line opens the chapter'
    else:
        two = abs(V['a']['w'] - V['b']['w']) <= 2 and not (t['rules'] is None and not y); w0 = t['rules'] if t['rules'] in (V['a']['w'], V['b']['w']) else V['a']['w']; rest = [v for who, v in V.items() if who not in 'ab']
        if R3over and abs(oa['i'] - ob['i']) <= 2: i, how = w0, 'two agree' if not rest else 'all agree' if all(abs(v['w'] - w0) <= 2 for v in rest) else 'two agree, a later reader apart'
        elif two and all(min(abs(v['w'] - V['a']['w']), abs(v['w'] - V['b']['w'])) <= 2 for v in rest): i, how = w0, 'two agree' if not rest else 'all agree'
        else: w = carry(V, t['rules']); i, how = (w, 'three or more') if w is not None else ((y and V['third']['w']) if y else w0, 'open')
        if R3over and how != 'open': how += ', over R3'
        q = next((v for v in V.values() if v['w'] == i), V['a']); rule, why = q['rule'], q['why']
    # both words, always: what the rules name and what readers think better, so that either can be applied later
    own = [v['own'] for v in V.values()] if n not in ECH else [i]; ruled = i if not R3over and not opening else collections.Counter(own).most_common(1)[0][0]
    bws = [v['other'] for v in V.values() if v['other'] is not None]; bw = max(bws, key=lambda w: sum(abs(w - z) <= 2 for z in bws)) if bws else None; nb = sum(abs(bw - z) <= 2 for z in bws) if bws else 0
    if opening: why = why if ruled == 0 else why + f'; by the rules alone, word {ruled}'
    # a short opener (up to six words) that a comma cuts off from the place, in the same English sentence and with no word of an earlier line in it
    W, raw, ws, we = c['words'], c['raw'], c['wstart'], c['wend']; L = [g_[0] for g_ in c['greek']]; me = L.index(n); q = ruled if n not in ECH else 0; gap = lambda q: raw[we[q - 1]:ws[q]]; r0 = q
    while q > 0 and r0 - q <= 6 and not re.search(r'[.;:?!—–\n]', gap(q)): q -= 1
    cut = r0 > 0 and r0 - 6 <= q < r0 and ',' in gap(r0) and not any(L.index(l) < me for w_ in range(q, r0) for l in c['links'].get(str(w_), []) if l in L)
    ix = list(C).index; shift = 0 if k == t['chapter'] else -len(c['words']) if ix(k) > ix(t['chapter']) else len(C[k]['words'])
    rows.append(dict(n=n, work=t['work'], chapter=k, greek_chapter=t['chapter'], i=i, rule=rule, how=how, why=why, rules_word=ruled, readers_better=bw, better_votes=nb, over_r3=R3over, sentence_opener=q if cut else None, readings={who: v['w'] for who, v in V.items()}, own={who: v['own'] for who, v in V.items()}, unsure=[who for who, v in V.items() if not v['sure']],
                     script=t['rules'] if k == t['chapter'] else None, script_rule=t['by'], script_full_stops=t['rules_fs'], now=None if t['now'] is None else t['now'] + shift, now_chapter=t['now_chapter'], top=bool(t.get('top')), closing=t.get('closing', 0), greek=t['greek'], words=' '.join(C[k]['words'][i:i + 6]), sent=x['third']))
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
        if len(hits) > 1 and m >= len(w) and [h for h in hits if h[0] == k] == [(k, o)]: print(f"  {r['n']}: too near the chapter's end for a phrase found once in the work: “{at}” (once in its chapter; the build looks only in the number's own column)")
        elif hits != [(k, o)]: fault(f"{r['n']}: its phrase stands at {hits}, wanted {(k, o)}")
        r['at'] = at; out.append(f'- bekker: "{r["n"]}"\n  at: {json.dumps(at, ensure_ascii=False)}\n' + ('  cut: true\n' if r['top'] and not re.search(r'[ab]1$', r['n']) or r['n'] in CUTS.get('mark', []) else '') + CUTS.get('after', {}).get(r['n'], ''))      # a column whose Greek opens below line 1
    (HERE / 'proposed' / f'{SRC[wk]}.yaml').write_text(f'# PROPOSED places for the English Bekker numbers of {wk}. Nothing reads this file.\n' + ''.join(out), encoding='utf-8')
json.dump(rows, open(HERE / 'result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
def tell(R, name):
    d = [abs(r['i'] - r['now']) for r in R if r['now'] is not None]; e = [abs(r['i'] - r['script']) for r in R if r['script'] is not None]; q = lambda d: f"{sum(v == 0 for v in d)} | {sum(1 <= v <= 2 for v in d)} | {sum(3 <= v <= 5 for v in d)} | {sum(6 <= v <= 11 for v in d)} | {sum(v > 11 for v in d)} | {max(d)}"
    print(f"| {name} | {len(R)} | {q(d)} | {sum(r['now'] is None for r in R)} | {sum(r['how'] == 'open' for r in R)} | {sum(v <= 2 for v in e)} of {len(e)} |")
print('| | numbers | same word | 1-2 | 3-5 | 6-11 | over 11 | furthest | none now | unsettled | within 2 of the script |'); [tell([r for r in rows if r['work'] == w], w) for w in dict.fromkeys(r['work'] for r in rows)]; tell(rows, 'all')
print('how:', dict(collections.Counter(r['how'] for r in rows)), '; open', sum(r['how'] == 'open' for r in rows))
print('script overturned (over 2 words), by its rule:', {q: f"{sum(r['script_rule'] == q and r['script'] is not None and abs(r['i'] - r['script']) > 2 for r in rows)} of {sum(r['script_rule'] == q for r in rows)}" for q in ('R1', 'R3', 'R4', 'R5', 'R6', 'R7')})
print('the same, chapter openings left out:', {q: f"{sum(r['script_rule'] == q and r['how'] != 'chapter opening' and r['script'] is not None and abs(r['i'] - r['script']) > 2 for r in rows)} of {sum(r['script_rule'] == q and r['how'] != 'chapter opening' for r in rows)}" for q in ('R1', 'R3', 'R4', 'R5', 'R6', 'R7')})
print('chapter openings where the rules name a later word:', [(r['n'], r['rules_word']) for r in rows if r['how'] == 'chapter opening' and r['rules_word']]); print('short opener cut off by a comma:', [(r['n'], ' '.join(C[r['greek_chapter']]['words'][r['sentence_opener']:r['rules_word'] + 3])) for r in rows if r['sentence_opener'] is not None])
print('two or more readers think another word better, over two words off:', [(r['n'], r['rule'], r['i'], r['readers_better'], r['better_votes']) for r in rows if not r['over_r3'] and r['how'] != 'chapter opening' and r['better_votes'] >= 2 and abs(r['readers_better'] - r['i']) > 2])
print(len(rows), 'numbers,', len(bad), 'faults'); sys.exit(bool(bad))
