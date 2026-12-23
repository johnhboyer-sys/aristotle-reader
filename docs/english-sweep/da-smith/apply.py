"""Put John's answers on Smith's De anima (answers.json) into the site's source.

Writes: sources/da-smith/book-0N.html (words, stops, dashes, Greek, four
paragraph breaks), sources/da-smith/paragraphs.yaml (verse lines),
sources/da-smith/italics.yaml (240 italics), sources/english-corrections.json.
The 33 Bekker numbers are bekker.py's. Every card must land exactly once, and
the new parse must equal the old one with only the cards applied.

usage (repo root): python3 docs/english-sweep/da-smith/apply.py <italics.json>
(italics.json: the 240 italics read from the print, offsets into the old parse)"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, 'pipeline')
from aristotle_pipeline import stage1_archive

HERE = Path(__file__).parent
SRC = Path('sources/da-smith')
CFG = {'dir': 'da-smith', 'books': 3, 'chapter_marker': 'part'}
CARDS = json.load(open('docs/mockups/2026-12-22-commentary-views/smith/overlay/list.json', encoding='utf-8'))
ANSWERS = json.load(open(HERE / 'answers.json', encoding='utf-8'))['answers']
SCAN = 'worksofaristotle03arisuoft (J. A. Smith, Oxford 1931), DA {bekker}, page image n{page}'
KIND = {'dash': 'hyphen or spacing', 'word': 'dropped words'}
# cards given in parts; 419a6's card said "its own" by mistake, the site and the print have "their own"
PARTS = {
    'g405': [('argue that sen (to live)', 'argue that ζῆν (to live)'),
             ('derived from sein (to boil)', 'derived from ζεῖν (to boil)'),
             ('that soul (psuche) is', 'that soul (ψυχή) is'),
             ('refrigeration (katapsuxis).', 'refrigeration (κατάψυξις).')],
    'g429': [('the name Phantasia (imagination)', 'the name φαντασία (imagination)'),
             ('formed from Phaos (light)', 'formed from φάος (light)')],
    'quote241-19': [("their own proper' colour", "their own 'proper' colour")],
}
PARA = {'para207-13': 'Such are the traditional opinions', 'para220-26': 'Certain thinkers say that soul',
        'para224-22': "We have now given an answer", 'para263-36': 'But is not this impossible?'}
VERSE = {'verse204-10': ['By Ether Ether divine,', 'By Love Love, and Hate'],
         'verse218-7': ['The kindly Earth in its', 'Won of clear Water two', 'And four of Fire; and']}


def visible(raw):
    """[(char, raw index)] outside tags, white space collapsed to its first character."""
    out, i, body = [], 0, raw.lower().index('<body')
    i = body
    while i < len(raw):
        if raw[i] == '<':
            i = raw.index('>', i) + 1
            continue
        c = ' ' if raw[i].isspace() else raw[i]
        if not (c == ' ' and out and out[-1][0] == ' '):
            out.append((c, i))
        i += 1
    return out


def swap(raw, find, rep):
    """raw with its one `find` (tags and line ends between its characters allowed) made `rep`."""
    vis = visible(raw)
    text = ''.join(c for c, _ in vis)
    assert text.count(find) == 1, (find, text.count(find))
    s = text.index(find)
    p = 0
    while p < min(len(find), len(rep)) and find[p] == rep[p]:
        p += 1
    q = 0
    while q < min(len(find), len(rep)) - p and find[-1 - q] == rep[-1 - q]:
        q += 1
    a, b = vis[s + p][1], vis[s + len(find) - q][1]      # raw span that changes
    gap = raw[a:b]
    keep = ''.join(re.findall(r'<[^>]*>', gap))           # tags inside it stay
    return raw[:a] + rep[p:len(rep) - q] + keep + raw[b:]


flat = lambda s: re.sub(r'\s+', ' ', s)
old = stage1_archive._load_prose(CFG)
raws = {b: (SRC / f'book-0{b}.html').read_text(encoding='utf-8') for b in (1, 2, 3)}
want = {k: v for k, v in old.items()}
done, edits = {}, []
assert set(ANSWERS) == {c['id'] for c in CARDS}


def edit(card, find, rep):
    hits = [(k, m.start()) for k, t in want.items() for m in re.finditer(re.escape(find), flat(t))]
    assert len(hits) == 1, (card['id'], find, hits)
    key = hits[0][0]
    pat = r'\s+'.join(re.escape(w) for w in find.split(' '))
    want[key], n = re.subn(pat, lambda _: rep, want[key])
    assert n == 1
    raws[key[0]] = swap(raws[key[0]], find, rep)
    edits.append((card, key, find, rep))
    done[card['id']] = done.get(card['id'], 0) + 1


for c in CARDS:
    if ANSWERS[c['id']] != 'accept':
        continue
    if c['id'] in PARTS or c['kind'] in ('word', 'punct', 'quote', 'dash', 'judgement'):
        for f, r in PARTS.get(c['id'], [(c['site'], c['proposed'])]):
            f = flat(f)
            if c['id'] in ('dash236-35', 'dash239-22'):
                f = f.replace('- ', '-')          # the card shows the source's line end as a space
            edit(c, f, r)
for cid, words in PARA.items():
    assert ANSWERS[cid] == 'accept'
    keys = [k for k, t in want.items() if t.count(' ' + words) == 1]
    assert len(keys) == 1, (cid, keys)
    k = keys[0]
    want[k] = want[k].replace(' ' + words, '\n' + words)
    vis = visible(raws[k[0]])
    text = ''.join(ch for ch, _ in vis)
    assert text.count(words) == 1
    at = vis[text.index(words)][1]
    raws[k[0]] = raws[k[0]][:at].rstrip(' ') + '\n<BR><BR>' + raws[k[0]][at:]
    done[cid] = 1

for b, raw in raws.items():
    (SRC / f'book-0{b}.html').write_text(raw, encoding='utf-8')
new = stage1_archive._load_prose(CFG)
assert set(new) == set(want)
for k in new:
    if new[k] != want[k]:
        i = next((i for i, (x, y) in enumerate(zip(new[k], want[k])) if x != y), None)
        sys.exit(f'{k} differs at {i}: {new[k][i-60:i+60]!r} / {want[k][i-60:i+60]!r}')

# verse lines, and italics: offsets into the new chapter prose
sys.path.insert(0, 'docs/english-sweep/apply')
from wordmap import Map


def words_at(t, o, n=5):
    return ' '.join(t[o:o + 80].split()[:n])


rows = []
for cid, lines in VERSE.items():
    for w in lines:
        keys = [k for k, t in new.items() if t.count(w) == 1]
        assert len(keys) == 1, (w, keys)
        o = new[keys[0]].index(w)
        rows.append((keys[0], o, words_at(new[keys[0]], o)))
    done[cid] = 1
(SRC / 'paragraphs.yaml').write_text(
    "# Line openings in OUR text where the print sets verse on its own lines: Empedocles,\n"
    "# pp. n204 and n218 of J. A. Smith, Oxford Works vol. III (1931), worksofaristotle03arisuoft.\n"
    "# A verse line after ',' needs an entry here; one after ':' or '.' already breaks.\n"
    "# offset = characters into the chapter's prose; at = our own opening words.\n"
    + ''.join(f'- {{book: {k[0]}, chapter: {k[1]}, offset: {o}, at: {json.dumps(a, ensure_ascii=False)}}}\n'
              for k, o, a in sorted(rows)), encoding='utf-8')

# italics.json's offsets run over each book's chapters joined end to end
starts = {}
for b in (1, 2, 3):
    n = 0
    for k in sorted(k for k in old if k[0] == b):
        starts[k] = n
        n += len(old[k])
out = []
for x in json.load(open(sys.argv[1], encoding='utf-8')):
    k = max((k for k in starts if k[0] == x['b'] and starts[k] <= x['o']), key=lambda k: starts[k])
    o, e = x['o'] - starts[k], x['e'] - starts[k]
    word = old[k][o:e]
    # the same occurrence in the new text: characters moved by the edits before it
    m = Map(old[k], new[k])
    n = m.f(o)
    if new[k][n:n + e - o] != word:                       # inside a changed token
        n = new[k].index(word, n)
        assert n - m.f(o) < 40, (k, o, word)
    n2 = n + len(word)
    lead = re.search(r'(?:[^\s*]+ ){0,2}[^\s*]*$', new[k][:n]).group(0)
    tail = re.match(r'[^\s*]*(?: [^\s*]+){0,2}', new[k][n2:]).group(0)
    out.append((k, n - len(lead), f'{lead}*{word}*{tail}'))
    before = re.sub(r'\W', '', old[k][max(0, o - 40):o])[-12:]
    assert re.sub(r'\W', '', new[k][max(0, n - 40):n])[-6:] == before[-6:], (k, word, before)
assert len(out) == len(set(out)) == 240
(SRC / 'italics.yaml').write_text(
    "# The print's italics in OUR text: 240, read from the page images of J. A. Smith, Oxford\n"
    "# Works vol. III (1931), worksofaristotle03arisuoft; John's yes, 2026-12-23.\n"
    "# The words between the stars are italic. The stars are not in the text.\n"
    "# offset = characters into the chapter's prose where `at` begins.\n"
    + ''.join(f'- {{book: {k[0]}, chapter: {k[1]}, offset: {o}, at: {json.dumps(a, ensure_ascii=False)}}}\n'
              for k, o, a in sorted(out)), encoding='utf-8')
done['italics'] = 1

# english-corrections.json: one entry per place, neighbours that touch in one entry
P = Path('sources/english-corrections.json')
doc = json.loads(P.read_text(encoding='utf-8'))
C = doc['corrections']
bo = {b: ' '.join(flat(old[k]).strip() for k in sorted(old) if k[0] == b) for b in (1, 2, 3)}
bn = {b: ' '.join(flat(new[k]).strip() for k in sorted(new) if k[0] == b) for b in (1, 2, 3)}
entries = []
for b in (1, 2, 3):
    m = Map(bo[b], bn[b])
    wins = []
    for card, key, f, r in edits:
        if key[0] != b:
            continue
        # where the finished text holds this reading (neighbouring cards may touch it)
        base = f if bo[b].count(f) == 1 else None
        assert base, (card['id'], f)
        i = bo[b].index(f)
        wins.append([i, i + len(f), [card]])
    wins.sort(key=lambda w: w[0])
    merged = []
    for w in wins:
        for _ in range(3):                                # three words of room each side
            w[0] = max(0, bo[b].rfind(' ', 0, max(0, w[0] - 1)) + 1)
        for _ in range(3):
            j = bo[b].find(' ', w[1] + 1)
            w[1] = len(bo[b]) if j < 0 else j
        if merged and w[0] <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], w[1])
            if w[2][0] is not merged[-1][2][-1]:
                merged[-1][2] += w[2]
        else:
            merged.append(w)
    for lo, hi, cards in merged:
        f = bo[b][lo:hi]
        r = bn[b][m.f(lo):m.f(hi + 1)]                     # hi is a space or the end
        r = r.strip()
        assert bo[b].count(f) == 1 and bn[b].count(r) == 1 and f not in bn[b], (f, r)
        c0 = cards[0]
        kinds = {KIND.get(c['kind'], 'changed words' if c['id'][0] == 'g' else 'punctuation') for c in cards}
        entries.append({'work': 'DA', 'book': b, 'column': c0['bekker'][:4], 'find': f, 'replace': r,
                        'source': SCAN.format(**c0), 'dir': 'da-smith', 'kind': sorted(kinds)[-1],
                        'confidence': 'print-checked',
                        'note': "John's answer on the review page, 2026-12-23: "
                                + ', '.join(c['id'] for c in cards)})
amended = []
for c in C:
    if c.get('dir') != 'da-smith':
        continue
    if c['find'].startswith('extending continuously from the object to the organ'):
        c['note'] = ("changed word: print 'from the object of the organ'. John, 2026-12-23: keep 'of the "
                     "organ' as printed. Deliberate; do not change it to 'to the organ'")
    if c['replace'] not in bn[c['book']]:                 # an earlier entry whose words a card changes
        i = bo[c['book']].index(c['replace'])
        m = Map(bo[c['book']], bn[c['book']])
        j = m.f(i)
        cand = bn[c['book']][j:m.f(i + len(c['replace']) + 1)].strip()
        amended.append((c['replace'], cand))
        c['replace'] = cand
        c['note'] = c.get('note', '') + "; set as the print has it 2026-12-23 (John's answer on the review page)"
        assert cand in bn[c['book']]
last = max(i for i, c in enumerate(C) if c.get('dir') == 'da-smith')
doc['corrections'] = C[:last + 1] + entries + C[last + 1:]
P.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + ('\n' if P.read_text(encoding='utf-8').endswith('\n') else ''),
             encoding='utf-8')
left = {i for i, a in ANSWERS.items() if a == 'accept'} - set(done) - {'bekker'}
assert not left, left
assert all(n == len(PARTS.get(i, [1])) for i, n in done.items()), done
print(len(edits), 'text edits from', len({e[0]['id'] for e in edits}), 'cards;', len(entries), 'entries;', len(amended), 'earlier entries amended')
for a in amended:
    print('  ', a)
