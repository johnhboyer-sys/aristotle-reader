"""John's own taps for these translations, as words of the book. python3 taps.py LC AUDIT ANCHORS   -> johns-taps.json   (needs PyYAML)
LC: docs/level-columns of claude/level-space. AUDIT: the folder with every translation's book.json. ANCHORS: sources/ of claude/level-space.
Owen (Topics, Refutations) and Butcher: round 3, the pilot, the spot-check, the critique and the R7 page, the latest answer first; checked against the anchors
that branch wrote from them. Taylor: his two first pages (artifacts Aeem3w3ghHWBrSk2iDgZSU and T7s6Z4nLM26mUWXm85qPsy, read 2026-12-24), as the words he tapped."""
import json, os, re, sys, yaml
LC, AU, SRC = sys.argv[1:4]; H = os.path.dirname(os.path.abspath(__file__)); WRE = re.compile(r"[A-Za-z’'-]+"); FN = re.compile(r"\[\^[^\]]+\]|\[\s*\d+\s*\]")
low = lambda s: [w.lower().replace('’', "'") for w in WRE.findall(FN.sub('', s))]
J = lambda p: json.load(open(f'{LC}/{p}'))
def D(p): h = open(f'{LC}/{p}').read(); return {d['id']: d for d in json.JSONDecoder().raw_decode(h[h.index('const D = ') + 10:])[0]}
KEY = {'Top/Owen': 'Top-owen', 'SE/Owen': 'SE-owen', 'Poet/Butcher': 'Poet-butcher'}; B = {}
def book(k): return B.setdefault(k, json.load(open(f'{AU}/{k}/book.json')))
def find(k, words):
    out = []
    for b, d in book(k).items():
        L = [w.lower().replace('’', "'") for w in d['words']]; out += [(b, i) for i in range(len(L) - len(words) + 1) if L[i] == words[0] and L[i:i + len(words)] == words]
    return out
def after(d, r, method=None):
    """the words from the tapped place on"""
    t, m = '', {}
    for s in d['seg']:
        if 'm' in s: m[s['m']] = len(t)
        else: t += s['t'] + ' '
    if r['choice'] in m: return low(t[m[r['choice']]:])
    w = [x.start() for x in re.finditer(r'\S+', t)]; return low(t[w[r['word']]:])
out = {}
D3, S3, K3 = D('taylor-page-3/index.v4.html'), J('taylor-page-3/db-snapshot.json'), J('taylor-page-3/answer-key.json')
for i, k in K3.items():
    if k['translation'] in KEY and S3[i]['choice'] != 'both': out[KEY[k['translation']], i.split('-')[1]] = [('words', after(D3[i], S3[i])[:14])]
DP, SP, KP = D('rules-pilot/index.full.html'), J('rules-pilot/db-snapshot.json'), J('rules-pilot/key.json')
for i, k in KP.items():
    if k['label'] in KEY: out[KEY[k['label']], i.split('-')[1]] = [('words', after(DP[i], SP[i])[:14])]
def at(key, n, pos):                                # a word counted in the line's chapter
    for b, d in book(key).items():
        for l, _, _, ch in d['greek']:
            if l == n: return ('at', b, d['base'][ch] + pos)
T, K = J('apply/spotcheck/taps.json'), J('apply/spotcheck/key.json')
for i, k in K.items():
    if k['label'] in KEY:
        r = T[i]; o = r['final']['accept_offsets'] if 'final' in r else [0] if r.get('choice') == 'A' else [r['word'] - min(40, k['pos'])] if 'word' in r else [x['words_after_tick'] for x in r['accept']]
        out[KEY[k['label']], k['bekker']] = [at(KEY[k['label']], k['bekker'], k['pos'] + q) for q in o]
T, K = J('apply/r7/taps.json'), J('apply/r7/key.json')
for i, k in K.items():
    if k['label'] in KEY: out[KEY[k['label']], k['bekker']] = [at(KEY[k['label']], k['bekker'], k[T[i]['choice']])]
TAY = {'Cat-taylor': {'10b15': 'the unjust is contrary to the just', '12a15': 'many other things; yet it is not', '12a30': 'is deprived of it, when it by no means', '13b25': 'naturally adapted to have them, both are false', '2a15': 'that are denominated primary essences',
 '2b30': 'species and genera alone among the rest', '3a15': 'in a certain man. Farther still, of those', '4a15': 'white and black; nor is an action', '5b20': 'things homogeneous. The reference therefore', '7a10': 'rudders; and hence they do not reciprocate',
 '7b20': 'the double not existing, the half is not', '8a15': 'second essences. For it is true, indeed', '9a10': 'is with more difficulty removed', '9b30': 'according to them certain quales', '10a15': 'is said to be a certain quale, and also a right line',
 '11b15': 'are asserted of these. What has been said', '12a5': 'and it is necessary that either health or disease', '12b25': 'the sight of blindness. That things also', '13a35': 'again see; nor being bald again possess', '13b30': 'and Socrates is not ill, that when he exists',
 '1a25': 'cannot exist without that in which it is', '3a10': 'that no one of them is in a subject is evident', '5a35': 'assumed. Hence there will not be', '6a30': 'of the above-mentioned particulars, each of them is said to be equal', '6b30': 'the master of a servant. The double also', '7a5': 'the wing of that which is winged; and'},
 'Int-taylor': {'16a26': 'Thus in the word Epaktrokeles, keles', '16b33': 'but not by itself, as we have before', '17a9': 'afterwards negation. But all the rest', '19a7': 'But these things are impossible', '19b30': 'is not are added to the just', '23a21': 'From what has been said, therefore, it is evident, that a thing which is from necessity',
 '16a29': 'something, such as the sounds of beasts', '16b11': 'I do not, however, call is not well', '17a20': 'that he speaks from deliberate intention', '17b16': 'man is every animal. I say', '18a13': 'signifies one thing of one, either universal', '18b9': 'subsists casually, does not more subsist',
 '23a32': 'is unjust. Which of these is contrary', '23b27': 'is not good. Farther still'}}
for k, v in TAY.items():
    for n, s in v.items(): out[k, n] = [('words', low(s))]
res, bad = [], 0
for (k, n), v in sorted(out.items()):
    js = []
    for x in v:
        if x[0] == 'at': js.append((x[1], x[2])); continue
        m = len(x[1])
        while not (h := find(k, x[1][:m])) and m > 4: m -= 1
        if len(h) != 1: print('??', k, n, x[1], h); bad += 1
        js += h[:1]
    if not js: continue
    b = js[0][0]; W = book(k)[b]['words']; line = f"{SRC}/{ {'Top-owen': 'top-owen', 'SE-owen': 'se-owen', 'Poet-butcher': 'poet-butcher'}.get(k)}/anchors.yaml"; note = None
    if os.path.exists(line):
        e = next((e for e in yaml.safe_load(open(line)) if str(e['bekker']) == n), None); h = find(k, low(e['at'])) if e else []
        if not e or not any(q in js for q in h): note = (e and e['at'][:60], h)
    res.append(dict(key=k, n=n, book=int(b), js=[j for _, j in js], words=[' '.join(W[j:j + 7]) for _, j in js]))
    if note: print('level-space has it elsewhere:', k, n, res[-1]['js'], res[-1]['words'], note)
json.dump(res, open(f'{H}/johns-taps.json', 'w'), ensure_ascii=False, indent=0)
import collections; print(len(res), collections.Counter(x['key'] for x in res), 'not found', bad)
for x in res:
    t = next((t for t in json.load(open(f"{AU}/{x['key']}/ticks.json")) if t['bekker'] == x['n']), None)
    if t is None: print('no such number in the set:', x['key'], x['n'])
    else: x['d'] = None if t['rules'] is None else min(abs(t['rules'] - j) for j in x['js']); x['dn'] = min(abs((t['now'] if t['now'] is not None else 10**6) - j) for j in x['js'])
for k in collections.Counter(x['key'] for x in res): v = [x for x in res if x['key'] == k and 'd' in x]; print(k, len(v), 'script within 2 of him', sum(x['d'] is not None and x['d'] <= 2 for x in v), '; the site now', sum(x['dn'] <= 2 for x in v))
