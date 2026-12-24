"""Where every Bekker number of a translation stands now, and where the script (John's R1-R7 run on the Fable word links) puts it.
Adapted from docs/english-sweep/bekker-audit-phys-cael/prep.py, for the Topics, Sophistical Refutations and Poetics: the links are the Opus set (topse/, poetics/). No printed scan is used.

python3 -I prep.py --work Phys --books 8 --translator Hardie --dist DIST --repo CHECKOUT --rules LEVEL_COLUMNS_DIR --out OUT
  --dist   folder holding <Work>/book-NN.json, the files the links were made from (hashes: fable/src-2026-12-11.sha256)
  --rules  docs/level-columns of claude/level-space, unpacked. The rule code is read from there, not copied.

A Greek sentence ends at a full stop, U+0387 or U+037E. The rule code as it stands looks for U+00B7 and U+003B, so there only
a full stop ends one. A stop after a closing bracket or quotation mark counts too (a finding of the Politics audit; the first readers' packets
here went out without it, see REPORT.md). ticks.json has the script's place both ways: `rules` (every stop) and `rules_dot` (full stop only)."""
import argparse, bisect, collections, glob, hashlib, json, os, re, subprocess, sys, unicodedata
ap = argparse.ArgumentParser()
for x in ('work', 'books', 'translator', 'dist', 'repo', 'rules', 'out'): ap.add_argument('--' + x, required=True)
a = ap.parse_args(); LC = a.rules; os.makedirs(a.out, exist_ok=True); WK = a.work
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
CTX = {}; WORK = lambda c: WK
exec(part(r3, 'END = ', 'def run_rule')); exec(part(r3, 'def frac_rule', 'def main')); exec(part(ru, 'def ctx(c)', '# ---- cases for every tick'))
DOT = END; ALL = re.compile("[\\s)\\]\"'\u201d\u2019\u00bb\u203a>]*[.\u00b7\u0387;\u037e:]"); assert not DOT.match('\u0387') and not DOT.match('\u037e') and ALL.match('\u0387') and ALL.match(')\u037e')
TXT = {}
def linetext(work): return TXT                  # the chapter's own lines, a line printed twice kept apart
PUNCT = re.compile(r"[.;:,?!—–\n(\"“‘]"); STRONG = re.compile(r"[.;:?!—–\n]")
class O: pass
want = {l.split()[1]: l.split()[0] for l in open(f'{PROD}/fable/src-2026-12-11.sha256')}
# Lines the OCT prints twice: the one that Bekker's number belongs to. 205b1 is one line set in two pieces.
LINKS = {'Top': '{p}/topse/out/Top{b}-{ch:02d}-pickard-p{k}-opus.json', 'SE': '{p}/topse/out/SE{b}-{ch:02d}-pickard-p{k}-opus.json', 'Poet': '{p}/poetics/out/Poet-{ch:02d}-fyfe-p{k}-opus.json'}[WK]
SECOND = {'205a25', '227a10', '226b23', '226b27'}; ONE = {'205b1'}
# Stocks's chapter 4.6 opens with the English of 313a14, while the site's Greek opens it at 313a16: these lines go with their English.
CARRY = {('Cael', '4.5', '313a14'), ('Cael', '4.5', '313a15')}
# 243a is printed 30-40, 11-20: cut.py goes by the number and files 11-20 under chapter 1. They stand in chapter 2, after 243a40.
CARRY |= {('Phys', '7.1', f'243a{n}') for n in range(11, 21)}
rows, chapters, carried = [], {}, []
for b in range(1, int(a.books) + 1):
    p = f'{a.dist}/{WK}/book-{b:02d}.json'; assert hashlib.sha256(open(p, 'rb').read()).hexdigest() == want[f'{WK}-{b:02d}.json'], p
    book = json.load(open(p)); segs = book['segments']; chs = [c['chapter'] for s in segs for c in s.get('chapterStarts') or []]
    st = [(si, c['beforeLine'], c['wordIndex'], c['chapter']) for si, s in enumerate(segs) for c in s.get('chapterStarts') or []]
    for ci, ch in enumerate(chs):
        f = f'{a.out}/_cut.json'; subprocess.run([sys.executable, '-I', f'{PROD}/cut.py', p, f, '--chapters', str(ch), '--slot', 'english', '--translator', a.translator], check=True, capture_output=True); c = json.load(open(f))
        units = []
        for k in range(1, len(c['parts']) + 1):
            fs = glob.glob(LINKS.format(p=PROD, b=b, ch=int(ch), k=k)); assert len(fs) == 1, (b, ch, k, fs)
            units += json.load(open(fs[0]))['units']
        r = rebuild(book, c['chapters'], 'english'); W = r['words']; raw = r['english_raw']; assert W == c['words']
        assert max((w for u in units for x in ('lit', 'loose', 'sup') for w in u[x]), default=0) < len(W) and {g for u in units for g in u['g']} == {g for g, _ in c['greek']}, ('links do not fit the text', b, ch)
        F = O(); F.W = W; F.B, F.S = [], []; prev = 0
        for s_, e_ in zip(r['wstart'], r['wend']):
            g = raw[prev:s_]; F.B.append(bool(PUNCT.search(g)) or prev == 0); F.S.append(bool(STRONG.search(g)) or prev == 0); prev = e_
        F.span = [(0,)] * len(W); win = O(); win.W = W; lk = {}; wl = collections.defaultdict(set)
        for u in units:
            ws = sorted(set(u['lit']) | set(u['loose'])); n = len(u['g'])
            for w in set(ws) | set(u['sup']):
                for g in u['g']: wl[w].add(lineof(g))
            for k, g in enumerate(u['g']):
                if not ws: lk[g] = []; continue
                s = k * len(ws) // n; e = max((k + 1) * len(ws) // n, s + 1); lk[g] = ws[s:e]
        # the Greek in the order of print; a line printed a second time is `<line>~2` (its links are shared with the first and not to be trusted)
        first = st[ci][:3]; after = st[ci + 1][:3] if ci + 1 < len(st) else None; toks = collections.OrderedDict(); TXT.clear(); start = {}; seen = collections.Counter(); order_ids = []
        for si, s in enumerate(segs):
            for l in s['greek']:
                keep = [(i, t['t']) for i, t in enumerate(l['tokens']) if (si, l['n'], i) >= first and (after is None or (si, l['n'], i) < after)]
                if not keep: continue
                lid = f"{s['id'].split(':')[1]}{l['n']}{l.get('sub', '')}"; seen[lid] += 1
                if seen[lid] > 1 and lid in ONE:
                    m = len(toks[lid]); toks[lid] += [(f'{lid}.{100 + i}', t) for i, t in keep]; TXT[lid] += ' ' + l['text']; lk.update({f'{lid}.{100 + i}': lk.get(f'{lid}.{i}', []) for i, _ in keep}); order_ids += [f'{lid}.{i}' for i, _ in keep]; continue
                me = lid if seen[lid] == 1 else lid + '~2'
                toks[me] = [(f'{me}.{i}', t) for i, t in keep]; TXT[me] = l['text']; start[me] = keep[0][0]; order_ids += [f'{lid}.{i}' for i, _ in keep]
        assert order_ids == [g for g, _ in c['greek']], ('Greek differs from cut.py', b, ch)
        for l, lt, t in reversed(carried): toks[l] = lt; toks.move_to_end(l, last=False); TXT[l] = t; start[l] = 0
        if '243a40' in toks and any(l == '243a11' for l, _, _ in carried):
            late = [l for l, _, _ in carried]; ks = [l for l in toks if l not in late]; q = ks.index('243a40') + 1
            for l in ks[:q] + late + ks[q:]: toks.move_to_end(l)
        carried = [(l, toks.pop(l), TXT[l]) for l in list(toks) if (WK, f'{b}.{ch}', l) in CARRY]
        # beforeLine compares line numbers, so a column whose lines run out of order cuts wrongly; both sides must agree with cut.py
        tokw = {g: lk.get(g.replace('~2', ''), []) for lt in toks.values() for g, _ in lt}; wline = collections.defaultdict(set)
        for w, v in wl.items(): wline[w] = {x for l in v for x in (l, l + '~2') if x in toks}
        lines = list(toks); at = lambda off: min(bisect.bisect_left(r['wstart'], off), len(W) - 1)
        phrase = lambda i: None if i is None else ' '.join(raw[r['wstart'][max(0, i)]:r['wend'][min(i + 8, len(W) - 1)]].split())
        ticks = list(r['ticks'])
        for s in segs:                  # a number the site puts after the column's last word: cut.py and rebuild() drop it
            for t in s['english'].get('bekker', []):
                k = s['id'].split(':')[1]
                if t['offset'] >= len(s['english']['text']) and f"{k}{t['n']}" in toks: ticks.append(('', len(raw) if len(lines) and k == lines[-1][:len(k)] else next(o for _, o, _, g, _ in r['ticks'] if int(g[:-1]) * 2 + (g[-1] == 'b') > int(k[:-1]) * 2 + (k[-1] == 'b')) - 1, t['real'], k, t['n']))
        ticks = [t for t in ticks if (WK, f'{b}.{ch}', f'{t[3]}{t[4]}') not in CARRY] + [('', 0, True, l[:4], int(l[4:])) for l in toks if WK == 'Cael' and any((WK, x, l) in CARRY and x != f'{b}.{ch}' for x in chapters) and re.fullmatch(r'\d+[ab](1|\d*[05])', l)]
        pos_ = {l: i for i, l in enumerate(lines)}; ticks.sort(key=lambda t: (t[1], pos_.get(f'{t[3]}{t[4]}', 0)))
        for lab, off, real, pg, n in ticks:
            num = f'{pg}{n}'; ln = num + '~2' if num in SECOND and num + '~2' in toks else num
            row = dict(bekker=num, line=ln, chapter=f'{b}.{ch}', now=at(off), real=real, rules=None, by=None, rules_dot=None, by_dot=None, links=None, twice=seen[num] > 1, inside=start.get(ln, 0) > 0, greek=TXT.get(ln))
            if ln in toks and not start[ln]:
                i = lines.index(ln); prv = lines[i - 1] if i else None
                q0 = _orig(F, tokw, wline, toks, ln, prv); CTX[(id(W), ln)] = (F, tokw, wline, toks, prv); q1 = _p2(F, tokw, wline, toks, ln, prv)
                if q0 and q1:
                    case = dict(bekker=ln, label=WK, win=win, old=q0['pos'], new=q1['pos'], cur=row['now'], flag=q1.get('flag') or [], first=n == 1); row['links'] = q0['pos']
                    for END, k in ((DOT, '_dot'), (ALL, '')): _FR.clear(); row['rules' + k], row['by' + k] = place(case)
            row['text'] = {k: phrase(row[k]) for k in ('now', 'rules', 'rules_dot')}; rows.append(row)
        # lines 1, 5, 10 ... that have no number on the site: placed too, and told apart by now = None
        for ln in lines:
            if re.fullmatch(r'\d+[ab](1|\d*[05])', ln) and not start[ln] and not any(x['bekker'] == ln for x in rows):
                n = int(re.split('[ab]', ln)[1]); row = dict(bekker=ln, line=ln, chapter=f'{b}.{ch}', now=None, real=False, rules=None, by=None, rules_dot=None, by_dot=None, links=None, twice=False, inside=False, greek=TXT[ln], added=True)
                i = lines.index(ln); prv = lines[i - 1] if i else None; q0 = _orig(F, tokw, wline, toks, ln, prv); CTX[(id(W), ln)] = (F, tokw, wline, toks, prv); q1 = _p2(F, tokw, wline, toks, ln, prv)
                if q0 and q1:
                    case = dict(bekker=ln, label=WK, win=win, old=q0['pos'], new=q1['pos'], cur=0, flag=q1.get('flag') or [], first=n == 1); row['links'] = q0['pos']
                    for END, k in ((DOT, '_dot'), (ALL, '')): _FR.clear(); row['rules' + k], row['by' + k] = place(case)
                row['text'] = {}; rows.append(row)
        def sent(rx):
            global END; END = rx; ends = sentence_ends(WK, toks); order = [g for lt in toks.values() for g, _ in lt]; ix = {g: i for i, g in enumerate(order)}; out = {}
            for l, lt in toks.items():
                i = s = e = ix[lt[0][0]]
                while s > 0 and order[s - 1] not in ends: s -= 1
                while e < len(order) - 1 and order[e] not in ends: e += 1
                out[l] = [i - s, e - s + 1]
            return out
        sa, sd = sent(ALL), sent(DOT)
        chapters[f'{b}.{ch}'] = dict(links={w: sorted(v, key=lines.index) for w, v in sorted(wline.items())}, words=W, raw=raw, wstart=r['wstart'], wend=r['wend'], greek=[[l, TXT[l], start[l], sa[l], sd[l]] for l in lines])
        os.remove(f)
# Pickard-Cambridge opens Topics 5.7 at 136b33 and 6.12 at 149a38; the Greek opens them at 136b15 and 149a29. The lines between go with their English, at the end of the chapter before.
for wk, k, prev, upto in (('Top', '5.7', '5.6', '136b33'), ('Top', '6.12', '6.11', '149a38')):
    if wk != WK: continue
    g = chapters[k]['greek']; q = [x[0] for x in g].index(upto); mv = g[:q]; chapters[prev]['greek'] += mv; chapters[k]['greek'] = g[q:]
    for r in rows:
        if r['chapter'] == k and r['line'] in {x[0] for x in mv}: r['chapter'] = prev; r['now'] = None if r['now'] is None else r['now'] + len(chapters[prev]['words'])
json.dump(rows, open(f'{a.out}/ticks.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0); json.dump(chapters, open(f'{a.out}/chapters.json', 'w', encoding='utf-8'), ensure_ascii=False)
R = [x for x in rows if x['rules'] is not None]; d = [abs(x['rules'] - x['rules_dot']) for x in R]
print(len(rows), 'numbers', len({x['bekker'] for x in rows}), 'different;', len(R), 'placed by the script', collections.Counter(x['by'] for x in rows), '; estimated on the site', sum(not x['real'] for x in rows))
print('no script place:', [(x['bekker'], 'chapter opens inside the line' if x['inside'] else x['greek']) for x in rows if x['rules'] is None])
print('every stop against full stop only: moved', sum(v > 0 for v in d), 'over 2 words', sum(v > 2 for v in d), 'furthest', max(d))
print('added, no number on the site:', [x['bekker'] for x in rows if x.get('added')]); e = [abs(x['rules'] - x['now']) for x in R if x['now'] is not None]; print('script against the site: same', sum(v == 0 for v in e), '1-2', sum(1 <= v <= 2 for v in e), '3-5', sum(3 <= v <= 5 for v in e), '6-11', sum(6 <= v <= 11 for v in e), 'over 11', sum(v > 11 for v in e), 'furthest', max(e))
