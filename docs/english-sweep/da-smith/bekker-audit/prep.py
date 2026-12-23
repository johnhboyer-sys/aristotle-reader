"""Where every Bekker number of Smith's De anima stands, by each source, counted in the words of the corrected text.

Writes ticks.json: one row a number, with its word (place in the chapter) in the live text, in the corrected text, by
John's rules R1-R7 run on the hover links, and the words of the printed line that carries the number.
The rule code is not copied: it is read from docs/level-columns on claude/level-space, unpacked in --rules.

python3 -I prep.py --old DIST --new DIST --repo MAIN_CHECKOUT --rules LEVEL_COLUMNS_DIR --print SM_DIR --out OUT
  --old/--new  a build's folder holding DA/ (before and after the corrections)
  --print      pairs.json, bek.json: the scan's lines tied to the old text, from the reading of the print"""
import argparse, bisect, collections, difflib, glob, json, os, re, subprocess, sys, unicodedata
ap = argparse.ArgumentParser()
for x in ('old', 'new', 'repo', 'rules', 'print', 'out'): ap.add_argument('--' + x, required=True)
ap.add_argument('--stops', action='store_true', help='count the raised stop and the Greek question mark as sentence ends: the rule code means to, but looks for other characters (U+00B7, U+003B) than the corpus has (U+0387, U+037E), so as it runs only a full stop ends a sentence')
a = ap.parse_args(); LC = a.rules; os.makedirs(a.out, exist_ok=True)
PROD = f'{a.repo}/docs/mockups/2026-11-18-word-hover/production'
def part(src, s, e=None):
    i = src.index(s); return src[i:src.index(e, i) if e else len(src)]
rd = lambda p: open(p, encoding='utf-8').read()
lineof = lambda g: g.rsplit('.', 1)[0]
ls, l2, co, r3, ru = (rd(f'{LC}/{p}') for p in ('audit/linestart/ls.py', 'audit/linestart2/ls2.py', 'audit/links-other/common_o.py', 'audit/rules3/rules3.py', 'apply/rules.py'))
exec(part(ls, 'ROUND=1', 'def book_data')); exec(part(ls, 'def content', 'def anchors_of')); _orig = place_line
exec(part(l2, 'CONJ=', '_orig=')); exec(part(l2, 'def phrase_bounds', 'def install')); _p2 = place_line2
WRE = re.compile(r"[A-Za-z’'-]+"); FN = re.compile(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]")
exec(part(co, 'def rebuild', 'def load_units'))
CTX = {}; DIST = a.new + '/'; WORK = lambda c: 'DA'
r3 = r3 if not a.stops else r3.replace(next(l for l in r3.splitlines() if l.startswith('END')), 'END = re.compile(r"\\s*[.\u00b7\u0387;\u037e:]")')
exec(part(r3, '_lt = {}', 'def run_rule')); exec(part(r3, 'def frac_rule', 'def main')); exec(part(ru, 'def ctx(c)', '# ---- cases for every tick'))
PUNCT = re.compile(r"[.;:,?!—–\n(\"“‘]"); STRONG = re.compile(r"[.;:?!—–\n]")
class O: pass
def cut(dist, b, ch):
    f = f'{a.out}/_cut.json'
    subprocess.run([sys.executable, '-I', f'{PROD}/cut.py', f'{dist}/DA/book-{b:02d}.json', f, '--chapters', str(ch), '--slot', 'english', '--translator', 'Smith'], check=True, capture_output=True)
    return json.load(open(f))
low = lambda ws: [w.lower().replace('’', "'") for w in ws]
def shift(o, n):
    """old word -> the first new word in its stead (a hyphened pair that is now two words, a word respelled)"""
    m = {}
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, low(o), low(n), autojunk=False).get_opcodes():
        for i in range(i1, i2): m[i] = [j1 + i - i1] if tag == 'equal' else (list(range(j1, j2)) if i2 - i1 == 1 else [min(j1 + (i - i1) * max(j2 - j1, 1) // (i2 - i1), max(j2 - 1, 0))])
    return m
PAIRS = json.load(open(f'{a.print}/pairs.json')); pi = {}
for i, p in enumerate(PAIRS): pi.setdefault((p['page'], p['line']), i)
printed = {k: pi[(pg, l)] for k, pg, l in json.load(open(f'{a.print}/bek.json')) if (pg, l) in pi}
site = {b['book']: b['text'] for b in json.load(open(f'{a.print}/site.json'))}
rows, chapters = [], {}
for b in (1, 2, 3):
    olds, news = (json.load(open(f'{d}/DA/book-{b:02d}.json')) for d in (a.old, a.new))
    chs = sorted({int(re.search(r'DA-\d+-(\d+)-english', f).group(1)) for f in glob.glob(f'{PROD}/fable/out/DA-{b:02d}-*-english-*.json')})
    words_before = 0; siteW = [m for m in WRE.finditer(site[b])]
    for ch in chs:
        c0, c = cut(a.old, b, ch), cut(a.new, b, ch); M = shift(c0['words'], c['words'])
        units = []
        for k in range(1, len(c0['parts']) + 1):
            fs = glob.glob(f'{PROD}/fable/out/DA-{b:02d}-{ch:02d}-english-p{k}-*.json'); assert len(fs) == 1, (b, ch, k, fs)
            units += json.load(open(fs[0]))['units']
        mv = lambda ws: sorted({y for w in ws for y in M[w]})
        units = [dict(u, lit=mv(u['lit']), loose=mv(u['loose']), sup=mv(u['sup'])) for u in units]
        r0, r = rebuild(olds, c0['chapters'], 'english'), rebuild(news, c['chapters'], 'english'); W = r['words']; raw = r['english_raw']; assert W == c['words'] and r0['words'] == c0['words']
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
        at = lambda r, off: min(bisect.bisect_left(r['wstart'], off), len(r['wstart']) - 1)
        live = {f'{pg}{n}': at(r0, off) for lab, off, real, pg, n in r0['ticks']}
        # the printed line: its words in the site's old book text, then in this chapter's old words, then in the new
        k0 = len(c0['words']); assert low(m.group() for m in siteW[words_before:words_before + k0]) == low(c0['words']), (b, ch)
        def line_words(ln):
            if ln not in printed: return None
            p = PAIRS[printed[ln]]
            if p['book'] != b: return None
            ix = [i - words_before for i, m in enumerate(siteW) if p['s'] <= m.start() < p['e'] and 0 <= i - words_before < k0]
            return [M[ix[0]][0], M[ix[-1]][-1]] if ix else None
        phrase = lambda i: None if i is None else ' '.join(raw[r['wstart'][max(0, i)]:r['wend'][min(i + 8, len(W) - 1)]].split())
        for lab, off, real, pg, n in r['ticks']:
            ln = f'{pg}{n}'; row = dict(bekker=ln, chapter=f'{b}.{ch}', now=at(r, off), live=M[live[ln]][0] if ln in live else None, printed_line=line_words(ln), rules=None, by=None, links=None)
            if ln in toks and first.get(ln) == 0:
                i = lines.index(ln); prv = lines[i - 1] if i else None
                q0 = _orig(F, tokw, wline, toks, ln, prv); CTX[(id(W), ln)] = (F, tokw, wline, toks, prv); q1 = _p2(F, tokw, wline, toks, ln, prv)
                if q0 and q1:
                    row['rules'], row['by'] = place(dict(bekker=ln, label='DA/Smith', win=win, old=q0['pos'], new=q1['pos'], cur=row['now'], flag=q1.get('flag') or [], first=n == 1)); row['links'] = q0['pos']
            # each Greek word of the line with its English, and every linked word's lines nearby, for order.py
            row['line_links'] = [[g, w, tokw.get(g, [])] for g, w in toks.get(ln, [])]
            row['prev_links'] = [[g, w, tokw.get(g, [])] for g, w in toks.get(lines[lines.index(ln) - 1], [])] if ln in toks and lines.index(ln) else []
            row['greek'] = r['lines'].get(ln); row['text'] = {k: phrase(row[k]) for k in ('now', 'live', 'rules', 'links')}
            rows.append(row)
        # sentence ends in the Greek, and how far each line's break falls in its sentence, for R3-R5
        ends = sentence_ends('DA', toks); order = [g for lt in toks.values() for g, _ in lt]; ix = {g: i for i, g in enumerate(order)}; sent = {}
        for l, lt in toks.items():
            i = ix[lt[0][0]]; s = i
            while s > 0 and order[s - 1] not in ends: s -= 1
            e = i
            while e < len(order) - 1 and order[e] not in ends: e += 1
            sent[l] = [i - s, e - s + 1]
        chapters[f'{b}.{ch}'] = dict(links={w: sorted(v, key=lines.index) for w, v in sorted(wline.items()) if all(l in toks for l in v)}, words=W, raw=raw, wstart=r['wstart'], wend=r['wend'], greek=[[l, r['lines'][l], first[l], sent[l]] for l in lines])
        words_before += k0
    assert words_before == len(siteW), (b, words_before, len(siteW))
os.remove(f'{a.out}/_cut.json')
json.dump(rows, open(f'{a.out}/ticks.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(chapters, open(f'{a.out}/chapters.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(len(rows), 'numbers', len({x['bekker'] for x in rows}), 'different;', sum(x['rules'] is not None for x in rows), 'placed by the rules;', sum(x['printed_line'] is not None for x in rows), 'with a printed line;', collections.Counter(x['by'] for x in rows))
