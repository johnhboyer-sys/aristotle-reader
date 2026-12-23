"""John's ruled column starts (R3) and reordered lines (R4) as one mixed packet. Run in the folder raised-dot/README.md describes (laptop paths pointed there), HOME set to its home/.
python3 build.py READ SMITH_PAGE.html SMITH_DIST KEY.json    writes READ/packets/m1.md, .json, READ/words/m1.json, and the key, which readers never see."""
import json, os, random, re, sys
RD, PAGE, SD, KEY = sys.argv[1:5]; A = os.path.abspath('docs/level-columns/apply'); sys.path.insert(0, A); import rules, test7
r3 = rules.rules3; P0 = r3.END; P1 = re.compile("[\\s)\\]\"'\u201d\u2019\u00bb\u203a>]*[.\u00b7\u0387;\u037e:]"); g = random.Random(7); cards = []; TR = dict(edghill='Edghill')
LT = {}
def lines_of(work):
    if work not in LT: r3.linetext(work); LT[work] = list(r3._lt[work].items())
    return LT[work]
def frac(c, E): r3.END = E; rules._FR.clear(); return rules.frac(c), rules.place(c)
def count(c, E):
    r3.END = E; F, tokw, wline, toks, prev = rules.ctx(c); ends = rules.sentence_ends(rules.WORK(c), toks); o = [x for lt in toks.values() for x, _ in lt]; i = s = e = o.index(toks[c['bekker']][0][0])
    while s > 0 and o[s - 1] not in ends: s -= 1
    while e < len(o) - 1 and o[e] not in ends: e += 1
    return i - s, e - s + 1
sets = [('round 3', test7.old132()), ('pilot', None), ('spot-check', test7.spot80())]; K3 = json.load(open(A + '/../taylor-page-3/answer-key.json'))
for name, rs in (('132', test7.with_r7_page(test7.old132())), ('80', test7.with_r7_page(test7.spot80()))):
    for cid, c, js in rs:
        f0, (q0, b0) = frac(c, P0); f1, (q1, b1) = frac(c, P1); col = bool(re.search(r'[ab]1$', c['bekker']))
        if not (col or 'R4' in (b0, b1)): continue
        W = c['win'].W; j = min(js, key=lambda j: abs(j - q0)); L = lines_of(rules.WORK(c)); ix = [x for x, _ in L].index(c['bekker']); s = 'round 3 (used to make R3 and R4)' if cid in K3 and name == '132' else 'pilot' if name == '132' else 'spot-check'
        lo = max(0, j - g.randint(60, 120)); hi = min(len(W), j + g.randint(60, 120))
        cards.append(dict(id=cid, label=c['label'], n=c['bekker'], kind='R3' if col else 'R4', set=s, john=js, rule_stop=f0, rule_every=f1, script=[q0, b0, q1, b1], first=c['old'], live=c['cur'], sent=count(c, P1), greek=L[max(0, ix - 4):ix] + [L[ix]] + L[ix + 1:ix + 4], at=min(ix, 4), lo=lo, words=W[lo:hi], parts=[c['win'].txt(k, k + 1) for k in range(lo, hi)], more=hi < len(W)))
D = json.loads(re.search(r'const D = (\[.*?\]);\n', open(PAGE).read(), re.S).group(1)); ANS = json.load(open(os.path.dirname(KEY) + '/smith-answers.json'))
GL = [(f"{s['column']}{l['n']}", l) for b in (1, 2, 3) for s in json.load(open(f'{SD}/DA/book-{b:02d}.json'))['segments'] for l in s['greek']]
for d in D:
    if not (d['id'].endswith(('a1', 'b1')) or d['id'] == '417b10'): continue
    ix = [x for x, _ in GL].index(d['id']); flat = [(ln, t['t'], bool(P1.match(l['text'][t['o'] + len(t['t']):]))) for ln, l in GL[max(0, ix - 60):ix + 60] for t in l['tokens']]; i = s = e = next(k for k, x in enumerate(flat) if x[0] == d['id'])
    while s > 0 and not flat[s - 1][2]: s -= 1
    while not flat[e][2]: e += 1
    w = [x[1] for x in d['w']]; lo = d['w'][0][2]; pt = [x[1] + (d['w'][k + 1][0] if k + 1 < len(w) else '') for k, x in enumerate(d['w'])]
    cards.append(dict(id='DA-' + d['id'], label='DA/Smith', n=d['id'], kind='R4' if d['id'] == '417b10' else 'R3', set='Smith (asked because readers doubted the rule)', john=[ANS[d['id']]], rule_stop=d['a'][0], rule_every=None, first=None, live=None, sent=(i - s, e - s + 1), greek=[(x, l['text']) for x, l in GL[ix - 4:ix + 4]], at=4, lo=lo, words=w, parts=pt, more=True))
g.shuffle(cards); out, want, words = [], [], {}
for k, c in enumerate(cards, 1):
    e = ''.join((f'‹{c["lo"] + q}›' if (c['lo'] + q) % 5 == 0 else '') + p + ' ' for q, p in enumerate(c['parts'])); n = f"L{k:02d}"; c['key'] = n
    out.append('\n'.join([f"## {n}   {c['label'].split('/')[0]} {c['n']}{'   COLUMN START' if c['kind'] == 'R3' else ''}", ''] + [('* ' if q == c['at'] else '  ') + f'{x}  {t}' for q, (x, t) in enumerate(c['greek'])] + ['', f"Sentence count: [{c['sent'][0]}/{c['sent'][1]}]", '', '… ' + re.sub(r'\s+', ' ', e).strip() + ' …', '']))
    want.append([n, n]); words[n] = ['x'] * c['lo'] + c['words']
open(f'{RD}/packets/m1.md', 'w').write('\n'.join(out)); json.dump(want, open(f'{RD}/packets/m1.json', 'w')); json.dump(words, open(f'{RD}/words/m1.json', 'w')); json.dump(cards, open(KEY, 'w'), ensure_ascii=False)
import collections; print(len(cards), collections.Counter((c['kind'], c['set']) for c in cards), len('\n'.join(out)))
