"""Where every English Bekker number of the Eudemian Ethics (Solomon) and the Magna Moralia (Stock) stands now and by the script (R1-R7 on the word links).
The same as ../bekker-audit-pn-ma-ia-pa/prep.py but for the works. No printed scan here.
The rule code is not copied: it is read from docs/level-columns on claude/level-space, unpacked in --rules.

python3 -I prep.py --dist DIST --repo CHECKOUT --rules LEVEL_COLUMNS_DIR --out OUT
  --dist   the live book files, DIST/<Work>/book-NN.json (sha256 as in fable/src-2026-12-11.sha256)
Writes OUT/ticks.json and OUT/chapters.json. `rules`/`by` count a full stop, U+0387 and U+037E as sentence ends (and `:`);
`rules_fs`/`by_fs` are the shared code as it runs, where only a full stop (and `:`) ends one."""
import argparse, bisect, collections, glob, json, os, re, subprocess, sys, unicodedata
ap = argparse.ArgumentParser()
for x in ('dist', 'repo', 'rules', 'out'): ap.add_argument('--' + x, required=True)
a = ap.parse_args(); LC = a.rules; os.makedirs(a.out, exist_ok=True)
WORKS = [('EE', b) for b in (1, 2, 3, 4, 5)] + [('MM', b) for b in (1, 2)]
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
CTX = {}; DIST = a.dist + '/'; WORK = lambda c: c['work']
exec(part(r3, '_lt = {}', 'def run_rule')); exec(part(r3, 'def frac_rule', 'def main')); exec(part(ru, 'def ctx(c)', '# ---- cases for every tick'))
END_FS = END; END_ALL = re.compile("[\\s)\\]\"'\u201d\u2019\u00bb\u203a>]*[.\u00b7\u0387;\u037e:]")      # a stop may follow a closing bracket or quotation mark
PUNCT = re.compile(r"[.;:,?!—–\n(\"“‘]"); STRONG = re.compile(r"[.;:?!—–\n]")
class O: pass
rows, chapters = [], {}; notes = []
for wk, b in WORKS:
    path = f'{a.dist}/{wk}/book-{b:02d}.json'; book = json.load(open(path))
    chs = list(dict.fromkeys(c['chapter'] for s in book['segments'] for c in s.get('chapterStarts') or [])); ticks_here = {}; mine = []
    # a column whose Greek does not begin at line 1 (704b begins at 4): its first line is still the column's first line
    tops = {f"{s['id'].split(':')[1]}{s['greek'][0]['n']}" for s in book['segments'][1:] if s['greek']}
    live = {f"{s['id'].split(':')[1]}{t['n']}" for s in book['segments'] for t in (s.get('english') or {}).get('bekker', [])}
    opens = {f"{s['id'].split(':')[1]}{c['beforeLine']}" for s in book['segments'] for c in s.get('chapterStarts') or [] if c['wordIndex'] > 0}
    for ch in chs:
        f = f'{a.out}/_cut.json'
        subprocess.run([sys.executable, '-I', f'{PROD}/cut.py', path, f, '--chapters', str(ch), '--slot', 'english', '--translator', 'x'], check=True, capture_output=True)
        c = json.load(open(f)); units = []
        for k in range(1, len(c['parts']) + 1):
            fs = glob.glob(f'{PROD}/fable/out/{wk}-{b:02d}-{int(ch):02d}-english-p{k}-*.json'); assert len(fs) == 1, (wk, b, ch, k, fs)
            units += json.load(open(fs[0]))['units']
        r = rebuild(book, c['chapters'], 'english'); W = r['words']; raw = r['english_raw']; assert W == c['words'], (wk, ch)
        assert all(0 <= x < len(W) for u in units for q in ('lit', 'loose', 'sup') for x in u[q]), (wk, ch)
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
        key = f'{wk}.{b}.{ch}'
        for lab, off, real, pg, n in r['ticks']:
            ln = f'{pg}{n}'; assert ln not in ticks_here, (ln, 'twice')
            ticks_here[ln] = (key, min(bisect.bisect_left(r['wstart'], off), len(W) - 1), bool(real))
        # Which numbers: every line 1, 5, 10 ... and every line on which a chapter opens. A number belongs to the chapter in which its
        # Greek line starts. Where a chapter opens inside a line, the number stands on the chapter's first word, as on the site now.
        for ln in lines:
            m = re.fullmatch(r'\d+[ab](\d+)', ln)
            if not m or not (int(m[1]) == 1 or int(m[1]) % 5 == 0 or (ln == lines[0] and ln in live) or ln in tops): continue      # a chapter's opening line only where the site numbers it (the EE does, the MM does not)
            if ln == lines[-1] and ln in opens: continue                    # the next chapter opens inside this line and has its number
            if first[ln] != 0:
                assert ln == lines[0]; notes.append(f'{ln}: {key} opens inside this line')
                mine.append(dict(bekker=ln, work=wk, chapter=key, rules=0, by='R1', rules_fs=0, by_fs='R1', links=0, greek=r['lines'][ln], inside=True)); continue
            i = lines.index(ln); prv = lines[i - 1] if i else None; row = dict(bekker=ln, work=wk, chapter=key, top=int(m[1]) == 1 or ln in tops, rules=None, by=None, rules_fs=None, by_fs=None, links=None)
            for suf, E in (('', END_ALL), ('_fs', END_FS)):
                END = E; _FR.clear()
                q0 = _orig(F, tokw, wline, toks, ln, prv); CTX[(id(W), ln)] = (F, tokw, wline, toks, prv); q1 = _p2(F, tokw, wline, toks, ln, prv)
                if q0 and q1:
                    row['before_r7'] = place_r6(dict(bekker=ln, work=wk, label=wk, win=win, old=q0['pos'], new=q1['pos'], cur=None, flag=q1.get('flag') or [], first=int(m[1]) == 1 or ln in tops)) if not suf else row['before_r7']
                    row['rules' + suf], row['by' + suf] = place(dict(bekker=ln, work=wk, label=wk, win=win, old=q0['pos'], new=q1['pos'], cur=None, flag=q1.get('flag') or [], first=int(m[1]) == 1 or ln in tops)); row['links'] = q0['pos']
            # how many words (postpositives left out) of the line close the sentence before it: R5's one-or-two and three-or-four
            END = END_ALL; ch5 = closing_chunk(dict(bekker=ln, work=wk, win=win)); row['closing'] = sum(1 for g, w in ch5 if norm(w) not in POST) if ch5 else 0
            # the line's first linked word stands well after the line's own earliest English
            own_ = [min(x) for g, w in toks[ln] if norm(w) not in POST for x in [tokw.get(g)] if x]; row['late'] = bool(own_) and own_[0] - min(own_) >= 4 and sum(y < own_[0] for y in own_) >= 2
            row['greek'] = r['lines'][ln]; mine.append(row)
        sent = {}
        for nm, E in (('all', END_ALL), ('fs', END_FS)):
            END = E; ends = sentence_ends(wk, toks); order = [g for lt in toks.values() for g, _ in lt]; ix = {g: i for i, g in enumerate(order)}
            for l, lt in toks.items():
                i = ix[lt[0][0]]; s = i
                while s > 0 and order[s - 1] not in ends: s -= 1
                e = i
                while e < len(order) - 1 and order[e] not in ends: e += 1
                sent.setdefault(l, {})[nm] = [i - s, e - s + 1]
        chapters[key] = dict(links={w: sorted(v, key=lines.index) for w, v in sorted(wline.items()) if all(l in toks for l in v)}, words=W, raw=raw, wstart=r['wstart'], wend=r['wend'],
                             greek=[[l, r['lines'][l], first[l], sent[l]['all'], sent[l]['fs'], [g for g, _ in toks[l]][0]] for l in lines])
        CTX.clear()
    # the number's place now, in its own chapter's words; a number now standing in another chapter keeps that fact
    base, acc = {}, 0
    for ch in chs: base[f'{wk}.{b}.{ch}'] = acc; acc += len(chapters[f'{wk}.{b}.{ch}']['words'])
    for row in mine:
        k = ticks_here.get(row['bekker'])
        row['now'] = None if k is None else base[k[0]] + k[1] - base[row['chapter']]; row['now_chapter'] = k and k[0]; row['now_real'] = k and k[2]
    miss = set(ticks_here) - {r['bekker'] for r in mine}
    if miss: notes.append(f'{wk} {b}: numbers in the live file with no Greek line start of that number: {sorted(miss)}')
    no = [r['bekker'] for r in mine if r['now'] is None]
    if no: notes.append(f'{wk} {b}: Greek lines with no number in the live file: {no}')
    other = [r['bekker'] for r in mine if r['now_chapter'] and r['now_chapter'] != r['chapter']]
    if other: notes.append(f'{wk} {b}: now standing in another chapter: {other}')
    rows += mine; print(wk, b, len(mine), 'numbers; live file', len(ticks_here), '; placed by the script', sum(r['rules'] is not None for r in mine), dict(collections.Counter(r['by'] for r in mine)))
os.remove(f'{a.out}/_cut.json'); assert len({r['bekker'] for r in rows}) == len(rows)
json.dump(rows, open(f'{a.out}/ticks.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(chapters, open(f'{a.out}/chapters.json', 'w', encoding='utf-8'), ensure_ascii=False)
D = [abs(r['rules'] - r['rules_fs']) for r in rows if r['rules'] is not None and r['rules_fs'] is not None]
print(len(rows), 'numbers; the two ways of counting stops differ on', sum(d > 0 for d in D), ', by over two words on', sum(d > 2 for d in D)); print('\n'.join(notes))
