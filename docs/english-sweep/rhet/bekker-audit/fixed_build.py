"""Do the audit's texts and places hold in a build with the corrected book starts (claude/rhetoric-book-starts)? python3 -I fixed_build.py DIST OUTROOT HERE LEVEL_COLUMNS_DIR
Every chapter's words must be the same, and the Greek line must be in the same chapter. Also counts the numbers whose word stands in another column's piece of English."""
import json, os, re, sys, collections
D, O, H, LC = sys.argv[1:5]
def part(src, s, e): i = src.index(s); return src[i:src.index(e, i)]
co = open(f'{LC}/audit/links-other/common_o.py', encoding='utf-8').read(); exec(part(co, 'WRE = ', '# key ->')); exec(part(co, 'def rebuild', 'def load_units'))
B = {b: json.load(open(f'{D}/Rhet/book-{b:02d}.json')) for b in (1, 2, 3)}; bad = 0
for s in ('ross', 'english'):
    C = json.load(open(f'{O}/{s}/chapters.json')); R = json.load(open(f'{H}/{s}/result.json')) if os.path.exists(f'{H}/{s}/result.json') else []; n = 0
    for k, c in C.items():
        b, ch = k.split('.'); r = rebuild(B[int(b)], [ch], s); n += len(r['words'])
        if r['words'] != c['words']: bad += 1; i = next((i for i, (x, y) in enumerate(zip(r['words'], c['words'])) if x != y), min(len(r['words']), len(c['words']))); print(s, k, 'words differ at', i, r['words'][i - 3:i + 5], c['words'][i - 3:i + 5], len(r['words']), len(c['words']))
        g = {l.rsplit('.', 1)[0] for l in r['greek_ids']}; m = {x[0] for x in c['greek']}
        if g != m: print(s, k, 'Greek lines differ:', sorted(g ^ m))
    seg = collections.defaultdict(list)                     # chapter -> the column of each word
    for b in B:
        cur = None
        for x in B[b]['segments']:
            col = x['id'].split(':')[1]; v = x.get(s) or []
            if s == 'ross':
                for p in v: seg[f"{b}.{p['chapter']}"] += [col] * len(WRE.findall(FN.sub('', p['text'])))
            elif v:
                cs = [(q['engOffset'], q['chapter']) for q in x.get('chapterStarts') or []]; at = [0] + [o for o, _ in cs] + [len(v['text'])]; ks = [cur] + [q for _, q in cs]
                for a, z, q in zip(at, at[1:], ks):
                    if q: seg[f'{b}.{q}'] += [col] * len(WRE.findall(FN.sub('', v['text'][a:z])))
                if cs: cur = cs[-1][1]
    assert all(len(seg[k]) == len(C[k]['words']) for k in C) or bad, [k for k in C if len(seg[k]) != len(C[k]['words'])]
    off = [(r['n'], seg[r['chapter']][r['i']]) for r in R if seg[r['chapter']][r['i']] != re.match(r'\d+[ab]', r['n']).group()]
    print(s, n, 'words;', len(R), 'places;', len(off), 'on a word the site files under another column', len([x for x in off if re.fullmatch(r"\d+[ab]1", x[0])]), "of them a column start")
print('texts the same' if not bad else f'{bad} chapters differ'); sys.exit(bool(bad))
