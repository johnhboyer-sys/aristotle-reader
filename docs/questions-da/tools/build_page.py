#!/usr/bin/env python3
"""page/questions.json from final/questions.json and base.json. Marks the quoted words on their lines; refuses a quotation it cannot place."""
import importlib.util, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)) + '/..'
sp = importlib.util.spec_from_file_location('check', H + '/tools/check.py'); ck = importlib.util.module_from_spec(sp); sp.loader.exec_module(ck)
BASE, IX = ck.BASE, ck.IX; Q = json.load(open(H + '/final/questions.json', encoding='utf-8'))
c = ck.C(); ck.final(Q, c)
if c.e: print(*c.e, sep='\n'); sys.exit(f'{len(c.e)} errors; no page written')
import unicodedata
G = lambda s: unicodedata.normalize('NFC', s).replace("'", '’').replace('ʼ', '’').replace('᾽', '’')
GR = [(m.group(), i, m.start(), m.end()) for i, r in enumerate(BASE) for m in re.finditer(r'[^\W\d_]+’?', G(r['gr']))]
EN = [(m.group(), i, m.start(), m.end()) for i, r in enumerate(BASE) for m in re.finditer(r'[a-z0-9]+', r['en'].lower())]
def place(T, q, i, slack):
    best = None
    for k in range(len(T)):
        if abs(T[k][1] - i) <= slack and [t[0] for t in T[k:k + len(q)]] == q and (best is None or abs(T[k][1] - i) < abs(T[best][1] - i)): best = k
    if best is None: return None
    out = {}
    for w, l, a, z in T[best:best + len(q)]: out[l] = [out.get(l, [a])[0], z]
    return [[l, *v] for l, v in out.items()]
def slim(r, keys):
    o = {k: r[k] for k in keys if r.get(k)}; i = IX[r['line']]
    g = place(GR, ck.words(r['gr']), i, 0); assert g, r
    o['hg'] = g
    if not r.get('en_ours'):
        e = place(EN, ck.ew(r['en']), i, 2); assert e, r; o['he'] = e
    return o
opening = lambda q: IX[q['raised'][0]['from']] <= IX['403b19']
out = []
for q in Q:
    out.append({**{k: q[k] for k in ('id', 'q', 'theme', 'short', 'status', 'sure')}, 'main': q['main'], 'opening': opening(q), 'undecided': q.get('undecided', ''), 'open_words': q.get('open_words', ''), 'differed': q.get('differed', ''),
      'scholars': q.get('scholars', []), 'see': q.get('see', []),
      'raised': [slim(r, ('from', 'to', 'gr', 'en', 'en_ours', 'how')) for r in q['raised']], 'views': [slim(r, ('from', 'to', 'who', 'said', 'reply')) for r in q['views']],
      'answers': [slim(r, ('from', 'to', 'says', 'part')) for r in q['answers']]})
def curl(t):
    t = re.sub(r"(^|[\s(\[—“])'(?=\S)", r'\1‘', t).replace("'", '’'); t = re.sub(r'(^|[\s(\[—‘])"(?=\S)', r'\1“', t).replace('"', '”')
    return re.sub(r'‘([^‘’]{2,}?)’(?!\w)', r'“\1”', t)
for q in out:
    for f in ('q', 'short', 'undecided', 'open_words', 'differed'): q[f] = curl(q[f])
    for f in ('views', 'answers'):
        for x in q[f]:
            for g in ('who', 'said', 'reply', 'says'):
                if g in x: x[g] = curl(x[g])
ids = {q['id'] for q in out}; bad = [(q['id'], s) for q in out for s in q['see'] if s not in ids]
if bad: sys.exit(f'see: {bad}')
TH = ['What the soul is', 'Soul and body', 'Parts and powers', 'How to study the soul', 'Does the soul move?', 'Is the soul made of elements?', 'Food and growth', 'Perceiving', 'The five senses', 'Imagination', 'Mind', 'What moves animals']
json.dump({'themes': TH, 'q': out, 'lines': [{'i': r['id'], 'l': r['loc'], 'b': r['b'], 'c': r['ch'], 'g': r['gr'], 'e': r['en']} for r in BASE]}, open(H + '/page/questions.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(out), 'questions,', c.quotes, 'quotations checked,', os.path.getsize(H + '/page/questions.json') // 1024, 'KB;', sum(q['main'] for q in out), 'main,', sum(q['opening'] for q in out), 'opening')
from collections import Counter; print(Counter(q['status'] for q in out))
