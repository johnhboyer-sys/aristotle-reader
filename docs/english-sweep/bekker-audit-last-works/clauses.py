"""The numbers where R6 turns on a count: python3 -I clauses.py WORK READ HERE K [BOOKS]. A number is taken when its clause opens three to fifteen words earlier with a word linked to its own line.
Those again.py already picked are left out. Writes packet rWORK-K for two fresh readers: options without reasons or sources."""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from again import block
W_, R, H, K = sys.argv[1:5]; lo, hi = map(int, sys.argv[5].split('-')) if len(sys.argv) > 5 else (1, 99); C = json.load(open(f'{R}/chapters.json'))['chapters']; B = re.compile(r"[.;:,?!—–\n(\"“‘]"); ns, rows = [], []
done = {n for f in glob.glob(f'{R}/packets/r{W_}-[0-9].json') if not f.endswith(f'-{K}.json') for n in json.load(open(f))}
for r in json.load(open(f'{H}/{W_}/result.json')):
    n = r['n']; c = C[r['chapter']]; lk = c['links']
    if n in done or not lo <= int(r['chapter'].split('.')[0]) <= hi or r['rule'] not in ('R1', 'R2', 'R6', 'R7') or r['how'] in ('chapter opening', 'seam') or r['untranslated'] or re.search('[ab]1$', n): continue
    i = q = r['i']
    while q > 0 and not B.search(c['raw'][c['wend'][q - 1]:c['wstart'][q]]): q -= 1
    if r['rule'] == 'R6' and q == i:            # the number has been moved back: was the count close?
        i = next((x for x in sorted({r['script'], *r['readers'], *(int(w) for w, v in lk.items() if n in v and int(w) > q)} - {None}) if x > q + 2), q)
        own = sum(n in lk.get(str(k), []) for k in range(q, i)); oth = sum(bool(lk.get(str(k))) and n not in lk[str(k)] for k in range(q, i))
        if not oth or own - oth > 1: continue
    if not 2 < i - q <= 15: continue
    f = next((k for k in range(q, i) if lk.get(str(k))), None)
    if f is None or n not in lk[str(f)]: continue
    ns.append(n); rows.append(block(c, r, sorted({q, i, r['i'], *r['readers']} | ({r['script']} - {None})), r['chapter']))
open(f'{R}/packets/r{W_}-{K}.md', 'w').write('\n'.join(rows)); json.dump(ns, open(f'{R}/packets/r{W_}-{K}.json', 'w')); print(len(ns), sum(map(len, rows)), ns)
