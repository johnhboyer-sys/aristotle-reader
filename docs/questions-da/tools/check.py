#!/usr/bin/env python3
"""Checks a reader's files. usage: python3 -I check.py [--base base.json] file.json ...   |   --selftest
Passages (B-CC.json): fields, every line covered in order, every quotation at its line. Questions (questions-*.json): fields, quotations."""
import json, os, re, sys, unicodedata, copy
HERE = os.path.dirname(os.path.abspath(__file__))
def base():
    for p in (HERE + '/base.json', HERE + '/../base.json'):
        if os.path.exists(p): return json.load(open(p, encoding='utf-8'))
    sys.exit('no base.json')
BASE = base(); IX = {r['id']: i for i, r in enumerate(BASE)}
DOES = {'raises a question','reports a view','objects','argues','defines','draws a distinction','answers','sums up','digresses','states','sets the plan'}
VOICE = {'own','asks','reported','supposed','tentative'}; TAKEN = {'accepted','accepted in part','rejected','not judged here'}
HOW = {'asks','puzzle','sets as a task','against an opponent','left standing'}; TO = {'back','ahead','other work'}; PART = {'whole','part','leans'}
THEMES = {'How to study the soul','What the soul is','Soul and body','Parts and powers','Does the soul move?','Is the soul made of elements?','Food and growth','Perceiving','The five senses','Imagination','Mind','What moves animals'}
STATUS = {'answered','answered in part','open here','left open','put off'}; SURE = {'high','medium','low'}
def words(s):
    """Greek words with accents kept; punctuation, brackets and editors' signs dropped."""
    s = unicodedata.normalize('NFC', s).replace("'", '’').replace('ʼ', '’').replace('᾽', '’')
    return re.findall(r'[^\W\d_]+’?', s)
W = [words(r['gr']) for r in BASE]
FLAT = [(w, i) for i, ws in enumerate(W) for w in ws]; FIRST = {}
for k, (w, i) in enumerate(FLAT): FIRST.setdefault(i, k)
def quote_at(line, gr):
    """None if the words stand in the text, together, beginning on the line; else what is wrong."""
    if line not in IX: return f'no line {line!r}'
    q = words(gr)
    if not q: return 'empty quotation'
    if '…' in gr or '...' in gr: return 'dots in a quotation'
    i = IX[line]; n = 0
    for k in range(FIRST.get(i, 0), FIRST.get(i, 0) + len(W[i])):
        if [w for w, _ in FLAT[k:k+len(q)]] == q and BASE[FLAT[min(k+len(q), len(FLAT))-1][1]]['b'] == BASE[i]['b']: return None
    near = [BASE[FLAT[k][1]]['id'] for k in range(max(0, FIRST.get(i,0)-120), min(len(FLAT), FIRST.get(i,0)+120)) if [w for w, _ in FLAT[k:k+len(q)]] == q]
    return f'«{gr}» does not begin on {line}' + (f'; it stands at {near[0]}' if near else ' or near it')
def ew(t): return re.findall(r'[a-z0-9]+', t.lower())
EF = [(w, i) for i, r in enumerate(BASE) for w in ew(r['en'])]
def english_at(line, en):
    q = ew(en); i = IX.get(line)
    if len(q) < 3 or i is None: return f'English too short or no line: «{en}»'
    if any([w for w, _ in EF[k:k+len(q)]] == q for k in range(len(EF)) if abs(EF[k][1] - i) <= 2): return None
    return f'English «{en}» is not in Smith at {line}'
def final(d, c):
    ids = set()
    for n, q in enumerate(d):
        at = f"#{n+1} {q.get('id')}"; c.text(at, q, 'id', 'q', 'short'); c.one(at, 'theme', q.get('theme'), THEMES); c.one(at, 'status', q.get('status'), {'answered','answered in part','left open','put off'}); c.one(at, 'sure', q.get('sure'), SURE); c.one(at, 'main', q.get('main'), {True, False})
        if q.get('id') in ids: c.bad(at, 'id used twice')
        ids.add(q.get('id'))
        if len(q.get('q', '').split()) > 24: c.bad(at, 'question too long')
        if len(q.get('short', '').split()) > 44: c.bad(at, 'short too long')
        if not q.get('raised'): c.bad(at, 'raised nowhere')
        if q.get('status', '').startswith('answered') != bool([a for a in q.get('answers', []) if a.get('part') != 'leans' or q['status'] == 'answered in part']): c.bad(at, 'status and answers do not fit')
        if q.get('status') == 'answered in part' and not q.get('undecided'): c.bad(at, 'answered in part, and nothing undecided')
        if q.get('a') is None and q.get('b') is None and not q.get('added'): c.bad(at, 'from neither reader')
        for f in ('raised', 'views', 'answers'):
            for r in q.get(f, []):
                sp = c.span(f'{at} {f}', r)
                if not sp: continue
                c.q(f'{at} {f}', r.get('line'), r.get('gr'), *sp, top=16)
                if not r.get('en'): c.bad(f'{at} {f}', 'no English')
                elif not r.get('en_ours'):
                    m = english_at(r.get('line'), r['en']); c.quotes += 1
                    if m: c.bad(f'{at} {f}', m)
                if f == 'raised': c.one(at, 'how', r.get('how'), HOW)
                if f == 'answers': c.one(at, 'part', r.get('part'), PART); c.text(at, r, 'says')
                if f == 'views':
                    c.text(at, r, 'who', 'said')
                    if r.get('reply'): c.q(f'{at} reply', r.get('reply_line'), r.get('reply_gr'), top=16)
class C:
    def __init__(s): s.e = []; s.quotes = 0
    def bad(s, at, m): s.e.append(f'{at}: {m}')
    def one(s, at, f, v, allowed):
        if v not in allowed: s.bad(at, f'{f} is {v!r}')
    def text(s, at, o, *fs):
        for f in fs:
            if not isinstance(o.get(f), str) or not o[f].strip(): s.bad(at, f'{f} is empty')
    def q(s, at, line, gr, lo=None, hi=None, short=2, top=12):
        s.quotes += 1; m = quote_at(line, gr or '')
        if m: return s.bad(at, m)
        n = len(words(gr))
        if not short <= n <= top: s.bad(at, f'«{gr}» has {n} words; 2 to 12 wanted')
        if lo and not (IX[lo] <= IX[line] <= IX[hi]): s.bad(at, f'quotation at {line} lies outside {lo} to {hi}')
    def span(s, at, o):
        a, z = o.get('from'), o.get('to')
        if a not in IX or z not in IX: s.bad(at, f'no such lines {a} to {z}'); return None
        if IX[a] > IX[z]: s.bad(at, f'{a} comes after {z}'); return None
        return a, z
def passages(d, b, ch, c):
    want = [r['id'] for r in BASE if (r['b'], r['ch']) == (b, ch)]; prev = None
    for n, p in enumerate(d):
        at = f"{b}.{ch} #{n+1} {p.get('from')}"; sp = c.span(at, p)
        if not sp: continue
        a, z = sp
        if prev is None and a != want[0]: c.bad(at, f'the chapter begins at {want[0]}')
        if prev is not None and IX[a] not in (IX[prev], IX[prev] + 1): c.bad(at, f'gap or overlap: the passage before ends at {prev}')
        prev = z
        m = quote_at(a, p.get('starts') or '')
        if m: c.bad(at, 'starts: ' + m)
        c.one(at, 'does', p.get('does'), DOES); [c.one(at, 'also', x, DOES) for x in p.get('also', [])]
        c.one(at, 'voice', p.get('voice'), VOICE); c.one(at, 'sure', p.get('sure'), SURE); c.text(at, p, 'question', 'claim')
        if p.get('sure') != 'high' and not p.get('doubt'): c.bad(at, 'not sure, and no doubt given')
        if not p.get('rests_on'): c.bad(at, 'claim rests on no words')
        for r in p.get('rests_on', []): c.q(at + ' rests_on', r.get('line'), r.get('gr'), a, z)
        for r in p.get('reasons', []): c.text(at, r, 'why'); c.q(at + ' reasons', r.get('line'), r.get('gr'), a, z)
        if not 1 <= len(p.get('concepts', [])) <= 5: c.bad(at, 'one to five concepts wanted')
        for r in p.get('concepts', []):
            c.text(at, r, 'c', 'term'); c.one(at, 'group', r.get('group'), {1, 2, 3, 4}); c.q(at + ' concept', r.get('line'), r.get('gr'), a, z, 1)
        for r in p.get('points', []): c.one(at, 'points', r.get('to'), TO); c.q(at + ' points', r.get('line'), r.get('gr'), a, z, 1)
        for r in p.get('views', []):
            c.text(at, r, 'who', 'said'); c.one(at, 'taken', r.get('taken'), TAKEN); c.q(at + ' views', r.get('line'), r.get('gr'), a, z)
        if p.get('does') == 'reports a view' and not p.get('views'): c.bad(at, 'reports a view, and no view given')
    if prev != want[-1]: c.bad(f'{b}.{ch}', f'the chapter ends at {want[-1]}, the record at {prev}')
def questions(d, c):
    if not d: c.bad('questions', 'nothing in the file')
    for n, q in enumerate(d):
        at = f"question #{n+1}"
        if 'also_answers' in q:
            for r in q['also_answers']:
                c.text(at, r, 'q', 'says'); sp = c.span(at, r)
                if sp: c.q(f'{at} also_answers', r.get('line'), r.get('gr'), *sp)
            continue
        c.text(at, q, 'q', 'why'); c.one(at, 'status', q.get('status'), STATUS); c.one(at, 'sure', q.get('sure'), SURE)
        if not q.get('raised'): c.bad(at, 'raised nowhere')
        if q.get('status') in ('answered', 'answered in part') and not q.get('answers'): c.bad(at, 'answered, and no answer given')
        for f in ('raised', 'views', 'answers'):
            for r in q.get(f, []):
                sp = c.span(f'{at} {f}', r)
                if sp: c.q(f'{at} {f}', r.get('line'), r.get('gr'), *sp)
                if f == 'raised': c.one(at, 'how', r.get('how'), HOW)
                if f == 'answers': c.one(at, 'part', r.get('part'), PART); c.text(at, r, 'says')
                if f == 'views':
                    c.text(at, r, 'who', 'said')
                    if r.get('reply'): c.q(f'{at} reply', r.get('reply_line'), r.get('reply_gr'))
def run(path, d=None):
    c = C(); d = d if d is not None else json.load(open(path, encoding='utf-8')); f = os.path.basename(path)
    m = re.fullmatch(r'(\d)-(\d\d)\.json', f)
    if m: passages(d, int(m[1]), int(m[2]), c)
    elif 'questions' in f: questions(d, c)
    elif f.startswith('final'): final(d, c)
    else: c.bad(f, 'file name not known')
    return c, len(d)
def selftest():
    g = [{'from':'402a1','to':'403b19','starts':'Τῶν καλῶν','does':'argues','also':[],'question':'q','claim':'c','voice':'own','rests_on':[{'line':'402a1','gr':'τὴν εἴδησιν'}],'reasons':[],'concepts':[{'c':'x','term':'x','group':1,'line':'402a1','gr':'εἴδησιν'}],'views':[],'sure':'high'}]
    assert not run('1-01.json', g)[0].e, run('1-01.json', g)[0].e
    def t(name, f):
        d = copy.deepcopy(g); f(d); e = run('1-01.json', d)[0].e; print(('caught ' if e else 'MISSED ') + name, e[:1]); return bool(e)
    P = lambda d: d[0]
    ok = [t('wrong ending', lambda d: P(d)['rests_on'][0].update(gr='τὴν εἴδησις')), t('wrong accent', lambda d: P(d)['rests_on'][0].update(gr='τὴν εἰδησιν')),
      t('wrong line', lambda d: P(d)['rests_on'][0].update(line='402a2')), t('joined phrases', lambda d: P(d)['rests_on'][0].update(gr='Τῶν τιμίων')),
      t('part of a word', lambda d: P(d)['rests_on'][0].update(gr='τὴν εἴδησ')), t('gap at end', lambda d: P(d).update(to='403b18')), t('gap at start', lambda d: P(d).update({'from':'402a2','starts':'ἑτέραν ἑτέρας'})),
      t('no words for claim', lambda d: P(d).update(rests_on=[])), t('empty file', lambda d: d.clear()), t('bad kind', lambda d: P(d).update(does='muses')), t('quote outside passage', lambda d: P(d)['rests_on'][0].update(line='403b20',gr='Ἐπισκοποῦντας δὲ περὶ')),
      t('gap in the middle', lambda d: (P(d).update(to='402a4'), d.append(dict(copy.deepcopy(g[0]), **{'from':'402a7','starts':'φύσεως','rests_on':[{'line':'402a7','gr':'ἐπιζητοῦμεν δὲ'}],'concepts':[{'c':'x','term':'x','group':1,'line':'402a7','gr':'ἐπιζητοῦμεν'}]}))))]
    sys.exit(0 if all(ok) else 1)
if __name__ == '__main__':
    if '--selftest' in sys.argv: selftest()
    fs = sys.argv[1:]; tot = 0
    if not fs: sys.exit('no files given')
    for f in fs:
        c, n = run(f); tot += len(c.e); print(f'{f}: {n} entries, {c.quotes} quotations checked, {len(c.e)} errors'); [print('  ' + x) for x in c.e]
    sys.exit(1 if tot else 0)
