"""Where every English Bekker number of a work stands now, and where John's rules R1-R7 put it on the word links.
Adapted from docs/english-sweep/da-smith/bekker-audit/prep.py (claude/blissful-curie-p286lm): one text, no print, and the
rules are run twice, with every Greek stop ending a sentence (`rules`) and with the full stop alone (`rules_dot`).
The rule code is read from docs/level-columns of claude/level-space, unpacked in --rules; it is not copied or changed.

python3 -I prep.py --work GA --dist DIST --repo CHECKOUT --rules LEVEL_COLUMNS_DIR --out KEY --read READ
  KEY/ticks.json      places by every source (never shown to a blind reader);  READ/chapters.json  the text, for packets"""
import argparse, bisect, collections, glob, json, os, re, subprocess, sys, unicodedata
ap = argparse.ArgumentParser()
for x in ('work', 'dist', 'repo', 'rules', 'out', 'read'): ap.add_argument('--' + x, required=True)
a = ap.parse_args(); LC = a.rules; WK = a.work; os.makedirs(a.out, exist_ok=True); os.makedirs(a.read, exist_ok=True)
PROD = f'{a.repo}/docs/mockups/2026-11-18-word-hover/production'; NAME = 'translator'
def part(src, s, e=None):
    i = src.index(s); return src[i:src.index(e, i) if e else len(src)]
rd = lambda p: open(p, encoding='utf-8').read()
lineof = lambda g: g.rsplit('.', 1)[0]
ls, l2, co, r3, ru = (rd(f'{LC}/{p}') for p in ('audit/linestart/ls.py', 'audit/linestart2/ls2.py', 'audit/links-other/common_o.py', 'audit/rules3/rules3.py', 'apply/rules.py'))
exec(part(ls, 'ROUND=1', 'def book_data')); exec(part(ls, 'def content', 'def anchors_of')); _orig = place_line
exec(part(l2, 'CONJ=', '_orig=')); exec(part(l2, 'def phrase_bounds', 'def install')); _p2 = place_line2
WRE = re.compile(r"[A-Za-z’'-]+"); FN = re.compile(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]")
exec(part(co, 'def rebuild', 'def load_units'))
CTX = {}; DIST = a.dist + '/'; WORK = lambda c: WK
exec(part(r3, '_lt = {}', 'def run_rule')); exec(part(r3, 'def frac_rule', 'def main')); exec(part(ru, 'def ctx(c)', '# ---- cases for every tick'))
DOT, EVERY = END, re.compile('[^\\w,]*?[.\u00b7\u0387;\u037e:]')     # a stop may follow a closing bracket, a quotation mark, a dagger, or the asterisks of a gap
PUNCT = re.compile(r"[.;:,?!—–\n(\"“‘]"); STRONG = re.compile(r"[.;:?!—–\n]")
class O: pass
def cut(b, ch):
    f = f'{a.out}/_cut.json'
    subprocess.run([sys.executable, '-I', f'{PROD}/cut.py', f'{a.dist}/{WK}/book-{b:02d}.json', f, '--chapters', str(ch), '--slot', 'english', '--translator', NAME], check=True, capture_output=True)
    return json.load(open(f))
def sent_counts(toks):
    ends = sentence_ends(WK, toks); order = [g for lt in toks.values() for g, _ in lt]; ix = {g: i for i, g in enumerate(order)}; out = {}
    for l, lt in toks.items():
        i = ix[lt[0][0]]; s = i
        while s > 0 and order[s - 1] not in ends: s -= 1
        e = i
        while e < len(order) - 1 and order[e] not in ends: e += 1
        out[l] = [i - s, e - s + 1]
    return out
rows, chapters, live, keep, base = [], {}, {}, [], 0
for p in sorted(glob.glob(f'{a.dist}/{WK}/book-*.json')):
    b = int(p[-7:-5]); book = json.load(open(p))
    for ch in dict.fromkeys(int(c['chapter']) for s in book['segments'] for c in (s.get('chapterStarts') or [])):
        c = cut(b, ch); units = []
        for k in range(1, len(c['parts']) + 1):
            fs = glob.glob(f'{PROD}/fable/out/{WK}-{b:02d}-{ch:02d}-english-p{k}-*.json'); assert len(fs) == 1, (b, ch, k, fs)
            units += json.load(open(fs[0]))['units']
        r = rebuild(book, c['chapters'], 'english'); W = r['words']; raw = r['english_raw']; assert W == c['words']
        G = {g for g, _ in c['greek']}; assert {g for u in units for g in u['g']} == G, ('links of another cut', b, ch)
        assert max(w for u in units for x in ('lit', 'loose', 'sup') for w in u[x]) < len(W), (b, ch)
        F = O(); F.W = W; F.B, F.S = [], []; prev = 0
        for s_, e_ in zip(r['wstart'], r['wend']):
            g = raw[prev:s_]; F.B.append(bool(PUNCT.search(g)) or prev == 0); F.S.append(bool(STRONG.search(g)) or prev == 0); prev = e_
        F.span = [(0,)] * len(W); win = O(); win.W = W; tokw = {}; wline = collections.defaultdict(set)
        for u in units:
            ws = sorted(set(u['lit']) | set(u['loose'])); n = len(u['g'])
            for w in set(ws) | set(u['sup']):
                for g in u['g']: wline[w].add(lineof(g))
            for k, g in enumerate(u['g']):
                if not ws: tokw[g] = []; continue
                s = k * len(ws) // n; e = max((k + 1) * len(ws) // n, s + 1); tokw[g] = ws[s:e]
        toks = collections.OrderedDict()
        for g, w in c['greek']: toks.setdefault(lineof(g), []).append((g, w))
        lines = list(toks); first = {}; _lt[WK] = r['lines']      # each line's text, for the sentence ends
        for g, _ in c['greek']: l, i = g.rsplit('.', 1); first.setdefault(l, int(i))
        for lab, off, real, pg, n in r['ticks']: live[f'{pg}{n}'] = (f'{b}.{ch}', min(bisect.bisect_left(r['wstart'], off), len(W) - 1), real)
        here = {f'{t[3]}{t[4]}' for t in r['ticks']}
        for i, ln in enumerate(lines):
            n = re.sub(r'^\d+[ab]', '', ln); sub = not n.isdigit(); n = int(re.match(r'\d+', n)[0]); cad = not sub and (n == 1 or n % 5 == 0)
            if first[ln]:                       # the line starts in the chapter before; here it can only mark the chapter's opening
                if ln in here and not cad: rows.append(dict(bekker=ln, chapter=f'{b}.{ch}', opening=True, rules=0, by='opening', rules_dot=0, by_dot='opening', links=0, greek=r['lines'][ln]))
                continue
            if not cad and ln not in here: continue
            row = dict(bekker=ln, chapter=f'{b}.{ch}', opening=False, rules=None, by=None, rules_dot=None, by_dot=None, links=None, greek=r['lines'][ln]); prv = lines[i - 1] if i else None
            q0 = _orig(F, tokw, wline, toks, ln, prv); CTX[(id(W), ln)] = (F, tokw, wline, toks, prv); q1 = _p2(F, tokw, wline, toks, ln, prv)
            if q0 and q1:
                case = dict(bekker=ln, label=WK, win=win, old=q0['pos'], new=q1['pos'], cur=None, flag=q1.get('flag') or [], first=n == 1); row['links'] = q0['pos']
                for END, x in ((DOT, '_dot'), (EVERY, '')):
                    _FR.clear(); row['rules' + x], row['by' + x] = place(case)
            rows.append(row)
        keep.append(W)                          # CTX and _FR are keyed by id(W)
        END = DOT; dot = sent_counts(toks); END = EVERY; ev = sent_counts(toks)
        chapters[f'{b}.{ch}'] = dict(base=base, links={w: sorted(v, key=lines.index) for w, v in sorted(wline.items())}, words=W, raw=raw, wstart=r['wstart'], wend=r['wend'],
            greek=[[l, r['lines'][l], first[l], ev[l], dot[l]] for l in lines]); base += len(W)
os.remove(f'{a.out}/_cut.json')
# A live number whose Greek line is in no chapter: in the Problems a book's title stands on lines of its own before the first problem. The number marks the book's opening and stays there, unread.
LN = {f"{sg['column']}{l['n']}": l['text'] for p in glob.glob(f'{a.dist}/{WK}/book-*.json') for sg in json.load(open(p))['segments'] for l in sg['greek']}; lost = []
have = {x['bekker'] for x in rows}; bk = lambda n: (int(re.match(r'\d+', n)[0]), re.sub(r'[^ab]', '', n)[0], int(re.search(r'[ab](\d+)', n)[1]), n)
for n, (k, i, real) in live.items():
    if n in have: continue
    if n in LN and i == 0 and chapters[k]['base'] == min(c['base'] for q, c in chapters.items() if q.split('.')[0] == k.split('.')[0]): rows.append(dict(bekker=n, chapter=k, opening=True, rules=0, by='opening', rules_dot=0, by_dot='opening', links=0, greek=LN[n]))
    else: lost.append((n, k, i, real, LN.get(n)))
rows.sort(key=lambda x: (chapters[x['chapter']]['base'], *(bk(x['bekker'])))) if WK == 'Prob' else None; print('live, in no chapter, left out', lost)
for x in rows:                                  # places are counted from the chapter's first word; a live number in another chapter from this one's too
    v = live.get(x['bekker']); x['now'] = None if v is None else chapters[v[0]]['base'] + v[1] - chapters[x['chapter']]['base']; x['real'] = v and v[2]; x['now_chapter'] = v and v[0]
ns = [x['bekker'] for x in rows]; assert len(set(ns)) == len(ns)
print(WK, len(rows), 'numbers;', sum(x['opening'] for x in rows), 'chapter openings in mid-line, not read;', 'not live', [x['bekker'] for x in rows if x['now'] is None], '; live with no Greek line', [k for k in live if k not in ns])
print('live in another chapter', [(x['bekker'], x['chapter'], x['now_chapter']) for x in rows if x['now_chapter'] not in (None, x['chapter'])])
print('off the 1/5/10 lines and not at a chapter opening', [(x['bekker'], x['now']) for x in rows if re.search(r'[ab]\d*[1-46-9]$', x['bekker']) and not re.search(r'[ab]1$', x['bekker']) and x['now']])
print('no place by the rules', [x['bekker'] for x in rows if x['rules'] is None]); print('by', collections.Counter(x['by'] for x in rows), 'by, full stop only', collections.Counter(x['by_dot'] for x in rows))
v = [x for x in rows if x['rules'] is not None and x['now'] is not None]; print('the two ways of counting differ on', sum(x['rules'] != x['rules_dot'] for x in v), 'by over two', sum(abs(x['rules'] - x['rules_dot']) > 2 for x in v))
d = [abs(x['rules'] - x['now']) for x in v]; print('script against live: same', d.count(0), 'within 2', sum(q <= 2 for q in d), 'over 5', sum(q > 5 for q in d)); print('by book', dict(collections.Counter(x['chapter'].split('.')[0] for x in rows)))
json.dump(rows, open(f'{a.out}/ticks.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(dict(star=[x['bekker'] for x in rows if not x['opening']], chapters=chapters), open(f'{a.read}/chapters.json', 'w', encoding='utf-8'), ensure_ascii=False)
