"""The two blind readings beside each other. python3 -I compare.py OUT READ GROUP   (GROUP: pn, ma, ia, pa1 ... or several, comma between)
Writes OUT/first-GROUP.json, prints how often they agree and who needs a third reader."""
import collections, glob, json, re, sys
# pn-1 to pn-4 were read with a sentence count that missed a stop after a closing bracket or quotation mark; these had the wrong count
RECOUNT = '436a20 436b1 438b30 439a1 439a30 439b1 441b30 442a1 443a25 445a20 445a25 445b10 448a30 448b1 450b25 451a30 452a20 452b15'.split()
O, D, G = sys.argv[1:4]; T = {t['bekker']: t for t in json.load(open(f'{O}/ticks.json'))}; OPEN = {c['greek'][0][0] for c in json.load(open(f'{O}/chapters.json')).values()} | {'469a25', '673b1'}      # no third reader here: a chapter's first line stands on its first word (settle.py), and the numbers at a chapter's edge are read in chapters.py
for grp in G.split(','):
    out = []; ps = sorted(glob.glob(f'{D}/packets/{grp}-*.json'), key=lambda p: int(re.search(r'-(\d+)\.json', p)[1]))
    for p in ps:
        g = p.rsplit('/', 1)[1]; a, b = (json.load(open(f'{D}/{x}/{g}')) for x in 'ab'); want = json.load(open(p))['want']
        assert want == [x['n'] for x in a] == [x['n'] for x in b], g
        out += [dict(n=x['n'], a=x, b=y) for x, y in zip(a, b)]
    assert out, 'nothing examined'
    for x in out:
        t, a, b = T[x['n']], x['a'], x['b']; d = abs(a['i'] - b['i']); why = []; oa, ob = a.get('objection'), b.get('objection'); x['stand'] = None
        # John's setting for a column's first line: both name R3's word, both object, and agree on a better one within two words -> theirs
        if x['n'] not in RECOUNT and t.get('top') and oa and ob and d <= 2 and abs(oa['i'] - ob['i']) <= 2: x['stand'] = oa['i']
        else:
            if x['n'] in RECOUNT and {a['rule'], b['rule']} & {'R3', 'R4', 'R5'}: why.append('count corrected')
            if d > 2: why.append('differ')
            if a['free'] or b['free']: why.append('free')
            if oa or ob: why.append('objection')
            if not why and t['rules'] is not None and min(abs(t['rules'] - a['i']), abs(t['rules'] - b['i'])) > 2: why.append('script elsewhere')      # both readers may share a blind spot
            if not why and t['rules'] is None: why.append('script has no place')
        if x['n'] in OPEN: why = []
        x.update(gap=d, third=why, rules=t['rules'], by=t['by'], now=t['now'])
    json.dump(out, open(f'{O}/first-{grp}.json', 'w'), ensure_ascii=False, indent=0)
    n = [x['gap'] for x in out]; print(f'== {grp}: {len(out)} numbers; same word', sum(d == 0 for d in n), 'within 2', sum(d <= 2 for d in n), '3-5', sum(3 <= d <= 5 for d in n), 'over 5', sum(d > 5 for d in n))
    print('   column starts where both object and agree:', sum(x['stand'] is not None for x in out), '; third reader:', sum(bool(x['third']) for x in out), dict(collections.Counter(w for x in out for w in x['third'])))
    ok = [x for x in out if x['gap'] <= 2 and x['rules'] is not None]
    for r in sorted({x['by'] for x in ok}): v = [x for x in ok if x['by'] == r]; print(f"   script {r}: {len(v)} agreed, readers elsewhere (over 2) {sum(min(abs(x['rules'] - x['a']['i']), abs(x['rules'] - x['b']['i'])) > 2 for x in v)}")
