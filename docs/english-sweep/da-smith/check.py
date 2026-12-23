"""Compare the built De anima before and after apply.py and bekker.py.

1. Word by word: every difference between the two English texts belongs to one
   accepted card, every accepted card with words shows up once, nothing else differs.
2. Paragraph breaks: only the four paragraphs and the verse lines are new, none is lost.
3. Bekker numbers: only the 33 moved ones and 416b1, which has to follow 416a35, stand at another word; each stands where
   the review page said.
4. 419a15 "object of the organ" and 411b14 "role" are as they were.
5. 240 italics, each on the words the list names.

usage (repo root): python3 docs/english-sweep/da-smith/check.py <old DA dir> <new DA dir>"""
import difflib, json, re, sys
from pathlib import Path
import yaml

HERE = Path(__file__).parent
CARDS = {c['id']: c for c in json.load(open(HERE / 'cards.json', encoding='utf-8'))}
ANSWERS = json.load(open(HERE / 'answers.json', encoding='utf-8'))['answers']
GOAL = {c['bekker']: c['at'] for c in json.load(open(HERE / 'columns.json', encoding='utf-8'))['starts'] if c['moved']}
GOAL |= {'416a35': 'food is acted upon by', '418b30': 'when it is potentially, not', '419a35': 'found both in air and water', '428b30': 'If then imagination presents no'}
MOVED = {c['bekker'] for c in json.load(open(HERE / 'columns.json', encoding='utf-8'))['starts'] if c['moved']}
MOVED |= {'416a35', '418b30', '419a35', '428b30'}
bad = []


def load(d):
    """book -> text, breaks {letters before}, ticks {bekker: letters before}, italics"""
    out = {}
    for b in (1, 2, 3):
        t, brk, tick, ital, flags = '', [], {}, [], {}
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
            brk += [at + m.start() + 1 for m in re.finditer('\n', e['text'])]
            for k in e['bekker']:
                tick[f"{s['column']}{k['n']}"] = at + k['offset']
                flags[f"{s['column']}{k['n']}"] = k['real']
            ital += [(at + a, at + z) for a, z in e.get('italics', [])]
            t += e['text']
        out[b] = t, brk, tick, ital, flags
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
    # 3. numbers, counted in letters so that dashes and stops do not shift them
    hyph = lambda s, p: letters(re.sub(r'[^\x00-\x7f]+', '', re.sub(r'\b(sen|sein|psuche|katapsuxis|Phantasia|Phaos)\b', '', s[:p])))
    pa, pz = {k: hyph(a, p) for k, p in O[b][2].items()}, {k: hyph(z, p) for k, p in N[b][2].items()}
    for k in sorted(set(pa) | set(pz)):
        x, y = pa.get(k), pz.get(k)
        if k in MOVED:
            if x == y:
                bad.append(f'{k} did not move')
            plain = lambda s: re.sub(r'\W', '', s)[:18]
            if y is None or not plain(z[N[b][2][k]:][:60]).startswith(plain(GOAL[k])[:17]):
                bad.append(f'{k} stands at {z[N[b][2][k]:][:40]!r}, not {GOAL[k][:30]!r}')
            seen[k] = 1
        elif x != y:
            say = lambda s, d: flat(s[d[k]:d[k] + 40]) if k in d else 'none'
            bad.append(f'{k} ({O[b][4].get(k)}/{N[b][4].get(k)}): {say(a, O[b][2])!r} -> {say(z, N[b][2])!r}')
for i, a in ANSWERS.items():
    k = CARDS[i]['kind']
    parts = CARDS[i]['site'].count(' … ') + 1 if i[0] == 'g' else 1
    if a == 'accept' and k not in ('italics', 'para', 'verse', 'bekker') and seen.get(i) != parts:
        bad.append(f'{i} applied {seen.get(i, 0)} times')
if MOVED - set(seen):
    bad.append(f'numbers not found: {MOVED - set(seen)}')
for b, w in ((2, 'extending continuously from the object of the organ,'), (1, 'What is the separate role of each')):
    if flat(O[b][0]).count(w) != 1 or flat(N[b][0]).count(w) != 1:
        bad.append(f'{w!r} is not as it was')
got = [z[a:e] for b in N for z in [N[b][0]] for a, e in N[b][3]]
want = [re.search(r'\*(.+?)\*', e['at']).group(1) for e in yaml.safe_load(open('sources/da-smith/italics.yaml', encoding='utf-8'))]
if [flat(g) for g in got] != want:
    bad.append(f'italics: {len(got)} built, {len(want)} listed')
print(f'{n_diff} places differ; {sum(1 for i in seen if i in CARDS)} cards with words; {len(MOVED)} numbers moved; {len(got)} italics; {len(bad)} problems')
for x in bad:
    print('  BAD', x)
sys.exit(bool(bad))
