"""Where every Bekker number of Ross's Metaphysics stands on the site and by John's rules R1-R7 run on the word links.
Adapted from docs/english-sweep/da-smith/bekker-audit/prep.py (claude/blissful-curie-p286lm): no print, one text, fourteen books,
words by tok.py. The rule code is not copied: it is read from docs/level-columns on claude/level-space, unpacked in --rules.
Writes ticks.json and chapters.json in --out. `rules` counts every Greek stop as a sentence end; `rules_dot` a full stop only.

python3 -I prep.py --dist DIST --repo CHECKOUT --rules LEVEL_COLUMNS_DIR --out OUT"""
import argparse, bisect, collections, concurrent.futures, glob, json, os, re, subprocess, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tok
ap = argparse.ArgumentParser()
for x in ('dist', 'repo', 'rules', 'out'): ap.add_argument('--' + x, required=True)
a = ap.parse_args(); LC = a.rules; os.makedirs(a.out, exist_ok=True)
PROD = f'{a.repo}/docs/mockups/2026-11-18-word-hover/production'
def part(src, s, e=None):
    i = src.index(s); return src[i:src.index(e, i) if e else len(src)]
rd = lambda p: open(p, encoding='utf-8').read()
lineof = lambda g: g.rsplit('.', 1)[0]
ls, l2, co, r3, ru = (rd(f'{LC}/{p}') for p in ('audit/linestart/ls.py', 'audit/linestart2/ls2.py', 'audit/links-other/common_o.py', 'audit/rules3/rules3.py', 'apply/rules.py'))
exec(part(ls, 'ROUND=1', 'def book_data')); exec(part(ls, 'def content', 'def anchors_of')); _orig = place_line
exec(part(l2, 'CONJ=', '_orig=')); exec(part(l2, 'def phrase_bounds', 'def install')); _p2 = place_line2
WRE = tok.RUN; FN = re.compile(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]")
exec(part(co, 'def rebuild', 'def load_units'))
CTX = {}; DIST = a.dist + '/'; WORK = lambda c: 'Meta'
exec(part(r3, '_lt = {}', 'def run_rule')); exec(part(r3, 'def frac_rule', 'def main')); exec(part(ru, 'def ctx(c)', '# ---- cases for every tick'))
DOT, STOPS = END, re.compile("\\s*[.\u00b7\u0387;\u037e:]")
# a closing quotation mark, bracket or dagger may stand between the word and its stop
DOT, STOPS = (re.compile(p.pattern.replace('\\s*', "[\\s\"')\\]>†*]*", 1)) for p in (DOT, STOPS))
PUNCT = re.compile(r"[.;:,?!—–\n(\"“‘]"); STRONG = re.compile(r"[.;:?!—–\n]")
class O: pass
def cut(b, ch):
    f = f'{a.out}/_cut-{b}-{ch}.json'
    subprocess.run([sys.executable, '-I', f'{PROD}/cut.py', f'{a.dist}/Meta/book-{b:02d}.json', f, '--chapters', str(ch), '--slot', 'english', '--translator', 'Ross'], check=True, capture_output=True)
    j = json.load(open(f)); os.remove(f); return j
# Greek lines whose English Ross has in the neighbouring chapter: Z 3/4 (the transposed lines 1029b3-12), Theta 6/7, Lambda 1/2
MOVE = {(7, 4): (['1029b%d' % n for n in range(3, 13)], (7, 3)), (9, 6): (['1048b36'], (9, 7)), (12, 1): (['1069b%d' % n for n in range(3, 8)], (12, 2))}
def greek_of(b, ch):
    away = MOVE.get((b, ch), ([], 0))[0]; own = [g for g in CUTS[b, ch]['greek'] if lineof(g[0]) not in away]
    for src, (ls_, to) in MOVE.items():
        if to == (b, ch):
            inn = [g for g in CUTS[src]['greek'] if lineof(g[0]) in ls_]; own = own + inn if src > to else inn + own
    return own
rows, chapters, extra = [], {}, []
UN = sorted({(int(m[1]), int(m[2])) for f in glob.glob(f'{PROD}/fable/out/Meta-*-english-*.json') if (m := re.search(r'Meta-(\d+)-(\d+)-english', f))})
with concurrent.futures.ThreadPoolExecutor(4) as ex: CUTS = dict(zip(UN, ex.map(lambda x: cut(*x), UN)))
CAD = re.compile(r'\d+[ab](1|\d*[05])')
for b in range(1, 15):
    book = json.load(open(f'{a.dist}/Meta/book-{b:02d}.json'))
    chs = sorted({int(re.search(r'Meta-\d+-(\d+)-english', f).group(1)) for f in glob.glob(f'{PROD}/fable/out/Meta-{b:02d}-*-english-*.json')})
    assert [str(x) for x in chs] == [c['chapter'] for s in book['segments'] for c in s.get('chapterStarts') or []], (b, chs)
    ticks_seen = {f"{s['column']}{k['n']}" for s in book['segments'] for k in (s.get('english') or {}).get('bekker', [])}
    MID = [dict(chapter_line=f"{s['column']}{c['beforeLine']}") for s in book['segments'] for c in s.get('chapterStarts') or [] if c['wordIndex']]
    for ch in chs:
        c = CUTS[b, ch]; units = []
        for k in range(1, len(c['parts']) + 1):
            fs = glob.glob(f'{PROD}/fable/out/Meta-{b:02d}-{ch:02d}-english-p{k}-*.json'); assert len(fs) == 1, (b, ch, k, fs)
            units += json.load(open(fs[0]))['units']
        assert not glob.glob(f"{PROD}/fable/out/Meta-{b:02d}-{ch:02d}-english-p{len(c['parts']) + 1}-*"), (b, ch)
        r = rebuild(book, c['chapters'], 'english'); assert r['words'] == c['words']
        raw = r['english_raw']; sp, dash = tok.split(raw); W = [raw[s:e] for s, e, _ in sp]; ws, we = [s for s, _, _ in sp], [e for _, e, _ in sp]
        M = collections.defaultdict(list)
        for i, (_, _, k) in enumerate(sp): M[k].append(i)
        def mv(xs, u):
            """a run the cutter took for one word: the half nearer the unit's other words"""
            every = sorted(set(u['lit']) | set(u['loose'])); out = set()
            for x in xs:
                h = M.get(x, [])
                if len(h) > 1:
                    o = [y for y in every if y != x and abs(y - x) <= 12]
                    if o and all(y < x for y in o): h = h[:1]
                    elif o and all(y > x for y in o): h = h[-1:]
                out |= set(h)
            return sorted(out)
        units = [dict(u, lit=mv(u['lit'], u), loose=mv(u['loose'], u), sup=mv(u['sup'], u)) for u in units]
        F = O(); F.W = W; F.B, F.S = [], []; prev = 0
        for i, (s_, e_) in enumerate(zip(ws, we)):
            g = raw[prev:s_]; F.B.append(bool(PUNCT.search(g)) or prev == 0 or i in dash); F.S.append(bool(STRONG.search(g)) or prev == 0 or i in dash); prev = e_
        F.span = [(0,)] * len(W); win = O(); win.W = W; tokw = {}; wline = collections.defaultdict(set)
        for u in units:
            x = sorted(set(u['lit']) | set(u['loose'])); n = len(u['g'])
            for w in set(x) | set(u['sup']):
                for g in u['g']: wline[w].add(lineof(g))
            for k, g in enumerate(u['g']):
                if not x: tokw[g] = []; continue
                s = k * len(x) // n; e = max((k + 1) * len(x) // n, s + 1); tokw[g] = x[s:e]
        toks = collections.OrderedDict()
        GR = greek_of(b, ch); LT = {l: x for y in CUTS if y[0] == b for l, x in CUTS[y]['lines'].items()}
        for g, w in GR: toks.setdefault(lineof(g), []).append((g, w))
        lines = list(toks); first = {}
        for g, _ in GR: l, i = g.rsplit('.', 1); first.setdefault(l, int(i))
        phrase = lambda i: None if i is None else ' '.join(raw[ws[i]:we[min(i + 7, len(W) - 1)]].split())
        T = [(f'{pg}{n}', min(bisect.bisect_left(ws, off), len(ws) - 1), real) for lab, off, real, pg, n in r['ticks']]
        # numbers of this chapter: those whose Greek line opens in it; a number that marks a chapter opening inside a line belongs to that chapter
        at = {ln: (i, real) for ln, i, real in T}; mine = []
        for ln in lines:
            if first[ln] and not (ln in at): continue
            if not CAD.fullmatch(ln) and ln in ticks_seen and ln not in at and any(ln == k['chapter_line'] for k in MID): continue
            if ln in ticks_seen or CAD.fullmatch(ln) and not first[ln]: mine.append(ln)
        for ln in at:
            if ln not in mine: extra.append((ln, f'{b}.{ch}', at[ln]))
        ctx_rows = []
        for ln in mine:
            row = dict(bekker=ln, chapter=f'{b}.{ch}', now=at[ln][0] if ln in at else None, real=at[ln][1] if ln in at else None, on_site=ln in ticks_seen, midline=first[ln], rules=None, by=None, rules_dot=None, by_dot=None, links=None)
            i = lines.index(ln); prv = lines[i - 1] if i else None
            q0 = _orig(F, tokw, wline, toks, ln, prv); CTX[(id(W), ln)] = (F, tokw, wline, toks, prv); q1 = _p2(F, tokw, wline, toks, ln, prv)
            if q0 and q1:
                row['links'] = q0['pos']
                for END, k in ((DOT, '_dot'), (STOPS, '')):
                    _FR.clear(); row['rules' + k], row['by' + k] = place(dict(bekker=ln, label='Meta/Ross', win=win, old=q0['pos'], new=q1['pos'], cur=row['now'], flag=q1.get('flag') or [], first=bool(re.fullmatch(r'\d+[ab]1', ln))))
            row['greek'] = LT[ln]; row['text'] = {k: phrase(row[k]) for k in ('now', 'rules', 'rules_dot')}; rows.append(row)
        order = [g for lt in toks.values() for g, _ in lt]; ix = {g: i for i, g in enumerate(order)}; sent = {}
        for END, k in ((STOPS, 0), (DOT, 1)):
            ends = sentence_ends('Meta', toks)
            for l, lt in toks.items():
                i = s = ix[lt[0][0]]
                while s > 0 and order[s - 1] not in ends: s -= 1
                e = i
                while e < len(order) - 1 and order[e] not in ends: e += 1
                sent.setdefault(l, []).append([i - s, e - s + 1])
        chapters[f'{b}.{ch}'] = dict(links={w: sorted(v, key=lines.index) for w, v in sorted(wline.items())}, words=W, raw=raw, wstart=ws, wend=we, dash=sorted(dash), tokw=tokw,
            tokens={l: [w for _, w in lt] for l, lt in toks.items()}, greek=[[l, LT[l], first[l], sent[l][0], sent[l][1]] for l in lines])
json.dump(rows, open(f'{a.out}/ticks.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(chapters, open(f'{a.out}/chapters.json', 'w', encoding='utf-8'), ensure_ascii=False)
ns = [x['bekker'] for x in rows]; assert len(ns) == len(set(ns)), [n for n, k in collections.Counter(ns).items() if k > 1]
print(len(rows), 'numbers;', sum(x['on_site'] for x in rows), 'on the site;', 'not placed by the script:', [x['bekker'] for x in rows if x['rules'] is None])
print('now in another chapter than their Greek:', extra); print(collections.Counter(x['by'] for x in rows), collections.Counter(x['by_dot'] for x in rows))
d = [abs(x['rules'] - x['rules_dot']) for x in rows if x['rules'] is not None]; print('two counts differ', sum(v > 0 for v in d), 'over 2', sum(v > 2 for v in d), 'max', max(d))
d = [abs(x['rules'] - x['now']) for x in rows if None not in (x['rules'], x['now'])]; print('script from site: same', sum(v == 0 for v in d), '1-2', sum(1 <= v <= 2 for v in d), '3-5', sum(3 <= v <= 5 for v in d), '6-11', sum(6 <= v <= 11 for v in d), 'over 11', sum(v > 11 for v in d), 'max', max(d))
