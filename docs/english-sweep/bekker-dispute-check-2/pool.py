"""The disputed numbers of the works audited here: which are to be read once more by each model. python3 -I pool.py READ OUT
In dispute: two of the audit's blind readings over two words apart; or settled by a deciding reader or by three of the readings; or placed by R5. Left out: column starts (R3: both words are
listed for John), chapter openings, seam numbers, untranslated lines, what is unsettled, and numbers an end check of each model has already read."""
import collections, glob, json, os, re, sys
R, O = sys.argv[1:3]; H = os.path.dirname(os.path.abspath(__file__)); out = {}
WORKS = ['GA', 'HA', 'Prob', 'RhetAl', 'Oec', 'Mech', 'Phgn', 'Mirab', 'VV', 'MXG', 'Col', 'Aud', 'Lin', 'Spir', 'Vent']
where = lambda w: f"{H}/../bekker-audit-{'ga-ha' if w in ('GA', 'HA') else 'last-works'}/{w}/result.json"
def readings(w):
    """every blind reading of each number, by the set it was read in: {n: [(set, model, reading)]}"""
    V = collections.defaultdict(list)
    for f in sorted(glob.glob(f'{R}/{w}/answers/*.json')):
        s = os.path.basename(f)[:-5]
        if s == 'x': continue
        second = SECOND(w, s)
        for x in json.load(open(f)):
            if 'i' in x: V[x['n']].append((s, 'second' if second else 'own', x))
    return V
def SECOND(w, s): return s in (f's9{w}-c', f'm{w}-c') or (s == f's2{w}-c' and w not in ('GA', 'HA')) or bool(re.match(rf'(q|z){w}-', s))      # GA's s2 set was read by the readers' own model
if __name__ == '__main__':
    tot = collections.Counter()
    for w in WORKS:
        V = readings(w); res = json.load(open(where(w))); pick = []; why = collections.Counter()
        for r in res:
            n = r['n']
            if re.search('[ab]1$', n) or r['how'] in ('chapter opening', 'seam', 'unsettled') or r['untranslated']: continue
            own = [x['i'] for s, m, x in V[n] if m == 'own' and not re.match(r's\d?' + w, s)]
            c = 'readings apart' if own and max(own) - min(own) > 2 else 'decided' if re.search('third|three', r['how']) else 'R5' if r['rule'] == 'R5' else None
            if not c: continue
            e = {m for s, m, x in V[n] if re.match(rf's\d?{w}-c|m{w}-c', s)}
            if e == {'own', 'second'}: why['read by both'] += 1; continue
            pick.append(n); why[c] += 1
        out[w] = pick; tot.update(why); print(w, len(pick), dict(why))
    json.dump(out, open(O, 'w')); print(sum(map(len, out.values())), dict(tot))
