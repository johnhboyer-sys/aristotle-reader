"""python3 -I score.py OUT READ            the second model against the audits
python3 -I score.py OUT READ --fresh PARTS writes READ/packets/f-N for a fresh reader of the main model: every number where the second model is over two words from the audit, with as many
                                           numbers where it is not (seed 'fresh-20261224'), shuffled, in the same blocks, not marked
python3 -I score.py OUT READ --final       with the fresh readings: who sides with whom, by work and rule"""
import collections, glob, json, random, sys
O, D = sys.argv[1:3]; A = json.load(open(f'{O}/key.json')); B = json.load(open(f'{O}/key-d.json')); K = {**A, **B}      # A: 60 at random a work; B: 30 more a work, from the numbers that had been in dispute
WORKS = ['Meta', 'Phys', 'Cael', 'DA', 'GC', 'Mete', 'Rhet', 'Pol']; S = {}
for w in [w + d for w in WORKS for d in ('', '-d')]:
    try: S.update({f'{w.split("-")[0]} {x["n"]}': x for x in json.load(open(f'{D}/second/{w}.json'))})
    except FileNotFoundError: pass
better = lambda x: (x.get('objection') or {}).get('i')
def against(x, i):
    """same: within two words. own: another word, but the reader's better word is this one. apart: neither"""
    return 'same' if abs(x['i'] - i) <= 2 else 'own' if better(x) is not None and abs(better(x) - i) <= 2 else 'apart'
if '--fresh' in sys.argv:
    P = int(sys.argv[-1]); dis = [k for k, x in S.items() if against(x, K[k]['i']) != 'same']; ok = [k for k in S if k not in dis]; g = random.Random('fresh-20261224'); mix = dis + g.sample(ok, len(dis)); g.shuffle(mix); json.dump(dict(disputed=dis, controls=[k for k in mix if k not in dis]), open(f'{O}/fresh-key.json', 'w'))
    for p in range(P):
        b = mix[p * len(mix) // P:(p + 1) * len(mix) // P]; ch = {}; W = {}
        for k in b:
            w = k.split()[0]; q = json.load(open(f'{D}/packets/{w}{"" if k in A else "-d"}.json')); ch[k] = f'{w} {K[k]["chapter"]}'; W[ch[k]] = q['words'][K[k]['chapter']]
        open(f'{D}/packets/f-{p + 1}.md', 'w').write('\n'.join(K[k]['block'].replace(f'## {K[k]["n"]} ', f'## {k} ', 1) for k in b)); json.dump(dict(want=b, chapter=ch, words=W), open(f'{D}/packets/f-{p + 1}.json', 'w')); print(f'f-{p + 1}', len(b))
    sys.exit()
def table(ks, name):
    a = [k for k in ks if not K[k]['top']]; t = [k for k in ks if K[k]['top']]; c = lambda q, v: sum(against(S[k], K[k]['i']) == v for k in q); r = lambda n, d: f'{n} ({100 * n / d:.0f}%)' if d else '-'
    print(f"| {name} | {len(a)} | {r(c(a, 'apart'), len(a))} | {c(a, 'own')} | {len(t)} | {c(t, 'apart')} | {c(t, 'own')} |")
print('| | numbers, column starts apart | on another place | gives another word but ours as better | column starts | on another place | ours as better |\n|---|---|---|---|---|---|---|')
for w in WORKS:
    ks = [k for k in S if k in A and k.startswith(w + ' ')]
    if ks: table(ks, w)
table([k for k in S if k in A], 'all'); q = [k for k in S if k in A and not K[k]['top']]; bad = lambda ks: sum(against(S[k], K[k]['i']) == 'apart' for k in ks)
print('\n| | the first two readers had agreed | had been in dispute (random draw) | had been in dispute (30 more) | disputed, both draws |\n|---|---|---|---|---|')
for w in WORKS + ['all']:
    m = lambda k: w == 'all' or k.startswith(w + ' '); u = [k for k in q if m(k) and not K[k]['disputed']]; v = [k for k in q if m(k) and K[k]['disputed']]; x = [k for k in S if k in B and m(k)]; f = lambda ks: f'{bad(ks)} of {len(ks)}' + (f' ({100 * bad(ks) / len(ks):.0f}%)' if len(ks) > 20 else ''); print(f'| {w} | {f(u)} | {f(v)} | {f(x)} | {f(v + x)} |')
for nm, ks in (('random draw', q), ('disputed, both draws', [k for k in S if not K[k]['top'] and K[k]['disputed']])): print(f'\nby the audit’s rule, {nm}:', {r: f"{bad([k for k in ks if K[k]['rule'] == r])} of {sum(K[k]['rule'] == r for k in ks)}" for r in ('R1', 'R2', 'R4', 'R5', 'R6', 'R7')})
print('chapter openings:', bad([k for k in q if K[k]['opens']]), 'of', sum(K[k]['opens'] for k in q))
if '--final' in sys.argv:
    FK = json.load(open(f'{O}/fresh-key.json')); Y = {}
    for f in glob.glob(f'{D}/fresh/f-*.json'): Y.update({x['n']: x for x in json.load(open(f))})
    def side(k):
        y, x = Y[k], S[k]; me = against(y, K[k]['i']); a = me != 'apart'; m = [x['i']] + ([better(x)] if better(x) is not None else []); n = [y['i']] + ([better(y)] if better(y) is not None else [])
        s = min(abs(p - q_) for p in m for q_ in n) <= 2 if K[k]['top'] else abs(y['i'] - x['i']) <= 2 or better(x) is not None and abs(y['i'] - better(x)) <= 2 or better(y) is not None and abs(better(y) - x['i']) <= 2
        if abs(y['i'] - K[k]['i']) <= 2: return 'audit'
        if abs(y['i'] - x['i']) <= 2 and not (a and K[k]['top']): return 'second' if not a else 'second, but names the audit’s word as better'
        return 'audit' if a else 'second' if s else 'neither'
    C = [k for k in FK['controls']]; print('\ncontrols (second model and audit agree): fresh reader apart', sum(against(Y[k], K[k]['i']) == 'apart' for k in C), 'of', len(C), [(k, K[k]['i'], Y[k]['i']) for k in C if against(Y[k], K[k]['i']) == 'apart'])
    for t in (False, True):
        d = [k for k in FK['disputed'] if K[k]['top'] == t and against(S[k], K[k]['i']) == 'apart']; print('\n' + ('column starts' if t else 'column starts apart') + f': the second model is elsewhere on {len(d)};', dict(collections.Counter(side(k) for k in d)), '| where the first two had agreed', dict(collections.Counter(side(k) for k in d if not K[k]['disputed'])), '| had been in dispute', dict(collections.Counter(side(k) for k in d if K[k]['disputed'])))
        for w in WORKS: print('  ', w, dict(collections.Counter(side(k) for k in d if k.startswith(w + ' '))))
        print('   by rule', {r: dict(collections.Counter(side(k) for k in d if K[k]['rule'] == r)) for r in ('R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7') if any(K[k]['rule'] == r for k in d)})
        for k in d: print('     ', k, side(k), '| audit', K[k]['rule'], K[k]['i'], K[k]['words'], '|', K[k]['how'], '| second', S[k]['rule'], S[k]['i'], S[k]['w'], better(S[k]), '| fresh', Y[k]['rule'], Y[k]['i'], Y[k]['w'], better(Y[k]), '|', K[k]['greek'], '|', S[k]['why'][:110], '|', Y[k]['why'][:110])
    Z = {}      # the second model's own second reading of the same packets, blind to its first
    for f in glob.glob(f'{D}/again/f-*.json'): Z.update({x['n']: x for x in json.load(open(f))})
    if Z:
        def again(k): return 'back on the audit’s word' if abs(Z[k]['i'] - K[k]['i']) <= 2 else 'its first answer again' if abs(Z[k]['i'] - S[k]['i']) <= 2 else 'names the audit’s word as better' if against(Z[k], K[k]['i']) == 'own' else 'a third place'
        for t in (False, True):
            d = [k for k in FK['disputed'] if k in Z and K[k]['top'] == t and against(S[k], K[k]['i']) == 'apart']; print('\nthe second model read again,', 'column starts' if t else 'column starts apart', f'({len(d)}):', dict(collections.Counter(again(k) for k in d)), '| by the fresh reader’s side', {s_: dict(collections.Counter(again(k) for k in d if side(k) == s_)) for s_ in ('audit', 'second', 'neither')})
        C = [k for k in FK['controls'] if k in Z]; print('controls: the second model, read again, apart from the audit on', sum(against(Z[k], K[k]['i']) == 'apart' for k in C), 'of', len(C), [k for k in C if against(Z[k], K[k]['i']) == 'apart'])
    dq = lambda ks: f"{len(ks)} read, {sum(against(S[k], K[k]['i']) == 'apart' for k in ks)} apart, {sum(k in Y and against(S[k], K[k]['i']) == 'apart' and side(k) == 'second' for k in ks)} with both later readers against the audit"
    L = [k for k in S if not K[k]['top']]; print('\nagreed:', dq([k for k in L if not K[k]['disputed']])); D_ = [k for k in L if K[k]['disputed']]; print('in dispute:', dq(D_))
    for nm, key in (('rule', lambda k: K[k]['rule']), ('how it was settled', lambda k: f"{k.split()[0]}: {K[k]['how']}"), ('work', lambda k: k.split()[0])):
        print(f'in dispute, by {nm}:'); [print('   ', v, '|', dq([k for k in D_ if key(k) == v])) for v in sorted({key(k) for k in D_})]
