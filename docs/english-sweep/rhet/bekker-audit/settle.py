"""The audit's result for one translation. python3 -I settle.py OUT READ HERE SLOT [BOOKS, e.g. 12]
Writes HERE/SLOT/result.json and HERE/SLOT/anchors-proposed.yaml, and checks the set as a whole. Nothing live is read or written.

How a number is settled:
  two          the two blind readers within two words of each other, no objection, and the script not elsewhere
  third        the deciding reader
  R3 both      a column start where both blind readers object to R3's word and agree on a better one: theirs stands
  R3 third     a column start where the deciding reader and at least one blind reader agree on a better word: theirs stands
  open         the rules' word is plain, a better one is proposed, and the readers did not agree on it: for John (the file has the rules' word)
  unsettled    the deciding reader could not choose
  fix          FIXES below: settled by a later reading, with the reason"""
import collections, glob, json, os, re, sys, unicodedata
O, D, H, SL = sys.argv[1:5]; BK = sys.argv[5] if len(sys.argv) > 5 else '123'; T = [t for t in json.load(open(f'{O}/ticks.json')) if t['chapter'][0] in BK]; C = json.load(open(f'{O}/chapters.json')); os.makedirs(f'{H}/{SL}', exist_ok=True)
F = {x['n']: x for b in BK for x in json.load(open(f'{O}/first-{b}.json'))}; third = {}
for f in sorted(glob.glob(f'{D}/answers/t[{BK}][0-9]-c.json')): third.update({x['n']: x for x in json.load(open(f))})
need = {n for n, x in F.items() if x['third']}; assert set(third) == need, (need - set(third), set(third) - need)
p = f'{H}/{SL}/fixes.json'; FIX = json.load(open(p)) if os.path.exists(p) else {}
POST = {"δε", "γαρ", "μεν", "ουν", "τε", "γε", "δη", "αρα", "τοινυν", "μεντοι", "αν", "που", "δητα", "τοι", "γουν", "δηπου"}
norm = lambda t: re.sub(r"[^α-ω]", "", "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c)))
def closing(g):
    """how many words, postpositives aside, close the last sentence at the head of the line; None if none do"""
    m = re.search(r"[.\u00b7\u0387;\u037e]", g); return sum(norm(w) not in POST and bool(norm(w)) for w in g[:m.start()].split()) if m and re.search(r'[\u0370-\u03ff\u1f00-\u1fff]', g[m.end():]) else None
rows = []
for t in T:
    n = t['bekker']; x = F[n]; a, b, y = x['a'], x['b'], third.get(n); first = n[-2:] in ('a1', 'b1'); W = C[t['chapter']]['words']; better = None; other = x['third'] == ['read in the wrong chapter']; obj = [] if other else [r['objection']['i'] for r in (a, b) if r.get('objection')]
    if 'agreed_better' in x:
        i = obj[1] if obj[1] == t['links'] else obj[0]; how, rule, why, rword = 'R3 both', 'R3', a['objection']['why'], a['i']
    elif y:
        i, rule, why, rword, better = y['i'], y['rule'], y['why'], y['i'], y.get('better'); how = 'third' if y['settled'] else 'unsettled'
        if better and abs(better['i'] - i) <= 2: better = None
        if better and how != 'unsettled':
            if first and any(abs(better['i'] - o) <= 2 for o in obj): i, why, how, better = better['i'], better['why'], 'R3 third', None
            else: how = 'open'
    else: r = b if b['i'] == t['rules'] else a; i, rule, why, rword, how = r['i'], r['rule'], r['why'], r['i'], 'two'
    if n in FIX: i, why = FIX[n]['i'], FIX[n]['why']; rule = FIX[n].get('rule', rule); how, better = FIX[n].get('how', 'fix'), FIX[n].get('better')
    rows.append(dict(n=n, chapter=t['chapter'], i=i, rule=rule, how=how, why=why, rules_word=rword, better=better, free=bool(y['free'] if y else False), readers=([] if other else [a['i'], b['i']]) + ([y['i']] if y else []), objections=obj, script=t['rules'], script_rule=t['by'],
        script_full_stops=t['rules_full'], live=t['live'], live_chapter=t['live_chapter'], live_real=t['live_real'], closing=closing(t['greek']), added=i < C[t['chapter']]['added'], greek=t['greek'], words=' '.join(W[i:i + 6]), sent=x['third']))
bad = []; ns = [r['n'] for r in rows]; want = [g[0] for k in C if k[0] in BK for g in C[k]['greek'] if re.fullmatch(r'\d+[ab](1|\d*[05])', g[0])]
if ns != want: bad.append(f'numbers: missing {set(want) - set(ns)}, extra {set(ns) - set(want)}, or out of order')
if len(set(ns)) != len(ns): bad.append('a number twice')
for p, r in zip(rows, rows[1:]):
    if p['chapter'] == r['chapter'] and r['i'] <= p['i']: bad.append(f"runs back or shares a word: {p['n']} {p['i']} {p['how']} “{p['words']}” then {r['n']} {r['i']} {r['how']} “{r['words']}”")
key = lambda n: (int(n[:4]), n[4], int(n[5:]))
if ns != sorted(ns, key=key): bad.append('not in Bekker order')
rx = lambda p: re.compile(r'\s+'.join(re.escape(w) for w in p.split())); out = []
for r in rows:
    k = r['chapter']; t = C[k]['raw']; o = C[k]['wstart'][r['i']]
    assert r['n'] in [g[0] for g in C[k]['greek']]
    while o and t[o - 1] in '(\'"‘“[': o -= 1
    w = t[o:].split()
    for m in range(8, 40):
        at = ' '.join(w[:m]); hits = [(q, h.start()) for q in C for h in rx(at).finditer(C[q]['raw'])]
        if len(hits) == 1 or m >= len(w): break
    if hits != [(k, o)]: bad.append(f"{r['n']}: phrase stands at {hits}, wanted {(k, o)}")
    r['at'] = at; out.append(f'- bekker: "{r["n"]}"\n  at: {json.dumps(at, ensure_ascii=False)}\n')
json.dump(rows, open(f'{H}/{SL}/result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
open(f'{H}/{SL}/anchors-proposed.yaml', 'w', encoding='utf-8').write(f'# PROPOSED places for the Bekker numbers of the Rhetoric, dist slot "{SL}" (audit begun 2026-12-23). Nothing reads this file.\n' + ''.join(out))
print(len(rows), 'numbers;', len(bad), 'faults in the set'); [print('  FAULT', b) for b in bad]
print('how settled:', dict(collections.Counter(r['how'] for r in rows)), '; free', sum(r['free'] for r in rows))
def tell(name, k):
    v = [abs(r['i'] - r[k]) for r in rows if r[k] is not None]; no = sum(r[k] is None for r in rows); print(f'{name}: same word {sum(x == 0 for x in v)}, 1-2 {sum(1 <= x <= 2 for x in v)}, 3-5 {sum(3 <= x <= 5 for x in v)}, 6-11 {sum(6 <= x <= 11 for x in v)}, over 11 {sum(x > 11 for x in v)}, furthest {max(v)}; not comparable {no}')
tell('against the live site', 'live'); tell('against the script, every stop', 'script'); tell('against the script, full stops only', 'script_full_stops')
print('script overturned (over 2 words):', {q: f"{sum(r['script_rule'] == q and abs(r['i'] - r['script']) > 2 for r in rows)} of {sum(r['script_rule'] == q for r in rows)}" for q in ('R1', 'R3', 'R4', 'R5', 'R6', 'R7')})
print('rule that fixed the place:', dict(collections.Counter(r['rule'] for r in rows)))
r5 = [r for r in rows if r['rule'] == 'R5' and r['closing'] in (3, 4)]; print('R5 with three or four closing words:', [(r['n'], r['how'], len(r['objections'])) for r in r5])
print('for John:', [(r['n'], r['how'], r['rule'], r['i'], r['better'] and r['better']['i']) for r in rows if r['how'] in ('open', 'unsettled')])
sys.exit(bool(bad))
