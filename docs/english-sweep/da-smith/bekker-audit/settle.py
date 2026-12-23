"""The audit's result. Run from a checkout whose sources/da-smith holds the corrected text (needs the pipeline's python).
python settle.py OUT AUDIT HERE    writes HERE/result.json and HERE/anchors-proposed.yaml, and checks the set as a whole.
sources/da-smith/anchors.yaml is read, never written."""
import collections, glob, json, os, re, sys
sys.path.insert(0, 'pipeline')
import yaml
from aristotle_pipeline import stage1_archive
O, A, HERE = sys.argv[1:4]; T = json.load(open(f'{O}/ticks.json')); C = json.load(open(f'{O}/chapters.json')); ORD = json.load(open(f'{O}/order.json'))
F = {x['n']: x for x in json.load(open(f'{O}/first.json'))}; third = {}
for f in sorted(glob.glob(f'{A}/answers/t[0-9]*-c.json')): third.update({x['n']: x for x in json.load(open(f))})
assert set(third) == {n for n, x in F.items() if x['third']}, 'a number that needs a third reader has none'
# the numbers R7 touches were read again by two fresh readers with R7 explained from John's taps (R7.md); those answers replace the first ones
again = json.load(open(f'{O}/again.json')); R = {}
for f in sorted(glob.glob(f'{A}/answers/r[0-9]-[abc].json')): R.setdefault(f[-6], {}).update({x['n']: x for x in json.load(open(f))})
assert all(n in R[r] for n in again for r in 'ab'), 'R7: a number not read twice'
apart = [n for n in again if n not in R.get('c', {}) and (abs(R['a'][n]['i'] - R['b'][n]['i']) > 2 or not R['a'][n]['settled'] or not R['b'][n]['settled'])]
assert not apart, f'R7: the two differ or one could not settle it: {apart}'
WRE = re.compile(r"[A-Za-z’'-]+"); low = lambda w: w.lower().replace('’', "'")
prose = {f'{b}.{c}': t for (b, c), t in stage1_archive._load_prose({'dir': 'da-smith', 'books': 3, 'chapter_marker': 'part'}).items()}
pos = {}
for k, t in prose.items():
    m = list(WRE.finditer(t)); assert [low(x.group()) for x in m] == [low(w) for w in C[k]['words']], k; pos[k] = [x.start() for x in m]
# after the end check: the fresh reader and the deciding reader's `better` agree on the chapter's opening word
LATER = {'412a3': (0, 'R1', 'the chapter opens with this line: Let the foregoing = τὰ μὲν δὴ ... παραδεδομένα')}
rows = []
for t in T:
    n = t['bekker']; x = F[n]; y = third.get(n); P = t['printed_line']; rd = [x['a']['i'], x['b']['i']]
    if n in again:
        a, b = R['a'][n], R['b'][n]; rd += [a['i'], b['i']]; y = R.get('c', {}).get(n)
        if y: i, rule, how = y['i'], y['rule'], 'again, third' if y['settled'] else 'unsettled'
        else: y = b if b['i'] == t['rules'] else a; i, rule, how = y['i'], y['rule'], 'again'
        y = dict(y, better=y.get('better') or a.get('better') or b.get('better'))
    elif y: i, rule, how = y['i'], y['rule'], 'third' if y['settled'] else 'unsettled'
    else: i, rule, how = (x['b']['i'], x['b']['rule'], 'two') if x['b']['i'] == t['rules'] else (x['a']['i'], x['a']['rule'], 'two')
    if n in LATER: i, rule, why = LATER[n]; how, y = 'end check', dict(why=why)
    rows.append(dict(n=n, chapter=t['chapter'], i=i, rule=rule, how=how, why=(y or x['a'])['why'], better=(y or {}).get('better'), print_reason=(y or {}).get('print'), other_count=(y or {}).get('other_count'),
        readers=rd, script=t['rules'], script_rule=t['by'], branch=t['now'], live=t['live'], printed_line=P,
        off_print=None if not P else 0 if P[0] <= i <= P[1] else i - P[0] if i < P[0] else i - P[1], reordered=bool(ORD.get(n, {}).get('reordered')), greek=t['greek'], words=' '.join(C[t['chapter']]['words'][i:i + 6]), sent=F[n]['third'] or []))
# ---- the set as a whole
bad = []; cur = [str(e['bekker']) for e in yaml.safe_load(open('sources/da-smith/anchors.yaml', encoding='utf-8'))]; ns = [r['n'] for r in rows]
if sorted(ns) != sorted(cur): bad.append(f'numbers: missing {set(cur) - set(ns)}, extra {set(ns) - set(cur)}')
if len(set(ns)) != len(ns): bad.append('a number twice')
want = [g[0] for k in C for g in C[k]['greek'] if re.fullmatch(r'\d+[ab](1|\d*[05])', g[0])]; miss = [w for w in want if w not in ns]
if miss: bad.append(f'Greek lines 1, 5, 10 ... with no number: {miss}')
back = [(p['n'], p['i'], r['n'], r['i']) for p, r in zip(rows, rows[1:]) if p['chapter'] == r['chapter'] and r['i'] <= p['i']]
if back: bad.append(f'runs backwards or shares a word: {back}')
for r in rows:
    if r['n'] not in [g[0] for g in C[r['chapter']]['greek']]: bad.append(f"{r['n']} is not in chapter {r['chapter']}")
rx = lambda p: re.compile(r'\s+'.join(re.escape(w) for w in p.split())); out = []
for r in rows:
    k = r['chapter']; t = prose[k]; o = pos[k][r['i']]
    while o and t[o - 1] in '(\'"‘“[': o -= 1
    w = t[o:].split()
    for m in range(8, 40):
        at = ' '.join(w[:m]); hits = [(q, h.start()) for q, s in prose.items() for h in rx(at).finditer(s)]
        if len(hits) == 1 or m >= len(w): break
    if hits != [(k, o)]: bad.append(f"{r['n']}: phrase stands at {hits}, wanted {(k, o)}")
    r['at'] = at; out.append(f'- bekker: "{r["n"]}"\n  at: {json.dumps(at, ensure_ascii=False)}\n')
order = lambda r: (int(r['n'][:3]), r['n'][3], int(re.sub(r'\D', '', r['n'][4:])))
if ns != [r['n'] for r in sorted(rows, key=order)]: bad.append('not in Bekker order')
json.dump(rows, open(f'{HERE}/result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
open(f'{HERE}/anchors-proposed.yaml', 'w', encoding='utf-8').write('# PROPOSED places for the Bekker numbers of Smith\'s De anima (audit of 2026-12-23). Nothing reads this file.\n' + ''.join(out))
print(len(rows), 'numbers;', len(bad), 'faults in the set'); [print('  FAULT', b) for b in bad]
def tell(name, key):
    d = [abs(r['i'] - r[key]) for r in rows if r['how'] != 'unsettled']; print(f'{name}: same word {sum(v == 0 for v in d)}, 1-2 {sum(1 <= v <= 2 for v in d)}, 3-5 {sum(3 <= v <= 5 for v in d)}, 6-11 {sum(6 <= v <= 11 for v in d)}, over 11 {sum(v > 11 for v in d)}, furthest {max(d)}')
print('how settled:', collections.Counter(r['how'] for r in rows)); print('unsettled', sum(r['how'] == 'unsettled' for r in rows), [r['n'] for r in rows if r['how'] == 'unsettled']); tell('against this branch', 'branch'); tell('against the live site', 'live'); tell('against the script', 'script')
print('better place than the rules’:', [(r['n'], r['rule'], r['i'], r['better']['i']) for r in rows if r['better']])
print('script overturned (over 2 words), by the script’s rule:', {q: f"{sum(r['script_rule'] == q and abs(r['i'] - r['script']) > 2 for r in rows)} of {sum(r['script_rule'] == q for r in rows)}" for q in ('R1', 'R3', 'R4', 'R5', 'R6', 'R7')})
print('rule that fixed the place:', collections.Counter(r['rule'] for r in rows)); P = [r for r in rows if r['off_print'] is not None]
print('from the printed line: on it', sum(r['off_print'] == 0 for r in P), 'within 11 words', sum(abs(r['off_print']) <= 11 for r in P), 'of', len(P)); v = [abs(r['i'] - r['branch']) for r in rows if order(r)[2] == 1]; print('column starts moved over 2 words from this branch:', sum(x > 2 for x in v), 'of', len(v))
sys.exit(bool(bad))
