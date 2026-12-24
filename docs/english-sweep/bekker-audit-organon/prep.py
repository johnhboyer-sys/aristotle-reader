"""Where every Bekker number of a translation stands now, and where John's rules R1-R7, run on the word links, would put it.
From docs/english-sweep/bekker-audit-wallace-gc-mete/prep.py. What differs: the Organon's links were made a Bekker column at a time (Opus and Codex, merged),
on cuts whose words are checked here against the saved hashes and then laid over the chapters' words; and John's taps are carried.

python3 -I prep.py --work APr --dist DIST --repo CHECKOUT --rules LEVEL_COLUMNS_DIR --cuts CUTS --taps taps.json --out OUT
  --cuts   what docs/mockups/2026-11-18-word-hover/organon/prep.py of commit 04c53856b3 makes from the live book files, with cut-index.json of that commit in it
  --taps   John's ruled lines, by the harness of docs/level-columns/apply/taps.py: [{label, n, book, js}], js counted in the book's words"""
import argparse, bisect, collections, glob, hashlib, json, os, re, subprocess, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from works import W as WORKS
ap = argparse.ArgumentParser()
for x in ('work', 'dist', 'repo', 'rules', 'cuts', 'taps', 'out'): ap.add_argument('--' + x, required=True)
a = ap.parse_args(); LC = a.rules; os.makedirs(a.out, exist_ok=True); w_ = WORKS[a.work]; SLOT = w_['slot']
PROD = f'{a.repo}/docs/mockups/2026-11-18-word-hover/production'
def part(src, s, e=None):
    i = src.index(s); return src[i:src.index(e, i) if e else len(src)]
rd = lambda p: open(p, encoding='utf-8').read(); lineof = lambda g: g.rsplit('.', 1)[0]
known = dict(reversed(l.split()) for l in rd(f'{PROD}/fable/src-2026-12-11.sha256').splitlines() if l.strip())
for b in range(1, w_['books'] + 1):
    h = hashlib.sha256(open(f'{a.dist}/{a.work}/book-{b:02d}.json', 'rb').read()).hexdigest(); assert h == known[f'{a.work}-{b:02d}.json'], ('hash differs', b)
ls, l2, co, r3, ru = (rd(f'{LC}/{p}') for p in ('audit/linestart/ls.py', 'audit/linestart2/ls2.py', 'audit/links-other/common_o.py', 'audit/rules3/rules3.py', 'apply/rules.py'))
exec(part(ls, 'ROUND=1', 'def book_data')); exec(part(ls, 'def content', 'def anchors_of')); _orig = place_line
exec(part(l2, 'CONJ=', '_orig=')); exec(part(l2, 'def phrase_bounds', 'def install')); _p2 = place_line2
WRE = re.compile(r"[A-Za-z’'-]+"); FN = re.compile(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]")
exec(part(co, 'def rebuild', 'def load_units'))
CTX = {}; WORK = lambda c: a.work
exec(part(r3, '_lt = {}', 'def run_rule')); exec(part(r3, 'def frac_rule', 'def main')); exec(part(ru, 'def ctx(c)', '# ---- cases for every tick'))
AS_CODED = END; EVERY = re.compile("[\\s)\\]\"'\u201d\u2019\u00bb\u203a>]*[.\u00b7\u0387;\u037e:]")     # `:` never occurs in these Greek texts
PUNCT = re.compile(r"[.;:,?!—–\n(\"“‘]"); STRONG = re.compile(r"[.;:?!—–\n]")
class O: pass
def cut(b, ch):
    f = f'{a.out}/_cut{b}-{ch}.json'
    subprocess.run([sys.executable, '-I', f'{PROD}/cut.py', f'{a.out}/_book-{b}.json', f, '--chapters', str(ch), '--slot', SLOT, '--translator', w_['who']], check=True, capture_output=True)
    c = json.load(open(f)); os.remove(f); return c
def fill(book, slot):
    """Give a number to every Greek line 1, 5, 10 ... that has none. A column's first line stands now where the column is cut."""
    segs = book['segments']; at, ch, got, miss = {}, None, set(), []
    starts = [(si, c['beforeLine'], c['wordIndex'], c['chapter']) for si, s in enumerate(segs) for c in s.get('chapterStarts') or []]
    def pieces(s): return [s[slot]] if isinstance(s.get(slot), dict) else s.get(slot) or []
    for si, s in enumerate(segs):
        for p in pieces(s):                          # a number at the very end of a column's text (358a35) would be dropped by rebuild
            for t in p.get('bekker', []): t['offset'] = min(t['offset'], len(p['text']) - 1)
        pg = s['id'].split(':')[1]; have = {t['n'] for p in pieces(s) for t in p.get('bekker', [])}
        for l in s['greek']:
            n = l['n']
            if l.get('sub') or n in have or not (n == 1 or n % 5 == 0): continue
            c = [x for x in starts if x[:3] <= (si, n, 0)][-1][3]; ps = [p for p in pieces(s) if slot == 'english' or p['chapter'] == c]
            if not ps: miss.append(f'{pg}{n}'); continue
            p = ps[0]; anchor = ANCH.get(f'{pg}{n}'); off = 0 if n == 1 else None
            if n != 1 and anchor:
                m = re.search(r'\s+'.join(re.escape(w) for w in anchor.split()), p['text']); off = m.start() if m else None
            if off is None: miss.append(f'{pg}{n}'); continue
            p['bekker'] = sorted(p.get('bekker', []) + [dict(n=n, offset=off, real=False)], key=lambda t: t['n']); got.add(f'{pg}{n}')
    return got, miss
ANCH = {m[1]: m[2] for m in re.finditer(r'- bekker: "([^"]+)"\n\s+at: "((?:[^"\\]|\\.)*)"', rd(f"{a.repo}/sources/{w_['dir']}/anchors.yaml"))}
rows, chapters, added = [], {}, []
def text_lines(book):
    T = {}
    for s in book['segments']:
        seen = collections.Counter()
        for l in s['greek']:
            k = f"{s['id'].split(':')[1]}{l['n']}{l.get('sub', '')}"; seen[k] += 1; T[k if seen[k] == 1 else f'{k}~{seen[k]}'] = [l['text']]      # APr 68a prints two lines 16
    return T
def mend(book, b):
    """The Oxford Greek moves APr 68a9-10 and 70a10; the English, and Bekker, have them in the order of their numbers. Read here in that order."""
    if (a.work, b) != ('APr', 2): return book
    for s in book['segments']:
        G = s['greek']; at = lambda n: next(i for i, l in enumerate(G) if l['n'] == n)
        if s['column'] == '68a': two = [G[at(9)], G[at(10)]]; G[:] = [l for l in G if l not in two]; i = at(8) + 1; G[i:i] = two
        if s['column'] == '70a':
            l = G.pop(at(10)); G.insert(at(9) + 1, l); c = s['chapterStarts'][0]; assert (c['chapter'], c['beforeLine'], c['wordIndex']) == ('27', 10, 8); c.update(beforeLine=3, wordIndex=0)
    return book
def twice(greek):
    seen = collections.Counter(); out = []
    for g, w in greek:
        l, i = g.rsplit('.', 1); seen[g] += 1; out.append([g if seen[g] == 1 else f'{l}~{seen[g]}.{i}', w])
    return out
INDEX = {c['id']: c for c in json.load(open(f'{a.cuts}/cut-index.json'))['chunks']}; respelled = []
def book_links(b):
    """The book's English words, column after column, and its units with words counted in them."""
    W, U = [], []
    for c in INDEX.values():
        if c['work'] != a.work or c['book'] != b: continue
        e = json.load(open(f"{a.cuts}/{c['id']}.json")); w = e['english'][w_['trans']]['words']; m = json.load(open(f"{PROD}/organon/merged/{c['id']}-{w_['trans']}.json"))
        if hashlib.sha256('\n'.join(w).encode()).hexdigest() != c['words_sha256'][w_['trans']]: assert len(w) == c['words'][w_['trans']], c['id']; respelled.append(c['id'])
        assert {g for u in m['units'] for g in u['g']} <= {g for g, _ in e['greek']}, c['id']
        U += [dict(g=u['g'], **{k: [len(W) + x for x in u[k]] for k in ('lit', 'loose', 'sup')}) for u in m['units']]; W += w
    return W, U
TAPS = {(x['book'], x['n']): x for x in json.load(open(a.taps)) if x['label'] == w_['label']}; tapped = set()
for b in range(1, w_['books'] + 1):
    book = mend(json.load(open(f'{a.dist}/{a.work}/book-{b:02d}.json')), b); json.dump(book, open(f'{a.out}/_book-{b}.json', 'w')); T = text_lines(book); got, miss = fill(book, SLOT); added += sorted(got); assert not miss, miss
    _lt.setdefault(a.work, {}).update({k: ' '.join(v) for k, v in T.items()})         # DA has two lines 430b20: both texts
    BW, BU = book_links(b); base = 0; names = [int(x) for x in dict.fromkeys(c['chapter'] for s in book['segments'] for c in s.get('chapterStarts') or [])]
    # where the site's numbers stand, in the book's words; a number belongs to the chapter of its Greek line (the later one, where a chapter opens inside a line, as on the site)
    site, home, k0 = {}, {}, 0
    for ch in names:
        r = rebuild(book, [ch], SLOT)
        for lab, off, real, pg, n in r['ticks']: site[f'{pg}{n}'] = k0 + min(bisect.bisect_left(r['wstart'], off), len(r['words']) - 1)
        for g in r['greek_ids']: home[lineof(g)] = ch
        k0 += len(r['words'])
    for ch in names:
        c = cut(b, ch); c['greek'] = twice(c['greek'])
        r = rebuild(book, c['chapters'], SLOT); W = r['words']; raw = r['english_raw']; assert W == [m.group() for m in WRE.finditer(raw)] and W == c['words'], (b, ch)
        assert BW[base:base + len(W)] == W, (b, ch, 'the columns and the chapters do not hold the same words'); mine = {g for g, _ in c['greek']}; n_ = len(W)
        units = [dict(g=[g for g in u['g'] if g in mine], **{k: [x - base for x in u[k] if 0 <= x - base < n_] for k in ('lit', 'loose', 'sup')}) for u in BU if any(g in mine for g in u['g'])]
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
        lines = list(toks); first = {}
        for g, _ in c['greek']: l, i = g.rsplit('.', 1); first.setdefault(l, int(i))
        done = set()
        for ln in lines:
            pg, n = re.match(r'(\d+[ab])(\d+)', ln).groups(); n = int(n)
            if f'{pg}{n}' not in site or f'{pg}{n}' in done or home[ln.split('~')[0]] != ch: continue
            done.add(f'{pg}{n}'); now = site[f'{pg}{n}'] - base; row = dict(bekker=ln, chapter=f'{b}.{ch}', now=now, stored=f'{pg}{n}' not in got, rules=None, by=None, rules1=None, by1=None, links=None)
            if ln in toks:
                i = lines.index(ln); prv = lines[i - 1] if i else None
                q0 = _orig(F, tokw, wline, toks, ln, prv); CTX[(id(W), ln)] = (F, tokw, wline, toks, prv); q1 = _p2(F, tokw, wline, toks, ln, prv)
                if q0 and q1:
                    case = dict(bekker=ln, label=a.work, win=win, old=q0['pos'], new=q1['pos'], cur=now, flag=q1.get('flag') or [], first=n == 1); row['links'] = q0['pos']
                    for END, x in ((EVERY, ''), (AS_CODED, '1')): _FR.clear(); row['rules' + x], row['by' + x] = place(case)
            x = TAPS.get((b, ln)); row['john'] = None
            if x: js = [q - base for q in x['js']]; assert all(0 <= q < len(W) for q in js), ln; tapped.add((b, ln)); row['john'] = js
            row['greek'] = ' / '.join(T.get(ln, [])) or None; row['text'] = {k: None if row[k] is None else ' '.join(W[max(0, row[k]):row[k] + 6]) for k in ('now', 'rules', 'rules1')}
            rows.append(row)
        order = [g for lt in toks.values() for g, _ in lt]; ix = {}; sent = {}
        for i, g in enumerate(order): ix.setdefault(g, i)
        for END in (EVERY, AS_CODED):
            ends = sentence_ends(a.work, toks)
            for l, lt in toks.items():
                i = ix[lt[0][0]]; s = i
                while s > 0 and order[s - 1] not in ends: s -= 1
                e = i
                while e < len(order) - 1 and order[e] not in ends: e += 1
                sent.setdefault(l, []).append([i - s, e - s + 1])
        chapters[f'{b}.{ch}'] = dict(links={w: sorted(v, key=lines.index) for w, v in sorted(wline.items()) if all(l in toks for l in v)}, words=W, raw=raw, wstart=r['wstart'], wend=r['wend'],
            greek=[[l, ' / '.join(T[l]), first[l], sent[l][0], sent[l][1]] for l in lines]); base += len(W)
    lost = set(site) - {re.match(r'\d+[ab]\d+', x['bekker']).group() for x in rows}; print('  numbers of the site with no Greek line:', lost) if lost else 0
    os.remove(f'{a.out}/_book-{b}.json'); assert base == len(BW), (b, base, len(BW))
json.dump(rows, open(f'{a.out}/ticks.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0); json.dump(chapters, open(f'{a.out}/chapters.json', 'w', encoding='utf-8'), ensure_ascii=False)
ns = [x['bekker'] for x in rows]; P = [x for x in rows if x['rules'] is not None]; d = [abs(x['rules'] - x['rules1']) for x in P]
print(a.work, len(rows), 'numbers,', len(set(ns)), 'different; added (none on the site):', len(added), added if len(added) < 9 else '', '; per book', dict(collections.Counter(x['chapter'].split('.')[0] for x in rows)))
print('  placed by the script', len(P), '; not:', [x['bekker'] for x in rows if x['rules'] is None]); print('  rules, every stop:', dict(collections.Counter(x['by'] for x in P)), '; full stop only:', dict(collections.Counter(x['by1'] for x in P)))
print('  the two counts part on', sum(v > 0 for v in d), 'numbers,', sum(v > 2 for v in d), 'by over two words, furthest', max(d)); e = [abs(x['rules'] - x['now']) for x in P]; print('  script against now: same', sum(v == 0 for v in e), 'within 2', sum(v <= 2 for v in e), 'over 5', sum(v > 5 for v in e))
back = [(p['bekker'], q['bekker']) for p, q in zip(P, P[1:]) if p['chapter'] == q['chapter'] and q['rules'] <= p['rules']]; print('  script runs back at', len(back), back[:12])
want = [l for k in chapters.values() for l, *_ in k['greek'] if re.fullmatch(r'\d+[ab](1|\d*[05])', l)]; assert set(want) <= set(ns), set(want) - set(ns)
assert set(TAPS) == tapped, set(TAPS) - tapped
print('  John ruled', len(tapped), '; respelled since the links were made:', respelled)
