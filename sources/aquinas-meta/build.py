"""Aquinas, Sententia libri Metaphysicae, by Cathala's (Marietti's) paragraph number: Latin beside Rowan's English.

    python3 -I build.py            writes aquinas-metaphysics.json and NUMBERING.md; stops on anything it does not expect

Latin:   ../aquinas-latin/Meta.json (Corpus Thomisticum, with its corrections applied; n restarts in every lectio)
English: ../aquinas-meta-rowan/en/ (Isidore's English page), exactly as saved, no correction applied. Where that page has
         lost a paragraph, or part of one, or prints another in its place, the words come from Isidore's other page,
         ../aquinas-meta-rowan/la-en/ (Latin beside English), and the row says so in `en_from`.
Rows: {n, book, lectio, ct_id, ct_n, la, en[, en_from][, no_en]}. n is a string: "1" … "2663", with "1118a", "1442a" … "1442f", "2137a",
and "pr" for the prooemium. Blank lines in `en` are Isidore's paragraph breaks. Kenny's own short headings are left out of `en`
(they are not Rowan's) and kept in `kenny-headings.json`."""
import collections, html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(HERE + '/..')
def need(ok, msg):
    if not ok: sys.exit('build: ' + msg)
clean = lambda b: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', b))).strip()
LESSONS = {1: 17, 2: 5, 3: 15, 4: 17, 5: 22, 6: 4, 7: 17, 8: 5, 9: 11, 10: 12, 11: 13, 12: 12}
FIRST = {1: 1, 2: 273, 3: 338, 4: 529, 5: 749, 6: 1144, 7: 1245, 8: 1681, 9: 1768, 10: 1920, 11: 2146, 12: 2416}

# ---------- the numbers, and the Latin under them ----------
LABELS = []
for i in range(1, 2664):
    LABELS += [f'1442{c}' for c in 'abcdef'] if i == 1442 else [str(i)] + ([f'{i}a'] if i in (1118, 2137) else [])
SPLIT = {(3, 9, 3): 'Hanc autem dubitationem solvit philosophus in septimo', (10, 4, 2): 'Ratio vero unius consistit in hoc'}   # CT runs two of Cathala's paragraphs together: 445–446, 1984–1985
latin, pro = [], None
for p in json.load(open(SRC + '/aquinas-latin/Meta.json', encoding='utf-8')):
    if 'pr' in p['loc']: need(pro is None, 'two prooemia'); pro = p; continue
    k = (p['loc']['lib'], p['loc']['l'], p['loc']['n']); r = {'book': k[0], 'lectio': k[1], 'ct_id': p['ct_id'], 'ct_n': k[2]}
    if k in SPLIT:
        i = p['la'].find(SPLIT[k]); need(i > 0 and p['la'].count(SPLIT[k]) == 1, f'{k}: no place to split'); latin += [dict(r, la=p['la'][:i].strip()), dict(r, la=p['la'][i:].strip())]
    else: latin.append(dict(r, la=p['la']))
need(len(latin) == len(LABELS), f'{len(latin)} Latin paragraphs for {len(LABELS)} numbers')
for n, p in zip(LABELS, latin): p['n'] = n
for b, f in FIRST.items(): need(next(p for p in latin if p['book'] == b)['n'] == str(f), f'Book {b} does not begin at {f}')
WANT = collections.OrderedDict()
for p in latin: WANT.setdefault((p['book'], p['lectio']), []).append(p['n'])

# ---------- Rowan, the two pages ----------
def blocks(page, b):
    """[(lesson, Latin or '', English)] of the commentary, in order"""
    s = open(f'{SRC}/aquinas-meta-rowan/{page}/Metaphysics{b}.htm', encoding='utf-8').read(); out, mode, les = [], None, 0
    if page == 'en': bs = [('', clean('<' + x)) for x in re.split(r'<(?=p\b)', s)[1:]]
    else:
        bs = []
        for r in re.split(r'<tr\b', s)[1:]:
            c = [clean('<td' + x) for x in re.split(r'<td\b', r)[1:]]
            if c: bs.append((c[0] if len(c) > 1 else '', c[-1]))
    for la, en in bs:
        if re.match(r'^(ST\.? THOMAS.S )?COMMENTARY\b', en): mode = 'c'; les += 1; continue     # each lesson has one, and the page's own LESSON lines are not all there
        if re.match(r'^(LESSON\s*\d+|BOOK\b|ARISTOTLE.S TEXT)', en) and len(en) < 200: mode = 'a'; continue
        if mode == 'c' and (en or la): out.append((les, la, en))
    need(les == LESSONS[b], f'{page}, Book {b}: {les} lessons, not {LESSONS[b]}'); return out

WRONG = {   # numbers misprinted on Isidore's pages: (page, number printed, its first words) -> the number meant
 ('en', '1003', 'Now although a thing is a whole'): '1103', ('en', '199', 'But this case is not similar'): '1519', ('en', '296', 'Therefore it is evident that, if'): '2516', ('en', '299', 'After having shown that there is an'): '2519'}
WRONG.update({('la-en',) + k[1:]: v for k, v in list(WRONG.items())})
BARE = {   # paragraphs printed without their number: the words they begin with
 ('en', '388'): 'Here he argues one side of the question with a view', ('la-en', '123'): 'And if anything was lacking in the observable order',
 ('la-en', '388'): 'Here he argues one side of the question with a view', ('la-en', '421'): 'Then he gives the fourth argument, which runs',
 ('la-en', '750'): 'The first part is divided into three'}
# paragraphs the English page lost, cut short, or printed over: taken from the page with the Latin
MEND = {'52': 'not on the English page', '123': 'not on the English page', '274': 'the English page has only its last sentences: the three divisions are gone', '289': 'the English page lacks a division',
 '420': 'the English page repeats n. 410 here', '421': 'the English page repeats n. 411 here', '749': 'not on the English page', '750': 'not on the English page', '921': 'not on the English page', '1772': 'not on the English page'}
HEAD = json.load(open(HERE + '/kenny-headings.json', encoding='utf-8')) if os.path.exists(HERE + '/kenny-headings.json') else []   # [n, words]: Kenny's headings, found by tools/headings.py
LOG, KENNY = [], []
HEADS = {(n, t) for n, t in HEAD}
def parse(page):
    T = collections.OrderedDict(); used = set()
    for b in range(1, 13):
        cur = None
        for les, la, en in blocks(page, b):
            want = WANT[b, les]; m = re.match(r'^(\d+[a-f]?)\s*\.\s*(.*)', en, re.S); n = None
            if m:
                n = m[1]; w = next((v for k, v in WRONG.items() if k[0] == page and k[1] == n and m[2].startswith(k[2])), None)
                if w: LOG.append(f'{page}: Book {b}, lesson {les}: "{n}." is printed for {w} ("{m[2][:50]}")'); used.add((page, n)); n = w
                body = m[2]
                if n not in want: LOG.append(f'{page}: Book {b}, lesson {les}: number {n} is not one of this lesson\'s: "{en[:70]}"'); n = None
            if n is None:
                body = en; n = next((k[1] for k, v in BARE.items() if v and k[0] == page and k[1] in want and en.startswith(v)), None)
                if n: LOG.append(f'{page}: n. {n} is printed without its number ("{en[:50]}")')
            if n: 
                cur = n
                if n in T: LOG.append(f'{page}: n. {n} is printed twice')
                T.setdefault(n, [])
            if cur is None or (b, les) != where[cur]:
                KENNY.append((page, want[0], body)); continue     # nothing but Kenny's headings stands before a lesson's first number
            if (cur, body) in HEADS and not la: KENNY.append((page, cur, body)); continue
            T[cur].append((la, body, bool(m)))
    return T
where = {n: k for k, v in WANT.items() for n in v}
def main():
    A, B = parse('en'), parse('la-en'); log = list(LOG); out = [{'n': 'pr', 'book': 0, 'lectio': 0, 'ct_id': pro['ct_id'], 'ct_n': None, 'la': pro['la'], 'en': prologue()}]
    text = lambda T, n: '\n\n'.join(x[1] for x in T.get(n, []) if x[1])
    for p in latin:
        n = p['n']; a, b = text(A, n), text(B, n); r = {k: p[k] for k in ('n', 'book', 'lectio', 'ct_id', 'ct_n', 'la')}
        if n in MEND: need(b and b != a, f'n. {n}: nothing to mend it with'); r.update(en=b, en_from='la-en', en_why=MEND[n])
        else: need(a, f'n. {n}: no English'); r['en'] = a
        out.append(r)
    ids = [r['ct_id'] for r in out]; need(sorted(set(ids)) == list(range(min(ids), max(ids) + 1)) and len(ids) - len(set(ids)) == len(SPLIT), 'a paragraph of Corpus Thomisticum is lost or used twice')
    ratio = sorted((len(r['en'].split()) / len(r['la'].split()), r['n']) for r in out)
    print(len(out), 'rows; English words to Latin, least, middle, most:', ratio[:6], ratio[len(ratio) // 2], ratio[-6:])
    json.dump(out, open(HERE + '/aquinas-metaphysics.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(HERE + '/build.log', 'w', encoding='utf-8').write('\n'.join(log) + '\n'); print('\n'.join(log))
def prologue():
    s = open(SRC + '/aquinas-meta-rowan/en/Metaphysics.htm', encoding='utf-8').read(); bs = [clean('<' + x) for x in re.split(r'<(?=p\b)', s)[1:]]
    i = next(k for k, x in enumerate(bs) if x.startswith('When several things are ordained')); j = next(k for k, x in enumerate(bs) if k > i and 'by what names it is called' in x or k > i and 'what name' in x)
    return '\n\n'.join(x for x in bs[i:j + 1] if x)
if __name__ == '__main__': main()
