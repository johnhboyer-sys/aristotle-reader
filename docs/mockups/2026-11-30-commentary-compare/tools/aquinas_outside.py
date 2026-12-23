"""Files for a check by a model of another family: what it reads, our answers (kept apart), and the prompts to paste.
Usage: AQ_SITE=… python3 -I aquinas_outside.py read                 writes read/ and answers/
       AQ_SITE=… python3 -I aquinas_outside.py prompts <commit> [6] writes prompts/ 1 to 5, or 6 alone, with links to that commit
       AQ_SITE=… python3 -I aquinas_outside.py score <reply.txt>…   a pasted reply to a lecture prompt against our placement
       AQ_SITE=… python3 -I aquinas_outside.py selftest             our own answers must score full marks, and planted changes must be found
Folder: sources/aquinas-da/outside-check/"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aquinas_lecture as A
OUT = f'{A.AQD}/outside-check'; REL = 'sources/aquinas-da/outside-check'; REPO = 'johnhboyer-sys/aristotle-reader'; BRANCH = 'claude/nice-cerf-75dwsl'
SETS = {'a': [(1, 3), (1, 8), (2, 4)], 'b': [(2, 9), (2, 14), (2, 21)], 'c': [(3, 3), (3, 11), (3, 15)]}
cite = lambda b, l: f'Book {A.ROMAN[b]}, lect. {l}'
def put(name, text):
    p = f'{OUT}/{name}'; os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(text.rstrip('\n') + '\n'); return f'{name} {len(text.encode())}'
def words_from(T, s, e):
    """a stretch of the English cut at whole words"""
    while s and not T[s - 1].isspace(): s -= 1
    while e < len(T) and not T[e].isspace(): e += 1
    return ('… ' if s else '') + T[s:e].strip() + (' …' if e < len(T) else '')
def para(n): return f"n. {n}\nLATIN {A.AQ[n]['la']}\nENGLISH {A.AQ[n]['en']}"

def lecture(b, l):
    a, z, nx = A.extent(b, l); own = A.own_lines(b, l); hi = z[0] if z else len(A.LINES) - 1; L = A.LINES
    o = [f'{cite(b, l)}. Aquinas on Aristotle, De anima', '', f"1. ARISTOTLE IN GREEK. Lines to place: {own[0]['key']} to {own[-1]['key']}"]
    for i in range(a[0], hi + 1):
        note = ''
        if L[i]['key'] == L[a[0]]['key'] and a[1]: note = '   [begins in the lecture before: do not place this line; a part may begin in it]'
        elif z and i == z[0]: note = f"   [the next lecture begins at «{L[i]['gr'][z[1]:][:30].strip()}»" + (']' if z[1] else ': do not place this line]')
        o.append(f"{L[i]['key']} {L[i]['gr']}{note}")
    if any(k['key'].endswith('c') and k['key'][:-1] in A.IDX for k in own): o.append('(One line number stands on more than one line of this Greek text. The later ones have a letter after the number here. Treat each as a line of its own.)')
    s = max(0, A.approx(b, own[0]['key']) - 350); e = min(len(A.SMITH[b]), A.approx(b, own[-1]['key']) + 550)
    o += ['', '2. SMITH’S ENGLISH (J. A. Smith, 1931). It starts a little before the lecture and ends a little after it.', words_from(A.SMITH[b], s, e)]
    o += ['', '3. MOERBEKE’S LATIN, the translation Aquinas comments on', *[r['la'] for r in A.moer(b, l)]]
    o += ['', '4. PARTS that begin in this lecture: number | heading | the paragraph and Latin words where Aquinas announces the part']
    for x in A.DIV:
        if (x['book'], x['lectio']) == (b, l): o.append(f"{x['id']} | {x['en']} | n. {x['said']}: {x['la']}")
    o += ['', '5. AQUINAS: his Latin, and the English of Foster and Humphries']
    for n in A.paras_of(b, l): o += ['', para(n)]
    return '\n'.join(o)

def answers(b, l):
    p = A.placement(b, l); o = [f'LECTURE {b}.{l}', 'SMITH'] + [f'{k} | {w}' for k, w, *_ in p['smith']] + ['PARTS']
    for s in p['starts']: o += [f"{i} | {s['line']} | {s['gr']}" for i in s['ids']]
    o.append('PARAGRAPHS')
    for q in p['paras']: o.append(f"{q['n']} | " + (f"{q['from']} | {q['to']}" + (' | D' if q.get('sets_out') else '') if q.get('from') else 'none'))
    return '\n'.join(o)

# ---------- the doubtful places ----------
STARTS = [  # letter, lecture, part, Greek lines shown, paragraphs shown
 ('A', 1, 6, 'I.2.2.1.1.1.1.2.5', '406a26', '406b15', (74, 83, 84, 85)), ('B', 3, 14, 'III.4', '432a10', '432a26', (309, 794, 795, 796)),
 ('C', 2, 21, 'II.2.2.2.1.2.1.2.1.2.4.1.2', '422a16', '422b3', (501, 508, 509, 510, 511)), ('D', 3, 2, 'III.1.2.1.2', '425b9', '425b20', (583, 584, 585, 586))]
FIRST = [('A', 1, 11, ['I.2.2.1.2', 'I.2.2.1.2.1', 'I.2.2.1.2.1.1', 'I.2.2.1.2.1.1.1'], '408b30', '409a7', (168, 169, 170)), ('B', 1, 12, ['I.2.2.2', 'I.2.2.2.1', 'I.2.2.2.1.1'], '409b18', '410a13', (178, 179, 180)),
 ('C', 3, 4, ['III.2.2.1.2', 'III.2.2.1.2.a1'], '427b11', '427b24', (632, 633, 634)), ('D', 3, 5, ['III.2.2.2.2.1.2.3', 'III.2.2.2.2.1.2.3.a1'], '428a16', '428a26', (648, 649, 650)),
 ('E', 3, 14, ['III.4.2.1.2.3', 'III.4.2.1.2.3.1'], '432b21', '433a3', (811, 812, 813, 814))]
BREAKS = [('E', 1, 5, '405a14'), ('F', 1, 8, '407a23'), ('G', 1, 8, '407b4'), ('H', 1, 11, '409b1'), ('I', 1, 13, '411a18'), ('J', 2, 3, '413a12'),
 ('K', 2, 5, '414b30'), ('L', 2, 6, '415a13'), ('M', 2, 8, '416a4'), ('N', 2, 23, '423b19'), ('O', 3, 12, '431a26')]
def smith_at(b, k):
    """Smith's place for a line, whichever lecture holds it"""
    for (c, l) in A.LECT:
        if c == b and any(x['key'] == k for x in A.own_lines(b, l)): return A.smith_offsets(b, l, A.placement(b, l))[k]
def greek(f, z): return [f"{x['key']} {x['gr']}" for x in A.LINES[A.IDX[f]:A.IDX[z] + 1]]
def moerbeke(b, l, f, z):
    R = A.moer(b, l); num = lambda k: (int(k[:3]), k[3], int(re.match(r'\d+', k[4:]).group())); at = [num(r['ref']) if r['ref'] else None for r in R]; keep = []
    for i, r in enumerate(R):
        here = next((x for x in reversed(at[:i + 1]) if x), num(f)); after = next((x for x in at[i + 1:] if x), None)
        if here <= num(z) and (after is None or after >= num(f)): keep.append(r['la'])
    return keep
def start_block(c, b, l, i, f, z, ns):
    I = [i] if isinstance(i, str) else i; T = A.SMITH[b]; s, e = A.approx(b, f) - 300, A.approx(b, z) + 450
    return [f'===== {c} =====', f'Kind: where a part begins. {cite(b, l)}', *[f"Part {i}: “{x['en']}”. Aquinas announces it in n. {x['said']}: {x['la']}" for i in I for x in [A.BY[i]]], '', 'GREEK', *greek(f, z), '', 'SMITH', words_from(T, max(0, s), min(len(T), e)),
            '', 'MOERBEKE', *moerbeke(b, l, f, z), '', 'AQUINAS', *['\n' + para(n) for n in ns], '']
def around(k): i = A.IDX[k]; return [x['key'] for x in A.LINES[i - 3:i + 4]]
def break_block(c, b, l, k):
    ks = around(k); T = A.SMITH[b]; s, e = A.approx(b, ks[0]) - 350, A.approx(b, ks[-1]) + 500
    s = min(s, smith_at(b, ks[0]) - 150); e = max(e, (smith_at(b, ks[-1]) or 0) + 250)
    return [f'===== {c} =====', f'Kind: how the English falls on the Greek lines. {cite(b, l)}. Place these lines: {ks[1]} to {ks[-2]}', '', 'GREEK', *greek(ks[0], ks[-1]), '', 'SMITH', words_from(T, max(0, s), min(len(T), e)), '']
def start_answer(c, b, l, i, *_):
    at = lambda i: next(s for s in A.placement(b, l)['starts'] if i in s['ids'])
    return f"{c} | {at(i)['line']} | {at(i)['gr']}" if isinstance(i, str) else '\n'.join(f"{c} | {q} | {at(q)['line']} | {at(q)['gr']}" for q in i)
def break_answer(c, b, l, k):
    o = []
    for q in around(k)[1:-1]:
        r = next(r for (d, m) in A.LECT if d == b for r in A.placement(d, m)['smith'] if r[0] == q); o.append(f'{c} | {q} | {r[1]}')
    return '\n'.join(o)

def themistius():
    n = json.load(open(f'{A.DATA}/themistius-403a3-403b19.json', encoding='utf-8'))['note']; P = [dict(p) for p in n['parts']]
    P[0].setdefault('orig', n['orig']); P[0].setdefault('en', n['en']); g, d = [], []
    for i, p in enumerate(P, 1):
        h = f"[{i}] {p['cite'].replace('In De an. ', 'Heinze ')}. On De anima {p['from']}–{p['to']}"
        g += [h, p['orig'], '']; d += [h, 'GREEK ' + p['orig'], 'DRAFT ' + p['en'], '']
    top = 'Themistius, paraphrase of Aristotle’s De anima I.1, 403a3–403b19. Greek: Heinze, CAG V.3 (1899), pages 5–8, in 21 parts. Numbers are Heinze’s page and line.'
    return '\n'.join([top, '', *g, 'ARISTOTLE, De anima 403a3–403b19', *greek('403a3', '403b19')]), '\n'.join([top, 'With a draft English translation.', '', *d]), len(P)

def read():
    g, d, n = themistius(); A.need(n == 21, f'{n} parts of Themistius'); print(put('read/themistius-greek.txt', g)); print(put('answers/themistius-draft.txt', d))
    for k, v in SETS.items():
        for b, l in v: print(put(f'read/lecture-{b}-{l:02d}.txt', lecture(b, l)))
        print(put(f'answers/lectures-{k}.txt', '\n\n'.join(answers(*x) for x in v)))
    print(put('read/places.txt', '\n'.join(sum([start_block(*x) for x in STARTS] + [break_block(*x) for x in BREAKS], []))))
    print(put('answers/places.txt', '\n'.join([start_answer(*x) for x in STARTS] + [break_answer(*x) for x in BREAKS])))
    print(put('read/first-arguments.txt', '\n'.join(sum([start_block(*x) for x in FIRST], [])))); print(put('answers/first-arguments.txt', '\n'.join(start_answer(*x) for x in FIRST)))

# ---------- prompts ----------
def head(c, what): return f"""You are checking scholarly work on Aristotle's De anima. {what}

RULES
- This is a reading task. Do not change, create, commit, or push any file, and do not open a pull request or an issue. Your only output is your reply here.
- Work from the Greek and the Latin in the files below. Do not look for or use any other translation of these passages, or anyone's notes on them.
- Do step 1 completely before you open the file named in step 2. Do not go back and change step 1 afterwards.
- If you cannot open a file, or can read only part of it, say so in your reply and do not guess what it says.
- Do not assume that the work is right or that it is wrong. "No findings" is a useful answer if it is true.

THE FILES
Public repository https://github.com/{REPO}, branch {BRANCH}, commit {c}. No sign-in is needed. Use exactly this commit."""
def link(c, f): return f'{REL}/{f}\nhttps://raw.githubusercontent.com/{REPO}/{c}/{REL}/{f}'
def shut(f): return f"""
Do not open these at all, because they hold earlier answers or notes: anything in sources/aquinas-da/placement/, sources/aquinas-da/division/, or docs/mockups/2026-11-30-commentary-compare/, and any other file in {REL}/answers/."""
CUT = """How to cut Smith's English into lines. For each Greek line, give the first English words that belong to it. That line's English then runs up to the words you give for the next line, so together the pieces keep all of his text in his own order.
- Judge by which Greek words the English renders.
- Break where an English phrase or clause begins, never in the middle of one.
- If a clause opens with only its first one or two Greek words at the end of a line, start it on the next line. If it opens with three Greek words or more, start it on that line, and break it again at the best phrase for the next line.
- One or two Greek words that finish a clause at the start of a line stay with the line before.
- Where Smith changes the order of the Greek, keep his order and put each break at the best place.
- Copy at least four English words exactly, and more if those words come twice nearby. If a line has no English of its own, write = instead."""
START = """Where a part begins. Aquinas often quotes the first Latin words of a part ("ibi, ..." or "cum dicit ..."). Find those words in Moerbeke's Latin, then the Greek they render, and check that what Aquinas goes on to explain is those lines. Where he quotes nothing, go by what he explains. Give the line and the first three or so Greek words, copied from that line."""
INSIDE = """ Place every part listed under the letter, each on its own row. A part and the part inside it may begin at the same place or at different places: decide each one from the text."""
END = """FILES: each file you opened, and whether you read all of it
NOT READ OR NOT DONE: anything you could not read or did not finish, or "nothing"
MODEL: your model name and version, or "I can't tell\""""

def p_them(c): return head(c, 'The task is to check a draft English translation of a Greek text, Themistius\'s paraphrase of De anima I.1 (403a3 to 403b19), against the Greek. The draft has 21 numbered parts.') + f"""

Step 1 file (the Greek, with Aristotle's Greek at the end):
{link(c, 'read/themistius-greek.txt')}

Step 2 file (the same Greek with the draft; do not open it until step 1 is done):
{link(c, 'answers/themistius-draft.txt')}

Do not open anything in docs/mockups/2026-11-30-commentary-compare/, because it holds notes on this draft.

STEP 1
Translate all 21 parts yourself, plainly and closely, from the Greek.

STEP 2
Open the draft. Compare it with the Greek clause by clause, using your own version as a check. Look for: a wrong meaning; a Greek word or clause left out; something added that is not in the Greek; the wrong subject, or a pronoun that points to the wrong thing; a wrong tense, mood, negation, or connection between clauses; a technical term translated misleadingly or in two different ways; English that a reader would misunderstand. Also say if the Greek itself looks wrongly printed, or if a part is set against the wrong lines of Aristotle. Do not report a difference that is only a matter of taste.

YOUR REPLY
Use plain text in this form and nothing else, so that it can be copied in one go.

FINDINGS
One block for each, in the order of the text:
[part number] Heinze page,line | SERIOUS or SMALL or UNSURE
GREEK: the words
DRAFT: the words
PROBLEM: one or two sentences
BETTER: your wording
PARTS WITH NO FINDING: their numbers
{END}
MY TRANSLATION
Your step 1 version, [1] to [21]
"""
def p_lect(c, k):
    v = SETS[k]; names = ', '.join(cite(*x) for x in v)
    return head(c, f'The task is to say where three lectures of Aquinas\'s commentary stand against Aristotle\'s Greek lines, and then to compare your answer with an earlier one. The lectures are {names}.') + f"""

Step 1 files, one for each lecture. Each holds Aristotle's Greek by line, J. A. Smith's English, Moerbeke's Latin, the list of parts that begin in the lecture, and Aquinas in Latin and English:
""" + '\n'.join(link(c, f'read/lecture-{b}-{l:02d}.txt') for b, l in v) + f"""

Step 2 file (the earlier answer; do not open it until step 1 is done):
{link(c, f'answers/lectures-{k}.txt')}
{shut(k)}

STEP 1. Place each lecture yourself. Do one lecture fully before you go on to the next. Do it by reading, not with a script.

(a) SMITH: one row for every Greek line in "Lines to place".
{CUT}

(b) PARTS: one row for every part listed in section 4 of the file.
{START}

(c) PARAGRAPHS: for every numbered paragraph of Aquinas, the first and last Greek line it explains.
- A line shared by two paragraphs may be given to both.
- If a paragraph only sets out how the text is divided, give all the lines of the whole that it divides, stopping at the end of the lecture, and add D.
- If a paragraph is a preamble or digression inside the explanation of some lines, give those lines. If it belongs to no lines, write none.

STEP 2. Open the earlier answer, which is in the same form. Compare it with yours, row by row. For each difference, go back to the Greek or the Latin and decide which is right. For SMITH rows, report every difference that moves words to another line.

YOUR REPLY
Use plain text in this form and nothing else, so that it can be copied in one go.

STEP 1
LECTURE {v[0][0]}.{v[0][1]}
SMITH
line | first English words
PARTS
part number | line | first Greek words
PARAGRAPHS
paragraph number | first line | last line
(add " | D" where the rule says so, or write: paragraph number | none)
Then LECTURE {v[1][0]}.{v[1][1]} and LECTURE {v[2][0]}.{v[2][1]} in the same way.
STEP 2
One block for each difference:
lecture | SMITH or PART or PARAGRAPH | line, part, or paragraph number
MINE: ...
EARLIER: ...
RIGHT: MINE or EARLIER or EITHER, with the Greek or Latin words that decide it, and one sentence of reason
{END}
"""
def p_places(c, held=False):   # held: the five first arguments, where each place asks for several parts
    f = 'first-arguments' if held else 'places'; X = FIRST if held else STARTS
    kinds = f'{X[0][0]} to {X[-1][0]} ' + ('ask where two or more parts of Aquinas\'s commentary, one inside the other, begin in Aristotle.' if held else 'ask where a part of Aquinas\'s commentary begins in Aristotle.') + ('' if held else f' {BREAKS[0][0]} to {BREAKS[-1][0]} ask how Smith\'s English falls on the Greek lines.')
    return head(c, f'The task is to settle {len(X) + (0 if held else len(BREAKS))} separate places, lettered in the file, and then to compare your answers with earlier ones. {kinds}') + f"""

Step 1 file (everything you need for each place):
{link(c, f'read/{f}.txt')}

Step 2 file (the earlier answers; do not open it until step 1 is done):
{link(c, f'answers/{f}.txt')}
{shut(f)}

STEP 1. Answer every place yourself, by reading, not with a script.

{X[0][0]} to {X[-1][0]}. {START}{INSIDE if held else ''}
""" + ('' if held else f"""
{BREAKS[0][0]} to {BREAKS[-1][0]}. {CUT}
""") + f"""
For every place, say how sure you are (SURE, FAIRLY SURE, or DOUBTFUL), and name any other place that could fairly be right.

STEP 2. Open the earlier answers and compare them with yours. For each difference, go back to the Greek or the Latin and decide which is right.

YOUR REPLY
Use plain text in this form and nothing else, so that it can be copied in one go.

STEP 1
For {X[0][0]} to {X[-1][0]}: letter |{' part number |' if held else ''} line | first Greek words | how sure | other possible place, or none
""" + ('' if held else f"For {BREAKS[0][0]} to {BREAKS[-1][0]}, one row for each Greek line: letter | line | first English words\nand after the rows of each letter: letter | how sure | other possible break, or none\n") + f"""STEP 2
One block for each letter:
letter | SAME or DIFFERENT
RIGHT: MINE or EARLIER or EITHER (leave this out if they are the same)
WHY: the Greek or Latin words that decide it, and one or two sentences
{END}
"""
def prompts(c, only=None):
    A.need(re.fullmatch(r'[0-9a-f]{40}', c), 'the full commit is wanted')
    if only == '6': print(put('prompts/6-first-arguments.txt', p_places(c, True))); return
    print(put('prompts/1-themistius.txt', p_them(c)))
    for i, k in enumerate(SETS): print(put(f'prompts/{i + 2}-lectures-{k}.txt', p_lect(c, k)))
    print(put('prompts/5-doubtful-places.txt', p_places(c)))

# ---------- a reply against our placement ----------
FLAT = str.maketrans('‘’“”–—‑', "''\"\"---")
def score(text, say=print):
    """(kind -> [compared, exact, within one line, worse], problems). Reads the rows of STEP 1."""
    text = re.split(r'(?m)^\W*STEP 2\b', text)[0]; T = {}; bad = []; seen = set(); b = l = mode = None; got = {}
    for ln in text.splitlines():
        ln = ln.strip().strip('*`').strip(); m = re.match(r'#*\s*LECTURE\s+(\d)\.(\d+)', ln)
        if m: b, l = int(m[1]), int(m[2]); got[b, l] = {'SMITH': {}, 'PARTS': {}, 'PARAGRAPHS': {}}; continue
        m = re.fullmatch(r'#*\s*(SMITH|PARTS|PARAGRAPHS)\W*', ln)
        if m: mode = m[1]; continue
        if b and mode and '|' in ln:
            c = [x.strip() for x in ln.split('|')]; k = re.sub(r'^n\.\s*', '', c[0]); got[b, l][mode][k] = c[1:]
    def tally(kind, d, what):
        t = T.setdefault(kind, [0, 0, 0, 0]); t[0] += 1; t[1 if d == 0 else 2 if d == 1 else 3] += 1
        if d: say(f'  {kind}, {d if d < 99 else "?"} off: {what}')
    if not got: bad.append('no LECTURE found in the reply')
    for (b, l), g in got.items():
        p = A.placement(b, l); off = A.smith_offsets(b, l, p); S = A.SMITH[b]; F = S.translate(FLAT); ks = list(off); none = {r[0] for r in p['smith'] if r[1] == '='}; prev = off[ks[0]] - 400
        for k in off:
            if k not in g['SMITH']: bad.append(f'{b}.{l} SMITH {k}: no row'); continue
            w = g['SMITH'][k][0].strip('…. "“').translate(FLAT)
            if w == '=' or k in none: tally('Smith', 0 if (w == '=') == (k in none) else 1, f'{b}.{l} {k}: {g["SMITH"][k][0]}'); continue
            i = F.find(w, max(0, prev))
            if i < 0 or i > off[k] + 1500: bad.append(f'{b}.{l} SMITH {k}: «{w}» not found in Smith'); continue
            prev = i; i = A.back(S, i); n = max((j for j, q in enumerate(ks) if off[q] <= i), default=0); d = 0 if i == off[k] else max(1, abs(n - ks.index(k)))
            tally('Smith', d, f'{b}.{l} {k}: ours «{S[off[k]:off[k] + 40]}», theirs «{S[i:i + 40]}»')
        for s in p['starts']:
            for i in s['ids']:
                c = g['PARTS'].get(i)
                if not c or len(c) < 2 or c[0] not in A.IDX: bad.append(f'{b}.{l} PART {i}: no row, or no such line'); continue
                x, y = A.IDX[s['line']], A.IDX[c[0]]; q = A.same(c[1]).split(); r = A.same(A.LINES[x]['gr'])
                if x == y and (not q or A.same(c[1]).strip('… .') not in r): bad.append(f'{b}.{l} PART {i}: «{c[1]}» is not on {c[0]}'); continue
                same_place = x == y and r.find(A.same(c[1]).strip('… .')) == r.find(A.same(s['gr'])); tally('Part', 0 if same_place else max(1, abs(x - y)), f"{b}.{l} {i}: ours {s['line']} «{s['gr']}», theirs {c[0]} «{c[1]}»")
        for q in p['paras']:
            c = g['PARAGRAPHS'].get(str(q['n']))
            if not c: bad.append(f"{b}.{l} n. {q['n']}: no row"); continue
            if c[0].lower() == 'none' or not q.get('from'): tally('Paragraph', 0 if (c[0].lower() == 'none') == (not q.get('from')) else 99, f"{b}.{l} n. {q['n']}: ours {q.get('from')}–{q.get('to')}, theirs {' '.join(c)}"); continue
            if len(c) < 2 or c[0] not in A.IDX or c[1] not in A.IDX: bad.append(f"{b}.{l} n. {q['n']}: {' '.join(c)}"); continue
            d = max(abs(A.IDX[q['from']] - A.IDX[c[0]]), abs(A.IDX[q['to']] - A.IDX[c[1]])); tally('Paragraph', d, f"{b}.{l} n. {q['n']}: ours {q['from']}–{q['to']}, theirs {c[0]}–{c[1]}" + (' (sets out the division)' if q.get('sets_out') else ''))
    return T, bad
def report(T, bad):
    for k, (n, e, o, w) in T.items(): print(f'{k}: {n} compared; exact {e}, within one line {o}, worse {w}')
    print(f'{len(bad)} rows could not be compared' + ''.join('\n  ' + x for x in bad))
def selftest():
    q = lambda *_: None; ok = True
    def t(name, cond): nonlocal ok; ok &= bool(cond); print('ok  ' if cond else 'FAIL', name)
    for k in SETS:
        x = open(f'{OUT}/answers/lectures-{k}.txt', encoding='utf-8').read(); T, bad = score(x, q); t(f'set {k}: our own answers all exact ({sum(v[0] for v in T.values())} compared)', T and not bad and all(v[0] == v[1] for v in T.values()))
    x = open(f'{OUT}/answers/lectures-a.txt', encoding='utf-8').read(); base = {k: v[1] for k, v in score(x, q)[0].items()}
    def worse(name, kind, a, z): t(name, x.count(a) >= 1 and score(x.replace(a, z, 1), q)[0][kind][1] < base[kind])
    rows = [r.split(' | ') for r in x.split('PARTS')[0].splitlines() if ' | ' in r]; worse('a Smith break moved a line', 'Smith', ' | '.join(rows[5]), f'{rows[5][0]} | {rows[6][1]}')
    worse('a part moved a line', 'Part', 'I.2.1.2.1.1 | 403b31 | ὅθεν Δημόκριτος μὲν', 'I.2.1.2.1.1 | 403b30 | κινοῦν'); worse('a paragraph moved', 'Paragraph', '37 | 404a20 | 404a25', '37 | 404a16 | 404a25')
    t('a row left out is reported', score(x.replace('37 | 404a20 | 404a25\n', ''), q)[1]); t('words that are not Smith’s are reported', score(x.replace(rows[5][1], 'no such words here'), q)[1]); t('an empty reply is reported', score('', q)[1])
    sys.exit(not ok)
if __name__ == '__main__':
    A.need(A.SITE, 'set AQ_SITE to the folder of the site’s data'); c = sys.argv[1] if len(sys.argv) > 1 else ''
    if c == 'read': read()
    elif c == 'prompts': prompts(*sys.argv[2:4])
    elif c == 'score':
        for f in sys.argv[2:]: print(f); report(*score(open(f, encoding='utf-8').read()))
    elif c == 'selftest': selftest()
    else: sys.exit(__doc__)
