"""The audit's result for one translation, and the checks on the set as a whole. Needs the pipeline's python (yaml).
The file holds the rule's word for R3, R4, R5 and R6; result.json keeps both words and the readers' preference (`both`).
python settle.py OUT READ HERE [BOOKS] [--other R3,R4]    writes HERE/<Work>/result.json and anchors-proposed.yaml. The live anchors are read, never written."""
import collections, glob, json, os, re, sys
sys.path.insert(0, 'pipeline')
from aristotle_pipeline import stage1_archive
OTHER = sys.argv.pop(sys.argv.index('--other') + 1).split(',') if '--other' in sys.argv else []        # R3,R4,R5,R6: write the readers' word for these, once John has ruled
if OTHER: sys.argv.remove('--other')
O, R, HERE = sys.argv[1:4]; W = os.path.basename(O); T = json.load(open(f'{O}/ticks.json')); C = json.load(open(f'{O}/chapters.json')); SRC = {'Top': ('top-pickard', 8), 'SE': ('sr-pickard', 1), 'Poet': ('poet-fyfe', 1)}[W]
# the site's own order is not Bekker's everywhere (225a35 stood before 225a10), so take the Greek's
T.sort(key=lambda t: (list(C).index(t['chapter']), next((i for i, g in enumerate(C[t['chapter']]['greek']) if g[0] == t['line']), 10**6)))
bs = sys.argv[4].split(',') if len(sys.argv) > 4 else sorted({k.split('.')[0] for k in C}); T = [t for t in T if t['chapter'].split('.')[0] in bs]; whole = len(sys.argv) <= 4
EMPTY = [t['bekker'] for t in T if not t['greek']]; T = [t for t in T if t['greek']]; print('left out, the Greek line is empty and there is nothing to mark:', EMPTY)
F = {x['n']: x for x in json.load(open(f'{O}/first.json'))}; third = {}
for f in sorted(glob.glob(f'{R}/answers/{W}t*-c.json')): third.update({x['n']: x for x in json.load(open(f))})
need = {t['bekker'] for t in T if t['greek'] and F[t['bekker']]['third']}; assert need <= set(third), ('no third reading', need - set(third))
LATER = json.load(open(f'{HERE}/later.json')).get(W, {}) if os.path.exists(f'{HERE}/later.json') else {}       # places changed after the end check, each with its reason
WRE = re.compile(r"[A-Za-z’'-]+"); low = lambda w: w.lower().replace('’', "'")
prose = {f'{b}.{c}': t for (b, c), t in stage1_archive._load_prose({'dir': SRC[0], 'books': SRC[1], 'chapter_marker': 'part'}).items()}; pos = {}
for k, t in prose.items():
    m = list(WRE.finditer(t)); assert [low(x.group()) for x in m] == [low(w) for w in C[k]['words']], k; pos[k] = [x.start() for x in m]
rows = []
for t in T:
    n = t['bekker']; col = n.endswith(('a1', 'b1')); x = F.get(n); y = third.get(n) if n in need else None; card = None; better = None; ws = C[t['chapter']]['words']
    both = None
    if not t['greek']: i, rule, how, why = t['now'], None, 'no Greek line', 'the Greek line is empty; the number is left where the site has it'
    else:
        v = y or min((x['a'], x['b']), key=lambda v: abs(v['i'] - t['rules']) if t['rules'] is not None else 0); i, rule, how, why, better = v['i'], v['rule'], 'third' if y else 'two', v['why'], v.get('better')
        vs = [z for z in (x['a'], x['b'], y) if z and z.get('other') and z['rule'] == rule]
        if v.get('other') or vs:
            o = v.get('other') or vs[0]['other']; both = dict(rule=rule, rule_word=dict(i=i, w=' '.join(ws[i:i + 5])), other_word=dict(i=o['i'], w=' '.join(ws[o['i']:o['i'] + 5])), prefer=[z['prefer'] for z in vs], agree=sum(abs(z['other']['i'] - o['i']) <= 2 for z in vs), of=len(vs))
            if rule in OTHER and abs(o['i'] - i) > 2: i, how, why = o['i'], how + ', the line’s own words', why + '; put on the line’s own first words (--other)'
        if y and not y['settled']: card = 'unsettled'
        elif better: card = 'better'
    if n in LATER: v = LATER[n]; i, why, how, card, better, rule = v['i'], v['why'], v.get('how', 'end check'), v.get('card'), v.get('better'), v.get('rule', rule)
    moved = bool((y or {}).get('moved') if y else x and x.get('moved'))
    if moved and how in ('two', 'third'): how = 'moved line'
    rows.append(dict(n=n, chapter=t['chapter'], i=i, rule=rule, how=how, card=card, both=both, added=bool(t.get('added')), why=why, better=better, readers=[x[r]['i'] for r in 'ab'] if x else [], third=y['i'] if y else None, script=t['rules'], script_rule=t['by'], script_fullstop=t['rules_dot'], script_fullstop_rule=t['by_dot'], now=t['now'], estimated=not t['real'], greek=t['greek'], words=' '.join(ws[i:i + 6]), sent=x['third'] if x else [], r3=x['r3'] if x else None))
bad = []; ns = [r['n'] for r in rows]
if len(set(ns)) != len(ns): bad.append('a number twice')
if whole:
    site = {f"{s['id'].split(':')[1]}{t['n']}" for f in glob.glob(f'{os.path.dirname(O)}/dist/{W}/book-*.json') for s in json.load(open(f))['segments'] for t in (s.get('english') or {}).get('bekker', [])}
    add = {r['n'] for r in rows if r['added']}; print('added, no number on the site:', sorted(add))
    site -= set(EMPTY)
    if set(ns) - add != site or add & site: bad.append(f'numbers: missing {site - set(ns)}, extra {set(ns) - site}')
    lines = [g[0] for k in C for g in C[k]['greek'] if re.fullmatch(r'\d+[ab](1|\d*[05])', g[0])]; print('Greek lines 1, 5, 10 ... that have no number on the site:', [l for l in dict.fromkeys(lines) if l not in ns])
mv = [r['n'] for r in rows if r['how'] == 'moved line']; print('moved lines, on their true words:', mv)
stay = [r for r in rows if r['how'] != 'moved line']
back = [(p['n'], p['i'], r['n'], r['i']) for p, r in zip(stay, stay[1:]) if p['chapter'] == r['chapter'] and r['i'] <= p['i']]
if back: bad.append(f'runs backwards or shares a word: {back}')
order = lambda r: (int(re.match(r'\d+', r['n'])[0]), re.search('[ab]', r['n'])[0], int(re.split('[ab]', r['n'])[1])); chk = list(C)
if ns != [r['n'] for r in sorted(rows, key=order)]: bad.append('not in Bekker order')
if [chk.index(r['chapter']) for r in rows] != sorted(chk.index(r['chapter']) for r in rows): bad.append('chapters out of order')
for r in rows:
    if r['greek'] and r['n'] not in [g[0].replace('~2', '') for g in C[r['chapter']]['greek']]: bad.append(f"{r['n']} is not in chapter {r['chapter']}")
    if not 0 <= r['i'] < len(C[r['chapter']]['words']): bad.append(f"{r['n']} off the text")
# a phrase is looked for in the whole translation, chapter after chapter, so one at a chapter's end may run on into the next
joined, base = '', {}
for k in C: base[k] = len(joined); joined += prose[k] + '\n\n'
rx = lambda p: re.compile(r'\s+'.join(re.escape(w) for w in p.split())); out = []
for r in rows:
    k = r['chapter']; t = prose[k]; o = base[k] + pos[k][r['i']]; t = joined
    while o and t[o - 1] in '(\'"‘“[': o -= 1
    w = t[o:min(o + 1200, max(base[q] + len(prose[q]) for q in C if q.split('.')[0] == k.split('.')[0]))].split()        # never over a book's end
    for m in range(8, 60):
        at = ' '.join(w[:m]); hits = [h.start() for h in rx(at).finditer(joined)]
        if len(hits) == 1 or m >= len(w): break
    if hits != [o]: bad.append(f"{r['n']}: phrase stands at {hits}, wanted {o}")
    if (fixed := LATER.get(r['n'], {}).get('at')):        # the line's words are not counted words (a verse left in Greek): the phrase itself is given
        at = fixed; q = [h.start() for h in rx(at).finditer(joined)]
        if len(q) != 1 or not base[k] < q[0] < base[k] + len(prose[k]): bad.append(f"{r['n']}: given phrase stands at {q}")
    r['at'] = at; out.append(f'- bekker: "{r["n"]}"\n  at: {json.dumps(at, ensure_ascii=False)}\n')
os.makedirs(f'{HERE}/{W}', exist_ok=True); json.dump(rows, open(f'{HERE}/{W}/result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
if whole: open(f'{HERE}/{W}/anchors-proposed.yaml', 'w', encoding='utf-8').write(f'# PROPOSED places for the Bekker numbers of sources/{SRC[0]} (audit of December 2026). Nothing reads this file.\n' + ''.join(out))
print(W, 'books', ','.join(bs), len(rows), 'numbers;', len(bad), 'faults in the set'); [print('  FAULT', b) for b in bad]
def tell(name, key, rr=rows):
    d = [abs(r['i'] - r[key]) for r in rr if r[key] is not None and r['greek']]; print(f'{name}: same word {sum(v == 0 for v in d)}, 1-2 {sum(1 <= v <= 2 for v in d)}, 3-5 {sum(3 <= v <= 5 for v in d)}, 6-11 {sum(6 <= v <= 11 for v in d)}, over 11 {sum(v > 11 for v in d)}, furthest {max(d)}')
print('how settled:', dict(collections.Counter(r['how'] for r in rows)), 'sent to a third', len(need)); tell('against the site', 'now'); tell('against the script, every stop', 'script'); tell('against the script, full stop only', 'script_fullstop')
print('for John:', [(r['n'], r['card'], r['rule'], r['i'], (r['better'] or {}).get('i')) for r in rows if r['card']])
for k, q in (('script', 'script_rule'), ('script_fullstop', 'script_fullstop_rule')): print(f'{k} overturned (over 2 words), by its rule:', {u: f"{sum(r[q] == u and abs(r['i'] - r[k]) > 2 for r in rows)} of {sum(r[q] == u for r in rows)}" for u in ('R1', 'R3', 'R4', 'R5', 'R6', 'R7')})
print('column starts:', sum(r['n'].endswith(('a1', 'b1')) for r in rows), 'R3 put aside', sum(r['how'].startswith('R3 put') for r in rows), '| how the readers took R3:', dict(collections.Counter(r['r3'] for r in rows if r['r3'])))
open_ = [r for r in rows if r['both'] and abs(r['both']['rule_word']['i'] - r['both']['other_word']['i']) > 2]
print('two words kept, over two words apart, by rule:', {u: (len(v := [r for r in open_ if r['both']['rule'] == u]), 'readers’ votes', dict(collections.Counter(q for r in v for q in r['both']['prefer']))) for u in ('R3', 'R4', 'R5', 'R6')})
sys.exit(bool(bad))
