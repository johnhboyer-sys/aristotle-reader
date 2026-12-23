"""Every Bekker number of the Rhetoric in one translation, by the live site and by the script (R1-R7), in the words of that translation.
Adapted from docs/english-sweep/da-smith/bekker-audit/prep.py on claude/blissful-curie-p286lm; no printed scan here.

python3 -I prep.py --slot ross|english --dist DIR --repo CHECKOUT --rules LEVEL_COLUMNS_DIR --out OUT
  --dist   holds Rhet/book-0N.json as served live (sha256 as in fable/src-2026-12-11.sha256)
Writes OUT/ticks.json (one row a number) and OUT/chapters.json.

Two things differ from the De anima:
- A Greek sentence ends at . and at U+0387 and U+037E. The script is run both ways: `rules` counts every stop, `rules_full` full stops only.
- The site cuts the Greek of books II and III a page late (1378a16 and 1404a6; the editions have 1377b16 and 1403b6). Here the Greek goes with its
  own chapter: 1377b16-1378a15 to II.1, 1403b6-1404a5 to III.1. No word links were made for those lines, so the script has no place for them. For
  Freese the site also lacks the English of 1377b16-32 and 1403b6-36; it is taken from the Perseus source (chapters.json `added`: words not on the site)."""
import argparse, bisect, collections, glob, html, json, os, re, subprocess, sys, unicodedata
ap = argparse.ArgumentParser()
for x in ('slot', 'dist', 'repo', 'rules', 'out'): ap.add_argument('--' + x, required=True)
a = ap.parse_args(); LC = a.rules; os.makedirs(a.out, exist_ok=True); SL = a.slot
PROD = f'{a.repo}/docs/mockups/2026-11-18-word-hover/production'
def part(src, s, e=None):
    i = src.index(s); return src[i:src.index(e, i) if e else len(src)]
rd = lambda p: open(p, encoding='utf-8').read()
lineof = lambda g: g.rsplit('.', 1)[0]
ls, l2, co, r3, ru = (rd(f'{LC}/{p}') for p in ('audit/linestart/ls.py', 'audit/linestart2/ls2.py', 'audit/links-other/common_o.py', 'audit/rules3/rules3.py', 'apply/rules.py'))
exec(part(ls, 'ROUND=1', 'def book_data')); exec(part(ls, 'def content', 'def anchors_of')); _orig = place_line
exec(part(l2, 'CONJ=', '_orig=')); exec(part(l2, 'def phrase_bounds', 'def install')); _p2 = place_line2
exec(part(co, 'WRE = ', '# key ->')); exec(part(co, 'def rebuild', 'def load_units'))
CTX = {}; DIST = a.dist + '/'; WORK = lambda c: 'Rhet'
exec(part(r3, '_lt = {}', 'def run_rule')); exec(part(r3, 'def frac_rule', 'def main')); exec(part(ru, 'def ctx(c)', '# ---- cases for every tick'))
END_FULL, END_ALL = END, re.compile('[\\s)\\]"\'\u201d\u2019\u00bb\u203a>]*[.\u00b7\u0387;\u037e:]')      # a stop after a closing bracket or quotation mark counts too
PUNCT = re.compile(r"[.;:,?!—–\n(\"“‘]"); STRONG = re.compile(r"[.;:?!—–\n]"); CAD = re.compile(r'\d+[ab](1|\d*[05])')
class O: pass
BOOK = {b: json.load(open(f'{a.dist}/Rhet/book-{b:02d}.json')) for b in (1, 2, 3)}
col = lambda s: s['id'].split(':')[1]
_lt['Rhet'] = {f"{col(s)}{l['n']}{l.get('sub', '')}": l['text'] for b in BOOK for s in BOOK[b]['segments'] for l in s['greek']}
def cut(b, ch):
    f = f'{a.out}/_cut.json'
    subprocess.run([sys.executable, '-I', f'{PROD}/cut.py', f'{a.dist}/Rhet/book-{b:02d}.json', f, '--chapters', str(ch), '--slot', SL, '--translator', 'x'], check=True, capture_output=True)
    return json.load(open(f))
def source(p, q):
    """Freese's English between two milestones of the Perseus file, notes and tags off: the text the site drops."""
    t = rd(f'{a.repo}/sources/tlg0086.tlg038.perseus-eng2.xml'); i = t.index('subtype="book"', t.index(p[0])); i = t.index(p[1], i); t = t[i + len(p[1]):t.index(q, i)]
    t = re.sub(r'<note.*?</note>', '', t, flags=re.S); t = re.sub(r'</?q[^>]*>', '"', t); return ' '.join(html.unescape(re.sub(r'<[^>]+>', '', t)).split()).rsplit('<', 1)[0].strip()
D = {}
for b in BOOK:
    for ch in sorted({int(re.search(r'Rhet-\d+-(\d+)-', f).group(1)) for f in glob.glob(f'{PROD}/fable/out/Rhet-{b:02d}-*-{SL}-*.json')}):
        c = cut(b, ch); r = rebuild(BOOK[b], c['chapters'], SL); assert r['words'] == c['words'], (b, ch)
        units = []
        for k in range(1, len(c['parts']) + 1):
            fs = glob.glob(f'{PROD}/fable/out/Rhet-{b:02d}-{ch:02d}-{SL}-p{k}-*.json'); assert len(fs) == 1, (b, ch, k, fs)
            units += json.load(open(fs[0]))['units']
        assert {g for u in units for g in u['g']} == {g for g, _ in c['greek']}, (b, ch, 'links and Greek disagree')
        assert all(0 <= w < len(c['words']) for u in units for x in ('lit', 'loose', 'sup') for w in u[x]), (b, ch, 'a link past the English')
        D[b, ch] = dict(greek=c['greek'], units=units, raw=r['english_raw'], ticks=[(f'{pg}{n}', off, bool(real)) for lab, off, real, pg, n in r['ticks']], added=0)
# ---- the two book openings the site cuts late
for old, new, at in (((1, 15), (2, 1), '1377b16'), ((2, 26), (3, 1), '1403b6')):
    g = D[old]['greek']; i = next(i for i, (t, _) in enumerate(g) if lineof(t) == at); mv, D[old]['greek'] = g[i:], g[:i]; ids = {t for t, _ in mv}
    D[old]['units'] = [dict(u, g=[t for t in u['g'] if t not in ids]) for u in D[old]['units']]; D[old]['units'] = [u for u in D[old]['units'] if u['g']]
    D[new]['greek'] = mv + D[new]['greek']
    if SL == 'english':
        s0 = BOOK[new[0]]['segments'][0]; txt = FN.sub('', s0['english']['text']); lo = next(c for c in s0['chapterStarts'] if c['chapter'] == '1')['engOffset']; head = FN.sub('', s0['english']['text'][:lo]).strip()
        add = source(('n="1377b"', 'n="16"/>'), '<milestone unit="page" resp="Bekker" n="1378a"') if new[0] == 2 else source(('n="1403b"', 'n="6"/>'), '<milestone unit="page" resp="Bekker" n="1404a"')
        d = D[new]; raw = d['raw']; pre = add + ' ' + head + ' '; k = len(WRE.findall(pre)); assert WRE.findall(pre + raw) == WRE.findall(pre) + WRE.findall(raw)
        d['raw'] = pre + raw; d['ticks'] = [(n, o + len(pre), z) for n, o, z in d['ticks']]; d['units'] = [dict(u, **{x: [w + k for w in u[x]] for x in ('lit', 'loose', 'sup')}) for u in d['units']]; d['added'] = len(WRE.findall(add))
        print('added', new, d['added'], 'words from the source,', k - d['added'], 'from the site;', add[:60], '...', add[-50:], '|', head[:40], '|', raw[:40])
if SL == 'english':      # Freese divides two chapters elsewhere than the Greek: his I.8 opens with 1365b19-20, his II.4 closes with 1382a20. The Greek goes with its English
    g = D[1, 7]['greek']; i = next(i for i, (t, w) in enumerate(g) if lineof(t) == '1365b19' and w == 'ἐκ'); D[1, 8]['greek'], D[1, 7]['greek'] = g[i:] + D[1, 8]['greek'], g[:i]
    g = D[2, 5]['greek']; i = sum(lineof(t) == '1382a20' for t, _ in g); D[2, 4]['greek'], D[2, 5]['greek'] = D[2, 4]['greek'] + g[:i], g[i:]
    for k in ((1, 7), (1, 8), (2, 4), (2, 5)):
        mine = {t for t, _ in D[k]['greek']}; D[k]['units'] = [u for u in D[k]['units'] if set(u['g']) <= mine]
rows, chapters = [], {}; seen_live = {}
# a live number on the last character of its piece of text has no word after it there, and cut.py leaves it out: it stands before the next piece
ends = collections.defaultdict(int)
for b in BOOK:
    for s in BOOK[b]['segments']:
        v = s.get(SL) or []
        if SL == 'ross':
            for c in v:
                k = b, int(c['chapter']); ends[k] += len(WRE.findall(FN.sub('', c['text'])))
                for t in c.get('bekker', []):
                    if t['offset'] >= len(c['text']): seen_live[f"{col(s)}{t['n']}"] = (f'{k[0]}.{k[1]}', ends[k], bool(t['real']))
        elif v:
            cs = [c for c in s.get('chapterStarts') or []]; last = [k for k in D if k[0] == b and any(lineof(g).startswith(col(s)) for g, _ in D[k]['greek'])]
            for t in v.get('bekker', []):
                if t['offset'] >= len(v['text']): k = last[-1]; pre = D[k]['raw'].find(' '.join(FN.sub('', v['text']).split())[-60:]); assert pre >= 0, (k, t); seen_live[f"{col(s)}{t['n']}"] = (f'{k[0]}.{k[1]}', len(WRE.findall(D[k]['raw'][:pre + 60])), bool(t['real']))
for (b, ch), d in D.items():
    ms = list(WRE.finditer(d['raw'])); ws = [m.start() for m in ms]
    for n, off, real in d['ticks']: assert n not in seen_live or n in ('1378a1', '1404a1'), n; seen_live[n] = (f'{b}.{ch}', min(bisect.bisect_left(ws, off), len(ws) - 1), real)
for (b, ch), d in D.items():
    raw = d['raw']; ms = list(WRE.finditer(raw)); W = [m.group() for m in ms]; wstart = [m.start() for m in ms]; wend = [m.end() for m in ms]
    F = O(); F.W = W; F.B, F.S = [], []; prev = 0
    for s_, e_ in zip(wstart, wend):
        g = raw[prev:s_]; F.B.append(bool(PUNCT.search(g)) or prev == 0); F.S.append(bool(STRONG.search(g)) or prev == 0); prev = e_
    F.span = [(0,)] * len(W); win = O(); win.W = W; tokw = {}; wline = collections.defaultdict(set)
    for u in d['units']:
        ws = sorted(set(u['lit']) | set(u['loose'])); n = len(u['g'])
        for w in set(ws) | set(u['sup']):
            for g in u['g']: wline[w].add(lineof(g))
        for k, g in enumerate(u['g']):
            if not ws: tokw[g] = []; continue
            s = k * len(ws) // n; e = max((k + 1) * len(ws) // n, s + 1); tokw[g] = ws[s:e]
    toks = collections.OrderedDict()
    for g, w in d['greek']: toks.setdefault(lineof(g), []).append((g, w))
    lines = list(toks); first = {}
    for g, _ in d['greek']: l, i = g.rsplit('.', 1); first.setdefault(l, int(i))
    phrase = lambda i: None if i is None else ' '.join(raw[wstart[min(max(0, i), len(W) - 1)]:wend[min(i + 8, len(W) - 1)]].split())
    def both(f):
        global END
        out = []
        for END in (END_ALL, END_FULL): _FR.clear(); out.append(f())
        return out
    for i, ln in enumerate(lines):
        if not CAD.fullmatch(ln) or first[ln] != 0: continue
        lv = seen_live.get(ln); row = dict(bekker=ln, chapter=f'{b}.{ch}', live=lv[1] if lv and lv[0] == f'{b}.{ch}' else None, live_chapter=lv and lv[0], live_real=lv and lv[2], rules=None, by=None, rules_full=None, by_full=None, links=None)
        prv = lines[i - 1] if i else None; n1 = bool(re.search(r'[ab]1$', ln))
        CTX[(id(W), ln)] = (F, tokw, wline, toks, prv); q0 = _orig(F, tokw, wline, toks, ln, prv); q1 = _p2(F, tokw, wline, toks, ln, prv)
        if q0 and q1:
            c = dict(bekker=ln, label='Rhet', win=win, old=q0['pos'], new=q1['pos'], cur=lv and lv[1], flag=q1.get('flag') or [], first=n1)
            (row['rules'], row['by']), (row['rules_full'], row['by_full']) = both(lambda: place(c)); row['links'] = q0['pos']
        row['greek'] = _lt['Rhet'][ln]; row['text'] = {k: phrase(row[k]) for k in ('live', 'rules', 'rules_full')}; rows.append(row)
    def sents():
        ends = sentence_ends('Rhet', toks); order = [g for lt in toks.values() for g, _ in lt]; ix = {g: i for i, g in enumerate(order)}; sent = {}
        for l, lt in toks.items():
            i = ix[lt[0][0]]; s = i
            while s > 0 and order[s - 1] not in ends: s -= 1
            e = i
            while e < len(order) - 1 and order[e] not in ends: e += 1
            sent[l] = [i - s, e - s + 1]
        return sent
    s1, s2 = both(sents)
    chapters[f'{b}.{ch}'] = dict(links={w: sorted(v, key=lines.index) for w, v in sorted(wline.items()) if all(l in toks for l in v)}, words=W, raw=raw, wstart=wstart, wend=wend, added=d['added'], greek=[[l, _lt['Rhet'][l], first[l], s1[l], s2[l]] for l in lines])
os.remove(f'{a.out}/_cut.json')
json.dump(rows, open(f'{a.out}/ticks.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(chapters, open(f'{a.out}/chapters.json', 'w', encoding='utf-8'), ensure_ascii=False)
ns = [r['bekker'] for r in rows]; G = [l for l in _lt['Rhet'] if CAD.fullmatch(l)]
print(SL, len(ns), 'numbers', len(set(ns)), 'different; Greek lines 1, 5, 10 ... without a row', [g for g in G if g not in ns], '; live numbers with no Greek line', [n for n in seen_live if n not in _lt['Rhet']], '; not on the live site', [n for n in ns if n not in seen_live])
print('live in another chapter:', [(r['bekker'], r['live_chapter'], '->', r['chapter']) for r in rows if r['live_chapter'] and r['live_chapter'] != r['chapter']])
print('no script place:', [r['bekker'] for r in rows if r['rules'] is None])
for k in ('by', 'by_full'): print(k, dict(collections.Counter(r[k] for r in rows)))
v = [abs(r['rules'] - r['rules_full']) for r in rows if r['rules'] is not None]; print('stops: moved', sum(x > 0 for x in v), 'over 2', sum(x > 2 for x in v), 'most', max(v))
v = [abs(r['rules'] - r['live']) for r in rows if r['rules'] is not None and r['live'] is not None]; print('script against live: within 2', sum(x <= 2 for x in v), 'over 5', sum(x > 5 for x in v), 'over 11', sum(x > 11 for x in v), 'of', len(v))
