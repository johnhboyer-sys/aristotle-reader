"""Where the proposed numbers stand in a built Rhetoric: python3 -I landed.py DIST HERE OUTROOT LEVEL_COLUMNS_DIR SLOT"""
import bisect, collections, json, re, sys
D, H, O, LC, s = sys.argv[1:6]
def part(src, a, e): i = src.index(a); return src[i:src.index(e, i)]
co = open(f'{LC}/audit/links-other/common_o.py', encoding='utf-8').read(); exec(part(co, 'WRE = ', '# key ->')); exec(part(co, 'def rebuild', 'def load_units'))
B = {b: json.load(open(f'{D}/Rhet/book-{b:02d}.json')) for b in (1, 2, 3)}; R = json.load(open(f'{H}/{s}/result.json')); C = json.load(open(f'{O}/{s}/chapters.json')); at, same, dup = {}, 0, []
for k in C:
    b, ch = k.split('.'); r = rebuild(B[int(b)], [ch], s); same += r['words'] == C[k]['words']
    for _, off, real, pg, n in r['ticks']:
        if f'{pg}{n}' in at: dup.append(f'{pg}{n}')
        at[f'{pg}{n}'] = (k, bisect.bisect_left(r['wstart'], off), real)
allt = collections.Counter(f"{x['id'].split(':')[1]}{t['n']}" for b in B for x in B[b]['segments'] for p in ([x[s]] if isinstance(x.get(s), dict) else x.get(s) or []) for t in p.get('bekker', []))
ok = [r for r in R if r['n'] in at and at[r['n']][:2] == (r['chapter'], r['i'])]; off = [(r['n'], r['how'], (r['chapter'], r['i']), at.get(r['n'], 'none' if r['n'] not in allt else 'at the end of its piece')) for r in R if r not in ok]
print(s, 'chapters with the same words', same, 'of', len(C), '; on the proposed word', len(ok), 'of', len(R), '; not:', off[:40], '; doubled', dup, '; numbers built but not proposed', [n for n in allt if n not in {r['n'] for r in R}])
if s == 'english': print('notes', sum(len((x.get('english') or {}).get('notes') or []) for b in B for x in B[b]['segments']), 'markers', collections.Counter(m['kind'] for b in B for x in B[b]['segments'] for m in (x.get('english') or {}).get('markers') or []))
