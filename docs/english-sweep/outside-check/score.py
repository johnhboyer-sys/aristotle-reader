"""Scores the outside readers: python3 -I score.py KEY.json NAME=ANSWERS.txt [NAME=ANSWERS.txt ...] [--list]      python3 -I score.py --selftest
An answer is a line "017 | first three words". The words are looked for in that number's passage. "Within two" is the audits' own measure.
Words that come twice in the passage count as ambiguous: the nearer to our place is taken, which favours us, so they are counted and named. Words not found count as not answered."""
import collections, json, re, sys
low = lambda s: [w.lower().replace('’', "'") for w in re.findall(r"[A-Za-z’'-]+", re.sub(r'‹\d+›', '', s))]
sq = lambda ws: re.sub('[^a-z]', '', ' '.join(ws).lower())
def read(text, K):
    """{number: word}, and what went wrong"""
    A, bad = {}, collections.defaultdict(list)
    for l in text.splitlines():
        m = re.match(r'\W*(\d{3})\s*[|:]\s*(.+)$', l)
        if not m: continue
        k, w = m[1], low(m[2])
        if k not in K: bad['no such number'].append(k); continue
        if k in A: bad['answered twice, the last kept'].append(k)
        W = K[k]['words']; t = sq(w); find = lambda t: [i for i in range(len(W)) if t and any(h and sq([h] + W[i + 1:i + 12]).startswith(t) for h in {W[i], W[i].split('-')[-1]})]; hit = find(t)      # letters only; a hyphen that stands for a dash may be read as one
        if not hit and len(w) > 2: hit = find(sq(w[:2])); hit = hit if len(hit) == 1 else []      # a slip after the first words: two are enough if they stand once
        if not hit: bad['words not in the passage'].append(k); A.pop(k, None); continue
        if len(hit) > 1: bad['ambiguous'].append(k)
        A[k] = min(hit, key=lambda i: abs(i - K[k]['word']))
    bad['not answered'] = [k for k in K if k not in A]; return A, dict(bad)
def off_by(v, w):
    """words between w and the settled place, or the nearer of two where John accepted two"""
    return min((w - z for z in [v['word'], *v.get('also', [])]), key=abs)
def rate(d): d = list(d); n = sum(abs(x) <= 2 for x in d); return f'{n} of {len(d)}' + (f' ({100 * n / len(d):.0f}%)' if len(d) >= 10 else '') if d else '-'
def table(K, R, group, title):
    print(f'\n## {title}\n\n| | ' + ' | '.join(R) + (' | they agree | both against us, together |' if len(R) == 2 else ' |') + '\n|---' * 1 + '|---' * (len(R) + (2 if len(R) == 2 else 0)) + '|')
    G = collections.defaultdict(list)
    for k in K: G[group(k)].append(k)
    for v in sorted(G, key=str):
        row = [rate(off_by(K[k], A[k]) for k in G[v] if k in A) for A in R.values()]
        if len(R) == 2: a, b = R.values(); c = [k for k in G[v] if k in a and k in b]; row += [rate(a[k] - b[k] for k in c), str(sum(abs(a[k] - b[k]) <= 2 and abs(off_by(K[k], a[k])) > 2 and abs(off_by(K[k], b[k])) > 2 for k in c))]
        print(f'| {v} | ' + ' | '.join(row) + ' |')
def report(K, R, bads, full):
    for n, b in bads.items(): print(f'{n}: {len(R[n])} of {len(K)} read;', '; '.join(f'{w} {len(v)}{": " + " ".join(v[:12]) if v else ""}' for w, v in b.items()))
    ours = {k: v for k, v in K.items() if v['kind'] != 'john'}; john = {k: v for k, v in K.items() if v['kind'] == 'john'}
    table(ours, R, lambda k: {'agreed': '1 our first two readers agreed', 'disputed': '2 once disputed'}[K[k]['kind']], 'Against our place: within two words'); table(ours, R, lambda k: K[k]['rule'], 'By our rule'); table(ours, R, lambda k: K[k]['id'], 'By work'); table(ours, R, lambda k: 'column start' if K[k]['top'] else 'other line', 'Column starts')
    table(john, R, lambda k: 'lines John tapped', 'Against John: within two words'); table(john, R, lambda k: K[k]['id'], 'Against John, by work')
    if full or len(R) == 2:
        print('\n## The numbers' + (' where both are against us, at the same place' if len(R) == 2 and not full else '') + '\n\n| | line | rule | settled | ours | ' + ' | '.join(R) + ' |\n|---' + '|---' * (4 + len(R)) + '|')
        for k, v in K.items():
            d = [A.get(k) for A in R.values()]; off = [x is not None and abs(off_by(v, x)) > 2 for x in d]
            if any(off) if full or len(R) != 2 else all(off) and abs(d[0] - d[1]) <= 2: print(f"| {k} | {v['id']} {v['n']} | {v['rule']} | {'John' if v['kind'] == 'john' else v['how']} | {' '.join(v['words'][v['word']:v['word'] + 5])} | " + ' | '.join('-' if x is None else ' '.join(v['words'][x:x + 5]) + ('' if o else ' (same)') for x, o in zip(d, off)) + ' |')
def selftest():
    w = 'the cat sat on the mat and the cat slept by the old warm fire-in peace'.split(); K = {f'{z:03d}': dict(kind=['agreed', 'disputed', 'john'][z % 3], id='X', n=str(z), rule='R1', how='two', top=False, word=5, words=w) for z in range(1, 7)}
    A, b = read('001 | mat and the\n002 | old warm fire\n003 | the cat\n004 | no such words\n- 005: MAT, and the\n006 | in peace\n999 | mat and\nMODEL: x', K)
    assert A == {'001': 5, '002': 12, '003': 7, '005': 5, '006': 14}, A; assert b['ambiguous'] == ['003'] and b['words not in the passage'] == ['004'] and b['not answered'] == ['004'] and b['no such number'] == ['999'], b
    assert rate([0, 2, 3]) == '2 of 3'; report(K, {'a': A, 'b': dict(A, **{'002': 11})}, {'a': b, 'b': {}}, False); print('\nselftest OK')
if sys.argv[1:] == ['--selftest']: selftest(); sys.exit()
K = json.load(open(sys.argv[1])); R, B = {}, {}
for a in sys.argv[2:]:
    if '=' in a: n, f = a.split('=', 1); R[n], B[n] = read(open(f, encoding='utf-8').read(), K)
report(K, R, B, '--list' in sys.argv)
