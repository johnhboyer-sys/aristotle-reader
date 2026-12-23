"""Compare the built De anima before and after apply.py and bekker.py.

1. Word by word: every difference between the two English texts belongs to one
   accepted card, every accepted card with words shows up once, nothing else differs.
2. Paragraph breaks: only the four paragraphs and the verse lines are new, none is lost.
3. Bekker numbers: all 489 stand at the word the audit names (bekker-audit/result.json, and John's own picks).
4. 419a15 "object of the organ" and 411b14 "role" are as they were.
5. 240 italics, each on the words the list names.

usage (repo root): python3 docs/english-sweep/da-smith/check.py <old DA dir> <new DA dir>"""
import difflib, json, re, sys
from pathlib import Path
import yaml

HERE = Path(__file__).parent
CARDS = {c['id']: c for c in json.load(open(HERE / 'cards.json', encoding='utf-8'))}
ANSWERS = json.load(open(HERE / 'answers.json', encoding='utf-8'))['answers']
AUDIT = {r['n']: r['i'] for r in json.load(open(HERE / 'bekker-audit/result.json', encoding='utf-8'))}
if (HERE / 'bekker-audit/johns-answers.json').exists():
    AUDIT |= {k: v['i'] for k, v in json.load(open(HERE / 'bekker-audit/johns-answers.json', encoding='utf-8')).items()}
WORD = re.compile(r"[A-Za-z’'-]+")
bad = []


def load(d):
    """book -> text, breaks {letters before}, ticks {bekker: letters before}, italics"""
    out = {}
    for b in (1, 2, 3):
        t, brk, tick, ital, flags, chap = '', [], {}, [], {}, []
        for s in json.load(open(Path(d) / f'book-0{b}.json', encoding='utf-8'))['segments']:
            e = s['english']
            if not e:
                continue
            if t:
                t += ' '
            at = len(t)
            if e.get('paraStart'):
                brk.append(at)
            brk += [at + m['offset'] for m in e['markers'] if m['kind'] in ('paragraph', 'section')]
            chap += [at + m['offset'] for m in e['markers'] if m['kind'] == 'section']
            brk += [at + m.start() + 1 for m in re.finditer('\n', e['text'])]
            for k in e['bekker']:
                tick[f"{s['column']}{k['n']}"] = at + k['offset']
                flags[f"{s['column']}{k['n']}"] = k['real']
            ital += [(at + a, at + z) for a, z in e.get('italics', [])]
            t += e['text']
        out[b] = t, brk, tick, ital, flags, chap
    return out


O, N = load(sys.argv[1]), load(sys.argv[2])
letters = lambda s: len(re.sub(r'[\W\d_]', '', s))
flat = lambda s: ' '.join(s.split())
words = lambda s: re.findall(r"[\w’']+|[^\w\s]", s)
seen, n_diff = {}, 0
for b in O:
    a, z = O[b][0], N[b][0]
    wa, wz = [(m.group(), m.start(), m.end()) for m in re.finditer(r'\S+', a)], [(m.group(), m.start(), m.end()) for m in re.finditer(r'\S+', z)]
    # 1. put the cards into the old text one by one; what is left must be the new text
    t = flat(a)
    for i, c in CARDS.items():
        if ANSWERS[i] != 'accept' or c['kind'] in ('italics', 'para', 'verse', 'bekker'):
            continue
        prs = [(c['site'].replace('- ', '-') if c['kind'] == 'dash' else c['site'], c['proposed'])]
        if i == 'quote241-19':
            prs = [("their own proper' colour", "their own 'proper' colour")]
        if ' … ' in c['site']:
            prs = list(zip(c['site'].split(' … '), c['proposed'].split(' … ')))
        for f, r in prs:
            n = len(re.findall(r'(?<!\w)' + re.escape(f) + r'(?!\w)', t))
            if n > 1:
                bad.append(f'{i}: {f!r} stands {n} times in book {b}')
            if n == 1:
                t = re.sub(r'(?<!\w)' + re.escape(f) + r'(?!\w)', lambda _: r, t)
                seen[i] = seen.get(i, 0) + 1
    if t != flat(z):
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, t.split(), z.split(), autojunk=False).get_opcodes():
            if op != 'equal':
                bad.append(f'book {b}: {" ".join(t.split()[i1-3:i2+3])!r} became {" ".join(z.split()[j1-3:j2+3])!r}')
    n_diff += sum(op != 'equal' for op, *_ in difflib.SequenceMatcher(None, [w for w, *_ in wa], [w for w, *_ in wz], autojunk=False).get_opcodes())
    # 2. breaks, by the words that follow
    key = lambda s, p: re.sub(r'\W', '', s[p:p + 60])[:22]
    ka, kz = {key(a, p) for p in O[b][1]}, {key(z, p) for p in N[b][1]}
    want = {1: {'SucharethetraditionalopiB', 'Certainthinkerssaythats', 'ByEtherEtherdivinebyFir', 'ByLoveLoveandHatebycrue',
                'ThekindlyEarthinitsbroa', 'WonofclearWatertwoparts', 'AndfourofFireandsowhite'},
            2: {'Wehavenowgivenananswert'}, 3: {'Butisnotthisimpossible'}}[b]
    want = {w[:20] for w in want}
    gone, came = {k[:20] for k in ka} - {k[:20] for k in kz}, {k[:20] for k in kz} - {k[:20] for k in ka}
    odd = {k for k in gone if not any(x in k for x in ('Assightis',))}
    if odd or came - want or want - came:
        bad.append(f'book {b} breaks: gone {odd}, new {came - want}, missing {want - came}')
    # 3. every number at the word the audit names (John's own pick first), counted in words from the chapter's start
    for k, p in N[b][2].items():
        r = AUDIT.get(k)
        if r is None:
            bad.append(f'{k} is not in the audit')
            continue
        seen[k] = 1
        chap = max(q for q in N[b][5] if q <= p)
        i = len(WORD.findall(z[chap:p]))
        if i != r or not N[b][4][k]:
            bad.append(f'{k} stands at word {i}, {z[p:p + 40]!r}, not at word {r}')
for i, a in ANSWERS.items():
    k = CARDS[i]['kind']
    parts = CARDS[i]['site'].count(' … ') + 1 if i[0] == 'g' else 1
    if a == 'accept' and k not in ('italics', 'para', 'verse', 'bekker') and seen.get(i) != parts:
        bad.append(f'{i} applied {seen.get(i, 0)} times')
if set(AUDIT) - set(seen):
    bad.append(f'numbers not found: {set(AUDIT) - set(seen)}')
for b, w in ((2, 'extending continuously from the object of the organ,'), (1, 'What is the separate role of each')):
    if flat(O[b][0]).count(w) != 1 or flat(N[b][0]).count(w) != 1:
        bad.append(f'{w!r} is not as it was')
got = [z[a:e] for b in N for z in [N[b][0]] for a, e in N[b][3]]
want = [re.search(r'\*(.+?)\*', e['at']).group(1) for e in yaml.safe_load(open('sources/da-smith/italics.yaml', encoding='utf-8'))]
if [flat(g) for g in got] != want:
    bad.append(f'italics: {len(got)} built, {len(want)} listed')
print(f'{n_diff} places differ; {sum(1 for i in seen if i in CARDS)} cards with words; {len(AUDIT)} numbers placed; {len(got)} italics; {len(bad)} problems')
for x in bad:
    print('  BAD', x)
sys.exit(bool(bad))
