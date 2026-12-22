"""Builds data/*.js for the commentary-views mock-ups. Real text only; nothing here is written by hand
but the places where Wallace's English is cut (CUTS), each read against the Greek.

  python3 -I tools/build.py <folder with book-01.json, book-02.json, book-03.json, chapters.json>

Those four are the site's own De anima data (https://aristotle-data.johnhboyer.com/DA/, use curl). They
also hold Smith's 1931 English, which this script never reads: the English of Aristotle here is Wallace (1882).
"""
import json, re, sys, os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(HERE + '/../../..')
SITE = sys.argv[1]
J = lambda p: json.load(open(p, encoding='utf-8'))
div = J(ROOT + '/docs/mockups/2026-12-04-division-views/finder/division.json')
aq = J(ROOT + '/sources/aquinas-da/aquinas-de-anima.json')
com = J(ROOT + '/docs/mockups/2026-11-30-commentary-compare/data/commentary.json')
rail = J(ROOT + '/docs/mockups/2026-12-05-lectio-rail/rail.json')
chapters = J(SITE + '/chapters.json')
apo = lambda s: s.replace("'", '’')

def key(l):
    m = re.match(r'(\d+)([ab])(\d+)$', l); return (int(m[1]), m[2], int(m[3]))

# ---------- Aristotle: Greek by line, Wallace by chapter ----------
G, W = [], {}
for b in (1, 2, 3):
    for s in J(f'{SITE}/book-0{b}.json')['segments']:
        for g in s['greek']: G.append([s['column'] + str(g['n']), apo(g['text'])])
        for r in s['ross']:                       # the site's field name for the second translation: Wallace
            o = W.setdefault(f"{b}.{r['chapter']}", {'t': '', 'a': []})
            if o['t'] and not o['t'][-1].isspace(): o['t'] += ' '
            base = len(o['t']); o['t'] += r['text']
            o['a'] += [[s['column'] + str(a['n']), base + a['offset']] for a in r['bekker']]
IDX = {}
for i, (l, _) in enumerate(G): IDX.setdefault(l, i)
CH = []
for b in chapters:
    for c in chapters[b]:
        CH.append({'id': f"{b}.{c['chapter']}", 'b': int(b), 'c': int(c['chapter']), 'from': c['column'] + c['line']})
for i, c in enumerate(CH):
    c['i0'] = IDX[c['from']]
    if i: CH[i-1]['i1'] = c['i0'] - 1; CH[i-1]['to'] = G[c['i0'] - 1][0]
CH[-1]['i1'] = len(G) - 1; CH[-1]['to'] = G[-1][0]
def chap(loc):
    i = IDX[loc]; return next(c['id'] for c in CH if c['i0'] <= i <= c['i1'])

# ---------- the division ----------
kids = {}
for x in div: kids.setdefault(x['p'], []).append(x)
for x in div: x['n1'] = max(x['n0'], x['n1'])
P = {p['n']: p for p in aq}
LEAF = [x for x in div if x['id'] not in kids]
def startline(n):
    """The line a paragraph starts from: its part's. A paragraph that only divides the text goes with the first part
    it opens: the next one in its own lecture (or, at a lecture's end, the last one before it)."""
    p = P[n]; mine = [y for y in LEAF if y['b'] == p['book'] and y['l'] == p['lectio']]
    x = next((y for y in mine if y['n0'] <= n <= y['n1']), None) or next((y for y in mine if y['n0'] > n), None) or mine[-1]
    return x['from']
# One paragraph treats two chapters: n. 30 closes I.1 at 403b16-19 ("sed redeundum") and opens I.2 at 403b20
# ("De qua, scilicet anima, intendentes ...": read in the Latin, 2026-12-22).
ALSO = {30: ['1.1', '1.2']}
crossing = [x['id'] for x in div if x['id'] not in kids and chap(x['from']) != chap(x['to'])]
assert crossing == ['I.1.3.2.2.2'], crossing      # the only leaf of the division that crosses a chapter: settled above
pc = {}
for n in P: pc[n] = ALSO.get(n) or [chap(startline(n))]
LECT = []
for l in rail['lectures']:
    ns = [n for n in P if P[n]['book'] == l['b'] and P[n]['lectio'] == l['l']]
    chs = {}
    for n in ns:
        for c in pc[n]: chs.setdefault(c, []).append(n)
    for c, v in chs.items(): assert v == list(range(v[0], v[-1] + 1)), (l, c, v)
    LECT.append({'id': f"{l['b']}.{l['l']}", 'b': l['b'], 'l': l['l'], 'n0': ns[0], 'n1': ns[-1], 'from': l['from'],
                 'to': l['to'], 'subj': l['subj'], 'ch': [[c, v[0], v[-1]] for c, v in chs.items()]})
order = [p['n'] for p in aq]; assert order == list(range(1, 875))

# ---------- Wallace cut at the edges of lectures ----------
def wall(c, lo, hi): return W[c]['t'][lo:hi].strip()
EDGE = {  # where a lecture begins inside a chapter: Wallace's first words for the Greek it begins with, read against it
}
EDGE.update(J(HERE + '/tools/wallace-edges.json') if os.path.exists(HERE + '/tools/wallace-edges.json') else {})
def snap(c, loc):
    a = W[c]['a']; k = key(loc); prev = [x for x in a if key(x[0]) <= k][-1]; nxt = next((x for x in a if key(x[0]) > k), None)
    ip, iq = IDX.get(prev[0], IDX[loc]), IDX.get(nxt[0]) if nxt else None
    if iq is None: iq = next(x['i1'] for x in CH if x['id'] == c) + 1
    end = nxt[1] if nxt else len(W[c]['t'])
    est = prev[1] + (end - prev[1]) * (IDX[loc] - ip) / max(1, iq - ip)
    cand = [m.end() for m in re.finditer(r'[.?!:;]["\'”’)\]]?\s+', W[c]['t'])] + [0]
    return min(cand, key=lambda x: abs(x - est))
starts = {}
report = []
for L in LECT:
    c = L['ch'][0][0] if L['id'] != '1.2' else '1.1'
    first = next(x for x in CH if x['id'] == chap(L['from']))
    if first['from'] == L['from']: starts[L['id']] = (first['id'], 0); continue
    if L['id'] in EDGE:
        i = W[first['id']]['t'].index(EDGE[L['id']]); assert W[first['id']]['t'].count(EDGE[L['id']]) == 1
    else:
        i = snap(first['id'], L['from']); report.append((L['id'], L['from'], first['id'], i))
    starts[L['id']] = (first['id'], i)
cid = [c['id'] for c in CH]
for k, L in enumerate(LECT):
    c0, o0 = starts[L['id']]; c1, o1 = starts[LECT[k+1]['id']] if k + 1 < len(LECT) else (cid[-1], None)
    out = []
    for c in cid[cid.index(c0):cid.index(c1) + 1]:
        lo = o0 if c == c0 else 0; hi = o1 if c == c1 else None
        if hi == 0: continue
        t = wall(c, lo, hi)
        if t: out.append([c, t])
    L['wal'] = out

# ---------- lectures whose passage is set out part by part, as in D ----------
CUTS = {
  '2.16': ['Sound may be regarded', 'As for actual sound', 'It is not however, as has been already said', 'Further, sound is heard', 'An echo is formed', 'It appears in fact'],
  '3.10': ['The same differences', 'This phase of reason', 'And thus, though knowledge', 'and when separated from the body', 'Of this unceasing work'],
}
def leaves(L): return [x for x in div if x['id'] not in kids and x['b'] == L['b'] and x['l'] == L['l']]
def greek(loc0, w0, loc1, w1):
    """Aristotle from the first words of one part to the first words of the next, cut inside a shared line."""
    i, j = IDX[loc0], IDX[loc1] if loc1 else None
    n0 = lambda s: apo(s).replace('…', '').strip()
    out = []
    for k in range(i, (j if j is not None else len(G)) + 1):
        if k >= len(G): break
        t = G[k][1]
        if k == j:
            q = t.find(n0(w1).split(' ')[0]) if n0(w1) not in t else t.find(n0(w1))
            assert q >= 0, (loc1, w1, t); t = t[:q]
        if k == i:
            q = t.find(n0(w0)); q = q if q >= 0 else t.find(' '.join(n0(w0).split(' ')[:2])); q = q if q >= 0 else t.find(n0(w0).split(' ')[0])
            assert q >= 0, (loc0, w0, t); t = t[q:]
        if t.strip(): out.append([G[k][0], t.strip()])
    return out
for L in LECT:
    if L['id'] not in CUTS and L['id'] != '1.1': continue
    lv = leaves(L); k = LECT.index(L)
    nx = next((x for x in div if x['b'] == LECT[k+1]['b'] and x['l'] == LECT[k+1]['l']), None)
    txt = '\n'.join(t for _, t in L['wal'])
    if L['id'] == '1.1':                          # Wallace already placed by hand, sentence by sentence (tools/wallace.py, r11)
        at = lambda x: next(w['t'] for w in com['aristotle']['wallace'] if w['loc'] == x)
        cuts = []
        for x in lv:
            w = [w for w in com['aristotle']['wallace'] if w['loc'] == x['from']]
            cuts.append(w[-1]['t'][:40] if w else None)
        cuts = [c or {'402a20': 'yet even so the question'}.get(x['from']) for c, x in zip(cuts, lv)]
    else: cuts = CUTS[L['id']]
    assert len(cuts) == len(lv) and all(cuts), (L['id'], [(x['from'], x['en'], c) for x, c in zip(lv, cuts)])
    pos = [txt.index(c) for c in cuts]; assert pos == sorted(pos) and pos[0] == 0, (L['id'], pos, txt[:80])
    L['parts'] = []
    for i, x in enumerate(lv):
        y = lv[i+1] if i + 1 < len(lv) else nx
        L['parts'].append({'id': x['id'], 'gr': greek(x['from'], x['gr'], y['from'], y['gr']), 'en': txt[pos[i]:pos[i+1] if i + 1 < len(lv) else None].strip()})

# ---------- Aquinas's text; lecture 1's English with Isidore's slips already mended in the mock-up ----------
fh = {p['n']: p.get('fh') for p in com['lectures']['aquinas']['lectio']['1']['paras']}
PAR = {n: [P[n]['la'], re.sub(r'<[^>]+>', '', fh.get(n) or P[n]['en'])] for n in P}

# ---------- passages of 402a1-403a2, on Wallace's sentences, and who comments on each ----------
wl = com['aristotle']['wallace']; AL = [[l['loc'], l['gr']] for l in com['aristotle']['lines']]
ai = {l: i for i, (l, _) in enumerate(AL)}
def cutgr(i): 
    w = wl[i]; line = AL[ai[w['loc']]][1]; q = round(w['f'] * len(line))
    while q > 0 and q < len(line) and line[q-1] != ' ': q -= 1
    return ai[w['loc']], q
PASS = []
for i, w in enumerate(wl):
    a, q = cutgr(i); e, r = cutgr(i + 1) if i + 1 < len(wl) else (len(AL) - 1, None)
    g = []
    for k in range(a, e + 1):
        t = AL[k][1]; t = t[:r] if (k == e and r is not None) else t; t = t[q:] if k == a else t
        if t.strip(): g.append([AL[k][0], t.strip()])
    PASS.append({'from': g[0][0], 'to': g[-1][0], 'gr': g, 'en': w['t'].strip(), 'notes': []})
strip = lambda s: re.sub(r'[^\w]', '', s.lower())
import unicodedata
bare = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if c.isalpha())
NOTES = []
for n in com['notes']:
    if n['by'] == 'aquinas':
        ns = n['paras']; NOTES.append({'id': n['id'], 'by': 'aquinas', 'from': n['from'], 'to': n['to'], 'cite': n['cite'].replace('In De an. ', ''), 'ps': ns}); continue
    for i, p in enumerate(n.get('parts') or [None]):
        src = p or n
        NOTES.append({'id': f"{n['id']}-p{i+1}" if p else n['id'], 'by': n['by'], 'from': src['from'], 'to': src['to'], 'cite': src['cite'].replace('In De an. ', ''),
                      'lemma': n.get('lemma') if not p else None, 'orig': src.get('orig') or n['orig'], 'en': re.sub(r'<[^>]+>', '', src.get('en') or n['en'])})
for n in NOTES:
    k = key(n['from']); cand = [i for i, p in enumerate(PASS) if key(p['from']) <= k]; at = cand[-1]
    if n.get('lemma') and at and key(PASS[at]['from']) == k:       # the line is shared: does his lemma open in the passage before?
        w = [bare(x) for x in n['lemma'].split()[:3]]
        inn = lambda p: ''.join(bare(t) for _, t in p['gr'])
        if ''.join(w[:2]) not in inn(PASS[at]) and ''.join(w[:2]) in inn(PASS[at-1]): at -= 1
    at += {'phil-16': 1, 'simp-9': 1}.get(n['id'], 0)      # Πρῶτον δ’ ἴσως, 402a23: the CAG lines them from a22
    n['p'] = at; PASS[at]['notes'].append(n['id'])

by = [c for c in com['commentators'] if c['id'] != 'alexander']
for c in by: c.pop('kind', None); c.pop('lang', None); c.pop('later', None); c.pop('color', None)
D = {'greek': G, 'chapters': CH, 'wallace': W, 'lectures': LECT, 'by': by, 'pass': PASS, 'held': ['402a1', '403a2'],
     'division': [{k: x[k] for k in ('id','p','en','la','said','n0','n1','from','to','gr','b','l','b1','l1','a')} for x in div]}
os.makedirs(HERE + '/data', exist_ok=True)
def out(name, var, o):
    open(f'{HERE}/data/{name}.js', 'w', encoding='utf-8').write(f'window.{var} = ' + json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('],["', '],\n["').replace('},{', '},\n{') + ';\n')
    print(name, os.path.getsize(f'{HERE}/data/{name}.js'))
out('work', 'DA', D); out('aquinas', 'AQ', PAR); out('notes', 'NOTES', NOTES)
if report:
    print('lectures cut by estimate (each read against the Greek, 2026-12-22; run with --edges to print them):', len(report))
    for i, l, c, o in report if '--edges' in sys.argv else []: print(i, l, '|', ' '.join(t for _, t in G[IDX[l]:IDX[l]+2])[:90], '|', next(x['gr'] for x in div if f"{x['b']}.{x['l']}" == i), '|', '…' + W[c]['t'][max(0,o-90):o].replace('\n', ' ') + '⟦' + W[c]['t'][o:o+130].replace('\n', ' '))
for p in PASS: print(p['from'], p['to'], p['gr'][0][1][:30], '|', p['en'][:40], '|', [n for n in p['notes']])
