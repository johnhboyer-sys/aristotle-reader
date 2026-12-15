"""Count Bekker ticks per work x slot in build/dist (public build). stdlib only.
usage: python3 dist_ticks.py [dist_dir] > dist_ticks.json"""
import json, glob, collections, sys
dist = sys.argv[1] if len(sys.argv) > 1 else '/Users/johnboyer/Developer/aristotle-reader/build/dist'
res = collections.defaultdict(lambda: collections.defaultdict(lambda: {'real': 0, 'interp': 0, 'chunks': 0}))
for f in sorted(glob.glob(dist + '/*/book-*.json')):
    w = f.split('/')[-2]
    d = json.load(open(f))
    for s in d['segments']:
        def add(slot, piece):
            if not piece or not piece.get('text'): return
            r = res[w][slot]; r['chunks'] += 1
            for t in piece.get('bekker') or []:
                r['real' if t.get('real') else 'interp'] += 1
        add('english', s.get('english'))
        for p in s.get('ross') or []: add('ross', p)
        for p in s.get('third') or []: add('third', p)
        for k, v in (s.get('overlays') or {}).items():
            for p in v: add('ov:' + k, p)
print(json.dumps(res, indent=1))
