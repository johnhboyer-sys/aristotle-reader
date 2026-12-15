import json, collections
d = json.load(open('column_starts.json'))['summary']
CTRL = {'Plant', 'RhetAl', 'Prob', 'Spir', 'Lin', 'Insomn'}   # manifests with anchor_cuts: true
def agg(keys):
    c = collections.Counter()
    for k in keys:
        for x, v in d[k].items(): c[x] += v
    return c
def line(name, c):
    t = c['tested']; b = c['base_n']
    if not t: return f"| {name} | {c['pieces']} | 0 | - | - | - |"
    bs = (c['base_short>=2'] + c['base_long>=2'])
    return (f"| {name} | {c['pieces']} | {t} | {c['abs>=2']} ({100*c['abs>=2']/t:.0f}%) | {c['abs>=3']} ({100*c['abs>=3']/t:.0f}%) "
            f"| {100*bs/b:.1f}% |")
print('| work/slot | col-start pieces | tested | abs late >=2 lines | >=3 lines | baseline: interior 5-line intervals off by >=2 |')
print('|---|---|---|---|---|---|')
prim = sorted(k for k in d if k.endswith('|english') or 'ross' in k or 'third' in k or 'ov:' in k)
for k in sorted(d):
    w = k.split('|')[0]
    print(line(k.replace('|', ' / ') + (' (anchor_cuts)' if w in CTRL else ''), collections.Counter(d[k])))
print()
ctrl = agg([k for k in d if k.split('|')[0] in CTRL])
test = agg([k for k in d if k.split('|')[0] not in CTRL and d[k].get('tested')])
print('CONTROL (anchor_cuts)', line('ctrl', ctrl)); print('TREATED (all other tested)', line('treated', test))
sa = lambda ks: (sum(d[k].get('starts_after_terminal', 0) for k in ks), sum(d[k].get('with_prev', 0) for k in ks))
print('sentence-start share, non-anchor_cuts english slots', sa([k for k in d if k.endswith('|english') and k.split('|')[0] not in CTRL and k.split('|')[0] not in ('EN', 'Rhet', 'Isa')]))
print('sentence-start share, anchor_cuts', sa([k for k in d if k.split('|')[0] in CTRL]))
