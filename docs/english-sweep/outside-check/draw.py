"""The outside check: python3 draw.py REPO DIST KEYDIR      writes read/batch-NN.txt here, and KEYDIR/key.json, which stays out of the repo until both outside readers have answered.
  REPO   a checkout with the commits in sources.json fetched (and claude/level-space, for the text cutter)      DIST  the live book files, <Work>/book-NN.json (sha256 in dist.sha256; from https://aristotle-data.johnhboyer.com/<Work>/)
The key can be made again from this script alone: same commits, same files, same seed, same bytes.

300 settled numbers, half from those the first two readers agreed on, half from those that went on to a deciding reader, a recount or a vote; and 40 lines John ruled on by tap, from the works he has tapped. Shuffled together and numbered 001 to 340.
Left out: Ostwald (in copyright) and Rackham (gated here); the works not settled yet; every number that waits on John: R3, R4 or R5 where a reader thinks another word better, and an R6 place cut off from a short opener by a comma;
what an audit left open or set by hand; lines whose English stands in another chapter; lines in which a chapter opens, or where the English divides the chapter elsewhere; and what this session's second readings recorded or left contested."""
import collections, glob, hashlib, json, os, random, re, subprocess, sys
import yaml
REPO, DIST, KEY = sys.argv[1:4]; H = os.path.dirname(os.path.abspath(__file__)); SEED = 'outside-20261224'; HALF, TAPS, SIZE = 150, 40, 20; os.makedirs(KEY, exist_ok=True); os.makedirs(f'{H}/read', exist_ok=True)
SRC = json.load(open(f'{H}/sources.json')); show = lambda c, p: subprocess.run(['git', '-C', REPO, 'show', f'{c}:{p}'], capture_output=True, text=True, check=True).stdout
common = show('c0ba3d67ba740a347c5e633a294ea143a153e21e', 'docs/level-columns/audit/links-other/common_o.py'); WRE = re.compile(r"[A-Za-z’'-]+"); FN = re.compile(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]"); exec(common[common.index('def rebuild'):common.index('def load_units')])
END = re.compile("[\\s)\\]\"'\u201d\u2019\u00bb\u203a>]*[.\u00b7\u0387;\u037e:]"); FIELDS = ('better', 'reader_word', 'rule_word', 'rules_word', 'other', 'both', 'readers_better', 'r3', 'objections')
SETTLED = re.compile(r'open|unsettled|split|by hand|order|moved line|no English|no Greek|chapter|seam|on the Greek|phrase|not one place'); PLAIN = {'two', 'two agree', 'all agree', 'two, and three readings', 'end check'}
def words(v):
    if isinstance(v, bool) or v is None: return []
    if isinstance(v, int): return [v]
    if isinstance(v, dict): return [v['i']] if 'i' in v else [w for z in v.values() for w in words(z)]
    return [w for z in v for w in words(z)] if isinstance(v, list) else []
def chapters(r):
    """each chapter of the translation, cut as the live files have it: its English, and its Greek lines with [line, text, first word kept, place of its first word in the Greek sentence, column start]"""
    C = {}
    for f in sorted(glob.glob(f"{DIST}/{r['work']}/book-*.json")):
        bk = json.load(open(f)); b = int(f[-7:-5]); tops = {f"{s['id'].split(':')[1]}{s['greek'][0]['n']}" for s in bk['segments'][1:] if s['greek']}; tok = {f"{s['id'].split(':')[1]}{l['n']}{l.get('sub', '') or ''}": [t['t'] for t in l['tokens']] for s in bk['segments'] for l in s['greek']}
        for ch in dict.fromkeys(c['chapter'] for s in bk['segments'] for c in s.get('chapterStarts') or []):
            try: u = rebuild(bk, [ch], r['slot'])
            except StopIteration: continue
            ids = u['greek_ids']; by = {}; ends = set()
            for g in ids: by.setdefault(g.rsplit('.', 1)[0], []).append(int(g.rsplit('.', 1)[1]))
            for l in by:
                p = 0
                for k, w in enumerate(tok.get(l, tok.get(l.replace('None', ''), []))):
                    at = u['lines'][l].find(w, p)
                    if at < 0: continue
                    p = at + len(w)
                    if END.match(u['lines'][l][p:]): ends.add(f'{l}.{k}')
            ix = {g: k for k, g in enumerate(ids)}; G = []
            for l in by:
                x = ix[f'{l}.{by[l][0]}']; s = e = x
                while s > 0 and ids[s - 1] not in ends: s -= 1
                while e < len(ids) - 1 and ids[e] not in ends: e += 1
                G.append((l.replace('None', ''), u['lines'][l], by[l][0], x - s, e - s + 1, l in tops or bool(re.search(r'[ab]1$', l))))
            C[f'{b}.{ch}'] = (u, G)
    return C
CONTESTED = set(); M = f'{H}/../bekker-second-model-check/moves'; NAME = {'DA': 'DA-Wallace', 'Rhet': 'Rhet-Roberts', 'Pol': 'Pol-Jowett'}
for f in glob.glob(f'{M}/*.json'):
    d = json.load(open(f)); CONTESTED |= {f"{NAME.get(d['work'], d['work'])} {x['n']}" for k in ('record', 'stay') for x in d[k]} | {f"{NAME.get(d['work'], d['work'])} {x['n']}" for x in d['move'] if x['close']}
g = random.Random(SEED); agreed, hard, taps, POOL = [], [], [], {}
for r in SRC:
    X = [x for x in json.loads(show(r['commit'], r['result'])) if x.get('work', r['work']) == r['work']]; at = {str(e['bekker']): e['at'] for e in yaml.safe_load(show(r['commit'], r['anchors']))} if 'anchors' in r else {}
    C = chapters(r); J = json.loads(show(r['commit'], os.path.dirname(r['result']) + '/johns-answers.json')) if r['id'] == 'DA-Smith' else {}; TWO = {(q['label'].split('/')[0], q['n']): q for q in json.loads(show(r['commit'], 'docs/english-sweep/bekker-audit-organon/johns-taps.json')) if len(q['js']) > 1} if 'organon' in r['result'] else {}; a, h, t, out = [], [], [], collections.Counter()
    for x in X:
        k = f"{r['id']} {x['n']}"; ch = '.'.join(x['chapter'].split('.')[-2:]); c = C.get(ch)
        if not c or x['n'] not in [q[0] for q in c[1]]: out['English in another chapter'] += 1; continue
        u, G = c; j = [q[0] for q in G].index(x['n']); top = G[j][5]; john = x['how'] == 'John' or x['n'] in J
        phrase = FN.sub('', x.get('at') or at.get(x['n'], '')).split(); hit = [m.start() for m in re.finditer(r'\s+'.join(re.escape(w) for w in phrase), u['english_raw'])] if phrase else []
        if len(hit) != 1: out['phrase not found once in its chapter'] += 1; continue
        i = next(z for z, e in enumerate(u['wend']) if e > hit[0]); it = dict(id=r['id'], n=x['n'], chapter=ch, j=j, i=i, rule=x['rule'] if x['rule'] != 'John' else x.get('script_rule'), how=x['how'], top=top)
        if i == 0 < j or i < 25 and j > 2 or len(u['words']) - i < 12 and j < len(G) - 3 or len(u['words']) - i < 3: out['the English divides the chapter elsewhere'] += 1; continue      # the passage would begin or end at the place itself
        if G[j][2] or j == 0: out['a chapter opens in it'] += 1; continue
        if john and (r['id'], x['n']) in TWO:      # John accepted two words; the other one, by its distance from the settled one
            q = TWO[r['id'], x['n']]; me = next(z for z, w in enumerate(q['words']) if WRE.findall(w)[:3] == u['words'][i:i + 3]); it['also'] = [i + v - q['js'][me] for z, v in enumerate(q['js']) if z != me]
        if john: t.append(k); POOL[k] = (it, u, G, r); continue
        if SETTLED.search(x['how']) or k in CONTESTED: out['open, by hand or contested'] += 1; continue
        if (top or x['rule'] in ('R3', 'R4', 'R5')) and (x.get('card') or 'R3' in x['how'] or x.get('r3') == 'both' or any(abs(w - x['i']) > 2 for q in FIELDS for w in words(x.get(q)))): out['waits on John: R3, R4, R5'] += 1; continue
        before = u['english_raw'][max(0, u['wstart'][i] - 60):u['wstart'][i]]; m = re.search(r'(?:^|[.;:?!—)])([^.;:?!—]*),\s*$', before)
        if x['rule'] == 'R6' and m and len(m[1].split()) <= 6: out['waits on John: R6 short opener'] += 1; continue
        rd = x.get('readers') or list((x.get('readings') or {}).values())[:2] if not isinstance(x.get('readings'), dict) else [x['readings'].get('a'), x['readings'].get('b')]; rd = [w for w in rd[:2] if isinstance(w, int)]
        (a if x['how'] in PLAIN and (len(rd) < 2 or abs(rd[0] - rd[1]) <= 2) else h).append(k); POOL[k] = (it, u, G, r)
    q = r['take']; nh = min(len(h), q - q // 2 if q % 2 == 0 or g.random() < .5 else q // 2); hard += g.sample(h, nh); agreed += g.sample(a, q - nh); taps += t; print(f"{r['id']}: {len(X)} numbers, {len(a)} agreed, {len(h)} once disputed, {len(t)} tapped; left out {dict(out)}")
left = lambda pool, have: sorted(set(pool) - set(have))
big = {r['id'] for r in SRC if r['take'] >= 8}; isagreed = lambda k: POOL[k][0]['how'] in PLAIN
for lst, want, test in ((hard, HALF, False), (agreed, HALF, True)):      # made up to 150 each from the larger works
    rest = [k for k in sorted(POOL) if POOL[k][0]['id'] in big and k not in hard and k not in agreed and k not in taps and isagreed(k) == test]
    if len(lst) < want: lst += g.sample(rest, want - len(lst))
    while len(lst) > want: lst.pop(g.randrange(len(lst)))
john = g.sample(sorted(taps), TAPS); mix = [(k, 'agreed') for k in agreed] + [(k, 'disputed') for k in hard] + [(k, 'john') for k in john]; g.shuffle(mix); key, blocks = {}, []
for z, (k, kind) in enumerate(mix, 1):
    it, u, G, r = POOL[k]; W, raw, i, j = u['words'], u['english_raw'], it['i'], it['j']; stop = lambda p: re.search(r'[.;:?!]["\'”’)\]]*\s+$', raw[:u['wstart'][p]][-6:])
    s = i
    while s > 0 and not stop(s): s -= 1
    e = i + 1
    while e < len(W) and not stop(e): e += 1
    k_, n_ = G[j][3:5]; cap = 340 if it['top'] else 190      # the whole Greek sentence should have its English in the passage: about two English words to a Greek one
    lo = max(0, i - cap, min(s - g.randint(3, 25), i - g.randint(45, 95), i - 2 * k_ - g.randint(10, 35))); hi = min(len(W), i + cap, max(e + g.randint(3, 25), i + g.randint(45, 95), i + 2 * (n_ - k_) + g.randint(10, 35))); t, p = '', u['wstart'][lo]
    for q in range(lo, hi): t += raw[p:u['wstart'][q]] + (f'‹{q - lo}›' if (q - lo) % 10 == 0 else ''); p = u['wstart'][q]
    t = ' '.join((t + raw[p:u['wend'][hi - 1]]).split()); no = f'{z:03d}'; top_, end_ = max(0, j - 3), j
    if it['top']:      # rule 3 needs the whole Greek sentence
        while top_ and G[top_][3] and G[top_][4] == G[j][4] or top_ > j: top_ -= 1
        while end_ < len(G) - 1 and G[end_ + 1][3] and G[end_ + 1][3] > G[end_][3] and G[end_ + 1][4] == n_: end_ += 1
    key[no] = dict(it, kind=kind, title=r['title'], lo=lo, word=i - lo, also=[w - lo for w in it.get('also', [])], words=W[lo:hi], greek=G[j][1])
    blocks.append('\n'.join([f"## {no}   {r['title']}, line {it['n']}" + ('   COLUMN START' if it['top'] else ''), ''] + [('> ' if q == j else '  ') + f'{G[q][0]}  {G[q][1]}' for q in range(top_, min(len(G), max(j + 4, end_ + 1)))] + ['', f"The marked line's first word is number {G[j][3]}, counting from 0, of the {G[j][4]} words of its Greek sentence.", '', ('… ' if lo else '') + t + (' …' if hi < len(W) else ''), '']))
for f in glob.glob(f'{H}/read/batch-*.txt'): os.remove(f)
for b in range(0, len(blocks), SIZE): open(f'{H}/read/batch-{b // SIZE + 1:02d}.txt', 'w').write(f'Batch {b // SIZE + 1} of {-(-len(blocks) // SIZE)}: numbers {b + 1:03d} to {min(b + SIZE, len(blocks)):03d}\n\n' + '\n'.join(blocks[b:b + SIZE]))
body = json.dumps(key, ensure_ascii=False, indent=0, sort_keys=True); open(f'{KEY}/key.json', 'w').write(body); print('\n', collections.Counter(v['kind'] for v in key.values()), 'by rule', collections.Counter(v['rule'] for v in key.values())); print('taps', len(taps), collections.Counter(v['id'] for v in key.values() if v['kind'] == 'john'))
print(collections.Counter(v['id'] for v in key.values() if v['kind'] != 'john')); print('key sha256', hashlib.sha256(body.encode()).hexdigest())
