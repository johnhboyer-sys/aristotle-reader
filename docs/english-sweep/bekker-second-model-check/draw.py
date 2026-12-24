"""60 settled numbers at random from each of eight finished audits, as blind packets: python3 -I draw.py DIST REPO RULES RESULTS READ OUT
  DIST     the live book files (sha256 as in fable/src-2026-12-11.sha256)      RULES  docs/level-columns of claude/level-space, unpacked (for the shared text cutter)
  RESULTS  each audit's result.json, as <NAME>.json (branches and commits in sources.json)
The settled place is found by the anchor phrase (`at`) in the chapter's own text, not by the audit's word number: the sessions count words a little differently. Seed: 'second-model-20261224-<NAME>'.
With a seventh argument `rest`: every disputed number not yet drawn, and those of the other session's own twelve works (own.py writes their RESULTS files) that no second model has read; pack.py makes the packets.
With `disputed`: 30 more from each, only numbers that had been in dispute (packets/<NAME>-d, key-d.json, seed '...-disputed'), none of them drawn before.
Left out: what an audit left open or gave to John, what order or a moved line fixed by hand, and lines whose English stands in another chapter."""
import json, os, random, re, subprocess, sys
DIST, REPO, LC, RES, D, O = sys.argv[1:7]; H = os.path.dirname(os.path.abspath(__file__)); REST = sys.argv[7:] == ['rest']; DIS = REST or sys.argv[7:] == ['disputed']; N = 9999 if REST else 30 if DIS else 60; DRAWN = {k for f in (['key.json', 'key-d.json'] if REST else ['key.json']) for k in json.load(open(f'{O}/{f}'))} if DIS else set(); PROD = f'{REPO}/docs/mockups/2026-11-18-word-hover/production'
WORKS = {'Meta': ('Meta', 'english', 'Metaphysics, Ross'), 'Phys': ('Phys', 'english', 'Physics, Hardie and Gaye'), 'Cael': ('Cael', 'english', 'De caelo, Stocks'), 'DA': ('DA', 'ross', 'De anima, Wallace'), 'GC': ('GC', 'english', 'Generation and Corruption, Joachim'),
         'Mete': ('Mete', 'english', 'Meteorology, Webster'), 'Rhet': ('Rhet', 'ross', 'Rhetoric, Roberts'), 'Pol': ('Pol', 'english', 'Politics, Jowett')}
co = open(f'{LC}/audit/links-other/common_o.py', encoding='utf-8').read(); i = co.index('def rebuild'); WRE = re.compile(r"[A-Za-z’'-]+"); FN = re.compile(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]"); exec(co[i:co.index('def load_units', i)])
if REST: WORKS.update({w: (w, 'english', w) for w in ('Sens', 'Mem', 'Somn', 'Insomn', 'Juv', 'MA', 'IA', 'PA', 'EE', 'MM')})
END = re.compile("[\\s)\\]\"'\u201d\u2019\u00bb\u203a>]*[.\u00b7\u0387;\u037e:]"); FNS = re.compile(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]"); os.makedirs(f'{D}/packets', exist_ok=True); KEY = {}
def disputed(r):
    """the first two readers were over two words apart, or the number went on to a deciding reader or a vote (an R7 recount of numbers they agreed on is no dispute)"""
    a = r['readers'][:2]; h = r['how']; return abs(a[0] - a[-1]) > 2 or any(w in h for w in ('third', 'three', 'vote', 'reread', 'recount', 'moved by'))
OUT = ('unsettled', 'open', 'vote: split', 'order', 'moved line', 'no Greek line', 'two, across a chapter break')
for nm, (wk, slot, title) in WORKS.items():
    R = json.load(open(f'{RES}/{nm}.json')); C = {}; books = sorted({int(r['chapter'].split('.')[0]) for r in R})
    for b in books:
        bk = json.load(open(f'{DIST}/{wk}/book-{b:02d}.json')); tops = {f"{s['id'].split(':')[1]}{s['greek'][0]['n']}" for s in bk['segments'][1:] if s['greek']}
        for ch in list(dict.fromkeys(c['chapter'] for s in bk['segments'] for c in s.get('chapterStarts') or [])):
            try: r = rebuild(bk, [ch], slot)
            except StopIteration: continue
            ids = r['greek_ids']; lines = list(dict.fromkeys(g.rsplit('.', 1)[0] for g in ids)); ends = set(); by = {}
            for g in ids: by.setdefault(g.rsplit('.', 1)[0], []).append(int(g.rsplit('.', 1)[1]))
            tok = {f"{s['id'].split(':')[1]}{l['n']}{l.get('sub', '') or ''}": [t['t'] for t in l['tokens']] for s in bk['segments'] for l in s['greek']}
            for l in lines:
                txt = r['lines'][l]; p = 0
                for k, w in enumerate(tok.get(l, tok.get(l.replace('None', ''), []))):
                    at = txt.find(w, p)
                    if at < 0: continue
                    p = at + len(w)
                    if END.match(txt[p:]): ends.add(f'{l}.{k}')
            G = []; ix = {g: k for k, g in enumerate(ids)}
            for l in lines:
                x = ix[f'{l}.{by[l][0]}']; s = x
                while s > 0 and ids[s - 1] not in ends: s -= 1
                e = x
                while e < len(ids) - 1 and ids[e] not in ends: e += 1
                G.append([l, r['lines'][l], by[l][0], [x - s, e - s + 1], l in tops or bool(re.search(r'[ab]1$', l))])
            C[f'{b}.{ch}'] = dict(words=r['words'], raw=r['english_raw'], wstart=r['wstart'], wend=r['wend'], greek=G)
    pool, skip = [], {}
    def no(why): skip[why] = skip.get(why, 0) + 1
    for r in R:
        k = r['chapter']; c = C.get(k)
        if r['how'] in OUT or r.get('card'): no('open, for John, or set by hand'); continue
        if not c or r['n'] not in [g[0] for g in c['greek']]: no('its English is in another chapter'); continue
        rx = re.compile(r'\s+'.join(re.escape(w) for w in FNS.sub('', r['at']).split())); hit = [m.start() for m in rx.finditer(c['raw'])]
        if len(hit) != 1: no('phrase not found once in its chapter'); continue
        o = hit[0]; i = next((z for z, e in enumerate(c['wend']) if e > o), None); pool.append(dict(r, i=i))
    if DIS: pool = [r for r in pool if (disputed(r) or r.get('dispute')) and not r.get('top') and f"{nm} {r['n']}" not in DRAWN and not next(g[4] for g in C[r['chapter']]['greek'] if g[0] == r['n'])]
    sfx = '-r' if REST else '-d' if DIS else ''; g = random.Random(f'second-model-20261224-{nm}' + ('-rest' if REST else '-disputed' if DIS else '')); pick = g.sample(pool, min(N, len(pool))); pick.sort(key=lambda r: [x['n'] for x in R].index(r['n'])); out = []; want = []
    for r in pick:
        c = C[r['chapter']]; W = c['words']; L = [x[0] for x in c['greek']]; j = L.index(r['n']); top = c['greek'][j][4]; q = 120 if top or r.get('script_rule') in ('R4', 'R5') or r['rule'] in ('R4', 'R5') else 65
        lo = max(0, r['i'] - g.randint(q, q + 70)); hi = min(len(W), r['i'] + g.randint(q, q + 70)); e, p = '', c['wstart'][lo]; first = c['greek'][j][2]
        for z in range(lo, hi): e += c['raw'][p:c['wstart'][z]] + (f'‹{z}›' if z % 5 == 0 else ''); p = c['wstart'][z]
        e += c['raw'][p:c['wend'][hi - 1]]; s = c['greek'][j][3]; note = ('   COLUMN START' if top else '') + (f'   CHAPTER OPENS INSIDE THIS LINE, {first} words in' if first else '')
        block = '\n'.join([f"## {r['n']}   ({r['chapter']}){note}", ''] + [('* ' if z == j else '  ') + f'{L[z]}  {c["greek"][z][1]}' for z in range(max(0, j - 5), min(len(L), j + 5))] + ['', f'Sentence count: [s {s[0]}/{s[1]}]', '', ('… ' if lo else '') + e + (' …' if hi < len(W) else ''), ''])
        out.append(block); want.append(r['n']); KEY[f'{nm} {r["n"]}'] = dict(work=nm, n=r['n'], chapter=r['chapter'], i=r['i'], words=' '.join(W[r['i']:r['i'] + 6]), rule=r['rule'], script_rule=r.get('script_rule'), how=r['how'], top=top, opens=j == 0, readers=r.get('readers'), disputed=disputed(r) or bool(r.get('dispute')), greek=c['greek'][j][1], block=block)
    f = f'{D}/packets/{nm}{sfx}'; open(f + '.md', 'w').write(f'# {title}\n\n' + '\n'.join(out)); chs = {n: KEY[f'{nm} {n}']['chapter'] for n in want}
    json.dump(dict(want=want, chapter=chs, words={k: C[k]['words'] for k in chs.values()}), open(f + '.json', 'w')); print(f'{nm}: {len(R)} numbers, {len(pool)} to draw from, left out {skip}; packet {os.path.getsize(f + ".md")} bytes; column starts {sum(KEY[f"{nm} {n}"]["top"] for n in want)}, chapter openings {sum(KEY[f"{nm} {n}"]["opens"] for n in want)}')
json.dump(KEY, open(f'{O}/key{"-r" if REST else "-d" if DIS else ""}.json', 'w'), ensure_ascii=False, indent=0)
