"""The audit's result for one work, as far as it has been read. From the repo root, with the pipeline's python (yaml).
python settle.py WORK KEY READ [BOOKS]     BOOKS such as 1-3; all when left out
Writes <WORK>/result.json and <WORK>/anchors-proposed.yaml beside this file, and checks the set as a whole. The live anchors are read, never written."""
import collections, glob, json, os, re, sys
sys.path.insert(0, 'pipeline')
import yaml
from aristotle_pipeline import stage1_archive
WK, K, R = sys.argv[1:4]; HERE = os.path.dirname(os.path.abspath(__file__)) + '/' + WK; os.makedirs(HERE, exist_ok=True)
cfg = yaml.safe_load(open(f'manifests/{WK}.yaml'))['english']['primary']; C = json.load(open(f'{R}/chapters.json'))['chapters']; T = json.load(open(f'{K}/ticks.json')); NB = cfg['books']
lo, hi = map(int, sys.argv[4].split('-')) if len(sys.argv) > 4 else (1, NB); bk = lambda x: int(x['chapter'].split('.')[0]); T = [t for t in T if lo <= bk(t) <= hi]
F, third = {}, {}
for f in glob.glob(f'{K}/first-*.json'): F.update({x['n']: x for x in json.load(open(f)) if x['n'] in {t['bekker'] for t in T}})
for f in sorted(glob.glob(f'{R}/answers/t[0-9]*-c.json')): third.update({x['n']: x for x in json.load(open(f)) if x['n'] in F})
assert set(third) == {n for n, x in F.items() if x['third']}, f"third reader: {set(third) ^ {n for n, x in F.items() if x['third']}}"
# the numbers where R7 is close were read again by two fresh readers with the count spelled out, and a third where those differ; these answers replace the first ones
G = {}
for f in sorted(glob.glob(f'{R}/answers/r{WK}-[0-9]*-[abc].json')): G.setdefault(f[-6], {}).update({x['n']: x for x in json.load(open(f)) if x['n'] in F})
again = set(G.get('a', {})) | set(G.get('b', {})); open_ = [n for n in again if n not in G.get('c', {}) and (n not in G.get('a', {}) or n not in G.get('b', {}) or abs(G['a'][n]['i'] - G['b'][n]['i']) > 2 or not (G['a'][n]['settled'] and G['b'][n]['settled']))]
if open_: print('REREAD, STILL APART:', open_); json.dump(open_, open(f'{K}/apart.json', 'w'))
LATER = json.load(open(f'{HERE}/later.json')) if os.path.exists(f'{HERE}/later.json') else {}      # changed after the end check: {number: {i, rule, how, why, settled, better}}
WRE = re.compile(r"[A-Za-z’'-]+"); low = lambda w: w.lower().replace('’', "'"); COL = re.compile(r'[ab]1$')
prose = {f'{b}.{c}': re.sub(r'\[\^[^\]]+\]|\[\[[^\]]+\]\]', '', t) for (b, c), t in stage1_archive._load_prose(cfg).items()}; pos = {}
for k in C:
    m = list(WRE.finditer(prose[k])); assert [low(x.group()) for x in m] == [low(w) for w in C[k]['words']], k; pos[k] = [x.start() for x in m]
# a line the translator leaves out: both readers found it so
UN = {n for n, x in F.items() if x['a']['free'] and x['b']['free'] and all(re.search('not translated|untranslated|no English|omit', x[r]['why'], re.I) for r in 'ab')}
UN |= {n for n, y in third.items() if y['why'].lower().startswith('not translated')}
# A number a deciding reader settled needs three readings within two words of each other. Where it has fewer, a fourth reader read it blind (set dWORK), and where that
# reading is over two words from the settled place, a fifth (eWORK). A cluster of three carries; with none the number is unsettled.
X = {}
for q in 'de':
    X[q] = {}
    for f in sorted(glob.glob(f'{R}/answers/{q}{WK}-*-c.json')): X[q].update({x['n']: x for x in json.load(open(f)) if x['n'] in F})
ATSEAM = {n for f in glob.glob(os.path.join(os.path.dirname(R.rstrip('/')), 'SEAM*/seams.json')) for b in json.load(open(f)).values() if b['work'] == WK for n in b['numbers']}      # settled by the seam readings below
need = {'d': [], 'e': []}; moved = []
def weigh(n, i, rule, how, y, rd):
    more = [X[q][n] for q in 'de' if n in X[q]]; near = lambda j: sum(abs(j - k) <= 2 for k in rd + [z['i'] for z in more])
    if near(i) >= 3: return i, rule, how + (', confirmed' if more else ''), y
    if n not in X['d']: need['d'].append(n); return i, rule, how, y
    pool = [i] + [z['i'] for z in more] + rd; best = max(pool, key=lambda j: (near(j), j == i))
    if near(best) < 3 and n not in X['e']: need['e'].append(n); return i, rule, how, y
    if near(best) < 3 or any(abs(j - best) > 2 and near(j) == near(best) for j in pool): return i, rule, 'unsettled', dict(y, better=dict(i=more[-1]['i'], w=more[-1]['w'], why=more[-1]['why']))
    z = next((z for z in more if z['i'] == best), None); moved.append((n, i, best)); return best, z['rule'] if z else rule, 'three of the readings', dict(z or y, better=None)
rows = []
for t in T:
    n = t['bekker']
    if t['opening']: i, rule, how, y, rd = 0, 'opening', 'chapter opening', dict(why='the chapter opens inside this line; the number marks its opening'), []
    else:
        x = F[n]; y = third.get(n); rd = [x['a']['i'], x['b']['i']]
        if n in LATER: y = LATER[n]; i, rule, how = y['i'], y['rule'], y['how'] if y.get('settled', True) else 'unsettled'
        elif n in again and n not in open_:
            a, b = G['a'][n], G['b'][n]; rd += [a['i'], b['i']]; y = G.get('c', {}).get(n)
            if y: i, rule, how = y['i'], y['rule'], 'reread, third' if y['settled'] else 'unsettled'
            else: y = b if b['i'] == t['rules'] else a; i, rule, how = y['i'], y['rule'], 'reread'
            y = dict(y, better=y.get('better') or a.get('better') or b.get('better'))
        elif y and COL.search(n) and y.get('r3') and not (x['a'].get('objection') and x['b'].get('objection')):      # one blind reader alone doubts R3 and the third is with it: the rule's word stands, and it is a card
            i, rule, how = y['r3']['i'], 'R3', 'third'; y = dict(y, better=dict(i=y['i'], w=y['w'], why=y['why']), why='R3; ' + y['why'])
        elif y: i, rule, how = y['i'], y['rule'] if not (COL.search(n) and y.get('r3')) else 'R3 overruled', 'third' if y['settled'] else 'unsettled'
        elif x['stand'] is not None: s = next(x[r] for r in 'ab' if x[r]['objection']['i'] == x['stand']); i, rule, how, y = x['stand'], 'R3 overruled', 'two, against R3', dict(why=s['objection'].get('why'), r3=dict(i=s['i'], w=s['w']))
        else: y = x['b'] if x['b']['i'] == t['rules'] else x['a']; i, rule, how = y['i'], y['rule'], 'two'
        if how in ('third', 'reread, third') and n not in UN and n not in ATSEAM and not (COL.search(n) and y.get('better')):
            rd3 = ([x[r]['objection']['i'] if COL.search(n) and x[r].get('objection') else x[r]['i'] for r in 'ab'] + ([third[n]['i']] if n in third else []) + [G[r][n]['i'] for r in 'abc' if n in again and n in G.get(r, {})])
            i, rule, how, y = weigh(n, i, rule, how, y, rd3)
    rows.append(dict(n=n, chapter=t['chapter'], i=i, rule=rule, how=how, why=y['why'], better=y.get('better'), r3=y.get('r3'), untranslated=n in UN,
        readers=rd, objections=[F[n][r]['objection']['i'] for r in 'ab' if F[n][r].get('objection')] if n in F else [], sent=F[n]['third'] if n in F else [], script=t['rules'], script_rule=t['by'], script_full_stop_only=t['rules_dot'], live=t['now'], live_chapter=t['now_chapter'],
        greek=t['greek'], words=' '.join(C[t['chapter']]['words'][i:i + 6])))
# ---- numbers at a chapter seam, read again with both chapters shown (seams.py). A number that is there only to mark the chapter's opening (not a 1, 5, 10 line) stays on the chapter's first word.
seam_apart, seam = [], {}
for SM in sorted(glob.glob(os.path.join(os.path.dirname(R.rstrip('/')), 'SEAM*'))):
    B = json.load(open(f'{SM}/seams.json')); SC = json.load(open(f'{SM}/chapters.json')); W2 = {k: {g[0] for g in c['greek']} for k, c in SC['chapters'].items()}
    for f in sorted(glob.glob(f'{SM}/answers/1-1-[a-z].json')):
        for x in json.load(open(f)):
            k = next(k for k in B if B[k]['work'] == WK and x['n'] in W2[k] and x['n'] in B[k]['numbers']) if any(b['work'] == WK and x['n'] in b['numbers'] for b in B.values()) else None
            if k is None: continue
            b = B[k]; ch, i = (b['first'], x['i'] + b['start']) if x['i'] < b['cut'] else (b['second'], x['i'] - b['cut']); e = seam.setdefault(x['n'], dict(chapters=[b['first'], b['second']], said=[])); e['said'].append(dict(x, chapter=ch, i=i, at=C[ch]['base'] + i))
for r in rows:
    n = r['n']; e = seam.get(n)
    if not e: continue
    P = [z['at'] for z in e['said']]; near = lambda q: sum(abs(q - v) <= 2 for v in P); best = max(e['said'], key=lambda z: near(z['at'])); r['seam'] = e['chapters']
    if not re.search(r'[ab](1|\d*[05])$', n): r.update(how='chapter opening', rule='opening', i=0, untranslated=False, better=None, chapter=e['chapters'][1], words=' '.join(C[e['chapters'][1]]['words'][:6]), its_english=[best['chapter'], best['i'], best['w']]); continue
    if near(best['at']) * 2 <= len(P): seam_apart.append((n, [(z['chapter'], z['i'], z['w']) for z in e['said']])); continue
    ch, d = best['chapter'], C[r['chapter']]['base'] - C[best['chapter']]['base']; r.update(moved_over_seam=ch != r['chapter'], chapter=ch, i=best['i'], rule=best['rule'], how='seam', why=best['why'], untranslated=False, better=None, words=' '.join(C[ch]['words'][best['i']:best['i'] + 6]),
        readers=[z['at'] - C[ch]['base'] for z in e['said']], objections=[], **{q: None if r[q] is None else r[q] + d for q in ('live', 'script', 'script_full_stop_only')})
# an opening's number whose next number stands before the opening goes with its own words after all
for r, z in zip(rows, rows[1:]):
    if r.get('its_english') and C[z['chapter']]['base'] + z['i'] <= C[r['chapter']]['base'] + r['i'] and z['how'] == 'seam' and z['chapter'] != r['chapter']:
        ch, i, _ = r.pop('its_english'); d = C[r['chapter']]['base'] - C[ch]['base']; r.update(moved_over_seam=True, chapter=ch, i=i, how='seam', rule='R1', words=' '.join(C[ch]['words'][i:i + 6]), live=None if r['live'] is None else r['live'] + d, script=None, script_full_stop_only=None)
if seam_apart: print('SEAM, APART', seam_apart)
# ---- the set as a whole
bad = []; ns = [r['n'] for r in rows]
if len(set(ns)) != len(ns): bad.append('a number twice')
want = [g[0] for k in C if lo <= int(k.split('.')[0]) <= hi for g in C[k]['greek'] if re.fullmatch(r'\d+[ab](1|\d*[05])', g[0]) and not g[2]]
if [w for w in want if w not in ns]: bad.append(f'Greek lines 1, 5, 10 ... with no number: {[w for w in want if w not in ns]}')
base = lambda r: C[r['chapter']]['base'] + r['i']; out = []; shared = []
MV = yaml.safe_load(open(f'{HERE}/moved-lines.yaml')) if os.path.exists(f'{HERE}/moved-lines.yaml') else {}      # lines the translation prints out of order, declared by hand: {column, from, to, before}
seq = list(rows)
for v in MV.get('moved_lines', []):
    num = lambda r: (re.sub(r'\d+$', '', r['n']), int(re.search(r'\d+$', r['n'])[0]))
    run = [r for r in seq if num(r)[0] == v['column'] and v['from'] <= num(r)[1] <= v['to']]; assert run, v; seq = [r for r in seq if r not in run]
    at_ = next(i for i, r in enumerate(seq) if num(r)[0] == v.get('into', v['column']) and num(r)[1] >= v['before']); seq[at_:at_] = run; print('moved, as declared:', v, [r['n'] for r in run])
    for r in run: r['moved_line'] = True
for p, r in zip(seq, seq[1:]):
    open2 = 'chapter opening' in (p['how'], r['how'])
    if base(r) < base(p) or (base(r) == base(p) and not (p['untranslated'] or r['untranslated'] or open2)): bad.append(f"runs back or shares a word: {p['n']} {p['i']} {p['words']!r} / {r['n']} {r['i']}")
    elif base(r) == base(p): (r if COL.search(p['n']) or r['how'] == 'chapter opening' else p)['dropped'] = True; shared.append((p['n'], r['n']))
for r in rows:
    if r['n'] not in [g[0] for g in C[r['chapter']]['greek']] and not r.get('seam') and r['how'] != 'chapter opening': bad.append(f"{r['n']} is not in chapter {r['chapter']}")
key = lambda r: (int(re.match(r'\d+', r['n'])[0]), re.sub(r'\d', '', r['n'])[0], int(re.sub(r'^\d+[ab]', '', r['n'])))
if ns != [r['n'] for r in sorted(rows, key=key)]: bad.append('not in Bekker order')
rx = lambda p: re.compile(r'\s+'.join(re.escape(w) for w in p.split())); allp = '\n'.join(prose.values()); at0, q = {}, 0
MARKS, at_, full = [], 0, stage1_archive._load_prose(cfg); fullp = '\n'.join(full.values()); keep = []; q_ = 0
for m_ in re.finditer(r'\[\^[^\]]+\]|\[\[[^\]]+\]\]', fullp): keep.append((q_, m_.start())); q_ = m_.end(); MARKS.append(sum(z - y for y, z in keep))
keep.append((q_, len(fullp)))
def full_span(a, b):            # from places in the text without markers to the site's text
    def to(x, end):
        for y, z in keep:
            if x < z - y or (end and x == z - y): return y + x
            x -= z - y
    return fullp[to(a, False):to(b, True)]
SHORT = json.load(open(f'{HERE}/phrases.json')) if os.path.exists(f'{HERE}/phrases.json') else {}      # phrases cut short before a word that claude/english-text-faults has mended, so that they are found in both texts; or, where that cannot be, in its wording
far_twins = []; low1 = {}; LEAD = json.load(open(f'{HERE}/lead.json')) if os.path.exists(f'{HERE}/lead.json') else {}      # figures or Greek letters that open the line's English; they are not counted as words, so the number is put before them by hand
for k in C:
    for g in C[k]['greek']: low1.setdefault(re.sub(r'\d+$', '', g[0]), g[0])
OPENS = set(list(low1.values())[1:])            # a column that opens at another line than 1 (RhetAl 1420b5) needs its break declared
for k, t in prose.items(): at0[k] = q; q += len(t) + 1
for r in rows:
    if r.get('dropped'): continue
    t = prose[r['chapter']]; o = pos[r['chapter']][r['i']]
    while o and t[o - 1] in '(\'"‘“[': o -= 1
    if r['n'] in LEAD: assert t[:o].endswith(LEAD[r['n']]), r['n']; o -= len(LEAD[r['n']]); r['lead'] = LEAD[r['n']]
    w = allp[at0[r['chapter']] + o:][:1500 if r['how'] != 'chapter opening' else 4000].split()                # a phrase may run on into the next chapter, as the column's text does
    inside = len(t[o:].split())                # the pipeline looks a column start up in one chapter's text, so its phrase stays inside the chapter where that is enough
    for m in ([inside] if COL.search(r['n']) and inside < 8 and len(rx(' '.join(w[:inside])).findall(allp)) == 1 else range(8, 120)):
        at = ' '.join(w[:m]); hits = [h.start() for h in rx(at).finditer(allp)]
        if len(hits) == 1 or m >= len(w): break
    kk = list(C); nx = kk.index(r['chapter']) + 1; last = nx == len(kk) or kk[nx].split('.')[0] != r['chapter'].split('.')[0]
    if last and inside < m:            # a phrase that runs on into the next book is not found: it ends with the book, if its own column has it only once
        at = ' '.join(w[:inside]); hits = [h.start() for h in rx(at).finditer(allp) if abs(h.start() - at0[r['chapter']] - o) < 5000]
    own = at0[r['chapter']] + o; near = [h for h in hits if abs(h - own) < 9000]      # the site looks a phrase up in its own column, some 2,500 letters
    if len(hits) > 1 and near == [own]: far_twins.append(r['n'])
    elif hits != [own]: bad.append(f"{r['n']}: phrase stands at {len(hits)} places, not once at its own")
    h = rx(at).match(allp, own)
    if h and any(own < q < h.end() for q in MARKS): at = ' '.join(full_span(own, h.end()).split())            # the site's text has a note's marker inside the phrase: the phrase must have it too
    if r['n'] in SHORT: assert at.startswith(SHORT[r['n']]) or not rx(SHORT[r['n']]).search(allp), r['n']; at = SHORT[r['n']]
    r['at'] = at; out.append(f'- bekker: "{r["n"]}"\n  at: {json.dumps(at, ensure_ascii=False)}\n' + ('  cut: true\n' if r['n'] in OPENS and not COL.search(r['n']) or COL.search(r['n']) and r['i'] == 0 and C[r['chapter']]['greek'][0][0] != r['n'] else ''))
if os.path.exists(f'{HERE}/mended.json'):            # numbers whose English was restored after the audit: read against the mended text (claude/english-text-faults), so their word numbers and phrases are that text's
    for n, z in json.load(open(f'{HERE}/mended.json')).items():
        r = next(r for r in rows if r['n'] == n); r.pop('dropped', None); r.update(i=z['i'], rule=z['rule'], how='read in the mended text', why=z['why'], words=z['words'], at=z['at'], readers=list(z['readings'].values()), untranslated=False, mended=True, better=None, script=None, script_full_stop_only=None, live=None)
        out[:] = [x for x in out if f'"{n}"' not in x]; ks = [int(re.match(r'- bekker: "(\d+)', x)[1]) * 10000 + (5000 if re.match(r'- bekker: "\d+b', x) else 0) + int(re.match(r'- bekker: "\d+[ab](\d+)', x)[1]) for x in out]; k0 = int(n[:-3]) * 10000 + (5000 if n[-3] == 'b' else 0) + int(n[-2:])
        out.insert(sum(k < k0 for k in ks), f'- bekker: "{n}"\n  at: {json.dumps(z["at"], ensure_ascii=False)}\n')
if os.path.exists(f'{HERE}/moved-lines.yaml'):            # column breaks that stand after a moved line: no number, only the break
    for e in yaml.safe_load(open(f'{HERE}/moved-lines.yaml')).get('extra_anchors', []):
        q = next(i for i, x in enumerate(out) if '"%s"' % re.sub(r'(?<=[ab])\d+$', '1', e['bekker']) in x); out.insert(q + 1, f'- bekker: "{e["bekker"]}"\n  at: {json.dumps(e["at"], ensure_ascii=False)}\n  cut: true\n  number: false\n')
json.dump(rows, open(f'{HERE}/result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
open(f'{HERE}/anchors-proposed.yaml', 'w', encoding='utf-8').write(f'# PROPOSED places for the English Bekker numbers of {WK} ({cfg["name"]}), books {lo}-{hi}. Nothing reads this file.\n' + ''.join(out))
S = [r for r in rows if r['how'] not in ('unsettled', 'chapter opening')]
rows = [r for r in rows if not r.get('mended')]            # the checks and tallies below are on the live text
for r in rows:            # does a line open at a figure or a Greek letter?
    k = C[r['chapter']]; g = k['raw'][k['wend'][r['i'] - 1] if r['i'] else 0:k['wstart'][r['i']]]
    if re.search(r'[0-9\u0370-\u03ff\u1f00-\u1fff]', g): print('after a figure or Greek letter:', r['n'], r.get('lead', '-'), '|', k['raw'][max(0, k['wstart'][r['i']] - 40):k['wstart'][r['i']]], '>>', r['words'], '|', r['greek'])
for r in rows:
    if not re.search('[A-Za-z]', C[r['chapter']]['words'][r['i']]): bad.append(f"{r['n']}: stands on a mark, not a word")
print('on two words joined by a hyphen for a dash:', [(r['n'], C[r['chapter']]['words'][r['i']]) for r in rows if '-' in C[r['chapter']]['words'][r['i']]])
print(WK, f'books {lo}-{hi}:', len(rows), 'numbers;', len(bad), 'faults in the set'); [print('  FAULT', b) for b in bad]
def tell(name, k, V=S):
    d = [abs(r['i'] - r[k]) for r in V if r[k] is not None]; print(f'{name} ({len(d)}): same word {d.count(0)}, 1-2 {sum(1 <= v <= 2 for v in d)}, 3-5 {sum(3 <= v <= 5 for v in d)}, 6-11 {sum(6 <= v <= 11 for v in d)}, over 11 {sum(v > 11 for v in d)}, furthest {max(d)}')
print('how settled:', dict(collections.Counter(r['how'] for r in rows))); print('unsettled', [r['n'] for r in rows if r['how'] == 'unsettled'])
tell('against the live site', 'live'); tell('  column starts', 'live', [r for r in S if COL.search(r['n'])]); tell('against the script', 'script'); tell('against the script, full stop only', 'script_full_stop_only')
print('better place than the rules’:', [(r['n'], r['rule'], r['i'], r['better']['i']) for r in rows if r['better'] and r['how'] != 'unsettled'])
far = lambda r: r['script'] is not None and abs(r['i'] - r['script']) > 2
print('script overturned (over 2 words), by its rule:', {q: f"{sum(r['script_rule'] == q and far(r) for r in S)} of {sum(r['script_rule'] == q for r in S)}" for q in ('R1', 'R3', 'R4', 'R5', 'R6', 'R7')}, 'no script place', [r['n'] for r in S if r['script'] is None])
print('not translated', [r['n'] for r in rows if r['untranslated']], '; left out of the anchors, their word being another number’s', [r['n'] for r in rows if r.get('dropped')])
print('want a fourth reading', len(need['d']), '; a fifth', len(need['e']), '; moved by the extra readings', moved); json.dump(need, open(f'{K}/need.json', 'w'))
print('phrase also found far off, outside the column', far_twins); sys.exit(bool(bad))
