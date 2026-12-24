"""Where every Bekker number of a translation stands now, and where John's rules (R1, R2, R4-R7; R3 is withdrawn), run on the word links, put it.

python3 -I prep.py KEY --dist DIST --repo CHECKOUT --rules LEVEL_COLUMNS_DIR --cutindex cut-index.json --out OUT
  --dist      build/dist of d0f86473: the book files the links were made from (their hashes are checked against fable/src-2026-12-11.sha256)
  --rules     docs/level-columns of claude/level-space; its rule code is read, never changed
  --cutindex  organon/cut-index.json at 04c53856b3: the hash of every column's words, for the Organon's links, which count words by column

Writes OUT/ticks.json (one row a number) and OUT/book.json. Words are counted through the whole BOOK here, so a line whose English stands in the
neighbouring chapter can still be placed. The set is every Greek line 1, 5, 10 ... that has words, and every other number the site shows."""
import argparse, bisect, collections, difflib, glob, hashlib, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from works import W as WORKS
ap = argparse.ArgumentParser(); ap.add_argument('key')
for x in ('dist', 'repo', 'rules', 'cutindex', 'out'): ap.add_argument('--' + x, required=True)
ap.add_argument('--old', help='the words the links were made on, a JSON list, where the text was mended since (Taylor, Categories 11: the text before c98ffdd9)')
a = ap.parse_args(); w_ = WORKS[a.key]; WK = w_['work']; SLOT = w_['slot']; LC = a.rules; os.makedirs(a.out, exist_ok=True)
PROD = f'{a.repo}/docs/mockups/2026-11-18-word-hover/production'
def part(src, s, e=None):
    i = src.index(s); return src[i:src.index(e, i) if e else len(src)]
rd = lambda p: open(p, encoding='utf-8').read(); lineof = lambda g: g.rsplit('.', 1)[0]
known = dict(reversed(l.split()) for l in rd(f'{PROD}/fable/src-2026-12-11.sha256').splitlines() if l.strip())
ls, l2, r3, ru = (rd(f'{LC}/{p}') for p in ('audit/linestart/ls.py', 'audit/linestart2/ls2.py', 'audit/rules3/rules3.py', 'apply/rules.py'))
exec(part(ls, 'ROUND=1', 'def book_data')); exec(part(ls, 'def content', 'def anchors_of')); _orig = place_line
exec(part(l2, 'CONJ=', '_orig=')); exec(part(l2, 'def phrase_bounds', 'def install')); _p2 = place_line2
CTX = {}; WORK = lambda c: WK
exec(part(r3, 'END = ', 'def run_rule')); exec(part(r3, 'def frac_rule', 'def main')); exec(part(ru, 'def ctx(c)', '# ---- cases for every tick'))
END = re.compile("[\\s)\\]\"'\u201d\u2019\u00bb\u203a>]*[.\u00b7\u0387;\u037e:]")          # every Greek stop, also behind a bracket
WRE = re.compile(r"[A-Za-z’'-]+"); FN = re.compile(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]|\[\s*\d+\s*\]")
PUNCT = re.compile(r"[.;:,?!—–\n(\"“‘]"); STRONG = re.compile(r"[.;:?!—–\n]")
TXT = {}; CHEND = set(); _se = sentence_ends
def linetext(work): return TXT
def sentence_ends(work, toks): return _se(work, toks) | CHEND
class O: pass
CUT = {c['id']: c for c in json.load(open(a.cutindex))['chunks']}
def pieces(s):
    if SLOT.startswith('overlays.'): return (s.get('overlays') or {}).get(SLOT[9:]) or []
    return s.get(SLOT) or []
rows, books = [], {}
for b in range(1, w_['books'] + 1):
    p = f'{a.dist}/{WK}/book-{b:02d}.json'; assert hashlib.sha256(open(p, 'rb').read()).hexdigest() == known[f'{WK}-{b:02d}.json'], p
    segs = json.load(open(p))['segments']
    if (WK, b) == ('APr', 2):              # the Oxford Greek moves 68a9-10 and 70a10; Bekker, and these translators, have them in the order of their numbers
        for s in segs:
            G = s['greek']; at = lambda n: next(i for i, l in enumerate(G) if l['n'] == n)
            if s['column'] == '68a': two = [G[at(9)], G[at(10)]]; G[:] = [l for l in G if l not in two]; i = at(8) + 1; G[i:i] = two
            if s['column'] == '70a': l = G.pop(at(10)); G.insert(at(9) + 1, l); s['chapterStarts'][0].update(beforeLine=3, wordIndex=0)
    # the Greek, in the order of print; chapters open at (segment, line, word)
    toks = collections.OrderedDict(); TXT.clear(); seen = collections.Counter(); home = {}; ch = None; CHEND.clear(); opens = {}; lastg = None
    for s in segs:
        st = {(c['beforeLine'], c['wordIndex']): c['chapter'] for c in s.get('chapterStarts') or []}
        for l in s['greek']:
            base = f"{s['column']}{l['n']}{l.get('sub', '')}"; seen[base] += 1; lid = base if seen[base] == 1 else f'{base}~{seen[base]}'
            if not l['tokens']: continue
            toks[lid] = []; TXT[lid] = l['text']
            for i, t in enumerate(l['tokens']):
                if (c_ := st.pop((l['n'], i), None)) is not None:
                    ch = c_; opens[ch] = [lid, i]
                    if lastg: CHEND.add(lastg)
                lastg = f'{lid}.{i}'; toks[lid].append((lastg, t['t'])); home.setdefault(lid, ch if i == 0 else None)
                if home[lid] is None: home[lid] = ch
        assert not st, ('a chapter opens on no word', s['column'], st)
    lines = list(toks); names = list(opens)
    # the English, chapter after chapter
    raw = {c: '' for c in names}; site = []; colw = collections.defaultdict(list)
    def add(c, text, bek, col):
        keep = [True] * len(text)
        for m in FN.finditer(text): keep[m.start():m.end()] = [False] * (m.end() - m.start())
        clean = ''.join(x for x, k in zip(text, keep) if k); lead = len(clean) - len(clean.lstrip()); base = len(raw[c]) + (1 if raw[c] else 0)
        for t in bek: site.append((c, base + max(0, sum(keep[:t['offset']]) - lead), f"{col}{t['n']}", bool(t.get('real'))))
        raw[c] += (' ' if raw[c] else '') + clean.strip(); colw[col].append((c, len(WRE.findall(clean))))
    if SLOT == 'english':
        cur = None
        for s in segs:
            e = s.get('english') or {}; T = e.get('text', ''); cs = [(c['engOffset'], c['chapter']) for c in s.get('chapterStarts') or []]; edges = [(0, cur)] + cs + [(len(T) + 1, None)]
            for (o, c), (o2, _) in zip(edges, edges[1:]):
                if c and o < o2: add(c, T[o:o2], [dict(t, offset=t['offset'] - o) for t in e.get('bekker', []) if o <= t['offset'] < o2], s['column'])
                if c: cur = c
    else:
        for s in segs:
            for q in pieces(s): add(q['chapter'], q['text'], q.get('bekker', []), s['column'])
    W, B_, S_, base, wst, wen = [], [], [], {}, {}, {}
    for c in names:
        base[c] = len(W); prev = 0; wst[c] = []; wen[c] = []
        for m in WRE.finditer(raw[c]):
            g = raw[c][prev:m.start()]; B_.append(prev == 0 or bool(PUNCT.search(g))); S_.append(prev == 0 or bool(STRONG.search(g))); prev = m.end(); W.append(m.group()); wst[c].append(m.start()); wen[c].append(m.end())
    now = {}
    for c, off, n, real in site: now.setdefault(n, (base[c] + min(bisect.bisect_left(wst[c], off), len(wst[c]) - 1), real))
    # the links, their words counted in the book
    units = []
    if w_['links'] == 'organon':
        k = 0; LW, to = W, None
        if a.old:
            LW = json.load(open(a.old)); to = {}
            for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, LW, W, autojunk=False).get_opcodes():
                if tag == 'equal': to.update(zip(range(i1, i2), range(j1, j2)))
            print('  words of the old text with no place in the new:', len(LW) - len(to))
        for s in segs:
            col = s['column']; cid = f'{WK}-{col}' if w_['books'] == 1 else f'{WK}{b}-{col}'; c = CUT[cid]; m = c['words'][w_['trans']] if a.old else sum(n for _, n in colw[col]); mine = LW[k:k + m]
            assert len(mine) == m == c['words'][w_['trans']], (cid, m, c['words'][w_['trans']])
            if hashlib.sha256('\n'.join(mine).encode()).hexdigest() != c['words_sha256'][w_['trans']]: print('  spelling changed since the links were made:', cid)
            for u in json.load(open(f"{PROD}/organon/merged/{cid}-{w_['trans']}.json"))['units']: units.append(dict(g=u['g'], **{x: [k + i for i in u[x]] for x in ('lit', 'loose', 'sup')}))
            k += m
        assert k == len(LW), (b, k, len(LW))
        if to is not None: units = [dict(u, **{x: [to[i] for i in u[x] if i in to] for x in ('lit', 'loose', 'sup')}) for u in units]
    else:
        for c in names:
            fs = sorted(glob.glob(f"{PROD}/{w_['links'].format(b=b, ch=int(c))}"), key=lambda f: int(re.search(r'-p(\d+)-', f)[1])); assert fs, c
            for f in fs:
                for u in json.load(open(f))['units']:
                    assert all(0 <= i < len(wst[c]) for x in ('lit', 'loose', 'sup') for i in u[x]), (f, 'links do not fit the text'); units.append(dict(g=u['g'], **{x: [base[c] + i for i in u[x]] for x in ('lit', 'loose', 'sup')}))
    all_g = {g for lt in toks.values() for g, _ in lt}; un = {g for u in units for g in u['g']}; print(f'  book {b}: {len(W)} words, {len(all_g)} Greek words, without a unit {len(all_g - un)}, units off the text {len(un - all_g)}')
    F = O(); F.W = W; F.B = B_; F.S = S_; F.span = [(0,)] * len(W); win = O(); win.W = W; tokw = {}; wline = collections.defaultdict(set)
    for u in units:
        ws = sorted(set(u['lit']) | set(u['loose'])); n = len(u['g'])
        for w in set(ws) | set(u['sup']):
            for g in u['g']: wline[w].add(lineof(g))
        for k, g in enumerate(u['g']):
            if not ws: tokw[g] = []; continue
            s = k * len(ws) // n; e = max((k + 1) * len(ws) // n, s + 1); tokw[g] = ws[s:e]
    order = [g for lt in toks.values() for g, _ in lt]; ix = {g: i for i, g in enumerate(order)}; ends = sentence_ends(WK, toks); sent = {}
    for l, lt in toks.items():
        i = s = e = ix[lt[0][0]]
        while s > 0 and order[s - 1] not in ends: s -= 1
        while e < len(order) - 1 and order[e] not in ends: e += 1
        sent[l] = [i - s, e - s + 1]
    for i, ln in enumerate(lines):
        n = int(re.match(r'\d+[ab](\d+)', ln)[1]); plain = re.fullmatch(r'\d+[ab]\d+', ln)
        if not plain or not (n == 1 or n % 5 == 0 or ln in now): continue
        prv = lines[i - 1] if i else None; q0 = _orig(F, tokw, wline, toks, ln, prv); CTX[(id(W), ln)] = (F, tokw, wline, toks, prv); q1 = _p2(F, tokw, wline, toks, ln, prv)
        row = dict(bekker=ln, book=b, chapter=f'{b}.{home[ln]}', now=now.get(ln, (None,))[0], real=now.get(ln, (None, None))[1], rules=None, by=None, greek=TXT[ln])
        if q0 and q1: _FR.clear(); row['rules'], row['by'] = place(dict(bekker=ln, label=WK, win=win, old=q0['pos'], new=q1['pos'], cur=0, flag=q1.get('flag') or [], first=False))
        rows.append(row)
    if lost := set(now) - {r['bekker'] for r in rows}: print('  numbers of the site on an empty or missing Greek line:', sorted(lost))
    books[b] = dict(words=W, base=base, raw=raw, wst=wst, wen=wen, opens=opens, links={w: sorted(v, key=lambda l: lines.index(l) if l in toks else -1) for w, v in sorted(wline.items())},
        greek=[[l, TXT[l], sent[l], home[l]] for l in lines])
json.dump(rows, open(f'{a.out}/ticks.json', 'w'), ensure_ascii=False, indent=0); json.dump(books, open(f'{a.out}/book.json', 'w'), ensure_ascii=False)
P = [x for x in rows if x['rules'] is not None]; e = [abs(x['rules'] - x['now']) for x in P if x['now'] is not None]
print(a.key, len(rows), 'numbers; not placed by the script', [x['bekker'] for x in rows if x['rules'] is None][:20], '; rules', dict(collections.Counter(x['by'] for x in P)))
print('  script against now: same', sum(v == 0 for v in e), 'within 2', sum(v <= 2 for v in e), 'over 5', sum(v > 5 for v in e), 'over 30', sum(v > 30 for v in e), 'furthest', max(e), '; not on the site', [x['bekker'] for x in rows if x['now'] is None])
print('  script runs back at', len([1 for p, q in zip(P, P[1:]) if p['book'] == q['book'] and q['rules'] <= p['rules']]))
