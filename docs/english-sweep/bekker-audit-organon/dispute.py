"""Every number ever in dispute, or resting on R5 or a deciding reader, for one blind reading by each model. python3 -I dispute.py WORK OUT READ
Left out: John's lines, and numbers that both a Sonnet reader and a later Opus reader (d, e, f, or an end check) have already read blind. Packets u1..; answers u<k>-o (Opus) and u<k>-s (Sonnet).
Method of docs/english-sweep/bekker-second-model-check (branch claude/bekker-audit-pa-parva)."""
import glob, json, os, sys
K, O, R = sys.argv[1:4]; H = os.path.dirname(os.path.abspath(__file__)); rows = json.load(open(f'{H}/{K}/result.json')); F = {}
for f in glob.glob(f'{H}/{K}/first-*.json'): F.update({x['n']: x for x in json.load(open(f))})
SON = {'APr': ['f1-g', 's2-a'], 'APo': ['f1-g', 's2-a', 's4-a', 's5-a'], 'Int': ['f1-g', 's2-a'], 'Cat': ['f1-g', 's2-a', 's3-a']}[K]; got = lambda fs: {x['n'] for f in fs if os.path.exists(f'{R}/answers/{f}.json') for x in json.load(open(f'{R}/answers/{f}.json'))}
opus = [os.path.basename(f)[:-5] for p in ('d*-d', 'e*-e', 'f*-f', 's*-a') for f in glob.glob(f'{R}/answers/{p}.json')]; opus = got([f for f in opus if f not in SON]); son = got(SON)
pool = [r for r in rows if r['how'] != 'John' and (F[r['n']]['third'] or r['rule'] == 'R5' or r['how'] not in ('two', 'two, over R3') or abs(r['readers'][0] - r['readers'][1]) > 2)]
X = [r for r in pool if not (r['n'] in son and r['n'] in opus)]; json.dump([r['n'] for r in pool], open(f'{R}/dispute.json', 'w'))
src = open(f'{H}/lone.py').read(); sys.argv = ['', K, O, R]; ns = dict(__name__='x', __file__=f'{H}/lone.py'); exec(src, ns); N = max(1, round(len(X) / 45))
for k in range(N):
    b = X[k * len(X) // N:(k + 1) * len(X) // N]; open(f'{R}/packets/u{k + 1}.md', 'w').write('\n'.join(map(ns['block'], b))); json.dump([r['n'] for r in b], open(f'{R}/packets/u{k + 1}.json', 'w'))
print(K, 'in question', len(pool), '; read by both already', len(pool) - len(X), '; to read', len(X), 'in', N)
