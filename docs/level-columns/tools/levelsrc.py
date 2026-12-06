# For each level file and slot: which public text field its anchor words come from.
# Long words (>=7 letters) only: translation-specific vocabulary. Reports the share found in each live field.
import json, glob, re, sys, collections
W, S = sys.argv[1], sys.argv[2]
word = re.compile(r"[A-Za-z’'-]+")
worst = []
for f in sorted(glob.glob(f'{W}/pipeline/data/level/*/book-*.json')):
    w, b = f.split('/')[-2], f.split('/')[-1]
    live = json.load(open(f'{S}/live/{w}/{b}'))
    fields = collections.defaultdict(set)
    def walk(x, key=None):
        if isinstance(x, str):
            if key: fields[key].update(t.lower() for t in word.findall(re.sub(r'<[^>]+>', ' ', x)))
        elif isinstance(x, dict):
            for k, v in x.items(): walk(v, k if k not in ('text',) else key)
        elif isinstance(x, list):
            for v in x: walk(v, key)
    for seg in live['segments']:
        for k, v in seg.items():
            if k in ('id', 'column', 'chapterStarts', 'greek'): continue
            walk(v, k)
    d = json.load(open(f))
    for key, t in d['t'].items():
        longw = [a[5].lower() for a in t['a'] if len(a[5]) >= 7]
        if not longw: continue
        share = {k: sum(x in v for x in longw) / len(longw) for k, v in fields.items()}
        best = max(share, key=share.get)
        worst.append((share[best], w, b, key, best, len(longw)))
for s, w, b, key, best, n in sorted(worst)[:15]:
    print(f'{s:.3f} {w} {b} {key} -> {best} (n={n})')
print('files', len({(w, b) for _, w, b, *_ in worst}), 'slots', len(worst), 'min share', min(worst)[0])
