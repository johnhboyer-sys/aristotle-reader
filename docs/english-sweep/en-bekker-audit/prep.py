"""Every Bekker number of the Ethics in one translation: its word on the live site, and the script's word by R1-R7 (rule code
read from docs/level-columns on claude/level-space, not copied), counted both ways of ending a Greek sentence.

python3 -I prep.py --dist DIST --prod PRODUCTION --rules LEVEL_COLUMNS_DIR --slot third|ross|peters|english --out OUT
Writes OUT/ticks.json, OUT/chapters.json, OUT/taps.json (John's taps in the same word count; keep it from the readers)."""
import argparse, bisect, collections, glob, json, os, re, subprocess, sys, unicodedata
ap = argparse.ArgumentParser()
for x in ('dist', 'prod', 'rules', 'slot', 'out'): ap.add_argument('--' + x, required=True)
a = ap.parse_args(); LC, PROD, OST = a.rules, a.prod, a.slot == 'third'; TR = {'third': 'ostwald', 'english': 'rackham'}.get(a.slot, a.slot); RAC = a.slot == "english"; os.makedirs(a.out, exist_ok=True); WH = os.path.dirname(PROD.rstrip('/'))
def part(src, s, e=None):
    i = src.index(s); return src[i:src.index(e, i) if e else len(src)]
rd = lambda p: open(p, encoding='utf-8').read(); L = lambda p: json.load(open(p, encoding='utf-8')); lineof = lambda g: g.rsplit('.', 1)[0]
ls, l2, co, r3, ru = (rd(f'{LC}/{p}') for p in ('audit/linestart/ls.py', 'audit/linestart2/ls2.py', 'audit/links-other/common_o.py', 'audit/rules3/rules3.py', 'apply/rules.py'))
exec(part(ls, 'ROUND=1', 'def book_data')); exec(part(ls, 'def content', 'def anchors_of')); _orig = place_line
exec(part(l2, 'CONJ=', '_orig=')); exec(part(l2, 'def phrase_bounds', 'def install')); _p2 = place_line2
WRE = re.compile(r"[A-Za-z’'-]+"); FN = re.compile(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]")
exec(part(co, 'def rebuild', 'def load_units'))
CTX = {}; DIST = a.dist + '/'; WORK = lambda c: 'EN'
exec(part(r3, '_lt = {}', 'def run_rule')); exec(part(r3, 'def frac_rule', 'def main')); exec(part(ru, 'def ctx(c)', '# ---- cases for every tick'))
END0, END1 = END, re.compile("[\\s)\\]\"'\u201d\u2019\u00bb\u203a>]*[.\u00b7\u0387;\u037e:]")      # as the code runs (full stop only, for this corpus); every stop
PUNCT = re.compile(r"[.;:,?!—–\n(\"“‘]"); STRONG = re.compile(r"[.;:?!—–\n]")
class O: pass
cases, rows, chapters, STRAY = {}, [], {}, {}; dots = collections.Counter()
SHIFT = {}
if RAC:      # books V and VIII begin at line 3 of their column, and the site spaces their chapter 1 some 26 words into his first sentence: the text starts at his first word
    import shutil
    shutil.copytree(f'{a.dist}/EN', f'{a.out}/dist/EN', dirs_exist_ok=True); DIST = f'{a.out}/dist/'
    for b in range(1, 11):
        f = f'{DIST}EN/book-{b:02d}.json'; J_ = L(f); s0 = J_['segments'][0]; c0 = s0['chapterStarts'][0]; assert c0['chapter'] == '1'
        if c0['engOffset']: SHIFT[b] = len(WRE.findall(s0['english']['text'][:c0['engOffset']])); c0['engOffset'] = 0; json.dump(J_, open(f, 'w', encoding='utf-8'), ensure_ascii=False)
    print('chapter 1 moved to the first word, words put back:', SHIFT)
def stems():
    for b in range(1, 11):
        if RAC:
            cs = sorted({int(os.path.basename(f).split('-')[2]) for f in glob.glob(f'{PROD}/fable/out/EN-{b:02d}-*-english-p1-opus.json')}); assert cs == list(range(1, len(cs) + 1))
            for c in [[1, 2]] * (b == 6) + [[c] for c in cs if b != 6 or c > 2]: yield b, [str(x) for x in c]      # VI.1-2 together, as for the others
            continue
        fs = glob.glob(f'{PROD}/out/en-{b}-*-p1-claude-opus-5-5.json' if OST else f'{PROD}/ethics/out/EN{b}-*-{TR}-p1-opus.json')
        cs = [re.search(r'en-\d+-([\d-]+)-p1' if OST else rf'EN\d+-([\d-]+)-{TR}', f).group(1).split('-') for f in fs]
        if OST and b == 1: cs += [['3'], ['4'], ['5']]
        for c in sorted([str(int(x)) for x in c] for c in cs) and sorted(([str(int(x)) for x in c] for c in cs), key=lambda c: int(c[0])): yield b, c
def units_of(b, chs, n):
    if RAC:
        out, base = [], 0
        for c in chs:
            f = f'{a.out}/_one.json'; subprocess.run([sys.executable, '-I', f'{PROD}/cut.py', f'{DIST}EN/book-{b:02d}.json', f, '--chapters', c, '--slot', 'english', '--translator', 'x'], check=True, capture_output=True); one = L(f); os.remove(f)
            base += SHIFT.get(b, 0) if c == '1' else 0; back = SHIFT.get(b, 0) if c == '1' else 0
            for k in range(1, len(one['parts']) + 1):
                for u in L(f'{PROD}/fable/out/EN-{b:02d}-{int(c):02d}-english-p{k}-opus.json')['units']: out.append(dict(u, **{x: [w + base for w in u[x]] for x in ('lit', 'loose', 'sup')}))
            base += len(one['words']) - back
        return out
    if OST and b == 1 and chs[0] in '345':                      # I.3-5 were linked before the production run; ids carry the column's letter only
        pg = {'3': ('1095a', '1094b'), '4': ('1095a', '1095b'), '5': ('1096a', '1095b')}[chs[0]]; f = f'{WH}/test-i{chs[0]}/out6-i{chs[0]}-claude-opus-5-5.json'
        return [dict(u, g=[pg[g[0] == 'b'] + g[1:] for g in u['g']]) for u in L(f)['units']]
    out = []
    for k in range(1, n + 1):
        out += L(f"{PROD}/out/en-{b}-{'-'.join(chs)}-p{k}-claude-opus-5-5.json" if OST else f"{PROD}/ethics/out/EN{b}-{'-'.join('%02d' % int(c) for c in chs)}-{TR}-p{k}-opus.json")['units']
    return out
bad = []
for b, chs in stems():
    bk = f'{DIST}EN/book-{b:02d}.json'; f = f'{a.out}/_cut.json'
    subprocess.run([sys.executable, '-I', f'{PROD}/cut.py', bk, f, '--chapters', *chs, '--slot', a.slot, '--translator', 'x'], check=True, capture_output=True)
    c = L(f); r = rebuild(L(bk), c['chapters'], a.slot); W, raw = r['words'], r['english_raw']; name = f"{b}.{'-'.join(chs)}"
    assert [w for w in W] == c['words'], name
    units = units_of(b, chs, len(c['parts'])); G = [g for g, _ in c['greek']]; got = collections.Counter(g for u in units for g in u['g']); ws = {w for u in units for x in ('lit', 'loose', 'sup') for w in u[x]}
    if set(got) != set(G) or max(got.values()) > 1 or max(ws) >= len(W): bad.append((name, len(set(got) - set(G)), len(set(G) - set(got)), max(got.values()), max(ws), len(W)))
    F = O(); F.W = W; F.B, F.S = [], []; prev = 0
    for s_, e_ in zip(r['wstart'], r['wend']):
        g = raw[prev:s_]; F.B.append(bool(PUNCT.search(g)) or prev == 0); F.S.append(bool(STRONG.search(g)) or prev == 0); prev = e_
    F.span = [(0,)] * len(W); win = O(); win.W = W; tokw = {}; wline = collections.defaultdict(set)
    for u in units:
        wss = sorted(set(u['lit']) | set(u['loose'])); n = len(u['g'])
        for w in set(wss) | set(u['sup']):
            for g in u['g']: wline[w].add(lineof(g))
        for k, g in enumerate(u['g']):
            if not wss: tokw[g] = []; continue
            s = k * len(wss) // n; e = max((k + 1) * len(wss) // n, s + 1); tokw[g] = wss[s:e]
    toks = collections.OrderedDict()
    for g, w in c['greek']: toks.setdefault(lineof(g), []).append((g, w))
    lines = list(toks); first = {}
    for g, _ in c['greek']: l, i = g.rsplit('.', 1); first.setdefault(l, int(i))
    for l in lines: dots.update(ch for ch in r['lines'][l] if ch in '.\u00b7\u0387;\u037e:')
    phrase = lambda i: None if i is None else ' '.join(raw[r['wstart'][i]:r['wend'][min(i + 5, len(W) - 1)]].split())
    have = {f'{pg}{n}' for _, _, _, pg, n in r['ticks']}; tk = [(l, off, real) for l, off, real in ((f'{pg}{n}', off, real) for _, off, real, pg, n in r['ticks'])]
    STRAY.update({l: [name, min(bisect.bisect_left(r['wstart'], off), len(W) - 1), real] for l, off, real in tk if l not in lines}); tk = [t for t in tk if t[0] in lines]      # Rackham: a spaced-out number can fall in the next chapter's English
    tk += [(l, None, False) for l in lines if (re.fullmatch(r'\d+[ab](1|\d*[05])', l) or RAC and l in ('1142b34', '1165a36')) and first[l] == 0 and l not in have]      # a line the live site has no number for
    for ln, off, real in sorted(tk, key=lambda t: lines.index(t[0])):
        n = int(re.sub(r'^\d+[ab]', '', ln)); row = dict(bekker=ln, chapter=name, book=b, live=None if off is None else min(bisect.bisect_left(r['wstart'], off), len(W) - 1), real=real, rules=None, by=None, rules2=None, by2=None, links=None, first=n == 1, start=first.get(ln))
        if ln in toks:
            i = lines.index(ln); prv = lines[i - 1] if i else None
            q0 = _orig(F, tokw, wline, toks, ln, prv); CTX[(id(W), ln)] = (F, tokw, wline, toks, prv); q1 = _p2(F, tokw, wline, toks, ln, prv)
            if q0 and q1:
                case = dict(bekker=ln, label='NE/' + TR.title(), win=win, old=q0['pos'], new=q1['pos'], cur=row['live'], flag=q1.get('flag') or [], first=n == 1)
                for E, x, y in ((END0, 'rules', 'by'), (END1, 'rules2', 'by2')): END = E; _FR.clear(); row[x], row[y] = place(case); row[x] = min(max(row[x], 0), len(W) - 1)
                END = END1; ch_ = closing_chunk(case); row['closing'] = sum(1 for g, w in ch_ if norm(w) not in POST) if ch_ else None; _FR.clear(); row['fraction'] = frac(case); row['next'] = next_start(case) if ch_ else None      # for R5: words that close the last sentence, the two places it can give
                END = END0; _FR.clear(); row['r6'] = place_r6(case)[0]; row['links'] = q0['pos']; cases[ln] = case
        row['greek'] = r['lines'].get(ln); row['text'] = {k: phrase(row[k]) for k in ('live', 'rules', 'rules2')}; rows.append(row)
    order = [g for lt in toks.values() for g, _ in lt]; ix = {g: i for i, g in enumerate(order)}; both = []
    for E in (END0, END1):
        END = E; ends = sentence_ends('EN', toks); sent = {}
        for l, lt in toks.items():
            i = s = e = ix[lt[0][0]]
            while s > 0 and order[s - 1] not in ends: s -= 1
            while e < len(order) - 1 and order[e] not in ends: e += 1
            sent[l] = [i - s, e - s + 1]
        both.append(sent)
    END = END0
    chapters[name] = dict(book=b, links={w: sorted(v, key=lines.index) for w, v in sorted(wline.items())}, words=W, raw=raw, wstart=r['wstart'], wend=r['wend'], greek=[[l, r['lines'][l], first[l], both[0][l], both[1][l]] for l in lines])
os.remove(f'{a.out}/_cut.json')
for t in rows:
    if t['live'] is None and t['bekker'] in STRAY: t['live_elsewhere'] = STRAY[t['bekker']]
if STRAY: print('live numbers standing in another chapter than their line:', STRAY)
# a line shared by two chapters has its number in the chapter that opens in it, as the site builds it (five lines)
live = {t['bekker'] for t in rows if t['live'] is not None}; rows = [t for t in rows if t['live'] is not None or t['bekker'] not in live]
# ---- John's taps on this translation, latest answer first (apply/taps.py): the R7 page, the critique (`final`), then the earlier cards
A = f'{LC}/apply/'; P = f'{LC}/rules-pilot/'; lab = 'NE/' + TR.title(); pre = {'ostwald': 'ENostwald-', 'ross': 'ENross-', 'peters': 'EN-', 'rackham': 'ENrackham-'}[TR]; J, faults = {}, []; strip = lambda w: w.strip("‘’'\"“”(),.;:—-")
for x in L(f'{LC}/audit/rules3/rows.json'):
    if x['id'].startswith(pre):
        c = cases[x['id'][len(pre):]]; j = c['old'] - x['plain']; J[c['bekker']] = [j]
        if x['live'] != c['cur'] - j: faults.append((c['bekker'], 'the live tick stood', x['live'], 'from the tap then,', c['cur'] - j, 'now'))
K, T = L(P + 'key.json'), L(P + 'db-snapshot.json'); h = rd(P + 'index.full.html'); D = json.JSONDecoder().raw_decode(h[h.index('const D = ') + 10:])[0]
for d in D:
    if not d['id'].startswith(pre): continue
    ln = d['id'][len(pre):]; t, pos = T[d['id']], K[d['id']]['pos']; W = cases[ln]['win'].W
    if place_r6(cases[ln])[0] != pos: faults.append((ln, 'pilot card stood on', pos, 'the script now says', place_r6(cases[ln])[0]))
    if t['choice'] == 'A': J[ln] = [pos]; continue
    j = pos + t['word'] - len(d['seg'][0]['t'].split()); jj = [k for k in sorted(range(j - 4, j + 5), key=lambda k: abs(k - j)) if strip(W[k]) == strip(t['text'])]; J[ln] = [jj[0]]
K, T = L(A + 'spotcheck/key.json'), L(A + 'spotcheck/taps.json')
for k, v in K.items():
    if v['label'] != lab: continue
    ln, t, pos = v['bekker'], T[k], v['pos']
    if place_r6(cases[ln])[0] != pos: faults.append((ln, 'spot-check card stood on', pos, 'the script now says', place_r6(cases[ln])[0]))
    J[ln] = [pos + o for o in (t['final']['accept_offsets'] if 'final' in t else [0] if t.get('choice') == 'A' else [t['word'] - min(40, pos)])]
    if t.get('text') and 'final' not in t: assert strip(cases[ln]['win'].W[J[ln][0]]) == strip(t['text']), (ln, t)
K, T = L(A + 'r7/key.json'), L(A + 'r7/taps.json')
for k, v in K.items():
    if v['label'] == lab and k in T: J[v['bekker']] = {'A': [v['A']], 'B': [v['B']], 'both': [v['A'], v['B']]}.get(T[k]['choice'], J.get(v['bekker']))
CHOF = {t['bekker']: t['chapter'] for t in rows}; script = {t['bekker']: t for t in rows}
taps = {}
for ln, js in J.items():
    q = script[ln]['rules']; j = min(js, key=lambda j: abs(j - q)); taps[ln] = dict(i=j, any=js, w=' '.join(chapters[CHOF[ln]]['words'][j:j + 5]))
json.dump(taps, open(f'{a.out}/taps.json', 'w'), ensure_ascii=False, indent=0)
json.dump(rows, open(f'{a.out}/ticks.json', 'w'), ensure_ascii=False, indent=0); json.dump(chapters, open(f'{a.out}/chapters.json', 'w'), ensure_ascii=False)
R = lambda x: re.fullmatch(r'\d+[ab](1|\d*[05])', x); want = [g[0] for c in chapters.values() for g in c['greek'] if R(g[0]) and g[2] == 0]; have = [t['bekker'] for t in rows]
print(lab, len(rows), 'numbers,', len(set(have)), 'different;', len(chapters), 'cuts; links that do not fit:', bad)
print(' Greek lines 1, 5, 10 ... with no number:', [w for w in want if w not in have], '| numbers whose line is not in their chapter:', [t['bekker'] for t in rows if t['start'] is None], '| begun in the chapter before:', [t['bekker'] for t in rows if t['start']], '| no script place:', [t['bekker'] for t in rows if t['rules'] is None])
print(' stops in the Greek:', {f'U+{ord(k):04X}': v for k, v in dots.items()}); d = [abs(t['rules'] - t['rules2']) for t in rows if t['rules'] is not None]
print(' script:', dict(collections.Counter(t['by'] for t in rows)), '| counting every stop changes', sum(x > 0 for x in d), 'by over two', sum(x > 2 for x in d))
e = [min(abs(script[l]['rules'] - j) for j in v['any']) for l, v in taps.items()]; e2 = [min(abs(script[l]['rules2'] - j) for j in v['any']) for l, v in taps.items()]; lv = [min(abs(script[l]['live'] - j) for j in v['any']) for l, v in taps.items()]
print(' taps', len(taps), 'faults', faults); print(' within two words of the tap: script', sum(x <= 2 for x in e), 'every stop', sum(x <= 2 for x in e2), 'live', sum(x <= 2 for x in lv), collections.Counter(l.split('b')[0].split('a')[0][:4] for l in taps))
