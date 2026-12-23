"""Every Bekker number of one translation of the Politics: where it stands today and where the script (R1-R7 on the word
links) puts it, counted in the words of its chapter. Adapted from da-smith/bekker-audit/prep.py (claude/blissful-curie-p286lm).

The rule code is not copied: it is read from docs/level-columns on claude/level-space, unpacked in --rules.
A Greek sentence ends at . U+00B7 U+0387 ; U+037E or : here, a closing bracket or quotation mark before it or not ("rules"). The rule code as it stands misses U+0387 and
U+037E; its place is kept beside ours as "rules_plain".

python3 -I prep.py --dist DIST --repo CHECKOUT --rules LEVEL_COLUMNS_DIR --slot english|ross --out OUT
Writes OUT/ticks.json (one row a number) and OUT/chapters.json. The numbers: every Greek line 1, 5, 10 ... and every line
the site numbers today."""
import argparse, bisect, collections, glob, hashlib, json, os, re, subprocess, sys, unicodedata
ap = argparse.ArgumentParser()
for x in ('dist', 'repo', 'rules', 'slot', 'out'): ap.add_argument('--' + x, required=True)
a = ap.parse_args(); LC = a.rules; os.makedirs(a.out, exist_ok=True)
PROD = f'{a.repo}/docs/mockups/2026-11-18-word-hover/production'
TR = {'english': 'Benjamin Jowett, rev. W. D. Ross (Oxford, 1921)', 'ross': 'William Ellis (1776; repr. 1912)'}[a.slot]
SHA = dict(reversed(l.split()) for l in open(f'{PROD}/fable/src-2026-12-11.sha256'))
def part(src, s, e=None):
    i = src.index(s); return src[i:src.index(e, i) if e else len(src)]
rd = lambda p: open(p, encoding='utf-8').read()
lineof = lambda g: g.rsplit('.', 1)[0]
ls, l2, co, r3, ru = (rd(f'{LC}/{p}') for p in ('audit/linestart/ls.py', 'audit/linestart2/ls2.py', 'audit/links-other/common_o.py', 'audit/rules3/rules3.py', 'apply/rules.py'))
exec(part(ls, 'ROUND=1', 'def book_data')); exec(part(ls, 'def content', 'def anchors_of')); _orig = place_line
exec(part(l2, 'CONJ=', '_orig=')); exec(part(l2, 'def phrase_bounds', 'def install')); _p2 = place_line2
WRE = re.compile(r"[A-Za-z’'-]+"); FN = re.compile(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]")
exec(part(co, 'def rebuild', 'def load_units'))
CTX = {}; DIST = a.dist + '/'; WORK = lambda c: 'Pol'
exec(part(r3, '_lt = {}', 'def run_rule')); exec(part(r3, 'def frac_rule', 'def main')); exec(part(ru, 'def ctx(c)', '# ---- cases for every tick'))
PLAIN = END; ALL = re.compile("[\\s)\\]\"'\u201d\u2019\u00bb\u203a>]*[.\u00b7\u0387;\u037e:]"); assert ALL.match(')\u0387') and ALL.match('".') and not PLAIN.match('\u0387') and not PLAIN.match('\u037e')
PUNCT = re.compile(r"[.;:,?!—–\n(\"“‘]"); STRONG = re.compile(r"[.;:?!—–\n]")
class O: pass
TODAY = {}; CAD = re.compile(r'\d+[ab](1|\d*[05])$'); rows, chapters = [], {}
for f in sorted(glob.glob(f'{DIST}Pol/book-*.json')):
    b = int(f[-7:-5]); assert hashlib.sha256(open(f, 'rb').read()).hexdigest() == SHA[f'Pol-{b:02d}.json'], f'book {b} is not the file the links were made from'
    book = json.load(open(f))
    for s in book['segments']:                       # a number at the very end of a column's text stands on the next word; cut.py would drop it
        for x in [s['english']] if a.slot == 'english' and s.get('english') else s.get(a.slot) or [] if a.slot != 'english' else []:
            for t in x.get('bekker', []): t['offset'] = min(t['offset'], len(x['text']) - 1)
    chs = [str(c['chapter']) for s in book['segments'] for c in s.get('chapterStarts') or []]; base = 0; todo = []; today = {}
    for ch in chs:
        tmp = f'{a.out}/_cut.json'
        subprocess.run([sys.executable, '-I', f'{PROD}/cut.py', f, tmp, '--chapters', ch, '--slot', a.slot, '--translator', TR], check=True, capture_output=True)
        c = json.load(open(tmp)); units = []
        for k in range(1, len(c['parts']) + 1):
            fs = glob.glob(f'{PROD}/fable/out/Pol-{b:02d}-{int(ch):02d}-{a.slot}-p{k}-*.json'); assert len(fs) == 1, (b, ch, k, fs)
            units += json.load(open(fs[0]))['units']
        ids = {g for g, _ in c['greek']}; assert all(g in ids for u in units for g in u['g']) and all(0 <= w < len(c['words']) for u in units for k in ('lit', 'loose', 'sup') for w in u[k]), (b, ch, 'links do not fit the text')
        r = rebuild(book, c['chapters'], a.slot); assert r['words'] == c['words']
        for lab, off, real, pg, n in r['ticks']: today[f'{pg}{n}'] = (base + min(bisect.bisect_left(r['wstart'], off), len(r['wstart']) - 1), real)
        todo.append((ch, c, r, units, base)); base += len(c['words'])
    TODAY.update(today)
    for ch, c, r, units, base in todo:
        W = r['words']; raw = r['english_raw']; F = O(); F.W = W; F.B, F.S = [], []; prev = 0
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
        phrase = lambda i: None if i is None or not 0 <= i < len(W) else ' '.join(raw[r['wstart'][i]:r['wend'][min(i + 8, len(W) - 1)]].split())
        for ln in lines:
            if first[ln] or not (CAD.match(ln) or ln in today): continue      # a line belongs to the chapter its first word is in
            now, real = today.get(ln, (None, None)); row = dict(bekker=ln, chapter=f'{b}.{ch}', now=None if now is None else now - base, real=real, rules=None, by=None, rules_plain=None, by_plain=None, links=None)
            i = lines.index(ln); prv = lines[i - 1] if i else None
            q0 = _orig(F, tokw, wline, toks, ln, prv); CTX[(id(W), ln)] = (F, tokw, wline, toks, prv); q1 = _p2(F, tokw, wline, toks, ln, prv)
            if q0 and q1:
                case = dict(bekker=ln, label='Pol', win=win, old=q0['pos'], new=q1['pos'], cur=row['now'], flag=q1.get('flag') or [], first=bool(re.search('[ab]1$', ln)))
                END = PLAIN; _FR.clear(); row['rules_plain'], row['by_plain'] = place(case); END = ALL; _FR.clear(); row['rules'], row['by'] = place(case); row['links'] = q0['pos']
            row['greek'] = r['lines'][ln]; row['text'] = {k: phrase(row[k]) for k in ('now', 'rules', 'rules_plain', 'links')}; rows.append(row)
        END = ALL; ends = sentence_ends('Pol', toks); order = [g for lt in toks.values() for g, _ in lt]; ix = {g: i for i, g in enumerate(order)}; sent = {}
        for l, lt in toks.items():
            s = e = i = ix[lt[0][0]]
            while s > 0 and order[s - 1] not in ends: s -= 1
            while e < len(order) - 1 and order[e] not in ends: e += 1
            sent[l] = [i - s, e - s + 1]
        chapters[f'{b}.{ch}'] = dict(base=base, links={w: sorted(v, key=lines.index) for w, v in sorted(wline.items())}, words=W, raw=raw, wstart=r['wstart'], wend=r['wend'],
                                     greek=[[l, r['lines'][l], first[l], sent[l], [w for _, w in toks[l]]] for l in lines], tok=[[g, tokw.get(g, [])] for g in order])
# 1334a10 holds only the end of a word broken over the line, which the corpus joins to line 9 (σχολά|ζειν): no word of its own, but a number
k = '7.14'; G = chapters[k]['greek']; assert G[-1][0] == '1334a9' and G[-1][1].endswith('σχολάζειν.') and chapters['7.15']['greek'][0][0] == '1334a11'
s_, n_ = G[-1][3]; G.append(['1334a10', '(-ζειν. — the end of σχολάζειν, broken over the line)', 0, [s_ + len(G[-1][4]) - 1, n_], ['(-ζειν.']])
j = next(i for i, x in enumerate(rows) if x['chapter'] == '7.15'); now = TODAY['1334a10']; W = chapters[k]
rows.insert(j, dict(bekker='1334a10', chapter=k, now=now[0] - W['base'], real=now[1], rules=None, by=None, rules_plain=None, by_plain=None, links=None, greek=G[-1][1], text={}))
os.remove(f'{a.out}/_cut.json')
assert len({x['bekker'] for x in rows}) == len(rows)
json.dump(rows, open(f'{a.out}/ticks.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0); json.dump(chapters, open(f'{a.out}/chapters.json', 'w', encoding='utf-8'), ensure_ascii=False)
C = collections.Counter
print(len(rows), 'numbers;', 'no number today', [x['bekker'] for x in rows if x['now'] is None], '; the script cannot place', [x['bekker'] for x in rows if x['rules'] is None])
print('by rule, every stop', C(x['by'] for x in rows), '| full stop only', C(x['by_plain'] for x in rows)); P = [x for x in rows if x['rules'] is not None]
print('the two counts differ on', sum(x['rules'] != x['rules_plain'] for x in P), 'by over 2 words on', sum(abs(x['rules'] - x['rules_plain']) > 2 for x in P))
d = [abs(x['rules'] - x['now']) for x in P if x['now'] is not None]; print('script against today: same', sum(v == 0 for v in d), 'within 2', sum(v <= 2 for v in d), 'over 11', sum(v > 11 for v in d)); print('per book', C(x['chapter'].split('.')[0] for x in rows))
