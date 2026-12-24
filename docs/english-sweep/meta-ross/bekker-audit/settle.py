"""The audit's result, for every packet read so far. Needs the pipeline's python (yaml, lxml), run from the repo root.
python3 docs/english-sweep/meta-ross/bekker-audit/settle.py OUT AUDIT [--partial]
Writes result.json and anchors-proposed.yaml beside this file and checks the set as a whole. sources/ is read, never written.
later.json (if there) holds places changed after these steps, each with its reason: {number: [word, rule, how, why]}."""
import collections, glob, json, os, re, sys
sys.path.insert(0, 'pipeline'); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tok
from aristotle_pipeline import stage1_archive
O, A = sys.argv[1:3]; PART = '--partial' in sys.argv; T = json.load(open(f'{O}/ticks.json')); C = json.load(open(f'{O}/chapters.json'))
F = {x['n']: x for x in json.load(open(f'{O}/first.json'))}; third = {}
for f in sorted(glob.glob(f'{A}/answers/t*-c.json')): third.update({x['n']: x for x in json.load(open(f))})
LATER = json.load(open(f'{HERE}/later.json')) if os.path.exists(f'{HERE}/later.json') else {}
# the numbers where R7 turns on a word or two, read again by two fresh readers with the count spelled out (R7-COUNT.md); a third where they differ
again = json.load(open(f'{O}/again.json')) if os.path.exists(f'{O}/again.json') else []; G = {}
for f in sorted(glob.glob(f'{A}/answers/r*-[abc].json')): G.setdefault(f[-6], {}).update({x['n']: x for x in json.load(open(f))})
# every number that rested on one deciding reader, read blind once more (d), and again where that reading was over two words off (e): lone.py
lone = dict(json.load(open(f'{O}/lone.json'))) if os.path.exists(f'{O}/lone.json') else {}; D = {}
for f in sorted(glob.glob(f'{A}/answers/[de][0-9]-a.json')): D.setdefault(f.rsplit('/', 1)[1][0], {}).update({x['n']: x for x in json.load(open(f))})
need = {n for n, x in F.items() if x['third']}; bad = []
if need - set(third): (print if PART else bad.append)(f'no third reader yet: {len(need - set(third))}')
if not PART and len(F) != len(T): bad.append(f'only {len(F)} of {len(T)} read')
near = lambda p, q: abs(p - q) <= 2
prose = {f'{b}.{c}': t for (b, c), t in stage1_archive._load_prose({'dir': 'meta-ross', 'books': 14, 'chapter_marker': 'part', 'strip_quote_repeats': True}).items()}; pos = {}
for k, t in prose.items():
    sp = tok.split(t)[0]; assert [t[s:e] for s, e, _ in sp] == C[k]['words'], k; pos[k] = [s for s, _, _ in sp]
# Ross moves this whole line up, to stand between 1070a10 and 1070a15: its number runs back, and the site can show that from claude/ross-moved-lines on (`moved_lines` in the manifest)
MOVED = {'1070a20'}
rows = []
for t in T:
    n = t['bekker']; x = F.get(n); y = third.get(n)
    if x is None or x['third'] and y is None: continue
    ob = [x[r].get('objection') for r in 'ab']; card = None; r3 = None
    if x['r3'] == 'agree': i, rule, how, why = ob[0]['i'], 'R3', 'R3, both readers', ob[0]['why']; r3 = x['a']['i'] if near(x['a']['i'], t['rules'] or -9) or not near(x['b']['i'], t['rules'] or -9) else x['b']['i']
    elif y:
        i, rule, how, why = y['i'], y['rule'], 'third', y['why']; z = y.get('better')
        if x['r3'] == 'differ':
            r3 = i
            if z and any(near(z['i'], o['i']) for o in ob): i, how, why = z['i'], 'R3, third', z['why']
            else: card = 'R3, readers differ'; z = z or min(ob, key=lambda o: abs(o['i'] - i))
        elif not y['settled']: how = 'unsettled'; card = 'unsettled'
        elif z and abs(z['i'] - i) > 3: card = 'R3 doubted' if x['column'] and rule == 'R3' else 'better word'
    else:
        q = x['b'] if x['b']['i'] == t['rules'] else x['a']; i, rule, how, why, z = q['i'], q['rule'], 'two', q['why'], None
    if card: alt = dict(z, by=sum(near(z['i'], o['i']) for o in ob if o) + 1) if z else None
    if n in again and not card:
        g = [G.get(k, {}).get(n) for k in 'abc']
        if g[2]: q, how = g[2], 'again, third'
        elif g[0] and g[1] and near(g[0]['i'], g[1]['i']) and g[0]['settled'] and g[1]['settled']: q, how = next((v for v in g[:2] if v['i'] == i), next((v for v in g[:2] if v['i'] == t['rules']), g[0])), 'again'
        else: q = None; bad.append(f'{n}: read again, and the two differ or could not settle it')
        if q:
            i, rule, why = q['i'], q['rule'], q['why']; z = q.get('better')
            if not q['settled']: how = card = 'unsettled'
            elif z and abs(z['i'] - i) > 3 and g[2]: card = 'better word'
            alt = dict(z, by=1) if card and z else None
    if n in lone:
        assert i == lone[n], (n, 'the deciding place has changed since lone.py'); d, e = (D.get(k, {}).get(n) for k in 'de')
        if d is None: bad.append(f'{n}: rests on one deciding reader')
        elif near(d['i'], i): how += ', confirmed'
        elif e is None: bad.append(f'{n}: no second blind reading')
        else:      # a word that three readings stand within two words of carries it: the one most stand by, then the nearest to them
            V = [x['a'], x['b']] + [v for v in (y, *(G.get(k, {}).get(n) for k in 'abc' if n in again), d, e) if v]; near3 = lambda v: [w['i'] for w in V if near(w['i'], v['i'])]
            v = min(V, key=lambda v: (-len(near3(v)), sum(abs(w - v['i']) for w in near3(v)), v['i'] != i)); top = len(near3(v)); rival = [w for w in V if len(near3(w)) >= min(3, top) and not near(w['i'], v['i']) and len([z for z in near3(w) if not near(z, v['i'])]) >= min(3, top)]
            if top >= 3 and not rival: i, rule, why, how = v['i'], v['rule'], v['why'], 'three readings' + ('' if near(v['i'], i) else ', moved')
            else: i, rule, why = v['i'], v['rule'], v['why']; how = card = 'split'; w = max((w for w in V if not near(w['i'], i)), key=lambda w: len(near3(w))); alt = dict(i=w['i'], w=w['w'], why=w['why'], by=len(near3(w)))
    if n in LATER: i, rule, how, why = LATER[n]; card = None
    rows.append(dict(n=n, chapter=t['chapter'], i=i, rule=rule, how=how, why=why, card=card, other=alt if card else None, r3_word=r3, readers=[x['a']['i'], x['b']['i']], script=t['rules'], script_rule=t['by'],
        script_dot=t['rules_dot'], script_dot_rule=t['by_dot'], live=t['now'], live_real=t['real'], on_site=t['on_site'], column=x['column'], sent=x['third'], greek=t['greek'], words=' '.join(C[t['chapter']]['words'][i:i + 6])))
# ---- the set as a whole
ns = [r['n'] for r in rows]
if len(set(ns)) != len(ns): bad.append('a number twice')
if not PART:
    want = [g[0] for k in C for g in C[k]['greek'] if re.fullmatch(r'\d+[ab](1|\d*[05])', g[0]) and not g[2]]; miss = [w for w in want if w not in ns ]
    if miss: bad.append(f'Greek lines 1, 5, 10 ... with no number: {miss}')
    site = [t['bekker'] for t in T if t['on_site']]; miss = [w for w in site if w not in ns]
    if miss or len(site) != 1837: bad.append(f'numbers of the site not placed: {miss} ({len(site)})')
kept = [r for r in rows if r['n'] not in MOVED]; back = [(p['n'], p['i'], r['n'], r['i']) for p, r in zip(kept, kept[1:]) if p['chapter'] == r['chapter'] and r['i'] <= p['i']]
if back: bad.append(f'runs backwards or shares a word: {back}')
flat = [g[0] for k in C for g in C[k]['greek'] if not g[2]] ; o = {l: i for i, l in enumerate(flat)}
if [o[n] for n in ns] != sorted(o[n] for n in ns): bad.append('not in the order of the Greek')
for r in rows:
    if r['n'] not in [g[0] for g in C[r['chapter']]['greek']]: bad.append(f"{r['n']} is not in chapter {r['chapter']}")
short = []
rx = lambda p: re.compile(r'\s+'.join(re.escape(w) for w in p.split())); out = []
for r in rows:
    k = r['chapter']; t = prose[k]; p = pos[k][r['i']]
    while p and t[p - 1] in '(\'"‘“[': p -= 1
    w = t[p:].split()
    for m in range(8, 60):
        at = ' '.join(w[:m]); hits = [(q, h.start()) for q, s in prose.items() for h in rx(at).finditer(s)]
        if len(hits) == 1 or m >= len(w): break
    if len(hits) > 1 and m >= len(w) and sum(h[0] == k for h in hits) == 1: short.append((r['n'], at)); hits = [(k, p)]      # the chapter's last words: found once in its chapter and column, not in the work
    if hits != [(k, p)]: bad.append(f"{r['n']}: phrase stands at {hits}, wanted {(k, p)}")
    r['at'] = at; out.append(f'- bekker: "{r["n"]}"\n  at: {json.dumps(at, ensure_ascii=False)}\n')
json.dump(rows, open(f'{HERE}/result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
open(f'{HERE}/anchors-proposed.yaml', 'w', encoding='utf-8').write("# PROPOSED places for the Bekker numbers of Ross's Metaphysics (audit, December 2026). Nothing reads this file.\n" + ''.join(out))
print('found once in its own chapter only:', short); print(len(rows), 'numbers;', len(bad), 'faults in the set'); [print('  FAULT', b) for b in bad]
def tell(name, key, rows=rows):
    d = [abs(r['i'] - r[key]) for r in rows if r[key] is not None]; print(f'{name}: {len(d)}; same word {sum(v == 0 for v in d)}, 1-2 {sum(1 <= v <= 2 for v in d)}, 3-5 {sum(3 <= v <= 5 for v in d)}, 6-11 {sum(6 <= v <= 11 for v in d)}, over 11 {sum(v > 11 for v in d)}, furthest {max(d, default=0)}; over 2 {sum(v > 2 for v in d)}')
for b in range(1, 15):
    v = [r for r in rows if r['chapter'].split('.')[0] == str(b)]
    if v: tell(f'book {b} against the site', 'live', v); print('    how', dict(collections.Counter(r['how'] for r in v)), 'cards', dict(collections.Counter(r['card'] for r in v if r['card'])))
tell('against the site', 'live'); tell('against the script, every stop', 'script'); tell('against the script, full stop only', 'script_dot')
S = [r for r in rows if r['script'] is not None and r['script'] != r['script_dot']]; print('where the two counts differ', len(S), ': every stop nearer', sum(abs(r['i'] - r['script']) < abs(r['i'] - r['script_dot']) for r in S), 'full stop nearer', sum(abs(r['i'] - r['script']) > abs(r['i'] - r['script_dot']) for r in S))
print('how settled:', collections.Counter(r['how'] for r in rows)); print('cards:', collections.Counter(r['card'] for r in rows if r['card']))
print('script overturned (over 2 words), by its rule:', {q: f"{sum(r['script_rule'] == q and abs(r['i'] - r['script']) > 2 for r in rows)} of {sum(r['script_rule'] == q for r in rows)}" for q in ('R1', 'R3', 'R4', 'R5', 'R6', 'R7')}); print('rule that fixed the place:', collections.Counter(r['rule'] for r in rows))
v = [abs(r['i'] - r['live']) for r in rows if r['column'] and r['live'] is not None]; print('column starts moved over 2 words from the site:', sum(x > 2 for x in v), 'of', len(v)); sys.exit(bool(bad))
