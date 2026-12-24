"""The audit's result for the books given. python settle.py OUT AUD SLOT HERE [books, e.g. 123]     (repo root; needs yaml and the pipeline)
Writes HERE/<jowett|ellis>/result.json and anchors-proposed.yaml, and checks the set as a whole. The live anchors are read, never written.

Who decides: the two blind readers where they agree within two words and nothing else asks for a look; else the third reader.
A column's first line: where both blind readers object to R3's word and agree on another within two words, theirs stands; where the
third reader's better word is within two of a blind reader's objection, that word stands (two of three); where the third reader wants a better word
no blind reader named, it is open. Elsewhere the rules' word stands and `better` is kept beside it."""
import collections, glob, json, os, re, sys
sys.path.insert(0, 'pipeline')
import yaml
from aristotle_pipeline import stage1_archive
O, A, SLOT, HERE = sys.argv[1:5]; BK = sys.argv[5] if len(sys.argv) > 5 else '12345678'; NAME = {'english': 'jowett', 'ross': 'ellis'}[SLOT]; OUT = f'{HERE}/{NAME}'; os.makedirs(OUT, exist_ok=True)
C = {k: c for k, c in json.load(open(f'{O}/chapters.json')).items() if k[0] in BK}; T = [t for t in json.load(open(f'{O}/ticks.json')) if t['chapter'][0] in BK]
F = {x['n']: x for b in BK for x in json.load(open(f'{A}/first-{b}.json'))}; third = {}
for b in BK:
    for f in sorted(glob.glob(f'{A}/answers/t{b}-*-c.json')): third.update({x['n']: x for x in json.load(open(f))})
assert set(third) == {n for n, x in F.items() if x['third']}, ('needs a third reader and has none, or has one too many', set(third) ^ {n for n, x in F.items() if x['third']})
P = f'{OUT}/after-check.json'; LATER = json.load(open(P)) if os.path.exists(P) else {}        # changed by hand, with the reason: to keep the order, or after the end check
WRE = re.compile(r"[A-Za-z’'-]+"); low = lambda w: w.lower().replace('’', "'")
prose = {f'{b}.{c}': t for (b, c), t in stage1_archive._load_prose({'english': dict(dir='pol-jowett', books=8, chapter_marker='part_roman'), 'ross': dict(dir='pol-ellis', books=8, chapter_marker='number')}[SLOT]).items()}
FN = re.compile(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]"); pos = {}
for k in C:
    m = [x for x in WRE.finditer(FN.sub(lambda z: '\0' * len(z.group()), prose[k]))]; assert [low(x.group()) for x in m] == [low(w) for w in C[k]['words']], f'{k}: the source is not the text that was read'; pos[k] = [x.start() for x in m]
X = {r: {x['n']: x for x in json.load(open(f'{A}/answers/x1-{r}.json'))} if os.path.exists(f'{A}/answers/x1-{r}.json') else {} for r in 'ab'}      # cross.py: numbers whose English stands in the chapter beside
# numbers that fit the pattern the end check found, read again by two fresh readers (again.py, AGAIN.md) and by a third where those differ; their answers replace the first
AG = {n for n in json.load(open(f'{A}/again.json'))} if os.path.exists(f'{A}/again.json') else set(); Z = {}
for f in sorted(glob.glob(f'{A}/answers/[rq][0-9]*-[abc].json')): Z.setdefault(f[-6], {}).update({x['n']: x for x in json.load(open(f))})
AG = {n for n in AG if n in F and all(n in Z.get(r, {}) for r in 'ab')} if '--partial' in sys.argv else {n for n in AG if n in F}
assert all(n in Z.get(r, {}) for n in AG for r in 'ab'), 'a number to be read again has not been read twice'
apart = [n for n in AG if n not in Z.get('c', {}) and (abs(Z['a'][n]['i'] - Z['b'][n]['i']) > 2 or not Z['a'][n]['settled'] or not Z['b'][n]['settled'])]; assert not apart, f'read again and still apart: {apart}'
# numbers that rested on one deciding reader (votes.py, blind.py): one more blind reading, and a second where that is over two words off; three readings within two words carry it
V = {}; ALLR = {}
for f in sorted(glob.glob(f'{A}/answers/[vw][0-9]*-a.json')): V.update({x['n']: x for x in json.load(open(f))})
for f in sorted(glob.glob(f'{A}/answers/[btrqvw][0-9]*.json')):
    for x in json.load(open(f)): ALLR.setdefault(x['n'], []).append((os.path.basename(f)[0], x))
MORE = []
def carried(n, i, rule, how, words):
    """(place, rule, how, why or None, other place or None) once every reading of n is counted"""
    read = 'read' in rule or 'opening' in how; v = []
    for f, x in ALLR[n]:
        o = x.get('objection') or x.get('better'); v.append(((o['i'], x['rule'] + ', read', o['why']) if read and o and abs(o['i'] - x['i']) > 2 else (x['i'], x['rule'], x['why'])))
    k = lambda p: sum(abs(z[0] - p) <= 2 for z in v)
    if k(i) >= 3: return i, rule, how + ', and three readings', None, None
    best = max((z for z in v if abs(z[0] - i) > 2), key=lambda z: k(z[0]))
    if k(best[0]) >= 3 and not read: return best[0], best[1], 'moved by three readings', best[2], None
    if not any(f == 'w' for f, _ in ALLR[n]): MORE.append(n); return i, rule, how, None, None
    if rule == 'R3, read':      # a column start, all agree on R3's word and fewer than three want another: R3 stands
        q = next(x for _, x in ALLR[n] if x['rule'] == 'R3'); return q['i'], 'R3', 'R3 stands, two readers against it', q['why'], dict(i=i, w=' '.join(words[i:i + 4]), why='two of the readers')
    return i, rule, 'unsettled', f'{len(v)} readings are split', dict(i=best[0], w=' '.join(words[best[0]:best[0] + 4]), why=best[2])
GAP = {'ross': ('1311b10', '1311b15', '1311b20', '1335b25')}.get(SLOT, ())      # Ellis leaves out 1311b6-23 and 1335b21-26 (dots in his text): these have no English to stand on, and get no phrase
rows = []
for t in T:
    n = t['bekker']; x = F[n]; y = third.get(n); a, b = x['a'], x['b']; col = n.endswith(('a1', 'b1')); obj = [z['objection'] for z in (a, b) if z.get('objection')]; bet = None; W = C[t['chapter']]['words']
    if x['both'] is not None: z = next(o for o in obj if o['i'] == x['both']); i, rule, how, why = z['i'], 'R3, read', 'both readers against R3', z['why']
    elif y:
        i, rule, how, why, bet = y['i'], y['rule'], 'third' if y['settled'] else 'unsettled', y['why'], y.get('better')
        if bet and abs(bet['i'] - i) <= 2: bet = None
        if bet and bet['i'] == 0 and C[t['chapter']]['greek'][0][0] == n: i, how, why, bet = 0, 'third, chapter opening', bet['why'], None      # the chapter opens with this line in both languages: as 412a3 in the De anima
        if bet and col and rule == 'R3':
            if any(abs(o['i'] - bet['i']) <= 2 for o in obj): i, rule, how, why, bet = bet['i'], 'R3, read', 'third with a reader against R3', bet['why'], None
            else: how = 'open R3'
    else: z = b if b['i'] == t['rules'] else a; i, rule, how, why = z['i'], z['rule'], 'two', z['why']
    if n in AG:
        p, q = Z['a'][n], Z['b'][n]; y = Z.get('c', {}).get(n)
        z = y or (q if q['i'] == t['rules'] or q['i'] == i else p); i, rule, how, why, bet = z['i'], z['rule'], ('again, third' if y else 'again') if z['settled'] else 'unsettled', z['why'], z.get('better') or (None if y else p.get('better') or q.get('better'))
        if bet and abs(bet['i'] - i) <= 2: bet = None
    ch = t['chapter']
    if n in X['a'] and n not in LATER:
        a, b = X['a'][n], X['b'][n]; assert abs(a['i'] - b['i']) <= 2, (n, 'the two readers of the chapter breaks differ'); g = a['i']; ch = [k for k in C if k[0] == ch[0] and C[k]['base'] <= g][-1]
        i, rule, how, why, bet, obj = g - C[ch]['base'], a['rule'], 'two, across a chapter break', a['why'], a.get('objection') and b.get('objection'), []; W = C[ch]['words']; bet = bet and dict(bet, i=bet['i'] - C[ch]['base'])
    if n in V and n not in GAP:
        i, rule, how, y2, b2 = carried(n, i, rule, how, W); why = y2 or why; bet = b2 or (bet if y2 is None else None)
    if n in GAP: how, why, bet = 'no English', 'Ellis leaves out the English of ' + ('1335b21-26' if n[:4] == '1335' else '1311b6-23'), None
    if n in LATER: i, rule, why = LATER[n]['i'], LATER[n]['rule'], LATER[n]['why']; how = LATER[n].get('how', 'end check'); bet = LATER[n].get('better'); ch = LATER[n].get('chapter', ch); W = C[ch]['words']
    rows.append(dict(readings=[x['i'] for _, x in ALLR[n]], n=n, chapter=ch, greek_chapter=t['chapter'], g=C[ch]['base'] + i, i=i, words=' '.join(W[i:i + 6]), rule=rule, how=how, why=why, better=bet, readers=[a['i'], b['i']], free=[a['free'], b['free']], objections=[[o['i'], o['why']] for o in obj],
        r3=y['i'] if y and y['rule'] == 'R3' else a['i'] if a['rule'] == 'R3' else None, today=None if t['now'] is None else t['now'] + C[t['chapter']]['base'] - C[ch]['base'], today_real=t['real'], script=t['rules'], script_rule=t['by'], script_full_stop=t['rules_plain'], script_full_stop_rule=t['by_plain'], sent=x['third'], greek=t['greek']))
json.dump(MORE, open(f'{A}/more.json', 'w'))
if MORE: print('one more blind reading is over two words off, a second is needed:', len(MORE), MORE)
# ---- the set as a whole
bad = []; ns = [r['n'] for r in rows]; spine = [g[0] for k in C for g in C[k]['greek'] if not g[2]]; IX = {l: q for q, l in enumerate(spine)}
want = [l for l in spine if re.fullmatch(r'\d+[ab](1|\d*[05])', l)]; miss = [w for w in want if w not in ns]; assert want
if miss: bad.append(f'Greek lines with no number: {miss}')
if len(set(ns)) != len(ns): bad.append('a number twice')
if [IX[n] for n in ns] != sorted(IX[n] for n in ns): bad.append('not in Bekker order')
back = [(p['n'], p['i'], p['how'], r['n'], r['i'], r['how']) for p, r in zip([x for x in rows if x['how'] != 'no English'], [x for x in rows if x['how'] != 'no English'][1:]) if p['chapter'][0] == r['chapter'][0] and r['g'] <= p['g']]
MV = {r['n'] for r in rows if r['how'] == 'moved line'}; seen = {n for n in MV if any(n in (p[0], p[3]) for p in back)}
if MV - seen: bad.append(f'declared as moved, but in order: {MV - seen}')
back = [x for x in back if x[0] not in MV and x[3] not in MV]
if back: bad.append(f'runs backwards or shares a word: {back}')
for r in rows:
    if r['n'] not in [g[0] for g in C[r['chapter']]['greek']] and 'chapter break' not in r['how'] and not (r['n'] in LATER and LATER[r['n']].get('chapter') != r['greek_chapter']): bad.append(f"{r['n']} is not in chapter {r['chapter']}")
rx = lambda p: re.compile(r'\s+'.join(re.escape(w) for w in p.split())); out = []
for r in rows:
    if r['how'] == 'no English': continue
    k = r['chapter']; s = prose[k]; o = pos[k][r['i']]
    while o and s[o - 1] in '(\'"‘“[': o -= 1
    w = s[o:].split()
    for m in range(min(8, len(w)), 60):
        at = ' '.join(w[:m]); hits = [(q, h.start()) for q, z in prose.items() for h in rx(at).finditer(z)]
        if len(hits) == 1 or m >= len(w): break
    while len(hits) > 1 and r['i'] > 0 and pos[k][r['i']] > len(s) - 60:      # the last words of a chapter, too few to be a phrase found once: start it earlier
        r['i'] -= 1; r['g'] -= 1; o = pos[k][r['i']]; at = ' '.join(s[o:].split()); hits = [(q, h.start()) for q, z in prose.items() for h in rx(at).finditer(z)]; r['words'] = ' '.join(C[k]['words'][r['i']:]); r['moved_for_phrase'] = True
    if hits != [(k, o)]: bad.append(f"{r['n']}: phrase {at!r} stands at {hits}, wanted {(k, o)}")
    r['at'] = at; out.append(f'- bekker: "{r["n"]}"\n  at: {json.dumps(at, ensure_ascii=False)}\n')
json.dump(rows, open(f'{OUT}/result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
open(f'{OUT}/anchors-proposed.yaml', 'w', encoding='utf-8').write(f'# PROPOSED places for the Bekker numbers of {NAME.title()}\'s Politics, books {BK[0]}-{BK[-1]} (audit of 2026-12). Nothing reads this file.\n' + ''.join(out))
assert [str(e['bekker']) for e in yaml.safe_load(open(f'{OUT}/anchors-proposed.yaml', encoding='utf-8'))] == [r['n'] for r in rows if r['how'] != 'no English']
Cn = collections.Counter; print(NAME, 'books', BK, len(rows), 'numbers;', len(bad), 'faults in the set'); [print('  FAULT', z) for z in bad]
OPEN = ('unsettled', 'open R3', 'no English')
def tell(name, key, rs):
    d = [abs(r['i'] - r[key]) for r in rs if r['how'] not in OPEN and r[key] is not None]; print(f"  {name}: {len(d)} compared; same word {sum(v == 0 for v in d)}, 1-2 {sum(1 <= v <= 2 for v in d)}, 3-5 {sum(3 <= v <= 5 for v in d)}, 6-11 {sum(6 <= v <= 11 for v in d)}, over 11 {sum(v > 11 for v in d)}, furthest {max(d)}")
print('how settled:', dict(Cn(r['how'] for r in rows))); tell('against today', 'today', rows); tell('against the script', 'script', rows); tell('against the script, full stop only', 'script_full_stop', rows)
print('unsettled', [r['n'] for r in rows if r['how'] == 'unsettled'], '| open R3', [r['n'] for r in rows if r['how'] == 'open R3']); print('better than the rules, not R3:', [(r['n'], r['rule'], r['i'], r['better']['i']) for r in rows if r['better'] and r['how'] not in OPEN])
over = lambda r: r['script'] is None or abs(r['i'] - r['script']) > 2
print('script overturned by over 2 words, by its rule:', {q: f"{sum(over(r) for r in rows if r['script_rule'] == q)} of {sum(r['script_rule'] == q for r in rows)}" for q in ('R1', 'R3', 'R4', 'R5', 'R6', 'R7', None)}); print('rule that fixed the place:', dict(Cn(r['rule'] for r in rows)))
sys.exit(bool(bad))
