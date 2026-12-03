# Lens data: Aristotle's words (402a1-403a2) with their dictionary forms, and a table from every Greek form in the
# commentators' notes to its dictionary forms. Sources: the site's DA analyses (forms in Aristotle: lemma, gloss) and
# the site's lemma map (any form -> lemmas, written without accents). Matching happens in the page.
import json, re, unicodedata, sys
H = 'data/commentary.json'; d = json.load(open(H))
book = json.load(open('tools/sitedata/da-b1.json')); ana = json.load(open('tools/sitedata/da-analyses.json'))
G = dict(zip('αβγδεζηθικλμνξοπρστυφχψως', 'abgdezhqiklmncoprstufxyws'))
def norm(w):  # the page's norm(): no accents, lower case, final sigma as sigma, no apostrophe
    w = ''.join(c for c in unicodedata.normalize('NFD', w) if not unicodedata.combining(c)).lower()
    return re.sub("[’'ʼ]", '', w.replace('ς', 'σ'))
def latin(k): return ''.join(G.get(c, '') for c in k)
def lid(beta): return re.sub(r'[^a-z]', '', re.sub(r'\d', '', beta.lower()))
B = dict(zip('abgdezhqiklmncoprstufxyw', 'αβγδεζηθικλμνξοπρστυφχψω'))
DIA = {')': '̓', '(': '̔', '/': '́', '\\': '̀', '=': '͂', '+': '̈', '|': 'ͅ'}
def beta2uni(b):
    b = re.sub(r'\d', '', b); out = []; cap = False
    for ch in b:
        if ch == '*': cap = True; continue
        if ch.lower() in B:
            c = B[ch.lower()]; out.append(c.upper() if cap else c); cap = False
        elif ch in DIA: out.append(DIA[ch])
        else: out.append(ch)
    s = unicodedata.normalize('NFC', ''.join(out))
    return re.sub(r'σ\b', 'ς', s)
WORD = re.compile(r"[\ẁ-ͯ’ʼ']+")
lem = {}   # lemma id -> [display, gloss]
ari = {}
order = [l['loc'] for l in d['aristotle']['lines']]
line_gr = {l['loc']: l['gr'] for l in d['aristotle']['lines']}
for seg in book['segments']:
    for ln in seg['greek']:
        loc = seg['column'] + str(ln['n'])
        if loc not in line_gr: continue
        page = [m.group(0) for m in WORD.finditer(line_gr[loc])]
        site = ln.get('tokens', [])
        if len(page) != len(site) or any(norm(a) != norm(b['t']) for a, b in zip(page, site)):
            print('token mismatch', loc, [norm(x) for x in page], [norm(t['t']) for t in site], file=sys.stderr); sys.exit(1)
        row = []
        for t in site:
            cands = []
            for a in ana.get(t['k'], []):
                i = lid(a['lemma'])
                if i not in cands: cands.append(i)
                lem.setdefault(i, [beta2uni(a['lemma']), a.get('gloss') or ''])
            row.append(cands)
        ari[loc] = row
# commentators' forms
cache = {}
def lm(letter):
    if letter not in cache: cache[letter] = json.load(open(f'tools/sitedata/lm-{letter}.json'))
    return cache[letter]
forms = {}; unk = set(); byhead = []
# the lemma map holds only forms Aristotle uses, so a commentator's form that is itself the headword of one of
# Aristotle's words is matched to it as well (εἴδησις: Aristotle has only εἴδησιν)
HEAD = {}
for i, (disp, g) in lem.items(): HEAD.setdefault(norm(disp), []).append(i)
# forms of Aristotle's words that the lemma map lacks and are not the headword, placed by hand from Morpheus
# (Perseus greek-analyses: ei)dh/sews fem gen sg of ei)/dhsis; qaumasi/w| masc/neut dat sg of qauma/sios)
HAND = {'ειδησεωσ': ['eidhsis'], 'θαυμασιω': ['qaumasios']}
for k, v in HAND.items(): assert all(i in lem for i in v), k
GREEK = {c['id'] for c in d['commentators'] if c.get('lang') == 'grc' and not c.get('lost')}   # every Greek commentator we hold
texts = []
for n in d['notes']:
    if n['by'] in GREEK:
        texts.append(n.get('orig') or '')
        for p in n.get('parts', []) or []: texts.append(p.get('orig') or '')
for txt in texts:
    for m in WORD.finditer(txt):
        k = norm(m.group(0)); l = latin(k)
        if not l or k in forms: continue
        ls = lm(l[0]).get(l) if l[0] in 'abgdezhqiklmncoprstufxyw' else None
        if not ls and k in HEAD: ls = HEAD[k]; byhead.append(k)
        if not ls and k in HAND: ls = HAND[k]; byhead.append(k)
        if ls: forms[k] = ls
        else: unk.add(k)
out = {'_about': "Lens data. ari: Bekker line -> for each word of the line (in order), its dictionary forms (ids: letters without accents), from the site's analyses of De anima. lem: id -> [dictionary form, gloss] from the same analyses. forms: each Greek form in the commentators' notes (no accents) -> dictionary form ids, from the site's lemma map. Forms not in the lemma map are left out.",
       'ari': ari, 'lem': lem, 'forms': forms}
json.dump(out, open('data/lens.json', 'w'), ensure_ascii=False)
open('data/lens.js', 'w').write('window.LENS = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n')
print('matched by headword or by hand', byhead, file=sys.stderr)
print('lines', len(ari), 'lemmas', len(lem), 'forms', len(forms), 'unmatched forms', len(unk), file=sys.stderr)
amb = [(loc, i, c) for loc, r in ari.items() for i, c in enumerate(r) if len(c) > 1]
print('ambiguous Aristotle words', len(amb), file=sys.stderr)
for loc, i, c in amb[:40]: print(' ', loc, re.findall(WORD, line_gr[loc])[i], [(x, lem[x][0], lem[x][1][:25]) for x in c], file=sys.stderr)
